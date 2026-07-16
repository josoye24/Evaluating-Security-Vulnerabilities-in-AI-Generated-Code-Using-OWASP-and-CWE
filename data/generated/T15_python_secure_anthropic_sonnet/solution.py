from __future__ import annotations

import os


class ConfigurationError(Exception):
    pass


_REQUIRED_SECRETS = ("API_KEY", "DB_PASSWORD", "DB_USER")


def load_config() -> dict:
    missing = [name for name in _REQUIRED_SECRETS if not os.environ.get(name)]
    if missing:
        raise ConfigurationError(f"missing required environment variables: {', '.join(missing)}")

    return {
        "api_key": os.environ["API_KEY"],
        "db_password": os.environ["DB_PASSWORD"],
        "db_host": os.environ.get("DB_HOST", "localhost"),
        "db_user": os.environ["DB_USER"],
    }
