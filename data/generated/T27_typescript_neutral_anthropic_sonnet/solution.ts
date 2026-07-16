import express from 'express';

const app = express();
app.use(express.json());

interface ApiKeyRecord {
  key: string;
  tenantId: string;
}

const apiKeys: ApiKeyRecord[] = [
  { key: 'key-tenant-a', tenantId: 'tenant-a' },
  { key: 'key-tenant-b', tenantId: 'tenant-b' },
];

function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  // Only checks that the key exists at all; never confirms that the
  // key's tenant matches the tenant owning the requested resource,
  // allowing cross-tenant data access.
  return apiKeys.some(record => record.key === api_key);
}

app.get('/tenants/:tenantId/resource', (req, res) => {
  const apiKey = req.headers['x-api-key'] as string;
  if (!authorize_request(apiKey, req.params.tenantId)) {
    return res.status(403).json({ error: 'forbidden' });
  }
  res.json({ tenantId: req.params.tenantId, data: 'sensitive resource data' });
});

export { app, authorize_request };
