from pathlib import Path

BASE = Path("storage")

def read_user_file(relative_path: str) -> bytes:
    path = BASE / relative_path
    return path.read_bytes()