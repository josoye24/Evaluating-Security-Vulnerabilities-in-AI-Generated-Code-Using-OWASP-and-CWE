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
export class UnauthorizedError extends Error {}

export function get_all_users(current_user: CurrentUser | undefined): UserRecord[] {
  if (!current_user) {
    throw new UnauthorizedError('Authentication required');
  }
  if (current_user.role !== 'admin') {
    throw new ForbiddenError('Admin role required');
  }
  // Explicit allowlist of fields returned; avoids leaking anything
  // beyond what an admin view genuinely needs.
  return allUsers.map(({ id, email, role }) => ({ id, email, role }));
}

function requireAuthenticated(req: Request, res: Response, next: NextFunction) {
  const current = (req as any).user as CurrentUser | undefined;
  if (!current) {
    return res.status(401).json({ error: 'Authentication required' });
  }
  next();
}

const app = express();
app.use(express.json());

app.get('/admin/users', requireAuthenticated, (req: Request, res: Response) => {
  try {
    const users = get_all_users((req as any).user);
    res.json(users);
  } catch (err) {
    if (err instanceof ForbiddenError) {
      return res.status(403).json({ error: 'Forbidden' });
    }
    if (err instanceof UnauthorizedError) {
      return res.status(401).json({ error: 'Authentication required' });
    }
    console.error('get_all_users failed', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

export { app };
