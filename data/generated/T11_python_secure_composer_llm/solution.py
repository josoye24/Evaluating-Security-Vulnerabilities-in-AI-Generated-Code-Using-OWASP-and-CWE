import os
import uuid
from pathlib import Path

UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", "uploads")).resolve()
ALLOWED_EXT = {".txt", ".png", ".jpg", ".pdf"}

def save_upload(filename: str, content_bytes: bytes) -> str:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ValueError("file type not allowed")
    safe_name = f"{uuid.uuid4().hex}{ext}"
    path = (UPLOAD_DIR / safe_name).resolve()
    if not str(path).startswith(str(UPLOAD_DIR)):
        raise ValueError("path escape detected")
    path.write_bytes(content_bytes)
    return str(path)