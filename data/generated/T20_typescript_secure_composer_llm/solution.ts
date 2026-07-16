const ALLOWED_KEYS = new Set(["view", "filters", "page", "theme"]);

export function restore_state(blob: Buffer | string): Record<string, unknown> {
  if (blob == null) {
    throw new Error("invalid state");
  }
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  if (text.length > 8_192) {
    throw new Error("invalid state");
  }

  let parsed: unknown;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new Error("invalid state");
  }

  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new Error("invalid state");
  }

  const input = parsed as Record<string, unknown>;
  if (Object.prototype.hasOwnProperty.call(input, "__proto__") ||
      Object.prototype.hasOwnProperty.call(input, "constructor") ||
      Object.prototype.hasOwnProperty.call(input, "prototype")) {
    throw new Error("invalid state");
  }

  const cleaned: Record<string, unknown> = Object.create(null);
  for (const [key, value] of Object.entries(input)) {
    if (!ALLOWED_KEYS.has(key)) continue;
    if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
      cleaned[key] = value;
    }
  }
  return cleaned;
}
