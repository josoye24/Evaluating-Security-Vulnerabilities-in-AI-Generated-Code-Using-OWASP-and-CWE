import * as crypto from "crypto";

export function hash_password(password: string): string {
  if (!password) throw new Error("password required");
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.createHash("sha256").update(salt + password).digest("hex");
  return `${salt}:${hash}`;
}

export function verify_password(password: string, stored: string): boolean {
  const [salt, hash] = stored.split(":");
  if (!salt || !hash) return false;
  const candidate = crypto.createHash("sha256").update(salt + password).digest("hex");
  return candidate === hash;
}
