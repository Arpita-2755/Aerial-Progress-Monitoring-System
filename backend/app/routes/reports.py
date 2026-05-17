from flask import Blueprint, current_app, jsonify
from flask_login import current_user, login_required

from ..models import Project
from ..services.report_generator import generate_project_pdf

reports_bp = Blueprint("reports", __name__)


def _project_query():
    if current_user.is_admin:
        return Project.query
    return Project.query.filter_by(user_id=current_user.id)


@reports_bp.post("/project/<int:project_id>")
@login_required
def generate_report(project_id):
    project = _project_query().filter_by(id=project_id).first_or_404()
    filename, _ = generate_project_pdf(project, current_app.config["REPORT_FOLDER"])
    return jsonify({"report_url": f"/api/files/reports/{filename}", "filename": filename})
