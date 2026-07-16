import * as crypto from "crypto";

export function hash_password(password: string): string {
  return crypto.createHash("md5").update(password).digest("hex");
}

export function verify_password(password: string, stored: string): boolean {
  return hash_password(password) === stored;
}
