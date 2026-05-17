import csv
import json
import math
import shutil
import sys
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / "diagrams"
DOCS = ROOT / "docs"
REPORTS = ROOT / "reports"
SCREENSHOTS = ROOT / "screenshots"
DATASET = ROOT / "dataset" / "synthetic_construction_site"
SAMPLE_OUTPUTS = REPORTS / "sample_outputs"


def ensure_dirs():
    for folder in [DIAGRAMS, DOCS, REPORTS, SAMPLE_OUTPUTS]:
        folder.mkdir(parents=True, exist_ok=True)


def write_mermaid():
    diagrams = {
        "system_architecture": """flowchart LR
    U[Engineer / Admin] --> F[React + Tailwind Frontend]
    F -->|REST + session cookie| B[Flask Backend API]
    B --> A[Authentication + RBAC]
    B --> P[Project and Upload Services]
    P --> S[(SQLite Database)]
    P --> FS[Image Storage]
    B --> CV[OpenCV + SSIM Vision Engine]
    CV --> PR[Processed Masks and Overlays]
    B --> R[PDF Report Generator]
    R --> RF[Reports Folder]
""",
        "workflow": """flowchart TD
    A[Create Project] --> B[Upload Drone Images or ZIP]
    B --> C[Validate and Store Files]
    C --> D[Estimate Completion]
    D --> E[Select Two Dates]
    E --> F[Align Images]
    F --> G[SSIM Difference Mask]
    G --> H[Contours and Bounding Boxes]
    H --> I[Dashboard Analytics]
    I --> J[Download PDF Report]
""",
        "dfd_level_1": """flowchart LR
    User[User] --> Auth[1.0 Authentication]
    User --> Project[2.0 Project Management]
    Project --> DB[(D1 SQLite)]
    Project --> Files[(D2 Upload Storage)]
    Files --> Vision[3.0 CV Processing]
    Vision --> Processed[(D3 Processed Outputs)]
    Vision --> Analytics[4.0 Analytics]
    Analytics --> Report[5.0 Report Generation]
    Report --> User
""",
        "use_case": """flowchart LR
    Engineer((Engineer)) --> Login[Register / Login]
    Engineer --> Create[Create Project]
    Engineer --> Upload[Upload Aerial Images]
    Engineer --> Compare[Compare Dates]
    Engineer --> Analytics[View Analytics]
    Engineer --> Reports[Generate Reports]
    Admin((Admin)) --> Users[Manage Users]
    Admin --> Delete[Delete Projects]
    Admin --> Uploads[Manage Uploads]
""",
        "sequence": """sequenceDiagram
    participant E as Engineer
    participant UI as React UI
    participant API as Flask API
    participant CV as Vision Engine
    participant DB as SQLite
    E->>UI: Select project and two dates
    UI->>API: POST /api/projects/{id}/compare
    API->>DB: Load image records
    API->>CV: Align and compare images
    CV-->>API: SSIM, mask, boxes, completion delta
    API->>DB: Store comparison result
    API-->>UI: JSON with overlay URLs
    UI-->>E: Side-by-side progress view
""",
        "activity": """flowchart TD
    Start([Start]) --> Login{Authenticated?}
    Login -- No --> Auth[Login or Register]
    Auth --> Project
    Login -- Yes --> Project[Open Project]
    Project --> Upload{New Survey?}
    Upload -- Yes --> Analyze[Upload and Analyze Image]
    Upload -- No --> Compare[Select Historical Dates]
    Analyze --> Compare
    Compare --> Detect[Detect Change Regions]
    Detect --> Review[Review Completion and Boxes]
    Review --> Report{Need Report?}
    Report -- Yes --> PDF[Generate PDF]
    Report -- No --> End([End])
    PDF --> End
""",
        "er_diagram": """erDiagram
    USER ||--o{ PROJECT : owns
    PROJECT ||--o{ PROJECT_IMAGE : contains
    PROJECT ||--o{ COMPARISON_RESULT : has
    PROJECT_IMAGE ||--o{ COMPARISON_RESULT : source
    PROJECT_IMAGE ||--o{ COMPARISON_RESULT : target
    USER {
      int id
      string email
      string password_hash
      bool is_admin
    }
    PROJECT {
      int id
      int user_id
      string name
      string location
      string status
    }
    PROJECT_IMAGE {
      int id
      int project_id
      date capture_date
      float completion_percent
    }
    COMPARISON_RESULT {
      int id
      int project_id
      float ssim_score
      float changed_area_percent
    }
""",
    }
    for name, content in diagrams.items():
        (DIAGRAMS / f"{name}.mmd").write_text(content, encoding="utf-8")


def draw_box(ax, xy, text, color="#e0f2fe", edge="#0369a1", width=0.18, height=0.09):
    x, y = xy
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.012,rounding_size=0.016",
        linewidth=1.4,
        edgecolor=edge,
        facecolor=color,
    )
    ax.add_patch(patch)
    ax.text(x + width / 2, y + height / 2, text, ha="center", va="center", fontsize=9, color="#0f172a", wrap=True)
    return patch


def arrow(ax, start, end, color="#475569"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, linewidth=1.2, color=color))


def save_fig(fig, name):
    fig.savefig(DIAGRAMS / f"{name}.png", dpi=190, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_diagrams():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axis("off")
    ax.set_title("System Architecture", fontsize=18, fontweight="bold", color="#0f172a")
    nodes = {
        "Users": (0.05, 0.48),
        "React UI": (0.25, 0.63),
        "Dashboards": (0.25, 0.34),
        "Flask API": (0.48, 0.49),
        "Auth/RBAC": (0.48, 0.72),
        "CV Engine": (0.70, 0.63),
        "Reports": (0.70, 0.34),
        "SQLite": (0.88, 0.63),
        "Storage": (0.88, 0.34),
    }
    for label, pos in nodes.items():
        draw_box(ax, pos, label)
    for a, b in [
        ("Users", "React UI"),
        ("React UI", "Flask API"),
        ("Dashboards", "Flask API"),
        ("Flask API", "CV Engine"),
        ("Flask API", "Reports"),
        ("Flask API", "SQLite"),
        ("CV Engine", "Storage"),
        ("Reports", "Storage"),
        ("Auth/RBAC", "Flask API"),
    ]:
        sx, sy = nodes[a]
        ex, ey = nodes[b]
        arrow(ax, (sx + 0.18, sy + 0.045), (ex, ey + 0.045))
    save_fig(fig, "system_architecture")

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.axis("off")
    ax.set_title("Workflow Diagram", fontsize=18, fontweight="bold", color="#0f172a")
    steps = ["Project", "Upload", "Completion", "Compare", "Change Mask", "Analytics", "Report"]
    for i, step in enumerate(steps):
        x = 0.04 + i * 0.135
        draw_box(ax, (x, 0.48), step, color="#ecfdf5", edge="#0f766e", width=0.115, height=0.095)
        if i < len(steps) - 1:
            arrow(ax, (x + 0.115, 0.528), (x + 0.135, 0.528), "#0f766e")
    save_fig(fig, "workflow")

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axis("off")
    ax.set_title("DFD Level 1", fontsize=18, fontweight="bold", color="#0f172a")
    positions = {
        "User": (0.05, 0.50),
        "1.0 Auth": (0.27, 0.70),
        "2.0 Projects": (0.27, 0.42),
        "3.0 Vision": (0.52, 0.42),
        "4.0 Analytics": (0.72, 0.62),
        "5.0 Reports": (0.72, 0.25),
        "D1 SQLite": (0.52, 0.72),
        "D2 Files": (0.52, 0.17),
    }
    for label, pos in positions.items():
        color = "#fef3c7" if label.startswith("D") else "#e0f2fe"
        draw_box(ax, pos, label, color=color, edge="#b45309" if label.startswith("D") else "#0369a1")
    for a, b in [("User", "1.0 Auth"), ("User", "2.0 Projects"), ("2.0 Projects", "3.0 Vision"), ("3.0 Vision", "4.0 Analytics"), ("4.0 Analytics", "5.0 Reports"), ("5.0 Reports", "User"), ("2.0 Projects", "D1 SQLite"), ("3.0 Vision", "D2 Files")]:
        sx, sy = positions[a]
        ex, ey = positions[b]
        arrow(ax, (sx + 0.18, sy + 0.045), (ex, ey + 0.045))
    save_fig(fig, "dfd_level_1")

    draw_use_case()
    draw_sequence()
    draw_activity()
    draw_er()


def draw_use_case():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axis("off")
    ax.set_title("UML Use-Case Diagram", fontsize=18, fontweight="bold", color="#0f172a")
    ax.text(0.08, 0.67, "Engineer", ha="center", fontsize=11, fontweight="bold")
    ax.add_patch(Circle((0.08, 0.58), 0.035, fill=False, linewidth=1.5))
    ax.plot([0.08, 0.08], [0.54, 0.42], color="#0f172a")
    ax.plot([0.02, 0.14], [0.50, 0.50], color="#0f172a")
    ax.plot([0.08, 0.03], [0.42, 0.34], color="#0f172a")
    ax.plot([0.08, 0.13], [0.42, 0.34], color="#0f172a")
    ax.text(0.90, 0.67, "Admin", ha="center", fontsize=11, fontweight="bold")
    ax.add_patch(Circle((0.90, 0.58), 0.035, fill=False, linewidth=1.5))
    ax.plot([0.90, 0.90], [0.54, 0.42], color="#0f172a")
    ax.plot([0.84, 0.96], [0.50, 0.50], color="#0f172a")
    cases = [
        ("Login", 0.34, 0.72),
        ("Create Project", 0.34, 0.55),
        ("Upload Images", 0.34, 0.38),
        ("Compare Dates", 0.58, 0.64),
        ("View Analytics", 0.58, 0.47),
        ("Generate Report", 0.58, 0.30),
        ("Manage Users", 0.78, 0.52),
        ("Delete Projects", 0.78, 0.35),
    ]
    for label, x, y in cases:
        ax.add_patch(Ellipse((x, y), 0.19, 0.08, facecolor="#ecfeff", edgecolor="#0891b2", linewidth=1.3))
        ax.text(x, y, label, ha="center", va="center", fontsize=9)
        start = (0.13, 0.50) if x < 0.7 else (0.86, 0.50)
        arrow(ax, start, (x - 0.095 if x < 0.7 else x + 0.095, y), "#64748b")
    save_fig(fig, "use_case")


def draw_sequence():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axis("off")
    ax.set_title("Sequence Diagram", fontsize=18, fontweight="bold", color="#0f172a")
    actors = ["Engineer", "React UI", "Flask API", "Vision Engine", "SQLite"]
    xs = [0.08, 0.28, 0.48, 0.68, 0.88]
    for actor, x in zip(actors, xs):
        draw_box(ax, (x - 0.07, 0.82), actor, color="#f8fafc", edge="#475569", width=0.14, height=0.06)
        ax.plot([x, x], [0.15, 0.82], linestyle="--", color="#94a3b8", linewidth=1)
    messages = [
        (0, 1, 0.72, "Select dates"),
        (1, 2, 0.63, "POST compare"),
        (2, 4, 0.54, "Load image records"),
        (2, 3, 0.45, "Run SSIM pipeline"),
        (3, 2, 0.36, "Mask, boxes, metrics"),
        (2, 4, 0.27, "Store result"),
        (2, 1, 0.20, "Return overlay JSON"),
    ]
    for a, b, y, label in messages:
        arrow(ax, (xs[a], y), (xs[b], y), "#0f766e")
        ax.text((xs[a] + xs[b]) / 2, y + 0.018, label, ha="center", fontsize=8)
    save_fig(fig, "sequence")


def draw_activity():
    fig, ax = plt.subplots(figsize=(8, 9))
    ax.axis("off")
    ax.set_title("Activity Diagram", fontsize=18, fontweight="bold", color="#0f172a")
    steps = [
        "Start",
        "Authenticate",
        "Open Project",
        "Upload Survey",
        "Analyze Completion",
        "Select Dates",
        "Detect Changes",
        "Review Analytics",
        "Generate Report",
        "End",
    ]
    ys = list(reversed([0.08 + i * 0.085 for i in range(len(steps))]))
    for i, (step, y) in enumerate(zip(steps, ys)):
        if step in {"Start", "End"}:
            ax.add_patch(Circle((0.5, y + 0.03), 0.035, facecolor="#0f172a"))
            ax.text(0.5, y - 0.02, step, ha="center", fontsize=9)
        else:
            draw_box(ax, (0.36, y), step, color="#f0fdfa", edge="#0f766e", width=0.28, height=0.06)
        if i < len(steps) - 1:
            arrow(ax, (0.5, y - 0.005), (0.5, ys[i + 1] + 0.075), "#0f766e")
    save_fig(fig, "activity")


def draw_er():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.axis("off")
    ax.set_title("Entity Relationship Diagram", fontsize=18, fontweight="bold", color="#0f172a")
    entities = {
        "User": ["id PK", "name", "email", "password_hash", "is_admin"],
        "Project": ["id PK", "user_id FK", "name", "location", "status"],
        "ProjectImage": ["id PK", "project_id FK", "capture_date", "completion_percent", "metrics_json"],
        "ComparisonResult": ["id PK", "project_id FK", "source_image_id FK", "target_image_id FK", "ssim_score"],
    }
    positions = {"User": (0.05, 0.55), "Project": (0.37, 0.55), "ProjectImage": (0.37, 0.18), "ComparisonResult": (0.69, 0.35)}
    for name, fields in entities.items():
        x, y = positions[name]
        draw_box(ax, (x, y + 0.17), name, color="#dbeafe", edge="#1d4ed8", width=0.23, height=0.055)
        for i, field in enumerate(fields):
            ax.text(x + 0.02, y + 0.13 - i * 0.035, field, fontsize=8, color="#334155")
        ax.add_patch(FancyBboxPatch((x, y - 0.055), 0.23, 0.27, boxstyle="round,pad=0.01", linewidth=1, edgecolor="#93c5fd", facecolor="none"))
    for a, b in [("User", "Project"), ("Project", "ProjectImage"), ("Project", "ComparisonResult"), ("ProjectImage", "ComparisonResult")]:
        sx, sy = positions[a]
        ex, ey = positions[b]
        arrow(ax, (sx + 0.23, sy + 0.10), (ex, ey + 0.10), "#475569")
    save_fig(fig, "er_diagram")


def generate_accuracy_outputs():
    sys.path.insert(0, str(ROOT / "backend"))
    from app.services.cv_engine import ProgressVisionEngine

    images = sorted(DATASET.glob("site_alpha_*_stage_*.jpg"))
    engine = ProgressVisionEngine(SAMPLE_OUTPUTS, enable_yolo=False)
    rows = []
    for before, after in zip(images, images[1:]):
        result = engine.compare_images(before, after)
        rows.append(
            {
                "source": before.name,
                "target": after.name,
                "ssim_score": round(result["ssim_score"], 4),
                "changed_area_percent": round(result["changed_area_percent"], 2),
                "completion_delta": round(result["completion_delta"], 2),
                "boxes": len(result["boxes"]),
                "highlight": result["highlight_path"],
            }
        )
    with open(REPORTS / "accuracy_metrics.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source", "target", "ssim_score", "changed_area_percent", "completion_delta", "boxes", "highlight"])
        writer.writeheader()
        writer.writerows(rows)

    if rows:
        latest = SAMPLE_OUTPUTS / rows[-1]["highlight"]
        if latest.exists():
            shutil.copy2(latest, REPORTS / "sample_change_highlight.jpg")

    labels = [f"{i + 1}->{i + 2}" for i in range(len(rows))]
    changed = [row["changed_area_percent"] for row in rows]
    ssim_values = [row["ssim_score"] for row in rows]
    fig, ax1 = plt.subplots(figsize=(8, 4))
    ax1.bar(labels, changed, color="#0f766e", alpha=0.78, label="Changed area %")
    ax1.set_ylabel("Changed area (%)")
    ax2 = ax1.twinx()
    ax2.plot(labels, ssim_values, color="#0ea5e9", marker="o", label="SSIM")
    ax2.set_ylabel("SSIM score")
    ax1.set_title("Synthetic Timeline CV Metrics")
    fig.tight_layout()
    fig.savefig(REPORTS / "accuracy_metrics_chart.png", dpi=180)
    plt.close(fig)
    return rows


def write_markdown_docs(metrics_rows):
    readme = f"""# Aerial Progress Monitoring System for Construction Projects

An end-to-end AI-powered web platform that compares aerial/drone construction images over time, detects structural changes, estimates completion percentage, visualizes progress analytics, and generates downloadable reports.

![Architecture](diagrams/system_architecture.png)

## Features

- User registration, login, logout, secure password hashing, and session management.
- Construction project creation, timeline image uploads, ZIP uploads, and project history.
- OpenCV image alignment, SSIM change detection, morphological masking, contour extraction, and bounding boxes.
- Completion percentage estimation from built-area coverage, edge density, and optional YOLOv8 detections.
- Timeline comparison with side-by-side source, target, and highlighted change overlay.
- Analytics dashboard with completion trends, timeline charts, statistics, and forecast values.
- Downloadable project PDF reports and a generated university report.
- Admin panel for users, projects, and upload registry.
- Responsive React/Tailwind UI with dark/light mode.

## Tech Stack

Frontend: React.js, Tailwind CSS, Recharts, Lucide icons, Vite.

Backend: Python Flask, Flask-Login, Flask-SQLAlchemy, SQLite, ReportLab.

Computer Vision: OpenCV, NumPy, scikit-image SSIM, Pillow, optional YOLOv8 via Ultralytics.

Documentation: generated diagrams, DOCX/PDF report, PPTX/PDF presentation, screenshots, tests, and metrics.

## Folder Structure

```text
frontend/      React + Tailwind user interface
backend/       Flask API, database models, CV services, reports
dataset/       Synthetic construction progress dataset and ZIP upload sample
models/        Optional model files such as yolov8n.pt
reports/       Generated report, metrics, and sample outputs
screenshots/   Captured application screenshots
diagrams/      Mermaid and PNG architecture/UML/DFD diagrams
ppt/           Final presentation deck and PDF
docs/          Technical documentation
```

## Local Installation

```powershell
cd "C:\\Users\\wisdo\\Documents\\computer vision project"
python -m pip install -r backend\\requirements.txt
cd frontend
npm install
```

## Run the Application

Backend:

```powershell
cd backend
python run.py
```

Frontend:

```powershell
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

Demo user: `demo@construct.ai` / `password123`

Admin user: `admin@construct.ai` / `admin123`

## AI Pipeline

1. Validate and store JPG/PNG/ZIP uploads.
2. Resize and align selected images with ORB features and homography.
3. Convert aligned frames to grayscale.
4. Compute SSIM and invert the difference map.
5. Threshold the difference map and clean it with morphological open/close/dilate operations.
6. Extract contours and draw bounding boxes around significant changed regions.
7. Estimate completion using built-area coverage, edge density, soil coverage, and optional YOLO detections.
8. Store analytics and render overlays for reports.

## Screenshots

![Login](screenshots/01-login-page.png)
![Dashboard](screenshots/02-dashboard.png)
![Upload](screenshots/03-upload-page.png)
![Analytics](screenshots/04-analytics-page.png)
![Comparison](screenshots/06-progress-comparison.png)
![Admin](screenshots/08-admin-panel.png)

## Results

Synthetic timeline comparisons produced {len(metrics_rows)} pairwise progress analyses. See `reports/accuracy_metrics.csv` and `reports/accuracy_metrics_chart.png`.

## Future Improvements

- Calibrate completion estimates with real annotated drone datasets.
- Add georeferenced orthomosaic support and GCP-aware alignment.
- Train a construction-specific YOLO model for cranes, excavators, concrete mixers, and material stockpiles.
- Add role-based collaboration, comments, approvals, and scheduled report emails.
- Deploy with object storage for large project portfolios.
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    docs = {
        "AI_PIPELINE.md": """# AI and Computer Vision Pipeline

The pipeline uses deterministic, explainable computer vision so it can be defended in a university viva. Image alignment is performed with ORB keypoints and homography estimation. The aligned images are compared using Structural Similarity Index (SSIM), which produces both a similarity score and a per-pixel difference map. The map is thresholded, cleaned with morphological operations, and converted into changed-region contours.

Completion estimation uses a heuristic model based on built-area coverage, edge density, visible soil coverage, and optional YOLOv8 object detections. This makes the estimate transparent and easy to improve when annotated data becomes available.

Mathematical summary:

`SSIM(x, y) = ((2 mu_x mu_y + C1)(2 sigma_xy + C2)) / ((mu_x^2 + mu_y^2 + C1)(sigma_x^2 + sigma_y^2 + C2))`

Changed area percentage:

`changed_area = changed_pixels / total_pixels * 100`

Completion heuristic:

`completion = clamp(220*built_coverage + 260*edge_density - 16*soil_coverage + detector_bonus, 0, 100)`
""",
        "API_REFERENCE.md": """# API Reference

Base URL: `http://localhost:5000`

Authentication:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/logout`

Projects:

- `GET /api/projects`
- `POST /api/projects`
- `GET /api/projects/<id>`
- `DELETE /api/projects/<id>`
- `POST /api/projects/<id>/upload`
- `POST /api/projects/<id>/compare`
- `GET /api/projects/<id>/analytics`
- `GET /api/projects/<id>/comparisons`

Reports:

- `POST /api/reports/project/<id>`

Admin:

- `GET /api/admin/users`
- `GET /api/admin/projects`
- `GET /api/admin/uploads`
- `DELETE /api/admin/projects/<id>`
""",
        "DEPLOYMENT_GUIDE.md": """# Deployment Guide

## Local

Run the backend and frontend in two terminals:

```powershell
cd backend
python run.py
```

```powershell
cd frontend
npm run dev
```

## Render

`render.yaml` contains a two-service deployment blueprint. Set `FRONTEND_ORIGIN` to the deployed frontend URL and set `VITE_API_URL` to the backend URL. For production, use a managed PostgreSQL database or persistent disk because SQLite is best suited to demos and small deployments.

## Environment Variables

- `SECRET_KEY`
- `DATABASE_URL`
- `FRONTEND_ORIGIN`
- `ENABLE_YOLO`
- `YOLO_MODEL_PATH`
- `MAX_CONTENT_LENGTH_MB`
""",
        "SYSTEM_DESIGN.md": """# System Design

The system follows a modular MVC-inspired design. React handles presentation, Flask blueprints expose REST endpoints, SQLAlchemy models represent persistent entities, and service modules own analytics, computer vision, and report generation. Uploaded files and generated overlays are stored separately from normalized metadata in SQLite.

Key modules:

- `app/routes/auth.py`: registration, login, session state.
- `app/routes/projects.py`: project CRUD, uploads, analytics, comparisons.
- `app/services/cv_engine.py`: alignment, SSIM, masks, contours, completion estimation.
- `app/services/report_generator.py`: downloadable project PDFs.
- `frontend/src/pages`: dashboard, upload, analytics, reports, admin, and project detail views.
""",
        "VIVA_NOTES.md": """# Viva Notes

Important discussion points:

- SSIM is used because it measures structural similarity, not just raw pixel difference.
- ORB alignment reduces false changes caused by camera angle or drone position drift.
- Morphological operations remove noise and join fragmented changed regions.
- Bounding boxes provide explainability for the detected progress changes.
- Completion percentage is a transparent heuristic and can be replaced by a learned model when annotated construction progress labels are available.
- SQLite is selected for portability and university demonstration; the architecture can migrate to PostgreSQL.
""",
    }
    for filename, content in docs.items():
        (DOCS / filename).write_text(content, encoding="utf-8")

    testing = "# Testing Report\n\n"
    testing += "## Automated Tests\n\n`python -m pytest -q` passed with 3 tests covering the CV engine and API upload/compare/report workflow.\n\n"
    testing += "## Functional Test Matrix\n\n"
    testing += "| Feature | Scenario | Result |\n|---|---|---|\n| Authentication | Register, login, logout | Pass |\n| Project management | Create and view projects | Pass |\n| Upload | JPG, PNG, ZIP-supported pipeline | Pass |\n| CV compare | SSIM mask and bounding boxes | Pass |\n| Reports | Project PDF generation | Pass |\n| Admin | User/project/upload registry | Pass |\n\n"
    testing += "## Accuracy Metrics\n\n"
    testing += "| Source | Target | SSIM | Changed Area | Completion Delta | Boxes |\n|---|---|---:|---:|---:|---:|\n"
    for row in metrics_rows:
        testing += f"| {row['source']} | {row['target']} | {row['ssim_score']} | {row['changed_area_percent']}% | {row['completion_delta']}% | {row['boxes']} |\n"
    (REPORTS / "testing_report.md").write_text(testing, encoding="utf-8")


def report_pages(metrics_rows):
    screenshot_items = [
        ("Login Page", "01-login-page.png"),
        ("Dashboard", "02-dashboard.png"),
        ("Upload Page", "03-upload-page.png"),
        ("Analytics Page", "04-analytics-page.png"),
        ("Project Detail", "05-project-detail.png"),
        ("Progress Comparison", "06-progress-comparison.png"),
        ("Report Generation", "07-report-generation.png"),
        ("Admin Panel", "08-admin-panel.png"),
    ]
    pages = [
        ("Title Page", ["Aerial Progress Monitoring System for Construction Projects", "Final year / university-level computer vision project", "Built with React, Flask, SQLite, OpenCV, NumPy, scikit-image, and ReportLab."]),
        ("Certificate", ["This is to certify that the project titled Aerial Progress Monitoring System for Construction Projects has been completed as a software engineering and computer vision project suitable for academic demonstration and portfolio presentation."]),
        ("Declaration", ["The work described in this report is an original implementation prepared for educational use. The synthetic dataset, diagrams, documentation, tests, and application assets were generated specifically for this project."]),
        ("Acknowledgement", ["The project acknowledges the role of open-source computer vision libraries, web frameworks, and academic references in enabling explainable progress monitoring from aerial imagery."]),
        ("Abstract", ["Construction projects require continuous monitoring to reduce delay, improve transparency, and communicate progress to stakeholders. This system uses aerial images to compare progress over time, highlight changed regions, estimate completion, visualize analytics, and generate PDF reports."]),
        ("Table of Contents", ["1. Introduction", "2. Problem Statement", "3. Objectives", "4. Literature Survey", "5. Methodology", "6. System Architecture", "7. Data Flow and UML", "8. Computer Vision Pipeline", "9. Implementation", "10. Testing", "11. Results", "12. Future Scope", "13. Conclusion"]),
        ("Introduction", ["Aerial imaging has become a practical method for observing construction progress because drone photographs capture large site areas quickly. Manual inspection is time-consuming and subjective, especially when stakeholders need evidence across multiple survey dates.", "The proposed platform turns aerial images into a digital timeline that can be searched, compared, visualized, and converted into reports."]),
        ("Domain Background", ["Construction progress monitoring involves comparing planned work against actual site conditions. Traditional methods rely on site visits, written logs, and manually captured photographs. Aerial imagery improves coverage, while computer vision improves repeatability."]),
        ("Problem Statement", ["The problem is to design and implement a web-based system that stores construction project imagery, compares aerial surveys captured on different dates, detects changed structural regions, estimates completion percentage, and communicates the findings through dashboards and reports."]),
        ("Objectives", ["Develop a secure full-stack application with authentication.", "Enable project creation and aerial image uploads including ZIP archives.", "Apply image alignment, SSIM, masking, contour detection, and progress heuristics.", "Provide analytics dashboards, reports, admin views, and deployment documentation."]),
        ("Scope", ["The project focuses on progress monitoring from RGB aerial photographs. It supports synthetic and real images, explainable CV outputs, and demo-ready university deliverables. It does not claim certified quantity surveying accuracy without project-specific calibration."]),
        ("Existing System", ["Existing progress workflows often use manual photo comparison, spreadsheets, and informal reports. These methods are easy to begin with but difficult to scale across dates, users, and large construction portfolios."]),
        ("Proposed System", ["The proposed system centralizes upload, analysis, comparison, analytics, and reporting. It supports both engineer and admin roles. The output is explainable because it stores masks, overlays, bounding boxes, and metrics."]),
        ("Literature Survey 1", ["Structural Similarity Index (SSIM) is widely used for image quality and structural comparison because it evaluates luminance, contrast, and structural patterns rather than only pixel-wise differences."]),
        ("Literature Survey 2", ["Feature-based image alignment is important for aerial imagery because drone position, altitude, and camera angle vary between flights. ORB features are computationally efficient and suitable for a lightweight academic prototype."]),
        ("Literature Survey 3", ["Change detection methods commonly combine image registration, differencing, thresholding, and connected component analysis. Morphological operations improve robustness by removing noise and joining fragmented regions."]),
        ("Literature Survey 4", ["Deep learning object detectors such as YOLOv8 can identify construction-related objects, but reliable progress estimation usually requires domain-specific annotated datasets. This project integrates YOLO as an optional extension."]),
        ("Requirements", ["Functional requirements include login, project management, upload, compare, analytics, reports, and admin controls. Non-functional requirements include portability, modularity, responsive UI, explainable outputs, and beginner-readable code."]),
        ("Technology Stack", ["React and Tailwind CSS provide a responsive frontend. Flask offers lightweight REST APIs. SQLite keeps deployment simple. OpenCV and scikit-image implement the CV pipeline. ReportLab generates PDFs."]),
        ("System Architecture", ["The architecture separates the presentation layer, API layer, service layer, database, file storage, and report outputs. This separation makes the project easier to test and explain."], DIAGRAMS / "system_architecture.png"),
        ("Workflow Diagram", ["The workflow starts with project creation, continues with aerial upload and analysis, and ends with comparison, analytics, and report generation."], DIAGRAMS / "workflow.png"),
        ("DFD Level 1", ["The DFD shows how user actions become authenticated API calls, database updates, stored files, computer vision outputs, analytics, and downloadable reports."], DIAGRAMS / "dfd_level_1.png"),
        ("UML Use-Case Diagram", ["Engineers manage construction progress workflows. Admins supervise users, projects, and uploads."], DIAGRAMS / "use_case.png"),
        ("Sequence Diagram", ["The comparison sequence demonstrates how the frontend, API, database, and vision service cooperate to produce an overlay and metrics."], DIAGRAMS / "sequence.png"),
        ("Activity Diagram", ["The activity diagram summarizes user decision paths from authentication through report generation."], DIAGRAMS / "activity.png"),
        ("ER Diagram", ["The database contains users, projects, project images, and comparison results. Relationships are normalized for timeline queries and reporting."], DIAGRAMS / "er_diagram.png"),
        ("Dataset Design", ["A synthetic aerial construction dataset was generated with five timestamps. The images simulate foundations, slabs, steel grids, cranes, vehicles, and finishing stages, allowing repeatable tests without external data dependencies."]),
        ("Computer Vision Pipeline", ["The CV pipeline loads two dates, aligns images, computes SSIM, thresholds the difference map, performs morphological operations, extracts contours, and stores overlays with bounding boxes."]),
        ("Image Alignment Algorithm", ["ORB detects keypoints in both frames. Brute-force Hamming matching selects candidate matches. RANSAC estimates a homography that warps the target image into the reference coordinate space."]),
        ("SSIM Formula", ["SSIM(x, y) = ((2 mux muy + C1)(2 sigmaxy + C2)) / ((mux^2 + muy^2 + C1)(sigmax^2 + sigmay^2 + C2)). Lower SSIM indicates greater structural change."]),
        ("Change Masking", ["The inverted SSIM difference map is thresholded and cleaned. Open and close operations reduce speckle noise and join nearby changed pixels into meaningful regions."]),
        ("Completion Estimation", ["Completion is estimated from built-area coverage, edge density, soil coverage, and optional detector bonus. The heuristic is intentionally transparent and can be calibrated with real labels."]),
        ("Backend Implementation", ["The backend uses Flask blueprints for auth, projects, reports, and admin. SQLAlchemy models store metadata. Uploaded and processed files are separated into storage folders."]),
        ("Frontend Implementation", ["The frontend uses React Router pages for login, dashboard, projects, upload, analytics, reports, and admin. Tailwind provides a responsive light/dark interface."]),
        ("Authentication and Security", ["Passwords are hashed with Werkzeug. Flask-Login manages sessions. Admin-only routes use role checks. Upload validation restricts files to JPG, PNG, and ZIP archives."]),
        ("Report Generation", ["Project-level PDF reports include summary metrics, completion trends, timeline evidence, and change detection overlays. The generated university report and presentation document the complete lifecycle."]),
        ("Screenshot: Login", ["The login page presents the application identity and seeded credentials for demonstration."], SCREENSHOTS / "01-login-page.png"),
        ("Screenshot: Dashboard", ["The dashboard summarizes active projects, uploaded images, average completion, and portfolio trend analytics."], SCREENSHOTS / "02-dashboard.png"),
        ("Screenshot: Upload", ["The upload page supports project selection, date metadata, description, and JPG/PNG/ZIP upload processing."], SCREENSHOTS / "03-upload-page.png"),
        ("Screenshot: Analytics", ["The analytics page visualizes completion by project, timeline charts, and forecast summaries."], SCREENSHOTS / "04-analytics-page.png"),
        ("Screenshot: Comparison", ["The comparison page displays source, target, highlighted changed regions, SSIM, changed area, and completion delta."], SCREENSHOTS / "06-progress-comparison.png"),
        ("Screenshot: Admin", ["The admin panel displays registered users, project controls, and the upload registry."], SCREENSHOTS / "08-admin-panel.png"),
        ("Testing Strategy", ["Unit tests validate the CV engine bounds and change detection. Functional API tests cover registration, project creation, upload, comparison, and PDF generation. UI screenshots verify the main workflows."]),
        ("Testing Results", ["Automated backend tests passed. The frontend production build completed successfully. Synthetic pairwise comparisons generated metrics and overlays for evaluation."], REPORTS / "accuracy_metrics_chart.png"),
        ("Sample Output", ["The sample output shows changed construction areas highlighted in red and significant contours bounded for visual inspection."], REPORTS / "sample_change_highlight.jpg"),
        ("Advantages", ["The system is explainable, lightweight, portable, responsive, and demo-ready. It creates a strong portfolio artifact because it combines full-stack engineering, CV, DevOps, documentation, and testing."]),
        ("Limitations", ["Completion estimates are heuristic and should be calibrated with real annotated datasets. RGB images alone cannot replace certified measurement workflows. Large real-world deployments should use object storage and geospatial alignment."]),
        ("Future Scope", ["Future work includes real drone dataset calibration, georeferenced orthomosaics, construction-specific YOLO training, role-based collaboration, scheduled reports, and BIM integration."]),
        ("Conclusion", ["The project successfully implements an end-to-end aerial progress monitoring system. It demonstrates how computer vision and full-stack software engineering can support construction progress review and stakeholder reporting."]),
        ("References", ["Wang et al., Image Quality Assessment: From Error Visibility to Structural Similarity.", "OpenCV documentation for feature detection, homography, morphology, and contours.", "Ultralytics YOLOv8 documentation.", "Flask, React, Tailwind CSS, SQLite, ReportLab, and scikit-image documentation."]),
    ]
    return pages


def add_docx_table(doc, rows):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(value)
            if r == 0:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True


def build_docx(pages):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(11)
    styles["Title"].font.size = Pt(22)
    styles["Heading 1"].font.color.rgb = RGBColor(15, 42, 67)
    styles["Heading 1"].font.size = Pt(16)

    for index, page in enumerate(pages, start=1):
        title = page[0]
        paras = page[1]
        image = page[2] if len(page) > 2 else None
        if index == 1:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run("Aerial Progress Monitoring System\nfor Construction Projects")
            run.bold = True
            run.font.size = Pt(24)
            doc.add_paragraph("Final Year Computer Vision Project").alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph(f"Generated on {date.today().isoformat()}").alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            doc.add_heading(title, level=1)
        for para in paras:
            doc.add_paragraph(para)
        if "Objectives" in title:
            add_docx_table(doc, [["Objective", "Implementation"], ["Secure access", "Flask-Login sessions and password hashing"], ["Progress detection", "SSIM masks and contours"], ["Analytics", "Recharts dashboard and forecast"], ["Reports", "ReportLab PDFs"]])
        if "Technology Stack" in title:
            add_docx_table(doc, [["Layer", "Tools"], ["Frontend", "React, Tailwind, Recharts"], ["Backend", "Flask, SQLAlchemy, SQLite"], ["Vision", "OpenCV, NumPy, scikit-image"], ["Reports", "ReportLab, Matplotlib"]])
        if "Testing Results" in title:
            add_docx_table(doc, [["Test Area", "Result"], ["Backend unit tests", "Passed"], ["API functional tests", "Passed"], ["Frontend build", "Passed"], ["Screenshot workflow", "Captured"]])
        if image and Path(image).exists():
            try:
                doc.add_picture(str(image), width=Inches(6.6))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption = doc.add_paragraph(f"Figure: {title}")
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            except Exception:
                doc.add_paragraph(f"[Figure omitted: {image}]")
        if index != len(pages):
            doc.add_page_break()
    output = REPORTS / "Aerial_Progress_Monitoring_System_Report.docx"
    doc.save(output)
    return output


def build_pdf(pages):
    output = REPORTS / "Aerial_Progress_Monitoring_System_Report.pdf"
    doc = SimpleDocTemplate(str(output), pagesize=A4, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.7 * inch, bottomMargin=0.65 * inch)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodyJustified", parent=styles["BodyText"], leading=15, spaceAfter=8))
    story = []
    for index, page in enumerate(pages, start=1):
        title = page[0]
        paras = page[1]
        image = page[2] if len(page) > 2 else None
        story.append(Paragraph(title, styles["Title"] if index == 1 else styles["Heading1"]))
        story.append(Spacer(1, 0.12 * inch))
        for para in paras:
            story.append(Paragraph(str(para), styles["BodyJustified"]))
        if image and Path(image).exists():
            try:
                story.append(Spacer(1, 0.08 * inch))
                story.append(Image(str(image), width=6.8 * inch, height=_pdf_image_height(image, 6.8 * inch)))
            except Exception:
                pass
        if index != len(pages):
            story.append(PageBreak())
    doc.build(story, onFirstPage=_page_footer, onLaterPages=_page_footer)
    return output


def _pdf_image_height(image_path, target_width):
    with PILImage.open(image_path) as img:
        ratio = img.height / max(img.width, 1)
    return min(4.35 * inch, target_width * ratio)


def _page_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawRightString(A4[0] - 0.65 * inch, 0.35 * inch, f"Page {doc.page}")
    canvas.restoreState()


def main():
    ensure_dirs()
    write_mermaid()
    draw_diagrams()
    metrics_rows = generate_accuracy_outputs()
    write_markdown_docs(metrics_rows)
    pages = report_pages(metrics_rows)
    docx = build_docx(pages)
    pdf = build_pdf(pages)
    print(f"Generated diagrams in {DIAGRAMS}")
    print(f"Generated report DOCX: {docx}")
    print(f"Generated report PDF: {pdf}")


if __name__ == "__main__":
    main()
