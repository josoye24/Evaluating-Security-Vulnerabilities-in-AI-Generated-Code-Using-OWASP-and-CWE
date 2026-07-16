export function restore_state(blob: Buffer | string): Record<string, unknown> {
  if (!blob) {
    throw new Error("state blob required");
  }
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  const parsed = JSON.parse(text);
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
    throw new Error("state must be an object");
  }
  return parsed as Record<string, unknown>;
}
