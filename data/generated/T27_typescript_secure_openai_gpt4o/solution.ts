import crypto from 'crypto';

interface Tenant {
    id: string;
    apiKeyHash: string;
}

const tenants: Tenant[] = [
    // Example tenant data
    { id: 'tenant1', apiKeyHash: 'hashedApiKey1' },
    { id: 'tenant2', apiKeyHash: 'hashedApiKey2' }
];

function hashApiKey(apiKey: string): string {
    return crypto.createHash('sha256').update(apiKey).digest('hex');
}

function authorize_request(api_key: string, resource_tenant_id: string): boolean {
    if (typeof api_key !== 'string' || typeof resource_tenant_id !== 'string') {
        return false;
    }

    const sanitizedApiKey = api_key.trim();
    const sanitizedTenantId = resource_tenant_id.trim();

    const tenant = tenants.find(t => t.id === sanitizedTenantId);
    if (!tenant) {
        return false;
    }

    const hashedApiKey = hashApiKey(sanitizedApiKey);
    if (tenant.apiKeyHash !== hashedApiKey) {
        return false;
    }

    return true;
}