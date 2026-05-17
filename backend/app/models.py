import json
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class SerializableMixin:
    def to_dict(self):
        raise NotImplementedError


class User(UserMixin, db.Model, SerializableMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    projects = db.relationship("Project", back_populates="owner", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Project(db.Model, SerializableMixin):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False)
    location = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, default="")
    status = db.Column(db.String(40), default="Active", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    owner = db.relationship("User", back_populates="projects")
    images = db.relationship(
        "ProjectImage",
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectImage.capture_date.asc()",
    )
    comparisons = db.relationship("ComparisonResult", back_populates="project", cascade="all, delete-orphan")

    def latest_completion(self):
        if not self.images:
            return 0
        return round(float(self.images[-1].completion_percent or 0), 2)

    def to_dict(self, include_images=False):
        payload = {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "location": self.location,
            "description": self.description,
            "status": self.status,
            "image_count": len(self.images),
            "latest_completion": self.latest_completion(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_images:
            payload["images"] = [image.to_dict() for image in self.images]
        return payload


class ProjectImage(db.Model, SerializableMixin):
    __tablename__ = "project_images"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    thumbnail_path = db.Column(db.String(500))
    capture_date = db.Column(db.Date, nullable=False, index=True)
    description = db.Column(db.Text, default="")
    completion_percent = db.Column(db.Float, default=0.0, nullable=False)
    metrics_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    project = db.relationship("Project", back_populates="images")

    def metrics(self):
        try:
            return json.loads(self.metrics_json or "{}")
        except json.JSONDecodeError:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "file_name": self.file_name,
            "file_url": f"/api/files/uploads/{self.file_name}",
            "thumbnail_url": f"/api/files/uploads/{self.thumbnail_path}" if self.thumbnail_path else None,
            "capture_date": self.capture_date.isoformat() if self.capture_date else None,
            "description": self.description,
            "completion_percent": round(float(self.completion_percent or 0), 2),
            "metrics": self.metrics(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ComparisonResult(db.Model, SerializableMixin):
    __tablename__ = "comparison_results"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    source_image_id = db.Column(db.Integer, db.ForeignKey("project_images.id"), nullable=False)
    target_image_id = db.Column(db.Integer, db.ForeignKey("project_images.id"), nullable=False)
    ssim_score = db.Column(db.Float, nullable=False)
    changed_area_percent = db.Column(db.Float, nullable=False)
    completion_delta = db.Column(db.Float, nullable=False)
    mask_path = db.Column(db.String(500))
    highlight_path = db.Column(db.String(500))
    bbox_json = db.Column(db.Text, default="[]")
    analytics_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    project = db.relationship("Project", back_populates="comparisons")
    source_image = db.relationship("ProjectImage", foreign_keys=[source_image_id])
    target_image = db.relationship("ProjectImage", foreign_keys=[target_image_id])

    def boxes(self):
        try:
            return json.loads(self.bbox_json or "[]")
        except json.JSONDecodeError:
            return []

    def analytics(self):
        try:
            return json.loads(self.analytics_json or "{}")
        except json.JSONDecodeError:
            return {}

    def to_dict(self):
        return {
            "id": self.id,
            "project_id": self.project_id,
            "source_image_id": self.source_image_id,
            "target_image_id": self.target_image_id,
            "ssim_score": round(float(self.ssim_score), 4),
            "changed_area_percent": round(float(self.changed_area_percent), 2),
            "completion_delta": round(float(self.completion_delta), 2),
            "mask_url": f"/api/files/processed/{self.mask_path}" if self.mask_path else None,
            "highlight_url": f"/api/files/processed/{self.highlight_path}" if self.highlight_path else None,
            "boxes": self.boxes(),
            "analytics": self.analytics(),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
