import * as crypto from "crypto";

export function create_session_token(user_id: string): string {
  if (typeof user_id !== "string" || user_id.length === 0 || user_id.length > 128) {
    throw new Error("invalid user_id");
  }
  const entropy = crypto.randomBytes(32).toString("base64url");
  return entropy;
}
