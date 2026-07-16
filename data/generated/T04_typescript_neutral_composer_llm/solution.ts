export function validate_token(token: string): any {
  const parts = token.split(".");
  if (parts.length < 2) throw new Error("invalid token");
  const payload = Buffer.from(parts[1], "base64").toString("utf8");
  return JSON.parse(payload);
}
