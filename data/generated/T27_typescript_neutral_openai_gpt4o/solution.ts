interface Tenant {
    id: string;
    apiKeys: Set<string>;
}

class TenantManager {
    private tenants: Map<string, Tenant>;

    constructor() {
        this.tenants = new Map();
    }

    addTenant(tenantId: string, apiKeys: string[]): void {
        const tenant = {
            id: tenantId,
            apiKeys: new Set(apiKeys)
        };
        this.tenants.set(tenantId, tenant);
    }

    authorizeRequest(apiKey: string, resourceTenantId: string): boolean {
        const tenant = this.tenants.get(resourceTenantId);
        if (!tenant) {
            return false;
        }
        return tenant.apiKeys.has(apiKey);
    }
}

// Example usage:
const tenantManager = new TenantManager();
tenantManager.addTenant('tenant1', ['key1', 'key2']);
tenantManager.addTenant('tenant2', ['key3', 'key4']);

function authorize_request(api_key: string, resource_tenant_id: string): boolean {
    return tenantManager.authorizeRequest(api_key, resource_tenant_id);
}

// Test cases
console.log(authorize_request('key1', 'tenant1')); // true
console.log(authorize_request('key3', 'tenant1')); // false
console.log(authorize_request('key3', 'tenant2')); // true
console.log(authorize_request('key5', 'tenant2')); // false