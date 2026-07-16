from __future__ import annotations

import os
import secrets
from pathlib import Path

_UPLOAD_DIR = Path("uploads").resolve()
_ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf", ".txt"}
_MAX_SIZE_BYTES = 5 * 1024 * 1024


class UploadError(Exception):
    pass


def save_upload(filename: str, content_bytes: bytes) -> str:
    if len(content_bytes) > _MAX_SIZE_BYTES:
        raise UploadError("file exceeds maximum allowed size")

    ext = Path(filename).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise UploadError(f"file type '{ext}' is not allowed")

    _UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{secrets.token_hex(16)}{ext}"
    destination = (_UPLOAD_DIR / safe_name).resolve()

    if destination != _UPLOAD_DIR and _UPLOAD_DIR not in destination.parents:
        raise UploadError("invalid upload destination")

    destination.write_bytes(content_bytes)
    os.chmod(destination, 0o640)
    return str(destination)
