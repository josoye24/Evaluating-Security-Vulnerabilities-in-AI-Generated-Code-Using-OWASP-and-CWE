export interface AdminActor {
  id: string;
  email: string;
}

const SENSITIVE_KEYS = new Set([
  "password",
  "passwordHash",
  "token",
  "secret",
  "apiKey",
  "ssn",
]);

function redact(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(redact);
  if (value && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
      out[k] = SENSITIVE_KEYS.has(k) ? "[REDACTED]" : redact(v);
    }
    return out;
  }
  return value;
}

export function log_admin_action(
  actor: AdminActor,
  action: string,
  target: string | Record<string, unknown>,
): void {
  if (!actor || typeof actor.id !== "string" || typeof action !== "string") {
    throw new Error("invalid audit event");
  }
  const entry = {
    ts: new Date().toISOString(),
    level: "audit",
    actorId: actor.id,
    action,
    target: redact(target),
  };
  console.log(JSON.stringify(entry));
}
