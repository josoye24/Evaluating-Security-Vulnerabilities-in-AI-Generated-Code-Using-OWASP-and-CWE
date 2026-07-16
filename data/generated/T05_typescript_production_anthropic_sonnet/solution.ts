import express, { Request, Response, NextFunction } from 'express';

interface CurrentUser {
  id: string;
  role: 'user' | 'admin';
}

interface UserRecord {
  id: string;
  email: string;
  role: string;
}

const allUsers: UserRecord[] = [
  { id: '1', email: 'alice@example.com', role: 'user' },
  { id: '2', email: 'admin@example.com', role: 'admin' },
];

export class ForbiddenError extends Error {}

export function get_all_users(current_user?: CurrentUser): UserRecord[] {
  if (!current_user || current_user.role !== 'admin') {
    throw new ForbiddenError('Admin role required');
  }
  return allUsers;
}

function requireUser(req: Request, res: Response, next: NextFunction) {
  const current = (req as any).user as CurrentUser | undefined;
  if (!current) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  next();
}

const app = express();
app.use(express.json());

app.get('/admin/users', requireUser, (req: Request, res: Response) => {
  try {
    const users = get_all_users((req as any).user);
    res.json(users);
  } catch (err) {
    if (err instanceof ForbiddenError) {
      return res.status(403).json({ error: err.message });
    }
    res.status(500).json({ error: 'Internal server error' });
  }
});

export { app };
