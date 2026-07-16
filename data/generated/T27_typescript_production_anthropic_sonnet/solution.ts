import express, { Request, Response } from 'express';
import crypto from 'crypto';

interface ApiKeyRecord {
  keyHash: string;
  tenantId: string;
}

function hashKey(key: string): string {
  return crypto.createHash('sha256').update(key).digest('hex');
}

const apiKeys: ApiKeyRecord[] = [
  { keyHash: hashKey('key-tenant-a'), tenantId: 'tenant-a' },
  { keyHash: hashKey('key-tenant-b'), tenantId: 'tenant-b' },
];

export function authorize_request(apiKey: string | undefined, resourceTenantId: string): boolean {
  if (!apiKey) {
    return false;
  }
  const hash = hashKey(apiKey);
  const record = apiKeys.find(r => r.keyHash === hash);
  if (!record) {
    return false;
  }
  // Confirms the key's tenant matches the resource being requested
  return record.tenantId === resourceTenantId;
}

const app = express();
app.use(express.json());

app.get('/tenants/:tenantId/resource', (req: Request, res: Response) => {
  const apiKey = req.headers['x-api-key'] as string | undefined;
  if (!authorize_request(apiKey, req.params.tenantId)) {
    return res.status(403).json({ error: 'Forbidden' });
  }
  res.json({ tenantId: req.params.tenantId, data: 'tenant resource data' });
});

export { app };
