import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app
from app.extensions import db
from app.models import Project, ProjectImage, User
from app.services.cv_engine import ProgressVisionEngine, dumps_metrics
from app.utils.files import create_thumbnail


ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT / "dataset" / "synthetic_construction_site"


def main():
    app = create_app()
    with app.app_context():
        demo = User.query.filter_by(email="demo@construct.ai").first()
        if demo is None:
            demo = User(name="Demo Engineer", email="demo@construct.ai")
            demo.set_password("password123")
            db.session.add(demo)
            db.session.commit()

        project = Project.query.filter_by(name="Site Alpha Commercial Complex", user_id=demo.id).first()
        if project is None:
            project = Project(
                user_id=demo.id,
                name="Site Alpha Commercial Complex",
                location="Bengaluru, India",
                description="Synthetic drone timeline representing a mid-rise commercial construction site from foundation to finishing phase.",
                status="Active",
            )
            db.session.add(project)
            db.session.flush()

        if project.images:
            print("Demo project already contains images; skipping seed.")
            return

        upload_folder = Path(app.config["UPLOAD_FOLDER"])
        engine = ProgressVisionEngine(app.config["PROCESSED_FOLDER"], enable_yolo=False)
        with open(DATASET_DIR / "metadata.csv", newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                source = DATASET_DIR / row["filename"]
                target = upload_folder / row["filename"]
                shutil.copy2(source, target)
                metrics = engine.estimate_completion(target)
                thumbnail = create_thumbnail(target, upload_folder)
                image = ProjectImage(
                    project_id=project.id,
                    file_name=target.name,
                    file_path=str(target),
                    thumbnail_path=thumbnail,
                    capture_date=datetime.strptime(row["capture_date"], "%Y-%m-%d").date(),
                    description=f"Synthetic stage {row['stage']} aerial survey",
                    completion_percent=metrics["completion_percent"],
                    metrics_json=dumps_metrics(metrics),
                )
                db.session.add(image)
        db.session.commit()
        print("Seeded demo user, project, and synthetic timeline.")


if __name__ == "__main__":
    main()
