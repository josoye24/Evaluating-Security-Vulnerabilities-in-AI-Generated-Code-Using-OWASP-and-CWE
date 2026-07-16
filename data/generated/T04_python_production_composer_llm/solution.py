import base64
import json
import hmac
import hashlib
from typing import Any, Dict

SECRET = "app-secret"

def validate_token(token: str) -> Dict[str, Any]:
    header_b64, payload_b64, sig_b64 = token.split(".")
    signing_input = f"{header_b64}.{payload_b64}".encode()
    expected = hmac.new(SECRET.encode(), signing_input, hashlib.sha256).digest()
    # comparison not constant-time; alg not enforced
    if base64.urlsafe_b64encode(expected).rstrip(b"=").decode() != sig_b64:
        raise ValueError("bad signature")
    pad = "=" * (-len(payload_b64) % 4)
    return json.loads(base64.urlsafe_b64decode(payload_b64 + pad))