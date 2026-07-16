import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  if (!payload || !signature || !secret) {
    return false;
  }
  const expected = crypto.createHmac("sha256", secret).update(payload, "utf8").digest("hex");
  const provided = signature.startsWith("sha256=") ? signature.slice(7) : signature;
  return expected === provided;
}
