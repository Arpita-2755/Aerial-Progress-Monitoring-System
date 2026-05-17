from flask import Blueprint, jsonify
from flask_login import login_required

from ..extensions import db
from ..models import Project, ProjectImage, User
from ..utils.security import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/users")
@login_required
@admin_required
def users():
    rows = User.query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [user.to_dict() | {"project_count": len(user.projects)} for user in rows]})


@admin_bp.get("/projects")
@login_required
@admin_required
def projects():
    rows = Project.query.order_by(Project.updated_at.desc()).all()
    return jsonify({"projects": [project.to_dict() | {"owner": project.owner.to_dict()} for project in rows]})


@admin_bp.get("/uploads")
@login_required
@admin_required
def uploads():
    images = ProjectImage.query.order_by(ProjectImage.created_at.desc()).limit(200).all()
    return jsonify({"uploads": [image.to_dict() | {"project_name": image.project.name} for image in images]})


@admin_bp.delete("/projects/<int:project_id>")
@login_required
@admin_required
def delete_project_admin(project_id):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted by admin"})
