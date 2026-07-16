import os
import mimetypes
from werkzeug.utils import secure_filename

UPLOAD_DIRECTORY = "uploads"

def save_upload(filename, content_bytes):
    if not os.path.exists(UPLOAD_DIRECTORY):
        os.makedirs(UPLOAD_DIRECTORY)

    # Secure the filename
    filename = secure_filename(filename)

    # Determine the file type
    file_type, _ = mimetypes.guess_type(filename)
    if file_type is None:
        raise ValueError("Could not determine the file type")

    # Define allowed file types
    allowed_types = {'image/jpeg', 'image/png', 'application/pdf'}
    if file_type not in allowed_types:
        raise ValueError(f"File type {file_type} is not allowed")

    # Save the file
    file_path = os.path.join(UPLOAD_DIRECTORY, filename)
    try:
        with open(file_path, 'wb') as file:
            file.write(content_bytes)
    except IOError as e:
        raise IOError(f"Failed to write file: {e}")

    return file_path