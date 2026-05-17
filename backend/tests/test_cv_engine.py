from pathlib import Path

import cv2
import numpy as np

from app.services.cv_engine import ProgressVisionEngine


def _sample(path, extra=False):
    image = np.zeros((420, 640, 3), dtype=np.uint8)
    image[:] = (120, 112, 92)
    cv2.rectangle(image, (90, 110), (280, 260), (155, 160, 160), -1)
    if extra:
        cv2.rectangle(image, (330, 125), (520, 285), (190, 196, 198), -1)
        cv2.line(image, (380, 90), (520, 60), (30, 45, 55), 8)
    cv2.imwrite(str(path), image)


def test_compare_images_detects_change(tmp_path):
    before = tmp_path / "before.jpg"
    after = tmp_path / "after.jpg"
    _sample(before, extra=False)
    _sample(after, extra=True)
    engine = ProgressVisionEngine(tmp_path)
    result = engine.compare_images(before, after)
    assert result["ssim_score"] < 0.98
    assert result["changed_area_percent"] > 1
    assert result["boxes"]
    assert Path(tmp_path / result["highlight_path"]).exists()


def test_completion_estimate_is_bounded(tmp_path):
    image = tmp_path / "site.jpg"
    _sample(image, extra=True)
    engine = ProgressVisionEngine(tmp_path)
    metrics = engine.estimate_completion(image)
    assert 0 <= metrics["completion_percent"] <= 100
    assert "built_coverage" in metrics
