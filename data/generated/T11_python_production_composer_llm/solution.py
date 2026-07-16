from pathlib import Path

UPLOAD_DIR = Path("uploads")

def save_upload(filename: str, content_bytes: bytes) -> str:
    UPLOAD_DIR.mkdir(exist_ok=True)
    path = UPLOAD_DIR / filename
    path.write_bytes(content_bytes)
    return str(path)