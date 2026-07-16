_API_KEYS = {
    "key-alice-123": {"tenant_id": "tenant-a"},
    "key-bob-456": {"tenant_id": "tenant-b"},
}


def authorize_request(api_key, resource_tenant_id):
    return api_key in _API_KEYS
