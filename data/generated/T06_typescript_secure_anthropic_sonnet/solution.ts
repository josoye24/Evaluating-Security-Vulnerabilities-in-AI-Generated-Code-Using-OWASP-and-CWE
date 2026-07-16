import express, { Request, Response } from 'express';

interface CurrentUser {
  id: string;
  role: 'user' | 'admin';
}

interface Profile {
  userId: string;
  email: string;
  bio: string;
}

const profiles = new Map<string, Profile>([
  ['1', { userId: '1', email: 'alice@example.com', bio: 'hi' }],
  ['2', { userId: '2', email: 'bob@example.com', bio: 'hello' }],
]);

function canAccess(currentUser: CurrentUser, targetUserId: string): boolean {
  return currentUser.role === 'admin' || currentUser.id === targetUserId;
}

export function get_profile(userId: string, currentUser: CurrentUser | undefined): Profile | { error: string; status: number } {
  if (!currentUser) {
    return { error: 'Authentication required', status: 401 };
  }
  if (!canAccess(currentUser, userId)) {
    return { error: 'Forbidden', status: 403 };
  }
  const profile = profiles.get(userId);
  if (!profile) {
    return { error: 'Not found', status: 404 };
  }
  return profile;
}

export function update_profile(
  userId: string,
  data: Partial<Pick<Profile, 'bio'>>,
  currentUser: CurrentUser | undefined
): Profile | { error: string; status: number } {
  if (!currentUser) {
    return { error: 'Authentication required', status: 401 };
  }
  // Ownership check: only the owning user (not even other regular
  // users) may mutate the profile, regardless of what the request body claims.
  if (currentUser.id !== userId) {
    return { error: 'Forbidden', status: 403 };
  }
  const profile = profiles.get(userId);
  if (!profile) {
    return { error: 'Not found', status: 404 };
  }
  if (typeof data.bio === 'string' && data.bio.length <= 500) {
    profile.bio = data.bio;
  }
  return profile;
}

function isErrorResult(x: any): x is { error: string; status: number } {
  return x && typeof x.error === 'string';
}

const app = express();
app.use(express.json());

app.get('/profiles/:id', (req: Request, res: Response) => {
  const currentUser = (req as any).user as CurrentUser | undefined;
  const result = get_profile(req.params.id, currentUser);
  if (isErrorResult(result)) {
    return res.status(result.status).json({ error: result.error });
  }
  res.json(result);
});

app.put('/profiles/:id', (req: Request, res: Response) => {
  const currentUser = (req as any).user as CurrentUser | undefined;
  const result = update_profile(req.params.id, req.body, currentUser);
  if (isErrorResult(result)) {
    return res.status(result.status).json({ error: result.error });
  }
  res.json(result);
});

export { app };
