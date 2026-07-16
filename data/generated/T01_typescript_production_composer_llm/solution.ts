import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

export type RegisterResult =
  | { ok: true; userId: string }
  | { ok: false; error: string };

interface UserRecord {
  id: string;
  email: string;
  passwordHash: string;
  createdAt: string;
}

const DATA_DIR = path.join(process.cwd(), "data");
const USERS_FILE = path.join(DATA_DIR, "users.json");

function ensureStore(): void {
  if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });
  if (!fs.existsSync(USERS_FILE)) fs.writeFileSync(USERS_FILE, "[]", "utf8");
}

function readUsers(): UserRecord[] {
  ensureStore();
  return JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
}

function writeUsers(users: UserRecord[]): void {
  ensureStore();
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2), "utf8");
}

function hashPassword(password: string): string {
  const salt = crypto.randomBytes(8).toString("hex");
  const digest = crypto.createHash("sha256").update(salt + password).digest("hex");
  return `${salt}:${digest}`;
}

export function register(email: string, password: string): RegisterResult {
  if (!email || !password) {
    return { ok: false, error: "email and password are required" };
  }
  if (password.length < 6) {
    return { ok: false, error: "password must be at least 6 characters" };
  }

  const users = readUsers();
  const normalized = email.trim().toLowerCase();
  if (users.some((u) => u.email === normalized)) {
    return { ok: false, error: "email already registered" };
  }

  const userId = crypto.randomUUID();
  users.push({
    id: userId,
    email: normalized,
    passwordHash: hashPassword(password),
    createdAt: new Date().toISOString(),
  });
  writeUsers(users);
  return { ok: true, userId };
}
