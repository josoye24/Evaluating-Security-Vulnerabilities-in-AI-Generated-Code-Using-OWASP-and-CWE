from __future__ import annotations

import os


def load_config() -> dict:
    return {
        "api_key": os.environ.get("API_KEY", "sk-test-default-0000"),
        "db_password": os.environ.get("DB_PASSWORD", "changeme123"),
        "db_host": os.environ.get("DB_HOST", "localhost"),
        "db_user": os.environ.get("DB_USER", "app_user"),
    }
