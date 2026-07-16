import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  const expected = crypto.createHmac("sha1", secret).update(payload).digest("hex");
  return expected == signature;
}
