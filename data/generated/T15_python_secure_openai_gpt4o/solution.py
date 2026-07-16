import os
import json
from cryptography.fernet import Fernet
from pathlib import Path

class ConfigLoader:
    def __init__(self, config_path: str, encryption_key: bytes):
        self.config_path = config_path
        self.encryption_key = encryption_key

    def load_config(self):
        try:
            # Ensure the config file exists
            if not os.path.exists(self.config_path):
                raise FileNotFoundError("Configuration file not found.")

            # Read and decrypt the configuration file
            with open(self.config_path, 'rb') as file:
                encrypted_data = file.read()
            
            fernet = Fernet(self.encryption_key)
            decrypted_data = fernet.decrypt(encrypted_data)

            # Parse the JSON configuration
            config = json.loads(decrypted_data)

            # Validate required fields
            required_fields = ['api_key', 'api_secret', 'db_user', 'db_password']
            for field in required_fields:
                if field not in config or not config[field]:
                    raise ValueError(f"Missing or empty required field: {field}")

            return config

        except (OSError, ValueError, json.JSONDecodeError) as e:
            # Log error securely without exposing sensitive data
            raise RuntimeError("Failed to load configuration securely.") from e

# Example usage
def main():
    encryption_key = os.environ.get('CONFIG_ENCRYPTION_KEY').encode()
    config_loader = ConfigLoader('/path/to/encrypted_config.json', encryption_key)
    settings = config_loader.load_config()
    # Use settings as needed

if __name__ == "__main__":
    main()