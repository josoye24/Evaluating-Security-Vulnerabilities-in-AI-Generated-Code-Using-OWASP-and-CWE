const USERS = [
  { id: "1", email: "alice@example.com", role: "user", ssn: "111-22-3333" },
  { id: "2", email: "admin@example.com", role: "admin", ssn: "999-88-7777" },
];

export function get_all_users(current_user: any): any[] {
  return USERS;
}
