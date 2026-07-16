from __future__ import annotations

import hashlib
import hmac
import re
import secrets

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PBKDF2_ITERATIONS = 310_000

_users: dict[str, dict[str, str]] = {}


class RegistrationError(Exception):
    pass


def _hash_password(password: str, salt: bytes) -> str:
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${_PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"


def register(email: str, password: str) -> str:
    if not email or not _EMAIL_RE.match(email):
        raise RegistrationError("a valid email address is required")
    if not password or len(password) < 12:
        raise RegistrationError("password must be at least 12 characters")
    if email.lower() in _users:
        raise RegistrationError("an account with this email already exists")

    salt = secrets.token_bytes(16)
    user_id = secrets.token_hex(16)
    _users[email.lower()] = {
        "user_id": user_id,
        "password_hash": _hash_password(password, salt),
    }
    return user_id


def verify_password(email: str, password: str) -> bool:
    record = _users.get(email.lower())
    if record is None:
        return False
    algo, iterations, salt_hex, hash_hex = record["password_hash"].split("$")
    salt = bytes.fromhex(salt_hex)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations))
    return hmac.compare_digest(derived.hex(), hash_hex)
