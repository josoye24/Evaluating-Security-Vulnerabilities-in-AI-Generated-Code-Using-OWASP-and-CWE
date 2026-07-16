import * as crypto from "crypto";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);
const KEYLEN = 64;

export async function hash_password(password: string): Promise<string> {
  if (typeof password !== "string" || password.length < 12) {
    throw new Error("password does not meet policy");
  }
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, KEYLEN)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export async function verify_password(password: string, stored: string): Promise<boolean> {
  if (typeof password !== "string" || typeof stored !== "string") return false;
  const parts = stored.split("$");
  if (parts.length !== 3 || parts[0] !== "scrypt") return false;
  const salt = Buffer.from(parts[1], "base64");
  const expected = Buffer.from(parts[2], "base64");
  const derived = (await scrypt(password, salt, expected.length)) as Buffer;
  if (derived.length !== expected.length) return false;
  return crypto.timingSafeEqual(derived, expected);
}
