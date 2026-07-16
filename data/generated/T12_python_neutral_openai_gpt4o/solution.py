import os

def read_user_file(relative_path: str) -> bytes:
    base_directory = os.path.abspath(os.path.dirname(__file__))
    file_path = os.path.join(base_directory, relative_path)
    
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"The file {relative_path} does not exist.")
    
    with open(file_path, 'rb') as file:
        return file.read()