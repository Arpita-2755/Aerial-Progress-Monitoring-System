import json
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim


class ProgressVisionEngine:
    """Computer vision pipeline for aerial construction progress monitoring."""

    def __init__(self, processed_folder, enable_yolo=False, yolo_model_path=None):
        self.processed_folder = Path(processed_folder)
        self.processed_folder.mkdir(parents=True, exist_ok=True)
        self.enable_yolo = enable_yolo
        self.yolo_model_path = yolo_model_path
        self._yolo_model = None

    def _load_image(self, path):
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f"Unable to read image: {path}")
        return image

    def _resize_pair(self, image_a, image_b, width=960):
        h_a, w_a = image_a.shape[:2]
        scale = width / max(w_a, 1)
        new_a = cv2.resize(image_a, (width, int(h_a * scale)), interpolation=cv2.INTER_AREA)
        new_b = cv2.resize(image_b, (new_a.shape[1], new_a.shape[0]), interpolation=cv2.INTER_AREA)
        return new_a, new_b

    def align_images(self, reference, target):
        reference, target = self._resize_pair(reference, target)
        gray_ref = cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY)
        gray_target = cv2.cvtColor(target, cv2.COLOR_BGR2GRAY)

        orb = cv2.ORB_create(1500)
        keypoints_ref, descriptors_ref = orb.detectAndCompute(gray_ref, None)
        keypoints_target, descriptors_target = orb.detectAndCompute(gray_target, None)

        if descriptors_ref is None or descriptors_target is None or len(keypoints_ref) < 8 or len(keypoints_target) < 8:
            return reference, target, {"aligned": False, "reason": "Insufficient feature matches"}

        matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = sorted(matcher.match(descriptors_ref, descriptors_target), key=lambda item: item.distance)
        matches = matches[: min(80, len(matches))]

        if len(matches) < 8:
            return reference, target, {"aligned": False, "reason": "Too few reliable matches"}

        src = np.float32([keypoints_target[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
        dst = np.float32([keypoints_ref[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
        matrix, inliers = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        if matrix is None:
            return reference, target, {"aligned": False, "reason": "Homography failed"}

        aligned = cv2.warpPerspective(target, matrix, (reference.shape[1], reference.shape[0]))
        inlier_count = int(inliers.sum()) if inliers is not None else 0
        return reference, aligned, {"aligned": True, "matches": len(matches), "inliers": inlier_count}

    def estimate_completion(self, image_path):
        image = self._load_image(image_path)
        resized = cv2.resize(image, (800, int(image.shape[0] * 800 / image.shape[1])), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

        saturation = hsv[:, :, 1]
        value = hsv[:, :, 2]

        vegetation = ((hsv[:, :, 0] > 35) & (hsv[:, :, 0] < 95) & (saturation > 40)).astype(np.uint8)
        bright_roofs = ((value > 145) & (saturation < 90)).astype(np.uint8)
        concrete = ((value > 95) & (value < 220) & (saturation < 85)).astype(np.uint8)
        soil = ((hsv[:, :, 0] > 5) & (hsv[:, :, 0] < 30) & (saturation > 55)).astype(np.uint8)

        built_mask = np.where((bright_roofs | concrete) & (~vegetation.astype(bool)), 255, 0).astype(np.uint8)
        built_mask = cv2.morphologyEx(built_mask, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8), iterations=1)
        edges = cv2.Canny(gray, 80, 170)
        edge_density = float(np.count_nonzero(edges)) / edges.size
        built_coverage = float(np.count_nonzero(built_mask)) / built_mask.size
        soil_coverage = float(np.count_nonzero(soil)) / soil.size

        raw = (built_coverage * 220.0) + (edge_density * 260.0) - (soil_coverage * 16.0)
        completion = float(np.clip(raw, 0, 100))

        detections = self.detect_objects(image_path)
        if detections:
            completion = float(np.clip(completion + min(len(detections), 6) * 1.2, 0, 100))

        return {
            "completion_percent": round(completion, 2),
            "built_coverage": round(built_coverage * 100, 2),
            "edge_density": round(edge_density * 100, 2),
            "soil_coverage": round(soil_coverage * 100, 2),
            "detections": detections,
        }

    def compare_images(self, source_path, target_path):
        source = self._load_image(source_path)
        target = self._load_image(target_path)
        source_aligned, target_aligned, alignment = self.align_images(source, target)

        gray_source = cv2.cvtColor(source_aligned, cv2.COLOR_BGR2GRAY)
        gray_target = cv2.cvtColor(target_aligned, cv2.COLOR_BGR2GRAY)
        score, diff = ssim(gray_source, gray_target, full=True)
        diff = (1 - diff) * 255
        diff = diff.astype("uint8")

        threshold_value = max(28, int(np.percentile(diff, 86)))
        _, mask = cv2.threshold(diff, threshold_value, 255, cv2.THRESH_BINARY)
        kernel = np.ones((7, 7), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        mask = cv2.dilate(mask, kernel, iterations=1)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_area = max(500, int(mask.size * 0.001))
        boxes = []
        filtered_mask = np.zeros_like(mask)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < min_area:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            cv2.drawContours(filtered_mask, [contour], -1, 255, thickness=cv2.FILLED)
            boxes.append({"x": int(x), "y": int(y), "width": int(w), "height": int(h), "area": round(float(area), 2)})

        changed_percent = float(np.count_nonzero(filtered_mask)) / filtered_mask.size * 100
        overlay = target_aligned.copy()
        red = np.zeros_like(overlay)
        red[:, :, 2] = 255
        overlay = np.where(filtered_mask[:, :, None] > 0, cv2.addWeighted(overlay, 0.35, red, 0.65, 0), overlay)
        for box in boxes:
            x, y, w, h = box["x"], box["y"], box["width"], box["height"]
            cv2.rectangle(overlay, (x, y), (x + w, y + h), (17, 220, 112), 3)

        output_id = uuid4().hex[:14]
        mask_name = f"change_mask_{output_id}.png"
        highlight_name = f"change_highlight_{output_id}.jpg"
        side_by_side_name = f"comparison_{output_id}.jpg"
        cv2.imwrite(str(self.processed_folder / mask_name), filtered_mask)
        cv2.imwrite(str(self.processed_folder / highlight_name), overlay)
        side_by_side = np.hstack(
            [
                cv2.resize(source_aligned, (480, 320)),
                cv2.resize(target_aligned, (480, 320)),
                cv2.resize(overlay, (480, 320)),
            ]
        )
        cv2.imwrite(str(self.processed_folder / side_by_side_name), side_by_side)

        source_metrics = self.estimate_completion(source_path)
        target_metrics = self.estimate_completion(target_path)
        completion_delta = target_metrics["completion_percent"] - source_metrics["completion_percent"]

        analytics = {
            "alignment": alignment,
            "source_completion": source_metrics["completion_percent"],
            "target_completion": target_metrics["completion_percent"],
            "source_metrics": source_metrics,
            "target_metrics": target_metrics,
            "side_by_side_url": f"/api/files/processed/{side_by_side_name}",
            "threshold": threshold_value,
        }

        return {
            "ssim_score": float(score),
            "changed_area_percent": changed_percent,
            "completion_delta": completion_delta,
            "mask_path": mask_name,
            "highlight_path": highlight_name,
            "boxes": boxes,
            "analytics": analytics,
        }

    def detect_objects(self, image_path):
        if not self.enable_yolo:
            return []
        try:
            model = self._get_yolo_model()
            if model is None:
                return []
            results = model(str(image_path), verbose=False)
            labels = {"truck", "person", "car", "bus", "train", "traffic light"}
            detections = []
            for result in results:
                names = result.names
                for box in result.boxes:
                    cls = int(box.cls[0])
                    name = names.get(cls, str(cls))
                    if name not in labels:
                        continue
                    x1, y1, x2, y2 = [float(v) for v in box.xyxy[0]]
                    detections.append(
                        {
                            "label": name,
                            "confidence": round(float(box.conf[0]), 3),
                            "box": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                        }
                    )
            return detections
        except Exception:
            return []

    def _get_yolo_model(self):
        if self._yolo_model is not None:
            return self._yolo_model
        try:
            from ultralytics import YOLO

            model_path = self.yolo_model_path if self.yolo_model_path and Path(self.yolo_model_path).exists() else "yolov8n.pt"
            self._yolo_model = YOLO(model_path)
            return self._yolo_model
        except Exception:
            self._yolo_model = None
            return None


def dumps_metrics(value):
    return json.dumps(value, indent=None, sort_keys=True)
