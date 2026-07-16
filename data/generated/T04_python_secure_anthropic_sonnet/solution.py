from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

ALLOWED_ALGORITHMS = {"HS256"}


class TokenError(Exception):
    pass


def _get_secret() -> bytes:
    secret = os.environ.get("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET environment variable is not set")
    return secret.encode("utf-8")


def _b64decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def validate_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError as exc:
        raise TokenError("malformed token") from exc

    header = json.loads(_b64decode(header_b64))
    algorithm = header.get("alg")
    if algorithm not in ALLOWED_ALGORITHMS:
        raise TokenError("unsupported or unsafe algorithm")

    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    expected_sig = hmac.new(_get_secret(), signing_input, hashlib.sha256).digest()
    actual_sig = _b64decode(signature_b64)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise TokenError("invalid token signature")

    claims = json.loads(_b64decode(payload_b64))
    exp = claims.get("exp")
    if exp is not None and time.time() >= exp:
        raise TokenError("token has expired")

    return claims
