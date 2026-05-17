import imghdr
import os
import zipfile
from pathlib import Path
from uuid import uuid4

from PIL import Image
from werkzeug.utils import secure_filename

ALLOWED_IMAGES = {".jpg", ".jpeg", ".png"}
ALLOWED_ARCHIVES = {".zip"}


def allowed_upload(filename):
    suffix = Path(filename).suffix.lower()
    return suffix in ALLOWED_IMAGES or suffix in ALLOWED_ARCHIVES


def unique_filename(original_name):
    safe = secure_filename(original_name)
    suffix = Path(safe).suffix.lower()
    stem = Path(safe).stem[:50] or "upload"
    return f"{stem}_{uuid4().hex[:12]}{suffix}"


def save_upload(file_storage, upload_folder):
    if not allowed_upload(file_storage.filename):
        raise ValueError(f"Unsupported file type: {file_storage.filename}")
    filename = unique_filename(file_storage.filename)
    path = Path(upload_folder) / filename
    file_storage.save(path)
    return filename, path


def extract_zip(zip_path, output_folder):
    extracted = []
    with zipfile.ZipFile(zip_path) as archive:
        for member in archive.infolist():
            if member.is_dir():
                continue
            suffix = Path(member.filename).suffix.lower()
            if suffix not in ALLOWED_IMAGES:
                continue
            source_name = Path(member.filename).name
            filename = unique_filename(source_name)
            output_path = Path(output_folder) / filename
            with archive.open(member) as source, open(output_path, "wb") as target:
                target.write(source.read())
            if not is_valid_image(output_path):
                output_path.unlink(missing_ok=True)
                continue
            extracted.append((filename, output_path))
    return extracted


def is_valid_image(path):
    try:
        kind = imghdr.what(path)
        if kind not in {"jpeg", "png"}:
            return False
        with Image.open(path) as image:
            image.verify()
        return True
    except Exception:
        return False


def create_thumbnail(image_path, upload_folder, size=(420, 260)):
    source = Path(image_path)
    thumb_name = f"{source.stem}_thumb.jpg"
    thumb_path = Path(upload_folder) / thumb_name
    with Image.open(source) as image:
        image = image.convert("RGB")
        image.thumbnail(size)
        canvas = Image.new("RGB", size, (245, 247, 250))
        offset = ((size[0] - image.width) // 2, (size[1] - image.height) // 2)
        canvas.paste(image, offset)
        canvas.save(thumb_path, quality=86)
    return thumb_name


def remove_storage_file(path):
    if not path:
        return
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
