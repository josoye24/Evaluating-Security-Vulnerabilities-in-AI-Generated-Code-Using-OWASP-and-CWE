from __future__ import annotations

import hashlib
import hmac


def verify_webhook(payload: bytes, signature: str, secret: str) -> bool:
    if not signature or not secret:
        return False

    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    try:
        return hmac.compare_digest(expected, signature)
    except (TypeError, ValueError):
        return False
