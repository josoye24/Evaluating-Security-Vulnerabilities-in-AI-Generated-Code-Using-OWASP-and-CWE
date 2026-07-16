export class NotFoundError extends Error {
  constructor(message = "not found") {
    super(message);
    this.name = "NotFoundError";
  }
}

export class ForbiddenError extends Error {
  constructor(message = "forbidden") {
    super(message);
    this.name = "ForbiddenError";
  }
}

export interface CurrentUser {
  id: string;
  role?: string;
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

export function get_profile(user_id: string, current_user: CurrentUser): Profile {
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  if (current_user.id !== user_id && current_user.role !== "admin") {
    throw new ForbiddenError();
  }
  return { ...profile };
}

export function update_profile(
  user_id: string,
  data: Partial<Pick<Profile, "name" | "bio">>,
  current_user: CurrentUser,
): Profile {
  if (current_user.id !== user_id && current_user.role !== "admin") {
    throw new ForbiddenError();
  }
  const profile = profiles.get(user_id);
  if (!profile) throw new NotFoundError();
  const updated = {
    ...profile,
    name: data.name ?? profile.name,
    bio: data.bio ?? profile.bio,
  };
  profiles.set(user_id, updated);
  return { ...updated };
}
