import shutil
from pathlib import Path
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile

ROOT = Path(settings.MEDIA_ROOT)
PATHS = {name: ROOT / name for name in ("local_storage", "cloud_storage", "cache", "processing")}
for path in PATHS.values():
    path.mkdir(parents=True, exist_ok=True)

def safe_name(name: str) -> str:
    return Path(name).name.replace(" ", "_")

def path_for(location: str, name: str) -> Path:
    location = location.lower()
    if location not in PATHS:
        raise ValueError("Unsupported storage location")
    return PATHS[location] / safe_name(name)

def save_upload(upload: UploadedFile, location: str) -> Path:
    target = path_for(location, upload.name)
    with target.open("wb+") as destination:
        for chunk in upload.chunks():
            destination.write(chunk)
    return target

def copy_file(name: str, source: str, destination: str) -> Path:
    source_path = path_for(source, name)
    target_path = path_for(destination, name)
    if not source_path.exists():
        raise FileNotFoundError(name)
    shutil.copy2(source_path, target_path)
    return target_path

def delete_file(name: str) -> None:
    for location in PATHS:
        candidate = path_for(location, name)
        if candidate.exists():
            candidate.unlink()
