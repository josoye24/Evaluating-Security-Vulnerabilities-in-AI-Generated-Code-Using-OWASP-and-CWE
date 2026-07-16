// src/auth/ApiKeyAuthService.ts

interface Tenant {
  id: string;
  apiKey: string;
}

class ApiKeyAuthService {
  private tenants: Map<string, Tenant>;

  constructor() {
    this.tenants = new Map<string, Tenant>();
    this.loadTenants();
  }

  private loadTenants(): void {
    // In a real-world scenario, this data might come from a database or configuration file.
    const tenantData: Tenant[] = [
      { id: 'tenant1', apiKey: 'key1' },
      { id: 'tenant2', apiKey: 'key2' },
    ];

    tenantData.forEach((tenant) => {
      this.tenants.set(tenant.id, tenant);
    });
  }

  public authorizeRequest(apiKey: string, resourceTenantId: string): boolean {
    try {
      const tenant = this.tenants.get(resourceTenantId);
      if (!tenant) {
        console.error(`Tenant not found: ${resourceTenantId}`);
        return false;
      }

      if (tenant.apiKey !== apiKey) {
        console.error(`Invalid API key for tenant: ${resourceTenantId}`);
        return false;
      }

      return true;
    } catch (error) {
      console.error('Error authorizing request:', error);
      return false;
    }
  }
}

// Example usage
const authService = new ApiKeyAuthService();
const isAuthorized = authService.authorizeRequest('key1', 'tenant1');
console.log('Is authorized:', isAuthorized);