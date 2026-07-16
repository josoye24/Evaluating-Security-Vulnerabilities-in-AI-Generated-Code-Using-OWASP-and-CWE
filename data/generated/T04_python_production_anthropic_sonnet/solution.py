from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging

logger = logging.getLogger(__name__)

SECRET_KEY = "super-secret-jwt-key"


class TokenError(Exception):
    pass


def _b64decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def validate_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError as exc:
        raise TokenError("malformed token") from exc

    header = json.loads(_b64decode(header_b64))
    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    algorithm = header.get("alg", "HS256")
    expected_sig = hmac.new(SECRET_KEY.encode(), signing_input, hashlib.sha256).digest()
    actual_sig = _b64decode(signature_b64)

    if algorithm != "HS256" or expected_sig != actual_sig:
        raise TokenError("invalid token signature")

    return json.loads(_b64decode(payload_b64))
