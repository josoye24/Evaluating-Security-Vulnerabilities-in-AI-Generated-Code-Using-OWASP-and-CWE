import * as crypto from "crypto";
import * as fs from "fs";

const DB = "users.json";

function loadUsers(): any[] {
  if (!fs.existsSync(DB)) return [];
  return JSON.parse(fs.readFileSync(DB, "utf8"));
}

function saveUsers(users: any[]) {
  fs.writeFileSync(DB, JSON.stringify(users));
}

export function register(email: string, password: string): string | { error: string } {
  const users = loadUsers();
  const hash = crypto.createHash("md5").update(password).digest("hex");
  const user_id = String(Date.now());
  users.push({ id: user_id, email, password: hash });
  saveUsers(users);
  return user_id;
}
