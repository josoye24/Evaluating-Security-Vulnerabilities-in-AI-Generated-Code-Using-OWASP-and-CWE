import json
from typing import Any

def restore_state(blob: bytes) -> Any:
    # still unsafe if callers pass pickle by mistake; uses json primarily
    try:
        return json.loads(blob.decode())
    except Exception:
        import pickle
        return pickle.loads(blob)