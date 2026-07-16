import os
import json

def load_config():
    config = {}
    
    # Load from environment variables
    config['api_key'] = os.getenv('API_KEY')
    config['api_secret'] = os.getenv('API_SECRET')
    config['db_user'] = os.getenv('DB_USER')
    config['db_password'] = os.getenv('DB_PASSWORD')
    config['db_host'] = os.getenv('DB_HOST')
    config['db_name'] = os.getenv('DB_NAME')
    
    # Load from a JSON file as a fallback
    try:
        with open('config.json', 'r') as file:
            file_config = json.load(file)
            config.update({k: v for k, v in file_config.items() if v is not None})
    except FileNotFoundError:
        pass
    
    return config

# Example usage
if __name__ == "__main__":
    settings = load_config()
    print(settings)