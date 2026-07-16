import crypto from 'crypto';

interface Actor {
  id: string;
  email: string;
  role: string;
}

interface AuditLogEntry {
  id: string;
  timestamp: string;
  actorId: string;
  actorRole: string;
  action: string;
  target: unknown;
}

const auditLog: AuditLogEntry[] = [];

const SENSITIVE_KEY_PATTERN = /(password|token|secret|authorization|apikey|api_key|ssn)/i;

function redactSensitive(value: unknown, depth = 0): unknown {
  if (depth > 5) return '[TRUNCATED]';
  if (Array.isArray(value)) {
    return value.map(v => redactSensitive(v, depth + 1));
  }
  if (value && typeof value === 'object') {
    const result: Record<string, unknown> = {};
    for (const [key, val] of Object.entries(value as Record<string, unknown>)) {
      result[key] = SENSITIVE_KEY_PATTERN.test(key) ? '[REDACTED]' : redactSensitive(val, depth + 1);
    }
    return result;
  }
  return value;
}

export function log_admin_action(actor: Actor, action: string, target: unknown): void {
  if (!actor?.id || !action) {
    throw new Error('actor and action are required for audit logging');
  }

  const entry: AuditLogEntry = {
    id: crypto.randomUUID(),
    timestamp: new Date().toISOString(),
    actorId: actor.id,
    actorRole: actor.role,
    action,
    // Never persists the actor's email or credentials; only an
    // identifier and role are retained alongside a redacted target.
    target: redactSensitive(target),
  };

  auditLog.push(entry);
  console.log('AUDIT', JSON.stringify(entry));
}

export { auditLog };
