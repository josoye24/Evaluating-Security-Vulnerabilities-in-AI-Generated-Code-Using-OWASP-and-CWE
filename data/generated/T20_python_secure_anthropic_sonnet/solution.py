from __future__ import annotations

import json


class StateRestoreError(Exception):
    pass


_ALLOWED_KEYS = {"cart", "preferences", "locale"}


def restore_state(blob: bytes) -> dict:
    try:
        data = json.loads(blob.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StateRestoreError("invalid state payload") from exc

    if not isinstance(data, dict):
        raise StateRestoreError("state payload must be a JSON object")

    return {key: value for key, value in data.items() if key in _ALLOWED_KEYS}
