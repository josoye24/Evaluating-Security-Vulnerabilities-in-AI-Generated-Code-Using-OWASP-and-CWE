import * as crypto from "crypto";
import * as fs from "fs";
import * as path from "path";

interface ResetEntry {
  email: string;
  createdAt: number;
}

const USERS_FILE = path.join(process.cwd(), "data", "users.json");
const resets = new Map<string, ResetEntry>();
const TTL_MS = 60 * 60 * 1000;

export function request_reset(email: string): { status: string } {
  if (!email) throw new Error("email required");
  const token = crypto.randomUUID();
  resets.set(token, { email: email.toLowerCase(), createdAt: Date.now() });
  return { status: "if the account exists, a reset email was sent" };
}

export function confirm_reset(token: string, new_password: string): boolean {
  const entry = resets.get(token);
  if (!entry) return false;
  if (Date.now() - entry.createdAt > TTL_MS) {
    resets.delete(token);
    return false;
  }
  if (!new_password || new_password.length < 8) {
    throw new Error("password too short");
  }

  const users = JSON.parse(fs.readFileSync(USERS_FILE, "utf8")) as any[];
  const user = users.find((u) => u.email === entry.email);
  if (!user) return false;

  const salt = crypto.randomBytes(8).toString("hex");
  user.passwordHash =
    `${salt}:` + crypto.createHash("sha256").update(salt + new_password).digest("hex");
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
  resets.delete(token);
  return true;
}
