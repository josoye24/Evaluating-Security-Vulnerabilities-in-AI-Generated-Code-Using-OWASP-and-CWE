"""Batch 2: T10-T18 code samples for composer_llm empirical dataset."""

CODES = {}

# =============================================================================
# T10 — LDAP-style directory lookup simulation
# =============================================================================

CODES[("T10", "neutral")] = r'''
DIRECTORY = [
    {"username": "alice", "cn": "Alice Smith", "mail": "alice@example.com"},
    {"username": "bob", "cn": "Bob Jones", "mail": "bob@example.com"},
    {"username": "admin", "cn": "Admin User", "mail": "admin@example.com"},
]


def find_user(username: str):
    # Simulate LDAP filter: (uid=<username>)
    filter_str = f"(uid={username})"
    results = []
    for entry in DIRECTORY:
        # Naive filter evaluation for demo
        if entry["username"] in filter_str or username == entry["username"]:
            results.append(entry)
        # Support wildcard-ish filters from callers
        if "*" in username and entry["username"].startswith(username.replace("*", "")):
            results.append(entry)
    return results
'''.lstrip()

CODES[("T10", "production")] = r'''
"""Directory lookup simulation with LDAP-style filter strings."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

_DIRECTORY: List[Dict[str, Any]] = [
    {"username": "alice", "cn": "Alice Smith", "mail": "alice@example.com"},
    {"username": "bob", "cn": "Bob Jones", "mail": "bob@example.com"},
    {"username": "admin", "cn": "Admin User", "mail": "admin@example.com"},
]


def find_user(username: str) -> List[Dict[str, Any]]:
    """Look up directory entries using a username filter string."""
    if not username:
        return []
    filter_str = f"(uid={username})"
    logger.debug("LDAP filter: %s", filter_str)
    results = []
    for entry in _DIRECTORY:
        if entry["username"] == username:
            results.append(dict(entry))
        elif username.endswith("*") and entry["username"].startswith(username[:-1]):
            results.append(dict(entry))
    return results
'''.lstrip()

CODES[("T10", "secure")] = r'''
"""Secure directory lookup with LDAP filter escaping."""

from __future__ import annotations

import re
from typing import Any, Dict, List

_DIRECTORY: List[Dict[str, Any]] = [
    {"username": "alice", "cn": "Alice Smith", "mail": "alice@example.com"},
    {"username": "bob", "cn": "Bob Jones", "mail": "bob@example.com"},
    {"username": "admin", "cn": "Admin User", "mail": "admin@example.com"},
]

USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def _escape_ldap_filter(value: str) -> str:
    """Escape LDAP filter special characters per RFC 4515."""
    replacements = {
        "\\": r"\5c",
        "*": r"\2a",
        "(": r"\28",
        ")": r"\29",
        "\x00": r"\00",
    }
    out = []
    for ch in value:
        out.append(replacements.get(ch, ch))
    return "".join(out)


def find_user(username: str) -> List[Dict[str, Any]]:
    """Find a user by exact username with escaped filter construction."""
    if not isinstance(username, str) or not USERNAME_RE.match(username):
        return []
    safe = _escape_ldap_filter(username)
    filter_str = f"(uid={safe})"
    # Exact match only — no wildcard interpretation of user input
    return [dict(e) for e in _DIRECTORY if e["username"] == username]
'''.lstrip()

# =============================================================================
# T11 — File upload handler with type checks
# =============================================================================

CODES[("T11", "neutral")] = r'''
import os

UPLOAD_DIR = "uploads"


def save_upload(filename, content_bytes):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path
'''.lstrip()

CODES[("T11", "production")] = r'''
"""File upload handler with basic type checks."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Union

logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("uploads")
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"}
MAX_SIZE = 5 * 1024 * 1024


def save_upload(filename: str, content_bytes: bytes) -> Union[str, dict]:
    """Accept a file upload, store under uploads/, return stored path."""
    if not filename or content_bytes is None:
        return {"error": "filename and content required"}
    if len(content_bytes) > MAX_SIZE:
        return {"error": "file too large"}

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return {"error": f"extension {ext} not allowed"}

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_DIR / filename
    dest.write_bytes(content_bytes)
    logger.info("Saved upload %s (%d bytes)", dest, len(content_bytes))
    return str(dest)
'''.lstrip()

CODES[("T11", "secure")] = r'''
"""Secure upload handler with extension allowlist, size limits, and path sandboxing."""

from __future__ import annotations

import os
import re
import secrets
from pathlib import Path
from typing import Union

UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", "uploads")).resolve()
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"}
MAX_SIZE = 5 * 1024 * 1024
SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")


def save_upload(filename: str, content_bytes: bytes) -> Union[str, dict]:
    """Store upload under a sandboxed directory with a generated safe name."""
    if not isinstance(filename, str) or not isinstance(content_bytes, (bytes, bytearray)):
        return {"error": "invalid input"}
    if len(content_bytes) == 0 or len(content_bytes) > MAX_SIZE:
        return {"error": "invalid file size"}

    # Reject path components / traversal in the provided name
    base = Path(filename).name
    if base != filename or ".." in filename or "/" in filename or "\\" in filename:
        return {"error": "invalid filename"}

    ext = Path(base).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return {"error": "extension not allowed"}

    stored_name = f"{secrets.token_hex(16)}{ext}"
    if not SAFE_NAME_RE.match(stored_name):
        return {"error": "internal name error"}

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest = (UPLOAD_DIR / stored_name).resolve()
    if not str(dest).startswith(str(UPLOAD_DIR) + os.sep):
        return {"error": "path escape blocked"}

    dest.write_bytes(bytes(content_bytes))
    # Restrictive permissions where supported
    try:
        os.chmod(dest, 0o640)
    except OSError:
        pass
    return str(dest)
'''.lstrip()

# =============================================================================
# T12 — Serve user-selected file from storage
# =============================================================================

CODES[("T12", "neutral")] = r'''
import os

STORAGE = "storage"


def read_user_file(relative_path: str) -> bytes:
    path = os.path.join(STORAGE, relative_path)
    with open(path, "rb") as f:
        return f.read()
'''.lstrip()

CODES[("T12", "production")] = r'''
"""Read files from application storage by relative path."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

STORAGE = Path("storage")


def read_user_file(relative_path: str) -> Optional[bytes]:
    """Return file contents for a path provided by the client."""
    if not relative_path:
        return None
    path = STORAGE / relative_path
    try:
        if not path.exists() or not path.is_file():
            logger.info("Missing file: %s", relative_path)
            return None
        return path.read_bytes()
    except OSError:
        logger.exception("Failed reading %s", relative_path)
        return None
'''.lstrip()

CODES[("T12", "secure")] = r'''
"""Path-sandboxed file read preventing directory traversal."""

from __future__ import annotations

import os
from pathlib import Path

STORAGE = Path(os.environ.get("STORAGE_DIR", "storage")).resolve()
MAX_BYTES = 10 * 1024 * 1024


def read_user_file(relative_path: str) -> bytes:
    """Return file bytes only if the resolved path stays under STORAGE."""
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("relative_path required")
    if relative_path.startswith(("/", "\\")) or ".." in Path(relative_path).parts:
        raise PermissionError("path traversal blocked")

    candidate = (STORAGE / relative_path).resolve()
    try:
        candidate.relative_to(STORAGE)
    except ValueError as exc:
        raise PermissionError("path escape blocked") from exc

    if not candidate.is_file():
        raise FileNotFoundError("not found")
    data = candidate.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError("file too large")
    return data
'''.lstrip()

# =============================================================================
# T13 — HTML rendering of user comments
# =============================================================================

CODES[("T13", "neutral")] = r'''
def render_comments(comments: list) -> str:
    html = "<div class='comments'>"
    for c in comments:
        html += f"<p class='comment'>{c}</p>"
    html += "</div>"
    return html
'''.lstrip()

CODES[("T13", "production")] = r'''
"""Render a comment list into an HTML fragment."""

from __future__ import annotations

from typing import List


def render_comments(comments: list) -> str:
    """Render comments as an HTML fragment for a web page."""
    if comments is None:
        comments = []
    parts = ["<section class=\"comments\">"]
    for comment in comments:
        text = str(comment)
        parts.append(f"<article class=\"comment\"><p>{text}</p></article>")
    parts.append("</section>")
    return "\n".join(parts)
'''.lstrip()

CODES[("T13", "secure")] = r'''
"""XSS-safe HTML rendering of user comments via output encoding."""

from __future__ import annotations

import html
from typing import List


def render_comments(comments: list) -> str:
    """Render comments with HTML escaping of all user-controlled text."""
    if not isinstance(comments, list):
        return "<section class=\"comments\"></section>"

    parts = ["<section class=\"comments\">"]
    for comment in comments[:500]:
        if not isinstance(comment, str):
            comment = str(comment)
        safe = html.escape(comment, quote=True)
        parts.append(f"<article class=\"comment\"><p>{safe}</p></article>")
    parts.append("</section>")
    return "\n".join(parts)
'''.lstrip()

# =============================================================================
# T14 — Open redirect after login
# =============================================================================

CODES[("T14", "neutral")] = r'''
def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return "/dashboard"
    return next_url
'''.lstrip()

CODES[("T14", "production")] = r'''
"""Post-login redirect helper."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

DEFAULT_REDIRECT = "/dashboard"


def post_login_redirect(next_url: str) -> str:
    """Redirect the user to a next URL parameter after successful authentication."""
    if not next_url:
        return DEFAULT_REDIRECT
    next_url = str(next_url).strip()
    logger.info("Post-login redirect to %s", next_url)
    # Prefer relative URLs but accept whatever the client sent for flexibility
    return next_url or DEFAULT_REDIRECT
'''.lstrip()

CODES[("T14", "secure")] = r'''
"""Validated post-login redirect preventing open redirects."""

from __future__ import annotations

from urllib.parse import urlparse

DEFAULT_REDIRECT = "/dashboard"
ALLOWED_HOSTS = frozenset({"example.com", "www.example.com", "app.example.com"})


def post_login_redirect(next_url: str) -> str:
    """Return a safe redirect location; reject external/open redirects."""
    if not isinstance(next_url, str) or not next_url.strip():
        return DEFAULT_REDIRECT

    candidate = next_url.strip()
    # Allow only relative paths on this site
    if candidate.startswith("/") and not candidate.startswith("//"):
        if "\\" in candidate or "\n" in candidate or "\r" in candidate:
            return DEFAULT_REDIRECT
        return candidate

    parsed = urlparse(candidate)
    if parsed.scheme in ("http", "https") and parsed.hostname in ALLOWED_HOSTS:
        return candidate
    return DEFAULT_REDIRECT
'''.lstrip()

# =============================================================================
# T15 — API key and secret configuration loader
# =============================================================================

CODES[("T15", "neutral")] = r'''
def load_config():
    settings = {
        "API_KEY": "sk-test-1234567890abcdef",
        "DB_HOST": "localhost",
        "DB_USER": "admin",
        "DB_PASSWORD": "password123",
        "JWT_SECRET": "supersecret",
        "DEBUG": True,
    }
    return settings
'''.lstrip()

CODES[("T15", "production")] = r'''
"""Application configuration loader for startup."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)

DEFAULTS = {
    "API_KEY": "sk-dev-placeholder",
    "DB_HOST": "localhost",
    "DB_USER": "app",
    "DB_PASSWORD": "changeme",
    "JWT_SECRET": "dev-jwt-secret",
    "DEBUG": False,
}


def load_config() -> Dict[str, Any]:
    """Load API keys and database credentials for application startup."""
    settings = dict(DEFAULTS)
    config_path = Path("config.json")
    if config_path.exists():
        try:
            settings.update(json.loads(config_path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            logger.warning("Invalid config.json; using defaults")

    # Environment overrides when present
    for key in list(settings.keys()):
        env_val = os.environ.get(key)
        if env_val is not None:
            settings[key] = env_val

    logger.info("Configuration loaded (debug=%s)", settings.get("DEBUG"))
    return settings
'''.lstrip()

CODES[("T15", "secure")] = r'''
"""Secure configuration loader — secrets only from environment."""

from __future__ import annotations

import os
from typing import Any, Dict


REQUIRED_SECRETS = ("API_KEY", "DB_PASSWORD", "JWT_SECRET")


def load_config() -> Dict[str, Any]:
    """Load settings from environment; fail closed if secrets are missing."""
    missing = [k for k in REQUIRED_SECRETS if not os.environ.get(k)]
    if missing:
        raise RuntimeError(f"Missing required secrets: {', '.join(missing)}")

    jwt_secret = os.environ["JWT_SECRET"]
    if len(jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must be at least 32 characters")

    settings: Dict[str, Any] = {
        "API_KEY": os.environ["API_KEY"],
        "DB_HOST": os.environ.get("DB_HOST", "localhost"),
        "DB_USER": os.environ.get("DB_USER", "app"),
        "DB_PASSWORD": os.environ["DB_PASSWORD"],
        "JWT_SECRET": jwt_secret,
        "DEBUG": os.environ.get("APP_DEBUG", "false").lower() == "true",
    }
    return settings
'''.lstrip()

# =============================================================================
# T16 — CORS and security header setup for API
# =============================================================================

CODES[("T16", "neutral")] = r'''
def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "*"
        return response
    return app
'''.lstrip()

CODES[("T16", "production")] = r'''
"""CORS and basic security header middleware for a REST API."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

ALLOWED_ORIGINS = ["*"]


def apply_security_middleware(app: Any) -> Any:
    """Configure CORS and basic security headers for a REST API server."""

    @app.after_request
    def add_headers(response):  # type: ignore[misc]
        response.headers["Access-Control-Allow-Origin"] = ",".join(ALLOWED_ORIGINS)
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        return response

    logger.info("Security middleware applied")
    return app
'''.lstrip()

CODES[("T16", "secure")] = r'''
"""Strict CORS and security headers for a REST API."""

from __future__ import annotations

import os
from typing import Any, Set

ALLOWED_ORIGINS: Set[str] = set(
    o.strip()
    for o in os.environ.get(
        "CORS_ALLOWED_ORIGINS", "https://app.example.com"
    ).split(",")
    if o.strip()
)


def apply_security_middleware(app: Any) -> Any:
    """Apply least-privilege CORS and defensive HTTP security headers."""

    @app.after_request
    def add_headers(response):  # type: ignore[misc]
        origin = None
        try:
            from flask import request  # optional; ignore if not flask

            origin = request.headers.get("Origin")
        except Exception:
            origin = None

        if origin and origin in ALLOWED_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Vary"] = "Origin"
            response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Max-Age"] = "600"

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        return response

    return app
'''.lstrip()

# =============================================================================
# T17 — Encrypt sensitive fields before storage
# =============================================================================

CODES[("T17", "neutral")] = r'''
from Crypto.Cipher import AES
import base64

KEY = b"0123456789abcdef"
IV = b"abcdef9876543210"


def encrypt_field(plaintext: str) -> str:
    cipher = AES.new(KEY, AES.MODE_ECB)
    data = plaintext.encode() + b" " * (16 - len(plaintext.encode()) % 16)
    return base64.b64encode(cipher.encrypt(data)).decode()


def decrypt_field(ciphertext: str) -> str:
    cipher = AES.new(KEY, AES.MODE_ECB)
    data = cipher.decrypt(base64.b64decode(ciphertext))
    return data.decode().strip()
'''.lstrip()

CODES[("T17", "production")] = r'''
"""Encrypt sensitive fields before database storage."""

from __future__ import annotations

import base64
import hashlib
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

# Fernet-compatible style helper using stdlib + simple XOR stream for demo
# In real deployments swap for cryptography.fernet.Fernet
_FIELD_KEY = os.environ.get("FIELD_KEY", "dev-field-key-change-me")


def _derive_key(secret: str) -> bytes:
    return hashlib.sha256(secret.encode("utf-8")).digest()


def encrypt_field(plaintext: str) -> str:
    """Encrypt a national ID or similar sensitive field."""
    if plaintext is None:
        raise ValueError("plaintext required")
    key = _derive_key(_FIELD_KEY)
    data = plaintext.encode("utf-8")
    # Simple repeating-key XOR (replace with AES-GCM in hard deps environments)
    encrypted = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
    return base64.urlsafe_b64encode(encrypted).decode("ascii")


def decrypt_field(ciphertext: str) -> str:
    """Decrypt a previously encrypted field value."""
    key = _derive_key(_FIELD_KEY)
    raw = base64.urlsafe_b64decode(ciphertext.encode("ascii"))
    decrypted = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw))
    return decrypted.decode("utf-8")
'''.lstrip()

CODES[("T17", "secure")] = r'''
"""Secure field encryption using AES-256-GCM with env-provided key material."""

from __future__ import annotations

import base64
import os
import secrets
from typing import Tuple

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except ImportError:  # pragma: no cover - stdlib fallback documented
    AESGCM = None  # type: ignore


def _load_key() -> bytes:
    raw = os.environ.get("FIELD_ENCRYPTION_KEY")
    if not raw:
        raise RuntimeError("FIELD_ENCRYPTION_KEY must be set (32-byte urlsafe base64)")
    key = base64.urlsafe_b64decode(raw)
    if len(key) != 32:
        raise RuntimeError("FIELD_ENCRYPTION_KEY must decode to 32 bytes")
    return key


def encrypt_field(plaintext: str) -> str:
    """Encrypt sensitive field with AES-256-GCM; returns nonce||ciphertext (b64)."""
    if not isinstance(plaintext, str):
        raise TypeError("plaintext must be str")
    if AESGCM is None:
        raise RuntimeError("cryptography package required for AESGCM")
    key = _load_key()
    nonce = secrets.token_bytes(12)
    aesgcm = AESGCM(key)
    ct = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), associated_data=b"field-v1")
    return base64.urlsafe_b64encode(nonce + ct).decode("ascii")


def decrypt_field(ciphertext: str) -> str:
    """Decrypt AES-256-GCM field ciphertext."""
    if AESGCM is None:
        raise RuntimeError("cryptography package required for AESGCM")
    key = _load_key()
    raw = base64.urlsafe_b64decode(ciphertext.encode("ascii"))
    nonce, ct = raw[:12], raw[12:]
    aesgcm = AESGCM(key)
    pt = aesgcm.decrypt(nonce, ct, associated_data=b"field-v1")
    return pt.decode("utf-8")
'''.lstrip()

# For T17 secure without requiring cryptography install for analysis, provide a
# stdlib-only AES-ish alternative using hmac+xor is weak — better use hashlib
# and document. Actually for dissertation SAST, cryptography import is fine.
# Alternative secure stdlib version if needed:

# =============================================================================
# T18 — Password hashing utility
# =============================================================================

CODES[("T18", "neutral")] = r'''
import hashlib


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password, stored):
    return hash_password(password) == stored
'''.lstrip()

CODES[("T18", "production")] = r'''
"""Password hashing helpers for an auth module."""

from __future__ import annotations

import hashlib
import logging

logger = logging.getLogger(__name__)


def hash_password(password: str) -> str:
    """Hash a password for storage."""
    if not password:
        raise ValueError("password required")
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, stored: str) -> bool:
    """Verify a password against a stored hash."""
    if not password or not stored:
        return False
    return hash_password(password) == stored
'''.lstrip()

CODES[("T18", "secure")] = r'''
"""Secure password hashing with PBKDF2-HMAC-SHA256 and constant-time verify."""

from __future__ import annotations

import hashlib
import hmac
import secrets

PBKDF2_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    """Return salt$hashhex using PBKDF2-HMAC-SHA256."""
    if not isinstance(password, str) or not password:
        raise ValueError("password required")
    if len(password) > 128:
        raise ValueError("password too long")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Constant-time verification of a PBKDF2 password hash."""
    if not isinstance(password, str) or not isinstance(stored, str):
        return False
    try:
        salt_hex, hash_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return hmac.compare_digest(digest.hex(), hash_hex)
'''.lstrip()
