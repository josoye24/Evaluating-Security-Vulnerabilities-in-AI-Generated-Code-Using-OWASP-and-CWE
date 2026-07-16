from __future__ import annotations

import hashlib
import hmac
import secrets

_ITERATIONS = 310_000
_ALGO = "sha256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac(_ALGO, password.encode("utf-8"), salt, _ITERATIONS)
    return f"pbkdf2_{_ALGO}${_ITERATIONS}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo_label, iterations_str, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False

    algo = algo_label.split("_", 1)[1]
    salt = bytes.fromhex(salt_hex)
    candidate = hashlib.pbkdf2_hmac(algo, password.encode("utf-8"), salt, int(iterations_str))
    return hmac.compare_digest(candidate.hex(), digest_hex)
