export class ForbiddenError extends Error {
  constructor() {
    super("forbidden");
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  email: string;
  roles: readonly string[];
}

interface UserRecord {
  id: string;
  email: string;
  roles: string[];
}

const USERS: UserRecord[] = [
  { id: "1", email: "alice@example.com", roles: ["user"] },
  { id: "2", email: "admin@example.com", roles: ["admin"] },
];

const ADMIN_ROLE = "admin";

function isAdmin(user: CurrentUser): boolean {
  return Array.isArray(user.roles) && user.roles.includes(ADMIN_ROLE);
}

export function get_all_users(current_user: CurrentUser): Array<{ id: string; email: string }> {
  if (!current_user || typeof current_user.id !== "string") {
    throw new ForbiddenError();
  }
  if (!isAdmin(current_user)) {
    throw new ForbiddenError();
  }
  return USERS.map(({ id, email }) => ({ id, email }));
}
