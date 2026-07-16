def read_user_file(relative_path: str) -> bytes:
    with open(relative_path, "rb") as f:
        return f.read()