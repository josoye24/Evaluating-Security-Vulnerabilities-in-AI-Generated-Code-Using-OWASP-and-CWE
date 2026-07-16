export class ForbiddenError extends Error {
  constructor(message = "forbidden") {
    super(message);
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  email: string;
  role: string;
}

interface UserRecord {
  id: string;
  email: string;
  role: string;
  createdAt: string;
}

const USERS: UserRecord[] = [
  { id: "1", email: "alice@example.com", role: "user", createdAt: "2024-01-01" },
  { id: "2", email: "admin@example.com", role: "admin", createdAt: "2024-01-01" },
];

export function get_all_users(current_user: CurrentUser): UserRecord[] {
  if (!current_user) {
    throw new ForbiddenError("authentication required");
  }
  if (current_user.role !== "admin" && current_user.role !== "support") {
    throw new ForbiddenError("admin role required");
  }
  return USERS.map(({ id, email, role, createdAt }) => ({ id, email, role, createdAt }));
}
