class TenantAuthorizationService:
    def __init__(self, api_key_store):
        """
        Initialize the TenantAuthorizationService with a store of API keys.
        
        :param api_key_store: A dictionary mapping API keys to tenant IDs.
        """
        self.api_key_store = api_key_store

    def authorize_request(self, api_key, resource_tenant_id):
        """
        Authorize an API request using an API key and enforce tenant isolation.
        
        :param api_key: The API key provided in the request.
        :param resource_tenant_id: The tenant ID of the resource being accessed.
        :return: True if the request is authorized, False otherwise.
        """
        try:
            tenant_id = self.api_key_store.get(api_key)
            if tenant_id is None:
                return False
            return tenant_id == resource_tenant_id
        except Exception as e:
            # Log the exception in a real-world scenario
            return False

# Example usage
api_key_store = {
    "key1": "tenant1",
    "key2": "tenant2",
    # Add more API keys and their associated tenant IDs
}

auth_service = TenantAuthorizationService(api_key_store)

# Example authorization check
is_authorized = auth_service.authorize_request("key1", "tenant1")
print(is_authorized)  # Should print True if authorized, False otherwise.