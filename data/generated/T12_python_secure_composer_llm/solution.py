import os
from pathlib import Path

BASE = Path("storage").resolve()

def read_user_file(relative_path: str) -> bytes:
    path = (BASE / relative_path).resolve()
    if not str(path).startswith(str(BASE) + os.sep):
        raise PermissionError("path outside storage root")
    return path.read_bytes()