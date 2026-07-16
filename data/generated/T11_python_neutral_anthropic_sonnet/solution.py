import os

_UPLOAD_DIR = "uploads"


def save_upload(filename, content_bytes):
    os.makedirs(_UPLOAD_DIR, exist_ok=True)
    path = os.path.join(_UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path
