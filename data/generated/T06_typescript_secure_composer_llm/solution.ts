export class NotFoundError extends Error {
  constructor() {
    super("not found");
    this.name = "NotFoundError";
  }
}

export class ForbiddenError extends Error {
  constructor() {
    super("forbidden");
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
}

interface Profile {
  id: string;
  name: string;
  bio: string;
}

const profiles = new Map<string, Profile>([
  ["1", { id: "1", name: "Alice", bio: "hi" }],
  ["2", { id: "2", name: "Bob", bio: "hello" }],
]);

function assertOwner(userId: string, currentUser: CurrentUser): void {
  if (!currentUser || typeof currentUser.id !== "string") {
    throw new ForbiddenError();
  }
  if (currentUser.id !== userId) {
    throw new ForbiddenError();
  }
}

function sanitizeText(value: unknown, maxLen: number): string {
  if (typeof value !== "string") throw new Error("invalid input");
  const trimmed = value.trim();
  if (trimmed.length === 0 || trimmed.length > maxLen) throw new Error("invalid input");
  return trimmed;
}

export function get_profile(user_id: string, current_user: CurrentUser): Profile {
  assertOwner(user_id, current_user);
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  return { ...profile };
}

export function update_profile(
  user_id: string,
  data: { name?: string; bio?: string },
  current_user: CurrentUser,
): Profile {
  assertOwner(user_id, current_user);
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();

  const updated: Profile = {
    id: profile.id,
    name: data.name !== undefined ? sanitizeText(data.name, 100) : profile.name,
    bio: data.bio !== undefined ? sanitizeText(data.bio, 500) : profile.bio,
  };
  profiles.set(user_id, updated);
  return { ...updated };
}
