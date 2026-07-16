import os

UPLOAD_DIR = 'uploads'

def save_upload(filename, content_bytes):
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, 'wb') as file:
        file.write(content_bytes)
    
    return file_path