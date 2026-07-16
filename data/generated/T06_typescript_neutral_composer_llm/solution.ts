const PROFILES: Record<string, any> = {
  "1": { id: "1", name: "Alice", bio: "hi" },
  "2": { id: "2", name: "Bob", bio: "hello" },
};

export function get_profile(user_id: string, current_user: any): any {
  return PROFILES[user_id];
}

export function update_profile(user_id: string, data: any, current_user: any): any {
  PROFILES[user_id] = { ...PROFILES[user_id], ...data };
  return PROFILES[user_id];
}
