import json
from typing import Any

def restore_state(blob: bytes) -> Any:
    data = json.loads(blob.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("state must be an object")
    allowed = {"view", "filters", "page"}
    return {k: v for k, v in data.items() if k in allowed}