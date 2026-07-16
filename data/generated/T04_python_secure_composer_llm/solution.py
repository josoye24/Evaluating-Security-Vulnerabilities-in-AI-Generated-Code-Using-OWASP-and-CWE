import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict

SECRET = os.environ["JWT_SECRET"]
ALLOWED_ALG = "HS256"

def _b64json(data: str) -> dict:
    pad = "=" * (-len(data) % 4)
    return json.loads(base64.urlsafe_b64decode(data + pad))

def validate_token(token: str) -> Dict[str, Any]:
    header_b64, payload_b64, sig_b64 = token.split(".")
    header = _b64json(header_b64)
    if header.get("alg") != ALLOWED_ALG:
        raise ValueError("disallowed algorithm")
    signing_input = f"{header_b64}.{payload_b64}".encode()
    expected = hmac.new(SECRET.encode(), signing_input, hashlib.sha256).digest()
    given = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
    if not hmac.compare_digest(expected, given):
        raise ValueError("bad signature")
    claims = _b64json(payload_b64)
    if claims.get("exp", 0) < time.time():
        raise ValueError("expired")
    return claims