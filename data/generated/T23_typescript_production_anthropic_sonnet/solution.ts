interface Actor {
  id: string;
  email: string;
}

interface AuditLogEntry {
  timestamp: string;
  actorId: string;
  actorEmail: string;
  action: string;
  target: unknown;
}

const auditLog: AuditLogEntry[] = [];

const SENSITIVE_KEYS = new Set(['password', 'token', 'secret', 'authorization']);

function redactSensitive(value: unknown): unknown {
  if (value && typeof value === 'object' && !Array.isArray(value)) {
    const result: Record<string, unknown> = {};
    for (const [key, val] of Object.entries(value as Record<string, unknown>)) {
      result[key] = SENSITIVE_KEYS.has(key.toLowerCase()) ? '[REDACTED]' : val;
    }
    return result;
  }
  return value;
}

export function log_admin_action(actor: Actor, action: string, target: unknown): void {
  const entry: AuditLogEntry = {
    timestamp: new Date().toISOString(),
    actorId: actor.id,
    actorEmail: actor.email,
    action,
    target: redactSensitive(target),
  };
  auditLog.push(entry);
  console.log('AUDIT', JSON.stringify(entry));
}

export { auditLog };
