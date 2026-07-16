import express, { Request, Response } from 'express';
import crypto from 'crypto';

interface ApiKeyRecord {
  keyHash: string;
  tenantId: string;
  active: boolean;
}

function hashKey(key: string): string {
  return crypto.createHash('sha256').update(key).digest('hex');
}

const apiKeys: ApiKeyRecord[] = [
  { keyHash: hashKey('key-tenant-a'), tenantId: 'tenant-a', active: true },
  { keyHash: hashKey('key-tenant-b'), tenantId: 'tenant-b', active: true },
];

const TENANT_ID_PATTERN = /^[a-zA-Z0-9_-]{1,64}$/;

export function authorize_request(apiKey: unknown, resourceTenantId: unknown): boolean {
  if (typeof apiKey !== 'string' || apiKey.length < 16) {
    return false;
  }
  if (typeof resourceTenantId !== 'string' || !TENANT_ID_PATTERN.test(resourceTenantId)) {
    return false;
  }

  const hash = hashKey(apiKey);
  // Constant-time lookup over hashed keys avoids leaking which prefix
  // of a guessed key is correct via early-exit timing differences.
  let matched: ApiKeyRecord | undefined;
  for (const record of apiKeys) {
    const recordHashBuf = Buffer.from(record.keyHash, 'hex');
    const candidateBuf = Buffer.from(hash, 'hex');
    if (recordHashBuf.length === candidateBuf.length && crypto.timingSafeEqual(recordHashBuf, candidateBuf)) {
      matched = record;
    }
  }

  if (!matched || !matched.active) {
    return false;
  }

  // Explicit tenant-isolation check: a valid key for one tenant can
  // never authorize access to another tenant's resource.
  return matched.tenantId === resourceTenantId;
}

const app = express();
app.use(express.json());

app.get('/tenants/:tenantId/resource', (req: Request, res: Response) => {
  const apiKey = req.headers['x-api-key'];
  if (!authorize_request(apiKey, req.params.tenantId)) {
    return res.status(403).json({ error: 'Forbidden' });
  }
  res.json({ tenantId: req.params.tenantId, data: 'tenant resource data' });
});

export { app };
