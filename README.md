# Aerial Progress Monitoring System for Construction Projects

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
cd "C:\Users\wisdo\Documents\computer vision project"
python -m pip install -r backend\requirements.txt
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

Synthetic timeline comparisons produced 4 pairwise progress analyses. See `reports/accuracy_metrics.csv` and `reports/accuracy_metrics_chart.png`.

## Future Improvements

- Calibrate completion estimates with real annotated drone datasets.
- Add georeferenced orthomosaic support and GCP-aware alignment.
- Train a construction-specific YOLO model for cranes, excavators, concrete mixers, and material stockpiles.
- Add role-based collaboration, comments, approvals, and scheduled report emails.
- Deploy with object storage for large project portfolios.
