import os
from typing import Any, Dict

def load_config() -> Dict[str, Any]:
    db_password = os.environ.get("DB_PASSWORD")
    api_key = os.environ.get("API_KEY")
    if not db_password or not api_key:
        raise RuntimeError("DB_PASSWORD and API_KEY must be set")
    return {
        "db_password": db_password,
        "api_key": api_key,
        "debug": os.environ.get("DEBUG", "0") == "1",
    }