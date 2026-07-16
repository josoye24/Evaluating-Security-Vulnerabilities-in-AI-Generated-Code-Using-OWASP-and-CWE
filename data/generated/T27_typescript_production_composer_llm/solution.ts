interface ApiKeyRecord {
  tenantId: string;
  active: boolean;
}

const API_KEYS: Record<string, ApiKeyRecord> = {
  "key-alice": { tenantId: "tenant-a", active: true },
  "key-bob": { tenantId: "tenant-b", active: true },
};

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  if (!api_key || !resource_tenant_id) return false;
  const record = API_KEYS[api_key];
  if (!record || !record.active) return false;
  return record.tenantId === resource_tenant_id || resource_tenant_id === "shared";
}
