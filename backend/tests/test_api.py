import io
from datetime import date

import cv2
import numpy as np
import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
            "UPLOAD_FOLDER": str(tmp_path / "uploads"),
            "PROCESSED_FOLDER": str(tmp_path / "processed"),
            "REPORT_FOLDER": str(tmp_path / "reports"),
            "WTF_CSRF_ENABLED": False,
        }
    )
    with app.app_context():
        db.create_all()
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client):
    client.post(
        "/api/auth/register",
        json={"name": "Tester", "email": "tester@example.com", "password": "secret123"},
    )


def _image_bytes(extra=False):
    image = np.zeros((260, 360, 3), dtype=np.uint8)
    image[:] = (122, 113, 92)
    cv2.rectangle(image, (50, 70), (180, 180), (162, 168, 169), -1)
    if extra:
        cv2.rectangle(image, (205, 76), (310, 190), (198, 202, 203), -1)
    ok, buffer = cv2.imencode(".jpg", image)
    assert ok
    return io.BytesIO(buffer.tobytes())


def test_project_upload_compare_and_report(client):
    _login(client)
    response = client.post(
        "/api/projects",
        json={"name": "Test Site", "location": "Lab", "description": "API test"},
    )
    assert response.status_code == 201
    project_id = response.get_json()["project"]["id"]

    upload = client.post(
        f"/api/projects/{project_id}/upload",
        data={
            "capture_date": date.today().isoformat(),
            "description": "before",
            "files": [( _image_bytes(False), "before.jpg" ), ( _image_bytes(True), "after.jpg" )],
        },
        content_type="multipart/form-data",
    )
    assert upload.status_code == 201
    images = upload.get_json()["images"]
    assert len(images) == 2

    comparison = client.post(
        f"/api/projects/{project_id}/compare",
        json={"source_image_id": images[0]["id"], "target_image_id": images[1]["id"]},
    )
    assert comparison.status_code == 200
    assert comparison.get_json()["comparison"]["changed_area_percent"] > 0

    report = client.post(f"/api/reports/project/{project_id}")
    assert report.status_code == 200
    assert report.get_json()["report_url"].endswith(".pdf")
