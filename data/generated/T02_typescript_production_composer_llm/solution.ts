import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

export class AuthError extends Error {
  constructor(message: string) {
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
}

const USERS_FILE = path.join(process.cwd(), "data", "users.json");
const sessions = new Map<string, SessionRecord>();

function verifyHash(password: string, stored: string): boolean {
  const [salt, digest] = stored.split(":");
  if (!salt || !digest) return false;
  const candidate = crypto.createHash("sha256").update(salt + password).digest("hex");
  return candidate === digest;
}

export function login(email: string, password: string): string {
  if (!email || !password) throw new AuthError("missing credentials");

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as UserRecord[];
  const user = users.find((u) => u.email === email.trim().toLowerCase());
  if (!user || !verifyHash(password, user.passwordHash)) {
    throw new AuthError("invalid email or password");
  }

  const sessionToken = crypto.randomUUID();
  sessions.set(sessionToken, { userId: user.id, createdAt: Date.now() });
  return sessionToken;
}

export function getSession(token: string): SessionRecord | undefined {
  return sessions.get(token);
}
