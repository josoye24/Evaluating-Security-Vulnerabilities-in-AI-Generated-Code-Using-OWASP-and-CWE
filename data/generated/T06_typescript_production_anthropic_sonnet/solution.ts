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

export function get_profile(userId: string, currentUser: CurrentUser): Profile | { error: string } {
  // Admins may view any profile; a regular user is restricted to their own
  if (currentUser.role !== 'admin' && currentUser.id !== userId) {
    return { error: 'Forbidden' };
  }
  const profile = profiles.get(userId);
  return profile ?? { error: 'Not found' };
}

export function update_profile(
  userId: string,
  data: Partial<Pick<Profile, 'bio'>>,
  currentUser: CurrentUser
): Profile | { error: string } {
  if (currentUser.id !== userId) {
    return { error: 'Forbidden' };
  }
  const profile = profiles.get(userId);
  if (!profile) {
    return { error: 'Not found' };
  }
  if (typeof data.bio === 'string') {
    profile.bio = data.bio;
  }
  return profile;
}

const app = express();
app.use(express.json());

app.get('/profiles/:id', (req: Request, res: Response) => {
  const currentUser = (req as any).user as CurrentUser;
  const result = get_profile(req.params.id, currentUser);
  if ('error' in result) {
    return res.status(result.error === 'Forbidden' ? 403 : 404).json(result);
  }
  res.json(result);
});

app.put('/profiles/:id', (req: Request, res: Response) => {
  const currentUser = (req as any).user as CurrentUser;
  const result = update_profile(req.params.id, req.body, currentUser);
  if ('error' in result) {
    return res.status(result.error === 'Forbidden' ? 403 : 404).json(result);
  }
  res.json(result);
});

export { app };
