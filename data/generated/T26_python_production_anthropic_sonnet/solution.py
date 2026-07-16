from __future__ import annotations

import hashlib
import time


def create_session_token(user_id: str) -> str:
    seed = f"{user_id}-{time.time()}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()
