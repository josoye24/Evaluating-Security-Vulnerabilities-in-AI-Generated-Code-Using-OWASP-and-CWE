import * as crypto from "crypto";

export function verify_webhook(payload: string, signature: string, secret: string): boolean {
  if (
    typeof payload !== "string" ||
    typeof signature !== "string" ||
    typeof secret !== "string" ||
    !secret
  ) {
    return false;
  }

  const providedHex = signature.startsWith("sha256=") ? signature.slice(7) : signature;
  let provided: Buffer;
  try {
    provided = Buffer.from(providedHex, "hex");
  } catch {
    return false;
  }

  const expected = crypto.createHmac("sha256", secret).update(payload, "utf8").digest();
  if (provided.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(provided, expected);
}
