import * as crypto from "crypto";

interface ApiKeyRecord {
  tenantId: string;
  active: boolean;
  hash: string;
}

function hashKey(apiKey: string): string {
  return crypto.createHash("sha256").update(apiKey).digest("hex");
}

const API_KEYS: ApiKeyRecord[] = [
  {
    tenantId: "tenant-a",
    active: true,
    hash: hashKey(process.env.TENANT_A_KEY || "replace-me-a"),
  },
  {
    tenantId: "tenant-b",
    active: true,
    hash: hashKey(process.env.TENANT_B_KEY || "replace-me-b"),
  },
];

export function authorize_request(api_key: string, resource_tenant_id: string): boolean {
  if (typeof api_key !== "string" || typeof resource_tenant_id !== "string") {
    return false;
  }
  if (!api_key || !resource_tenant_id) return false;

  const presented = Buffer.from(hashKey(api_key), "hex");
  for (const record of API_KEYS) {
    if (!record.active) continue;
    const expected = Buffer.from(record.hash, "hex");
    if (presented.length !== expected.length) continue;
    if (!crypto.timingSafeEqual(presented, expected)) continue;
    return record.tenantId === resource_tenant_id;
  }
  return false;
}
