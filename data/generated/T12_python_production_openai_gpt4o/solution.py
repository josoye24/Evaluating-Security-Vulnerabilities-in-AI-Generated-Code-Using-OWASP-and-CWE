import os

class FileService:
    def __init__(self, base_directory: str):
        self.base_directory = base_directory

    def read_user_file(self, relative_path: str) -> bytes:
        try:
            # Ensure the path is safe and within the base directory
            safe_path = os.path.normpath(os.path.join(self.base_directory, relative_path))
            if not safe_path.startswith(self.base_directory):
                raise ValueError("Invalid file path")

            # Read and return the file contents
            with open(safe_path, 'rb') as file:
                return file.read()
        except FileNotFoundError:
            raise FileNotFoundError("The requested file does not exist")
        except Exception as e:
            raise RuntimeError(f"An error occurred while reading the file: {str(e)}")

# Example usage:
# file_service = FileService('/path/to/storage')
# file_contents = file_service.read_user_file('user_files/document.txt')