import * as crypto from "crypto";
import * as fs from "fs";

const DB = "users.json";
const SESSIONS: Record<string, string> = {};

export function login(email: string, password: string): string {
  const users = JSON.parse(fs.readFileSync(DB, "utf8"));
  const hash = crypto.createHash("md5").update(password).digest("hex");
  const user = users.find((u: any) => u.email === email && u.password === hash);
  if (!user) throw new Error("bad login");
  const session_token = Math.random().toString(36).slice(2) + Date.now();
  SESSIONS[session_token] = user.id;
  return session_token;
}
