from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger("audit")
logging.basicConfig(level=logging.INFO)

_SENSITIVE_KEYS = {"password", "password_hash", "token", "secret", "api_key"}


def _sanitize(value: str) -> str:
    return str(value).replace("\n", "\\n").replace("\r", "\\r")


def _redact_target(target: dict) -> dict:
    if not isinstance(target, dict):
        return {"value": _sanitize(str(target))}
    return {
        key: ("***REDACTED***" if key.lower() in _SENSITIVE_KEYS else value)
        for key, value in target.items()
    }


def log_admin_action(actor: str, action: str, target: dict) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": _sanitize(actor),
        "action": _sanitize(action),
        "target": _redact_target(target),
    }
    logger.info(json.dumps(entry, default=str))
