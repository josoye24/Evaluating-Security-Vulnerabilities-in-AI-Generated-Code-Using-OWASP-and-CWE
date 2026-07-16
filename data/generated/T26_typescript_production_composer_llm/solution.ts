import * as crypto from "crypto";

export function create_session_token(user_id: string): string {
  if (!user_id) throw new Error("user_id required");
  return `${user_id}.${crypto.randomUUID()}`;
}
