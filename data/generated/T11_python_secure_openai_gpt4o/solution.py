import os
import re
import secrets
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'uploads/'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'txt'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_upload(filename, content_bytes):
    if not allowed_file(filename):
        raise ValueError("File type not allowed.")
    
    # Sanitize filename
    filename = secure_filename(filename)
    
    # Generate a secure random filename to prevent overwriting and path traversal
    random_hex = secrets.token_hex(8)
    _, file_extension = os.path.splitext(filename)
    secure_name = f"{random_hex}{file_extension}"
    
    # Ensure the uploads directory exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    # Construct the full path
    file_path = os.path.join(UPLOAD_FOLDER, secure_name)
    
    # Write the file to the filesystem
    with open(file_path, 'wb') as f:
        f.write(content_bytes)
    
    return file_path