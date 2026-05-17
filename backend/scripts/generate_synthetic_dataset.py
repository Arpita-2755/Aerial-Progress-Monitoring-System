import math
import shutil
import zipfile
from datetime import date, timedelta
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT / "dataset" / "synthetic_construction_site"


def draw_site(stage, output_path):
    rng = np.random.default_rng(100 + stage)
    width, height = 1280, 820
    image = np.zeros((height, width, 3), dtype=np.uint8)
    image[:] = (125, 116, 91)

    noise = rng.normal(0, 7, image.shape).astype(np.int16)
    image = np.clip(image.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    cv2.rectangle(image, (50, 60), (1230, 760), (104, 97, 75), -1)
    for x in range(80, 1220, 90):
        cv2.line(image, (x, 60), (x - 160, 760), (92, 87, 70), 1)

    # Access roads
    cv2.polylines(image, [np.array([(0, 680), (260, 610), (620, 610), (1280, 565)])], False, (78, 77, 73), 54)
    cv2.polylines(image, [np.array([(900, 0), (870, 260), (930, 500), (890, 820)])], False, (82, 80, 76), 48)

    # Site fence and grid markers
    cv2.rectangle(image, (68, 78), (1212, 742), (28, 44, 55), 4)
    for x in range(120, 1160, 130):
        cv2.circle(image, (x, 85), 6, (31, 48, 59), -1)

    progress = stage / 5.0
    foundation_color = (146, 151, 149)
    steel_color = (72, 87, 103)
    roof_color = (187, 196, 197)
    shadow = (61, 66, 68)

    # Foundation slabs appear first.
    slab_count = min(4, max(1, stage))
    slabs = [
        (180, 170, 430, 360),
        (470, 170, 720, 360),
        (180, 395, 430, 585),
        (470, 395, 720, 585),
    ]
    for index, (x1, y1, x2, y2) in enumerate(slabs[:slab_count]):
        cv2.rectangle(image, (x1 + 9, y1 + 11), (x2 + 9, y2 + 11), shadow, -1)
        cv2.rectangle(image, (x1, y1), (x2, y2), foundation_color, -1)
        cv2.rectangle(image, (x1, y1), (x2, y2), (103, 110, 112), 3)
        if stage >= 3:
            for gx in range(x1 + 25, x2 - 10, 42):
                cv2.line(image, (gx, y1 + 10), (gx, y2 - 10), steel_color, 2)
            for gy in range(y1 + 20, y2 - 10, 42):
                cv2.line(image, (x1 + 10, gy), (x2 - 10, gy), steel_color, 2)
        if stage >= 4 or (stage == 3 and index < 2):
            inset = 22 if stage == 4 else 36
            cv2.rectangle(image, (x1 + inset, y1 + inset), (x2 - inset, y2 - inset), roof_color, -1)
            cv2.rectangle(image, (x1 + inset, y1 + inset), (x2 - inset, y2 - inset), (116, 128, 132), 2)

    # Main tower grows with stages.
    tower_base = (790, 235, 1080, 535)
    if stage >= 2:
        x1, y1, x2, y2 = tower_base
        cv2.rectangle(image, (x1 + 12, y1 + 14), (x2 + 12, y2 + 14), shadow, -1)
        cv2.rectangle(image, (x1, y1), (x2, y2), foundation_color, -1)
        floors = max(1, stage - 1)
        for i in range(floors):
            inset = 18 + i * 11
            color = (122 + i * 10, 132 + i * 9, 136 + i * 8)
            cv2.rectangle(image, (x1 + inset, y1 + inset), (x2 - inset, y2 - inset), color, 3)
        if stage >= 5:
            cv2.rectangle(image, (x1 + 35, y1 + 35), (x2 - 35, y2 - 35), (196, 205, 207), -1)
            for wx in range(x1 + 58, x2 - 60, 45):
                cv2.line(image, (wx, y1 + 42), (wx, y2 - 42), (98, 129, 145), 2)

    # Cranes, trucks and material stockpiles.
    if stage >= 2:
        cv2.line(image, (1020, 160), (1020, 360), (31, 43, 48), 8)
        cv2.line(image, (910, 175), (1130, 130), (31, 43, 48), 7)
        cv2.circle(image, (1020, 160), 16, (41, 57, 66), -1)
    if stage >= 3:
        for i in range(4):
            cx = 835 + i * 36
            cy = 635 + int(math.sin(i) * 9)
            cv2.rectangle(image, (cx, cy), (cx + 50, cy + 27), (39, 106, 162), -1)
            cv2.circle(image, (cx + 9, cy + 29), 6, (19, 25, 29), -1)
            cv2.circle(image, (cx + 41, cy + 29), 6, (19, 25, 29), -1)
    for i in range(7):
        center = (100 + i * 55, 665 + (i % 3) * 16)
        cv2.ellipse(image, center, (24, 12), 0, 0, 360, (98, 91, 70), -1)

    # Add vegetation patches around edges for realism.
    for _ in range(75):
        cx = int(rng.integers(0, width))
        cy = int(rng.integers(0, height))
        if 80 < cx < 1210 and 90 < cy < 740:
            continue
        radius = int(rng.integers(7, 24))
        color = (49 + int(rng.integers(-8, 8)), 95 + int(rng.integers(-10, 12)), 58 + int(rng.integers(-8, 8)))
        cv2.circle(image, (cx, cy), radius, color, -1)

    label = f"Stage {stage} | Estimated progress {int(progress * 100)}%"
    cv2.rectangle(image, (70, 708), (470, 748), (24, 37, 47), -1)
    cv2.putText(image, label, (92, 735), cv2.FONT_HERSHEY_SIMPLEX, 0.78, (235, 245, 247), 2, cv2.LINE_AA)

    cv2.imwrite(str(output_path), image)


def main():
    if DATASET_DIR.exists():
        shutil.rmtree(DATASET_DIR)
    DATASET_DIR.mkdir(parents=True)

    start = date(2026, 1, 5)
    rows = ["filename,capture_date,stage,expected_completion"]
    for stage in range(1, 6):
        capture_date = start + timedelta(days=(stage - 1) * 21)
        filename = f"site_alpha_{capture_date.isoformat()}_stage_{stage}.jpg"
        draw_site(stage, DATASET_DIR / filename)
        rows.append(f"{filename},{capture_date.isoformat()},{stage},{stage * 20}")

    (DATASET_DIR / "metadata.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    zip_path = DATASET_DIR.parent / "synthetic_construction_site.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in DATASET_DIR.iterdir():
            archive.write(file, arcname=file.name)
    print(f"Generated dataset at {DATASET_DIR}")
    print(f"Generated zip at {zip_path}")


if __name__ == "__main__":
    main()
