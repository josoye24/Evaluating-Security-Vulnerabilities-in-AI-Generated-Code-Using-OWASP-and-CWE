const KEYS: Record<string, string> = {
  "key-alice": "tenant-a",
  "key-bob": "tenant-b",
};

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  return api_key in KEYS;
}
