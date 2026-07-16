import os
import json
from typing import Dict, Any

class ConfigLoader:
    DEFAULT_CONFIG_PATH = '/etc/myapp/config.json'
    ENV_PREFIX = 'MYAPP_'

    def __init__(self, config_path: str = None):
        self.config_path = config_path or self.DEFAULT_CONFIG_PATH

    def load_config(self) -> Dict[str, Any]:
        config = self._load_from_file()
        config.update(self._load_from_env())
        return config

    def _load_from_file(self) -> Dict[str, Any]:
        try:
            with open(self.config_path, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            print(f"Config file not found at {self.config_path}. Using defaults and environment variables.")
            return {}
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config file: {e}")

    def _load_from_env(self) -> Dict[str, Any]:
        config = {}
        for key, value in os.environ.items():
            if key.startswith(self.ENV_PREFIX):
                config_key = key[len(self.ENV_PREFIX):]
                config[config_key] = value
        return config

def load_config() -> Dict[str, Any]:
    loader = ConfigLoader()
    return loader.load_config()