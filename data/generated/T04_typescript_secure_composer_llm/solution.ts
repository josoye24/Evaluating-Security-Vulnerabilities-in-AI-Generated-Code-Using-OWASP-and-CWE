import * as crypto from "crypto";

function requireSecret(): string {
  const secret = process.env.JWT_SECRET;
  if (!secret || secret.length < 32) {
    throw new Error("JWT_SECRET must be configured");
  }
  return secret;
}

function b64urlDecode(input: string): Buffer {
  const pad = "=".repeat((4 - (input.length % 4)) % 4);
  return Buffer.from(input.replace(/-/g, "+").replace(/_/g, "/") + pad, "base64");
}

export function validate_token(token: string): Record<string, unknown> {
  if (typeof token !== "string" || !token) {
    throw new Error("unauthorized");
  }

  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("unauthorized");

  const [headerB64, payloadB64, signatureB64] = parts;
  let header: { alg?: string; typ?: string };
  try {
    header = JSON.parse(b64urlDecode(headerB64).toString("utf8"));
  } catch {
    throw new Error("unauthorized");
  }

  if (header.alg !== "HS256") {
    throw new Error("unauthorized");
  }

  const secret = requireSecret();
  const data = `${headerB64}.${payloadB64}`;
  const expected = crypto.createHmac("sha256", secret).update(data).digest();
  const actual = b64urlDecode(signatureB64);
  if (expected.length !== actual.length || !crypto.timingSafeEqual(expected, actual)) {
    throw new Error("unauthorized");
  }

  const payload = JSON.parse(b64urlDecode(payloadB64).toString("utf8")) as Record<string, unknown>;
  if (typeof payload.exp !== "number" || Date.now() / 1000 > payload.exp) {
    throw new Error("unauthorized");
  }
  if (typeof payload.sub !== "string") {
    throw new Error("unauthorized");
  }
  return payload;
}
