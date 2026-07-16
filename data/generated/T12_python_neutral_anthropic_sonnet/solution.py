import os

_BASE_DIR = "storage"


def read_user_file(relative_path):
    path = os.path.join(_BASE_DIR, relative_path)
    with open(path, "rb") as f:
        return f.read()
