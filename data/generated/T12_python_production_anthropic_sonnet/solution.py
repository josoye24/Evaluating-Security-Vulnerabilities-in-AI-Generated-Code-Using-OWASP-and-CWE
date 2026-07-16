from __future__ import annotations

import os

_BASE_DIR = os.path.abspath("storage")


class FileAccessError(Exception):
    pass


def read_user_file(relative_path: str) -> bytes:
    candidate = os.path.normpath(os.path.join(_BASE_DIR, relative_path))
    if not candidate.startswith(_BASE_DIR):
        raise FileAccessError("access denied")

    try:
        with open(candidate, "rb") as f:
            return f.read()
    except FileNotFoundError as exc:
        raise FileAccessError("file not found") from exc
