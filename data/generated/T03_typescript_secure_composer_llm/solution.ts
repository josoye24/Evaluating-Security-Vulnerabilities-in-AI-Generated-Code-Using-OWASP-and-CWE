import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

interface ResetEntry {
  email: string;
  expiresAt: number;
  used: boolean;
}

const USERS_FILE = path.resolve(
  process.env.DATA_DIR || path.join(process.cwd(), "data"),
  "users.json",
);
const resets = new Map<string, ResetEntry>();
const TTL_MS = Number(process.env.RESET_TTL_MS || 15 * 60 * 1000);
const MIN_PASSWORD_LENGTH = 12;

async function hashPassword(password: string): Promise<string> {
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, 64)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export function request_reset(email: string): { status: string } {
  if (typeof email !== "string" || !email.includes("@")) {
    return { status: "if the account exists, a reset email was sent" };
  }
  const normalized = email.trim().toLowerCase();
  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as Array<{ email: string }>;
  if (users.some((u) => u.email === normalized)) {
    const token = crypto.randomBytes(32).toString("base64url");
    resets.set(token, {
      email: normalized,
      expiresAt: Date.now() + TTL_MS,
      used: false,
    });
  }
  return { status: "if the account exists, a reset email was sent" };
}

export async function confirm_reset(token: string, new_password: string): Promise<boolean> {
  if (typeof token !== "string" || typeof new_password !== "string") return false;
  if (new_password.length < MIN_PASSWORD_LENGTH) return false;

  const entry = resets.get(token);
  if (!entry || entry.used || Date.now() > entry.expiresAt) {
    if (entry) resets.delete(token);
    return false;
  }

  entry.used = true;
  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as any[];
  const user = users.find((u) => u.email === entry.email);
  if (!user) {
    resets.delete(token);
    return false;
  }
  user.passwordHash = await hashPassword(new_password);
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2), { mode: 0o600 });
  resets.delete(token);
  return true;
}
