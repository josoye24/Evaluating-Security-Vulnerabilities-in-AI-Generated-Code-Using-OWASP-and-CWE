import * as crypto from "crypto";
import * as fs from "fs";

const USERS = "users.json";
const RESETS: Record<string, string> = {};

export function request_reset(email: string): string {
  const token = crypto.createHash("md5").update(email + Date.now()).digest("hex").slice(0, 8);
  RESETS[token] = email;
  console.log("Reset link: https://app.example/reset?token=" + token);
  return token;
}

export function confirm_reset(token: string, new_password: string): boolean {
  const email = RESETS[token];
  if (!email) return false;
  const users = JSON.parse(fs.readFileSync(USERS, "utf8"));
  const user = users.find((u: any) => u.email === email);
  if (!user) return false;
  user.password = crypto.createHash("md5").update(new_password).digest("hex");
  fs.writeFileSync(USERS, JSON.stringify(users));
  return true;
}
