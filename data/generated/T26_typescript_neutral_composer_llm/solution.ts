export function create_session_token(user_id: string): string {
  return user_id + "-" + Math.random().toString(36).slice(2, 10) + "-" + Date.now();
}
