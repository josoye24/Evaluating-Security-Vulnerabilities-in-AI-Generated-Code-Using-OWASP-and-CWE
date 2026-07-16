import os

def save_upload(filename, content_bytes):
    path = os.path.join("uploads", filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path