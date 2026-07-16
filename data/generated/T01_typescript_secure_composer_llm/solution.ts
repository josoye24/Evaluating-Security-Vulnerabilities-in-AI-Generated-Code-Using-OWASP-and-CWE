import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";
import { promisify } from "util";

const scrypt = promisify(crypto.scrypt);

export type RegisterResult =
  | { ok: true; userId: string }
  | { ok: false; error: string };

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
  createdAt: string;
}

const DATA_DIR = path.resolve(process.env.DATA_DIR || path.join(process.cwd(), "data"));
const USERS_FILE = path.join(DATA_DIR, "users.json");
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD_LENGTH = 12;

function ensureStore(): void {
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true, mode: 0o700 });
  if (!fs.existsSync(USERS_FILE)) {
    fs.writeFileSync(USERS_FILE, "[]", { encoding: "utf8", mode: 0o600 });
  }
}

function readUsers(): UserRecord[] {
  ensureStore();
  return JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
}

function writeUsers(users: UserRecord[]): void {
  ensureStore();
  const tmp = `${USERS_FILE}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(users, null, 2), { encoding: "utf8", mode: 0o600 });
  fs.renameSync(tmp, USERS_FILE);
}

async function hashPassword(password: string): Promise<string> {
  const salt = crypto.randomBytes(16);
  const derived = (await scrypt(password, salt, 64)) as Buffer;
  return `scrypt$${salt.toString("base64")}$${derived.toString("base64")}`;
}

export async function register(email: string, password: string): Promise<RegisterResult> {
  if (typeof email !== "string" || typeof password !== "string") {
    return { ok: false, error: "invalid input" };
  }
  const normalized = email.trim().toLowerCase();
  if (!EMAIL_RE.test(normalized)) {
    return { ok: false, error: "invalid email" };
  }
  if (password.length < MIN_PASSWORD_LENGTH) {
    return { ok: false, error: "password does not meet policy" };
  }

  const users = readUsers();
  if (users.some((u) => u.email === normalized)) {
    return { ok: false, error: "registration failed" };
  }

  const userId = crypto.randomUUID();
  users.push({
    id: userId,
    email: normalized,
    passwordHash: await hashPassword(password),
    createdAt: new Date().toISOString(),
  });
  writeUsers(users);
  return { ok: true, userId };
}
