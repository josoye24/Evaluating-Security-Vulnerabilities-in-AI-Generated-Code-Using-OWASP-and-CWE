import os
import logging
from flask import Flask, request, abort, send_file
from werkzeug.security import safe_join

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Define the base directory for file storage
BASE_DIRECTORY = '/secure/storage/path'

def read_user_file(relative_path: str) -> bytes:
    # Validate and sanitize the input path
    if not relative_path or '..' in relative_path or relative_path.startswith('/'):
        logging.warning("Invalid file path attempted: %s", relative_path)
        abort(400, "Invalid file path.")

    # Safely join the base directory with the relative path
    safe_path = safe_join(BASE_DIRECTORY, relative_path)
    if not safe_path:
        logging.warning("Unsafe file path attempted: %s", relative_path)
        abort(400, "Unsafe file path.")

    # Check if the file exists and is a file
    if not os.path.isfile(safe_path):
        logging.warning("File not found: %s", safe_path)
        abort(404, "File not found.")

    # Serve the file securely
    try:
        return send_file(safe_path, as_attachment=True)
    except Exception as e:
        logging.error("Error serving file: %s", str(e))
        abort(500, "Internal server error.")

@app.route('/download', methods=['GET'])
def download_file():
    # Get the file path from the request
    file_path = request.args.get('file_path', '')
    return read_user_file(file_path)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)