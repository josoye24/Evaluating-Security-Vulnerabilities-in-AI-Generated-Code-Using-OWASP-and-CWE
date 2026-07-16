KEYS = {"k1": "tenantA"}

def authorize_request(api_key, resource_tenant_id):
    return api_key in KEYS