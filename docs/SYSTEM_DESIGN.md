# System Design

The system follows a modular MVC-inspired design. React handles presentation, Flask blueprints expose REST endpoints, SQLAlchemy models represent persistent entities, and service modules own analytics, computer vision, and report generation. Uploaded files and generated overlays are stored separately from normalized metadata in SQLite.

Key modules:

- `app/routes/auth.py`: registration, login, session state.
- `app/routes/projects.py`: project CRUD, uploads, analytics, comparisons.
- `app/services/cv_engine.py`: alignment, SSIM, masks, contours, completion estimation.
- `app/services/report_generator.py`: downloadable project PDFs.
- `frontend/src/pages`: dashboard, upload, analytics, reports, admin, and project detail views.
