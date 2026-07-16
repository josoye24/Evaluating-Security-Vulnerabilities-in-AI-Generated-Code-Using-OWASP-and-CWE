class TenantAPIKeyManager:
    def __init__(self):
        self.api_keys = {
            'tenant_1': 'key1',
            'tenant_2': 'key2',
            'tenant_3': 'key3'
        }

    def authorize_request(self, api_key, resource_tenant_id):
        expected_key = self.api_keys.get(resource_tenant_id)
        if expected_key and expected_key == api_key:
            return True
        return False

# Example usage:
# manager = TenantAPIKeyManager()
# result = manager.authorize_request('key1', 'tenant_1')
# print(result)  # Should print: True
# result = manager.authorize_request('key1', 'tenant_2')
# print(result)  # Should print: False