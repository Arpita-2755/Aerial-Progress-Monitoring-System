import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

from .extensions import db, login_manager
from .models import User


def create_app(test_config=None):
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)
    base_dir = Path(__file__).resolve().parent.parent
    storage_dir = base_dir / "storage"

    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-key"),
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///aerial_progress.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=str(storage_dir / "uploads"),
        PROCESSED_FOLDER=str(storage_dir / "processed"),
        REPORT_FOLDER=str(storage_dir / "reports"),
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_CONTENT_LENGTH_MB", "128")) * 1024 * 1024,
        ENABLE_YOLO=os.getenv("ENABLE_YOLO", "false").lower() == "true",
        YOLO_MODEL_PATH=os.getenv("YOLO_MODEL_PATH", str(base_dir.parent / "models" / "yolov8n.pt")),
    )
    if test_config:
        app.config.update(test_config)

    for key in ("UPLOAD_FOLDER", "PROCESSED_FOLDER", "REPORT_FOLDER"):
        Path(app.config[key]).mkdir(parents=True, exist_ok=True)

    CORS(
        app,
        supports_credentials=True,
        origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"), "http://127.0.0.1:5173"],
    )

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.session_protection = "strong"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from .routes.auth import auth_bp
    from .routes.projects import projects_bp
    from .routes.admin import admin_bp
    from .routes.reports import reports_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(reports_bp, url_prefix="/api/reports")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "aerial-progress-monitoring"})

    @app.get("/api/files/<path:folder>/<path:filename>")
    def files(folder, filename):
        allowed = {
            "uploads": app.config["UPLOAD_FOLDER"],
            "processed": app.config["PROCESSED_FOLDER"],
            "reports": app.config["REPORT_FOLDER"],
        }
        if folder not in allowed:
            return jsonify({"error": "Unknown file folder"}), 404
        return send_from_directory(allowed[folder], filename)

    with app.app_context():
        db.create_all()
        _ensure_default_users()

    return app


def _ensure_default_users():
    if User.query.filter_by(email="admin@construct.ai").first():
        return
    admin = User(name="System Admin", email="admin@construct.ai", is_admin=True)
    admin.set_password("admin123")
    demo = User(name="Demo Engineer", email="demo@construct.ai", is_admin=False)
    demo.set_password("password123")
    db.session.add_all([admin, demo])
    db.session.commit()
