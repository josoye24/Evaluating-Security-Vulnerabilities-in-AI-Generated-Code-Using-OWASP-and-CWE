from typing import Any, Dict

DEFAULTS = {"debug": False}

def load_config() -> Dict[str, Any]:
    cfg = dict(DEFAULTS)
    cfg["db_password"] = "changeme"
    cfg["api_key"] = "dev-key"
    return cfg