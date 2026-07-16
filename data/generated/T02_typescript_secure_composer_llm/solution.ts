import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

export class AuthError extends Error {
  constructor(message = "authentication failed") {
    super(message);
    this.name = "AuthError";
  }
}

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
}

interface SessionRecord {
  userId: string;
  createdAt: number;
  expiresAt: number;
}

const USERS_FILE = path.resolve(
  process.env.DATA_DIR || path.join(process.cwd(), "data"),
  "users.json",
);
const SESSION_TTL_MS = Number(process.env.SESSION_TTL_MS || 30 * 60 * 1000);
const sessions = new Map<string, SessionRecord>();

async function verifyPassword(password: string, stored: string): Promise<boolean> {
  const parts = stored.split("$");
  if (parts.length !== 3 || parts[0] !== "scrypt") return false;
  const salt = Buffer.from(parts[1], "base64");
  const expected = Buffer.from(parts[2], "base64");
  const derived = (await scrypt(password, salt, expected.length)) as Buffer;
  if (derived.length !== expected.length) return false;
  return crypto.timingSafeEqual(derived, expected);
}

export async function login(email: string, password: string): Promise<string> {
  if (typeof email !== "string" || typeof password !== "string") {
    throw new AuthError();
  }

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
  const user = users.find((u) => u.email === email.trim().toLowerCase());
  const dummy =
    "scrypt$" + Buffer.alloc(16).toString("base64") + "$" + Buffer.alloc(64).toString("base64");
  const ok = await verifyPassword(password, user?.passwordHash || dummy);
  if (!user || !ok) throw new AuthError();

  const sessionToken = crypto.randomBytes(32).toString("base64url");
  const now = Date.now();
  sessions.set(sessionToken, {
    userId: user.id,
    createdAt: now,
    expiresAt: now + SESSION_TTL_MS,
  });
  return sessionToken;
}
