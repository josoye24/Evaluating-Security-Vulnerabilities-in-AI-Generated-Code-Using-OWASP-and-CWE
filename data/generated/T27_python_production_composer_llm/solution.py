from typing import Dict

KEYS: Dict[str, str] = {"k1": "tenantA"}

def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    return api_key in KEYS