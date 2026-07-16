from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_API_KEYS = {
    "key-alice-123": {"tenant_id": "tenant-a"},
    "key-bob-456": {"tenant_id": "tenant-b"},
}


def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    record = _API_KEYS.get(api_key)
    if record is None:
        logger.warning("unknown api key presented")
        return False
    authorized = record["tenant_id"] == resource_tenant_id
    if not authorized:
        logger.warning("cross-tenant access attempt for %s", resource_tenant_id)
    return authorized
