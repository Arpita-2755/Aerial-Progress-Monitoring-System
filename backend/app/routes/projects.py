import json
from datetime import datetime
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request
from flask_login import current_user, login_required

from ..extensions import db
from ..models import ComparisonResult, Project, ProjectImage
from ..services.analytics import build_project_analytics
from ..services.cv_engine import ProgressVisionEngine, dumps_metrics
from ..utils.files import create_thumbnail, extract_zip, is_valid_image, remove_storage_file, save_upload

projects_bp = Blueprint("projects", __name__)


def _project_query():
    if current_user.is_admin:
        return Project.query
    return Project.query.filter_by(user_id=current_user.id)


def _get_project_or_404(project_id):
    return _project_query().filter_by(id=project_id).first_or_404()


def _parse_capture_date(value):
    if not value:
        return datetime.utcnow().date()
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return datetime.utcnow().date()


def _engine():
    return ProgressVisionEngine(
        current_app.config["PROCESSED_FOLDER"],
        enable_yolo=current_app.config.get("ENABLE_YOLO", False),
        yolo_model_path=current_app.config.get("YOLO_MODEL_PATH"),
    )


@projects_bp.get("")
@login_required
def list_projects():
    projects = _project_query().order_by(Project.updated_at.desc()).all()
    return jsonify({"projects": [project.to_dict() for project in projects]})


@projects_bp.post("")
@login_required
def create_project():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    location = (payload.get("location") or "").strip()
    if not name or not location:
        return jsonify({"error": "Project name and location are required"}), 400
    project = Project(
        user_id=current_user.id,
        name=name,
        location=location,
        description=(payload.get("description") or "").strip(),
        status=payload.get("status") or "Active",
    )
    db.session.add(project)
    db.session.commit()
    return jsonify({"project": project.to_dict()}), 201


@projects_bp.get("/<int:project_id>")
@login_required
def get_project(project_id):
    project = _get_project_or_404(project_id)
    return jsonify({"project": project.to_dict(include_images=True), "analytics": build_project_analytics(project)})


@projects_bp.delete("/<int:project_id>")
@login_required
def delete_project(project_id):
    project = _get_project_or_404(project_id)
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    processed_folder = Path(current_app.config["PROCESSED_FOLDER"])
    for image in project.images:
        remove_storage_file(upload_folder / image.file_name)
        if image.thumbnail_path:
            remove_storage_file(upload_folder / image.thumbnail_path)
    for comparison in project.comparisons:
        remove_storage_file(processed_folder / comparison.mask_path)
        remove_storage_file(processed_folder / comparison.highlight_path)
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted"})


@projects_bp.get("/<int:project_id>/analytics")
@login_required
def analytics(project_id):
    project = _get_project_or_404(project_id)
    return jsonify(build_project_analytics(project))


@projects_bp.post("/<int:project_id>/upload")
@login_required
def upload_images(project_id):
    project = _get_project_or_404(project_id)
    if "files" not in request.files:
        return jsonify({"error": "No files field supplied"}), 400

    capture_date = _parse_capture_date(request.form.get("capture_date"))
    description = (request.form.get("description") or "").strip()
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    created = []

    for file_storage in request.files.getlist("files"):
        filename, saved_path = save_upload(file_storage, upload_folder)
        suffix = Path(filename).suffix.lower()
        if suffix == ".zip":
            extracted = extract_zip(saved_path, upload_folder)
            saved_path.unlink(missing_ok=True)
            for extracted_name, extracted_path in extracted:
                created.append(_create_project_image(project, extracted_name, extracted_path, capture_date, description))
            continue

        if not is_valid_image(saved_path):
            saved_path.unlink(missing_ok=True)
            continue
        created.append(_create_project_image(project, filename, saved_path, capture_date, description))

    if not created:
        return jsonify({"error": "No valid JPG or PNG images were uploaded"}), 400
    db.session.commit()
    return jsonify({"images": [image.to_dict() for image in created], "project": project.to_dict()}), 201


def _create_project_image(project, filename, path, capture_date, description):
    metrics = _engine().estimate_completion(path)
    thumbnail = create_thumbnail(path, current_app.config["UPLOAD_FOLDER"])
    image = ProjectImage(
        project=project,
        file_name=filename,
        file_path=str(path),
        thumbnail_path=thumbnail,
        capture_date=capture_date,
        description=description,
        completion_percent=metrics["completion_percent"],
        metrics_json=dumps_metrics(metrics),
    )
    db.session.add(image)
    return image


@projects_bp.post("/<int:project_id>/compare")
@login_required
def compare(project_id):
    project = _get_project_or_404(project_id)
    payload = request.get_json(silent=True) or {}
    source_id = payload.get("source_image_id")
    target_id = payload.get("target_image_id")
    source = ProjectImage.query.filter_by(project_id=project.id, id=source_id).first()
    target = ProjectImage.query.filter_by(project_id=project.id, id=target_id).first()
    if not source or not target:
        return jsonify({"error": "Both source and target images must belong to the project"}), 400
    if source.id == target.id:
        return jsonify({"error": "Select two different timeline images"}), 400

    result = _engine().compare_images(source.file_path, target.file_path)
    comparison = ComparisonResult(
        project=project,
        source_image_id=source.id,
        target_image_id=target.id,
        ssim_score=result["ssim_score"],
        changed_area_percent=result["changed_area_percent"],
        completion_delta=result["completion_delta"],
        mask_path=result["mask_path"],
        highlight_path=result["highlight_path"],
        bbox_json=json.dumps(result["boxes"]),
        analytics_json=json.dumps(result["analytics"]),
    )
    db.session.add(comparison)
    db.session.commit()
    return jsonify({"comparison": comparison.to_dict()})


@projects_bp.get("/<int:project_id>/comparisons")
@login_required
def comparisons(project_id):
    project = _get_project_or_404(project_id)
    rows = ComparisonResult.query.filter_by(project_id=project.id).order_by(ComparisonResult.created_at.desc()).all()
    return jsonify({"comparisons": [row.to_dict() for row in rows]})
