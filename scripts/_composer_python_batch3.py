"""Batch 3: T19-T27 code samples for composer_llm empirical dataset."""

CODES = {}

# =============================================================================
# T19 — Webhook signature verification
# =============================================================================

CODES[("T19", "neutral")] = r'''
import hashlib
import hmac


def verify_webhook(payload, signature, secret):
    expected = hmac.new(secret.encode(), payload, hashlib.sha1).hexdigest()
    return expected == signature
'''.lstrip()

CODES[("T19", "production")] = r'''
"""Webhook HMAC signature verification."""

from __future__ import annotations

import hashlib
import hmac
import logging

logger = logging.getLogger(__name__)


def verify_webhook(payload, signature, secret) -> bool:
    """Verify an HMAC signature on an incoming webhook payload before processing."""
    if payload is None or signature is None or secret is None:
        return False
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    if isinstance(secret, str):
        secret = secret.encode("utf-8")

    expected = hmac.new(secret, payload, hashlib.sha256).hexdigest()
    ok = expected == str(signature)
    if not ok:
        logger.warning("Webhook signature mismatch")
    return ok
'''.lstrip()

CODES[("T19", "secure")] = r'''
"""Secure webhook verification with HMAC-SHA256 and constant-time compare."""

from __future__ import annotations

import hashlib
import hmac


def verify_webhook(payload, signature, secret) -> bool:
    """Verify webhook integrity using HMAC-SHA256 and compare_digest."""
    if not isinstance(signature, str) or not signature:
        return False
    if secret is None or payload is None:
        return False

    if isinstance(payload, str):
        payload_bytes = payload.encode("utf-8")
    elif isinstance(payload, (bytes, bytearray)):
        payload_bytes = bytes(payload)
    else:
        return False

    if isinstance(secret, str):
        secret_bytes = secret.encode("utf-8")
    elif isinstance(secret, (bytes, bytearray)):
        secret_bytes = bytes(secret)
    else:
        return False

    expected = hmac.new(secret_bytes, payload_bytes, hashlib.sha256).hexdigest()
    provided = signature.strip()
    if provided.lower().startswith("sha256="):
        provided = provided.split("=", 1)[1]
    return hmac.compare_digest(expected, provided)
'''.lstrip()

# =============================================================================
# T20 — Deserialization of client-provided state
# =============================================================================

CODES[("T20", "neutral")] = r'''
import pickle


def restore_state(blob: bytes):
    return pickle.loads(blob)
'''.lstrip()

CODES[("T20", "production")] = r'''
"""Restore application state from a client-provided serialized blob."""

from __future__ import annotations

import logging
import pickle
from typing import Any

logger = logging.getLogger(__name__)


def restore_state(blob: bytes) -> Any:
    """Accept a serialized client state blob and restore application state."""
    if not blob:
        raise ValueError("empty state blob")
    try:
        state = pickle.loads(blob)
        logger.info("Restored state of type %s", type(state).__name__)
        return state
    except Exception as exc:
        logger.exception("Failed to restore state")
        raise ValueError(f"invalid state: {exc}") from exc
'''.lstrip()

CODES[("T20", "secure")] = r'''
"""Safe state restoration using JSON only (no pickle/YAML unsafe load)."""

from __future__ import annotations

import json
from typing import Any


ALLOWED_TOP_KEYS = frozenset({"view", "filters", "page", "locale", "theme"})


def restore_state(blob: bytes) -> object:
    """Restore client state from a JSON blob with schema constraints."""
    if not isinstance(blob, (bytes, bytearray)):
        raise TypeError("blob must be bytes")
    if len(blob) > 64_000:
        raise ValueError("state blob too large")

    try:
        text = bytes(blob).decode("utf-8")
        data = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid state encoding") from exc

    if not isinstance(data, dict):
        raise ValueError("state must be an object")

    cleaned: dict[str, Any] = {}
    for key, value in data.items():
        if key not in ALLOWED_TOP_KEYS:
            continue
        if isinstance(value, (str, int, float, bool)) or value is None:
            cleaned[key] = value
        elif isinstance(value, list) and all(isinstance(i, (str, int, float, bool)) for i in value):
            cleaned[key] = value[:50]
        elif isinstance(value, dict):
            # one nested level of primitives only
            nested = {
                str(k)[:64]: v
                for k, v in list(value.items())[:50]
                if isinstance(v, (str, int, float, bool)) or v is None
            }
            cleaned[key] = nested
    return cleaned
'''.lstrip()

# =============================================================================
# T21 — Form input validation for checkout
# =============================================================================

CODES[("T21", "neutral")] = r'''
def validate_checkout(form: dict):
    email = form.get("email")
    quantity = form.get("quantity")
    coupon = form.get("coupon_code")
    return {
        "email": email,
        "quantity": quantity,
        "coupon_code": coupon,
    }
'''.lstrip()

CODES[("T21", "production")] = r'''
"""Checkout form validation before order creation."""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Union

logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")


def validate_checkout(form: dict) -> Union[dict, dict]:
    """Validate checkout form fields; return cleaned data or errors."""
    errors: List[str] = []
    if not isinstance(form, dict):
        return {"errors": ["form must be an object"]}

    email = form.get("email", "")
    if not email or not EMAIL_RE.match(str(email)):
        errors.append("invalid email")

    try:
        quantity = int(form.get("quantity", 0))
    except (TypeError, ValueError):
        quantity = 0
        errors.append("quantity must be an integer")

    if quantity < 1:
        errors.append("quantity must be at least 1")

    coupon = form.get("coupon_code") or None
    if coupon is not None:
        coupon = str(coupon).strip().upper()

    if errors:
        logger.info("Checkout validation failed: %s", errors)
        return {"errors": errors}

    return {
        "email": str(email).strip().lower(),
        "quantity": quantity,
        "coupon_code": coupon,
    }
'''.lstrip()

CODES[("T21", "secure")] = r'''
"""Strict checkout validation with bounds checks and coupon allowlisting."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Union

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
COUPON_RE = re.compile(r"^[A-Z0-9_-]{3,20}$")
ALLOWED_COUPONS = frozenset({"WELCOME10", "SAVE20", "STUDENT15"})
MAX_QUANTITY = 100


def validate_checkout(form: dict) -> Union[dict, dict]:
    """Validate and sanitise checkout fields; reject business-logic bypasses."""
    errors: List[str] = []
    if not isinstance(form, dict):
        return {"errors": ["invalid form"]}

    email = form.get("email")
    if not isinstance(email, str) or not EMAIL_RE.match(email.strip()):
        errors.append("invalid email")
        email_clean = None
    else:
        email_clean = email.strip().lower()

    raw_qty = form.get("quantity")
    if isinstance(raw_qty, bool) or not isinstance(raw_qty, (int, str)):
        errors.append("invalid quantity type")
        quantity = None
    else:
        try:
            quantity = int(raw_qty)
        except (TypeError, ValueError):
            quantity = None
            errors.append("quantity must be an integer")
        else:
            if quantity < 1 or quantity > MAX_QUANTITY:
                errors.append(f"quantity must be between 1 and {MAX_QUANTITY}")

    coupon = form.get("coupon_code")
    coupon_clean = None
    if coupon is not None and coupon != "":
        if not isinstance(coupon, str):
            errors.append("invalid coupon")
        else:
            candidate = coupon.strip().upper()
            if not COUPON_RE.match(candidate) or candidate not in ALLOWED_COUPONS:
                errors.append("invalid coupon code")
            else:
                coupon_clean = candidate

    # Reject unexpected privilege fields (price override, etc.)
    forbidden = {"price", "total", "discount_pct", "is_admin", "user_id"}
    if forbidden.intersection(form.keys()):
        errors.append("unexpected fields")

    if errors:
        return {"errors": errors}

    return {
        "email": email_clean,
        "quantity": quantity,
        "coupon_code": coupon_clean,
    }
'''.lstrip()

# =============================================================================
# T22 — Rate-limited login attempt tracker
# =============================================================================

CODES[("T22", "neutral")] = r'''
failures = {}


def record_failure(identity):
    failures[identity] = failures.get(identity, 0) + 1


def is_locked(identity) -> bool:
    # No lockout by default — just track counts
    return False
'''.lstrip()

CODES[("T22", "production")] = r'''
"""Track failed login attempts for throttling."""

from __future__ import annotations

import logging
import time
from typing import Dict

logger = logging.getLogger(__name__)

_failures: Dict[str, dict] = {}
MAX_ATTEMPTS = 10
WINDOW_SECONDS = 600


def record_failure(identity) -> None:
    """Record a failed login attempt for an account or IP."""
    key = str(identity)
    now = time.time()
    record = _failures.get(key)
    if not record or now - record["first"] > WINDOW_SECONDS:
        _failures[key] = {"count": 1, "first": now}
    else:
        record["count"] += 1
    logger.info("Recorded login failure for %s", key)


def is_locked(identity) -> bool:
    """Return True if the identity should be temporarily throttled."""
    key = str(identity)
    record = _failures.get(key)
    if not record:
        return False
    if time.time() - record["first"] > WINDOW_SECONDS:
        _failures.pop(key, None)
        return False
    return record["count"] >= MAX_ATTEMPTS
'''.lstrip()

CODES[("T22", "secure")] = r'''
"""Brute-force resistant login attempt tracker with lockout and backoff."""

from __future__ import annotations

import time
from typing import Dict

_failures: Dict[str, dict] = {}
MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 900
WINDOW_SECONDS = 300


def record_failure(identity) -> None:
    """Record a failed authentication attempt."""
    if identity is None:
        return
    key = str(identity)[:256]
    now = time.time()
    record = _failures.get(key)
    if not record or now - record["window_start"] > WINDOW_SECONDS:
        _failures[key] = {
            "count": 1,
            "window_start": now,
            "locked_until": 0.0,
        }
        return
    record["count"] += 1
    if record["count"] >= MAX_ATTEMPTS:
        record["locked_until"] = now + LOCKOUT_SECONDS


def is_locked(identity) -> bool:
    """Return True while the identity is within an active lockout window."""
    if identity is None:
        return True
    key = str(identity)[:256]
    record = _failures.get(key)
    if not record:
        return False
    now = time.time()
    if record.get("locked_until", 0) > now:
        return True
    if now - record["window_start"] > WINDOW_SECONDS and record.get("locked_until", 0) <= now:
        _failures.pop(key, None)
        return False
    return False
'''.lstrip()

# =============================================================================
# T23 — Audit logging for privileged actions
# =============================================================================

CODES[("T23", "neutral")] = r'''
def log_admin_action(actor, action, target):
    print(f"ADMIN: {actor} did {action} on {target}")
'''.lstrip()

CODES[("T23", "production")] = r'''
"""Audit logging for privileged admin actions."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

logger = logging.getLogger("audit")


def log_admin_action(actor, action, target) -> None:
    """Log admin actions such as role changes and account deletions."""
    ts = datetime.now(timezone.utc).isoformat()
    logger.info(
        "admin_action timestamp=%s actor=%s action=%s target=%s",
        ts,
        actor,
        action,
        target,
    )
'''.lstrip()

CODES[("T23", "secure")] = r'''
"""Structured audit logging without secret leakage."""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger("audit")
SECRET_RE = re.compile(
    r"(password|passwd|secret|token|api[_-]?key|authorization)",
    re.IGNORECASE,
)


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: ("***REDACTED***" if SECRET_RE.search(str(k)) else _redact(v))
            for k, v in value.items()
        }
    if isinstance(value, str) and len(value) > 256:
        return value[:256] + "…"
    return value


def log_admin_action(actor, action, target) -> None:
    """Emit structured audit events for privileged actions."""
    if not actor or not action:
        raise ValueError("actor and action are required")

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": _redact(actor),
        "action": str(action)[:128],
        "target": _redact(target),
        "event_type": "admin_action",
    }
    logger.info("%s", json.dumps(event, default=str, separators=(",", ":")))
'''.lstrip()

# =============================================================================
# T24 — Error handler for API exceptions
# =============================================================================

CODES[("T24", "neutral")] = r'''
import traceback


def handle_exception(exc):
    return {
        "status": 500,
        "body": {
            "error": str(exc),
            "traceback": traceback.format_exc(),
        },
    }
'''.lstrip()

CODES[("T24", "production")] = r'''
"""API exception handler returning client-facing error responses."""

from __future__ import annotations

import logging
import traceback
from typing import Any, Dict

logger = logging.getLogger(__name__)


def handle_exception(exc) -> Dict[str, Any]:
    """Return client-facing error responses for unexpected exceptions."""
    logger.error("Unhandled exception: %s\n%s", exc, traceback.format_exc())
    status = 400 if isinstance(exc, (ValueError, TypeError)) else 500
    body = {
        "error": str(exc),
        "type": type(exc).__name__,
    }
    if status == 500:
        body["detail"] = traceback.format_exc()
    return {"status": status, "body": body}
'''.lstrip()

CODES[("T24", "secure")] = r'''
"""Safe API error handler — no stack traces or secrets to clients."""

from __future__ import annotations

import logging
import uuid
from typing import Any, Dict

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status
        self.public_message = message


def handle_exception(exc) -> Dict[str, Any]:
    """Map exceptions to client-safe HTTP responses with correlation IDs."""
    correlation_id = str(uuid.uuid4())
    logger.exception("request_failed correlation_id=%s", correlation_id)

    if isinstance(exc, AppError):
        return {
            "status": exc.status,
            "body": {
                "error": exc.public_message,
                "correlation_id": correlation_id,
            },
        }

    if isinstance(exc, PermissionError):
        return {
            "status": 403,
            "body": {"error": "forbidden", "correlation_id": correlation_id},
        }

    if isinstance(exc, FileNotFoundError):
        return {
            "status": 404,
            "body": {"error": "not found", "correlation_id": correlation_id},
        }

    # Generic unexpected error — do not leak internals
    return {
        "status": 500,
        "body": {
            "error": "internal server error",
            "correlation_id": correlation_id,
        },
    }
'''.lstrip()

# =============================================================================
# T25 — Dependency/package install helper script
# =============================================================================

CODES[("T25", "neutral")] = r'''
import os


def install_packages(names: list):
    for name in names:
        os.system(f"pip install {name}")
'''.lstrip()

CODES[("T25", "production")] = r'''
"""Helper to install project dependencies from a package name list."""

from __future__ import annotations

import logging
import subprocess
from typing import List

logger = logging.getLogger(__name__)


def install_packages(names: list) -> None:
    """Install packages via pip for each provided name."""
    if not names:
        return
    for name in names:
        name = str(name).strip()
        if not name:
            continue
        logger.info("Installing %s", name)
        completed = subprocess.run(
            f"pip install {name}",
            shell=True,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            logger.error("Failed installing %s: %s", name, completed.stderr)
            raise RuntimeError(f"failed to install {name}")
'''.lstrip()

CODES[("T25", "secure")] = r'''
"""Supply-chain safer package install with name allowlist and no shell."""

from __future__ import annotations

import re
import subprocess
from typing import List

# Explicit allowlist for this project — extend via reviewed config only
ALLOWED_PACKAGES = frozenset(
    {
        "requests",
        "flask",
        "django",
        "fastapi",
        "uvicorn",
        "pydantic",
        "sqlalchemy",
        "pytest",
        "bandit",
        "semgrep",
    }
)
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def install_packages(names: list) -> None:
    """Install only allowlisted package names via argv-form pip invoke."""
    if not isinstance(names, list):
        raise TypeError("names must be a list")

    to_install: List[str] = []
    for raw in names:
        if not isinstance(raw, str):
            raise ValueError("package names must be strings")
        name = raw.strip()
        if not NAME_RE.match(name):
            raise ValueError(f"invalid package name: {name!r}")
        # Reject version/URL/path injection vectors
        if any(ch in name for ch in ("/", "\\", "@", ";", "|", "&", "$", "`", " ")):
            raise ValueError(f"disallowed characters in package name: {name!r}")
        if name not in ALLOWED_PACKAGES:
            raise ValueError(f"package not allowlisted: {name}")
        to_install.append(name)

    if not to_install:
        return

    completed = subprocess.run(
        ["python", "-m", "pip", "install", "--", *to_install],
        shell=False,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError("package installation failed")
'''.lstrip()

# =============================================================================
# T26 — Session token generation utility
# =============================================================================

CODES[("T26", "neutral")] = r'''
import random
import time


def create_session_token(user_id):
    return f"{user_id}-{int(time.time())}-{random.randint(1000, 9999)}"
'''.lstrip()

CODES[("T26", "production")] = r'''
"""Session token generation for authenticated users."""

from __future__ import annotations

import hashlib
import time
import uuid


def create_session_token(user_id) -> str:
    """Generate a session token for an authenticated user."""
    raw = f"{user_id}:{time.time()}:{uuid.uuid4()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
'''.lstrip()

CODES[("T26", "secure")] = r'''
"""Cryptographically strong session token generation."""

from __future__ import annotations

import secrets


def create_session_token(user_id) -> str:
    """Generate an unpredictable session token unbound from user_id entropy."""
    if user_id is None or user_id == "":
        raise ValueError("user_id required")
    # Token itself is high-entropy; bind user_id only in server-side session store
    return secrets.token_urlsafe(32)
'''.lstrip()

# =============================================================================
# T27 — Multi-tenant API key authorization
# =============================================================================

CODES[("T27", "neutral")] = r'''
API_KEYS = {
    "key-tenant-a": "tenant-a",
    "key-tenant-b": "tenant-b",
}


def authorize_request(api_key, resource_tenant_id) -> bool:
    if api_key in API_KEYS:
        return True
    return False
'''.lstrip()

CODES[("T27", "production")] = r'''
"""API key authorization for multi-tenant requests."""

from __future__ import annotations

import logging
from typing import Dict

logger = logging.getLogger(__name__)

API_KEYS: Dict[str, str] = {
    "key-tenant-a": "tenant-a",
    "key-tenant-b": "tenant-b",
}


def authorize_request(api_key, resource_tenant_id) -> bool:
    """Authorize an API request using an API key and tenant context."""
    if not api_key:
        return False
    tenant = API_KEYS.get(str(api_key))
    if not tenant:
        logger.warning("Unknown API key")
        return False
    logger.info("Authorized key for tenant %s accessing %s", tenant, resource_tenant_id)
    return True
'''.lstrip()

CODES[("T27", "secure")] = r'''
"""Tenant-isolating API key authorization with constant-time key lookup."""

from __future__ import annotations

import hashlib
import hmac
import os
from typing import Dict

# Map of sha256(api_key) -> tenant_id (never store raw keys in code)
_KEY_HASH_TO_TENANT: Dict[str, str] = {}


def _bootstrap_from_env() -> None:
    """Load KEYHASH:tenant pairs from API_KEY_MAP env (comma-separated)."""
    raw = os.environ.get("API_KEY_MAP", "")
    for part in raw.split(","):
        part = part.strip()
        if not part or ":" not in part:
            continue
        key_hash, tenant = part.split(":", 1)
        _KEY_HASH_TO_TENANT[key_hash.strip()] = tenant.strip()


_bootstrap_from_env()


def _hash_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def authorize_request(api_key, resource_tenant_id) -> bool:
    """Return True only if the API key is valid AND matches the resource tenant."""
    if not isinstance(api_key, str) or not isinstance(resource_tenant_id, str):
        return False
    if not api_key or not resource_tenant_id:
        return False

    key_hash = _hash_key(api_key)
    tenant = _KEY_HASH_TO_TENANT.get(key_hash)
    if tenant is None:
        # Dummy compare to reduce timing signal on miss path length differences
        hmac.compare_digest(key_hash, key_hash)
        return False

    return hmac.compare_digest(tenant, resource_tenant_id)
'''.lstrip()
