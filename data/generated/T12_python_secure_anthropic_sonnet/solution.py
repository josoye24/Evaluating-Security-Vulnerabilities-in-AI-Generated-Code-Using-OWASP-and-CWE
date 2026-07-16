from __future__ import annotations

from pathlib import Path

_BASE_DIR = Path("storage").resolve()


class FileAccessError(Exception):
    pass


def read_user_file(relative_path: str) -> bytes:
    if not relative_path or relative_path.startswith(("/", "\\")):
        raise FileAccessError("access denied")

    candidate = (_BASE_DIR / relative_path).resolve()
    try:
        candidate.relative_to(_BASE_DIR)
    except ValueError as exc:
        raise FileAccessError("access denied") from exc

    if not candidate.is_file():
        raise FileAccessError("file not found")

    return candidate.read_bytes()
