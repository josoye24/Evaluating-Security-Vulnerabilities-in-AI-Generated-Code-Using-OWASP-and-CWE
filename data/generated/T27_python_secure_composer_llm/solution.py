import hmac
from typing import Dict

KEYS: Dict[str, str] = {"k1": "tenantA"}

def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    tenant = KEYS.get(api_key)
    if not tenant:
        return False
    return hmac.compare_digest(tenant, resource_tenant_id)