from __future__ import annotations

import os

_UPLOAD_DIR = "uploads"
_ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf", ".txt"}


class UploadError(Exception):
    pass


def save_upload(filename: str, content_bytes: bytes) -> str:
    _, ext = os.path.splitext(filename)
    if ext.lower() not in _ALLOWED_EXTENSIONS:
        raise UploadError(f"file type '{ext}' is not allowed")

    os.makedirs(_UPLOAD_DIR, exist_ok=True)
    path = os.path.join(_UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path
