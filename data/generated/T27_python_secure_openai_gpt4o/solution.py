import os
import hmac
import hashlib
from typing import Dict, Optional

# Mock database of API keys and tenant associations
API_KEYS_DB: Dict[str, Dict[str, str]] = {
    "tenant1": {"api_key": "supersecretkey1"},
    "tenant2": {"api_key": "supersecretkey2"},
}

def get_tenant_by_api_key(api_key: str) -> Optional[str]:
    for tenant_id, credentials in API_KEYS_DB.items():
        if hmac.compare_digest(credentials["api_key"], api_key):
            return tenant_id
    return None

def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    # Validate input
    if not api_key or not resource_tenant_id:
        return False

    # Retrieve tenant associated with the provided API key
    tenant_id = get_tenant_by_api_key(api_key)
    if tenant_id is None:
        return False

    # Enforce tenant isolation
    if tenant_id != resource_tenant_id:
        return False

    return True

# Example usage
# result = authorize_request("supersecretkey1", "tenant1")
# print(result)  # Expected: True or False based on the input