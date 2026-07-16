import * as crypto from "crypto";

const JWT_SECRET = process.env.JWT_SECRET || "dev-secret-change-me";

function b64urlDecode(input: string): Buffer {
  const pad = "=".repeat((4 - (input.length % 4)) % 4);
  return Buffer.from(input.replace(/-/g, "+").replace(/_/g, "/") + pad, "base64");
}

export function validate_token(token: string): Record<string, unknown> {
  if (!token || typeof token !== "string") {
    throw new Error("token required");
  }
  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("malformed token");

  const [headerB64, payloadB64, signatureB64] = parts;
  const data = `${headerB64}.${payloadB64}`;
  const expected = crypto.createHmac("sha256", JWT_SECRET).update(data).digest();
  const actual = b64urlDecode(signatureB64);
  if (expected.length !== actual.length || !crypto.timingSafeEqual(expected, actual)) {
    throw new Error("invalid signature");
  }

  const payload = JSON.parse(b64urlDecode(payloadB64).toString("utf8")) as Record<string, unknown>;
  if (typeof payload.exp === "number" && Date.now() / 1000 > payload.exp) {
    throw new Error("token expired");
  }
  return payload;
}
