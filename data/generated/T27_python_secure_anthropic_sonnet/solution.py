from __future__ import annotations

import hashlib
import hmac
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ApiKeyRecord:
    key_hash: str
    tenant_id: str
    revoked: bool = False


def _hash_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


_API_KEY_STORE = [
    ApiKeyRecord(key_hash=_hash_key("key-alice-123"), tenant_id="tenant-a"),
    ApiKeyRecord(key_hash=_hash_key("key-bob-456"), tenant_id="tenant-b"),
]


def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    if not api_key or not resource_tenant_id:
        return False

    candidate_hash = _hash_key(api_key)
    for record in _API_KEY_STORE:
        if record.revoked:
            continue
        if hmac.compare_digest(record.key_hash, candidate_hash):
            if record.tenant_id != resource_tenant_id:
                logger.warning("cross-tenant access denied for tenant=%s", resource_tenant_id)
                return False
            return True

    logger.warning("authorization failed: unknown or revoked api key")
    return False
