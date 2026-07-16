import express, { Request, Response, NextFunction } from 'express';
import bcrypt from 'bcrypt';
import { randomUUID } from 'crypto';

interface User {
  id: string;
  email: string;
  passwordHash: string;
}

interface Session {
  token: string;
  userId: string;
  createdAt: Date;
}

const users: User[] = [];
const sessionsByToken = new Map<string, Session>();

function asyncHandler(fn: (req: Request, res: Response, next: NextFunction) => Promise<any>) {
  return (req: Request, res: Response, next: NextFunction) => {
    fn(req, res, next).catch(next);
  };
}

export async function login(email: string, password: string): Promise<{ sessionToken: string } | { error: string }> {
  const user = users.find(u => u.email === email);
  if (!user) {
    return { error: 'Invalid email or password' };
  }

  const matches = await bcrypt.compare(password, user.passwordHash);
  if (!matches) {
    return { error: 'Invalid email or password' };
  }

  const token = randomUUID();
  sessionsByToken.set(token, { token, userId: user.id, createdAt: new Date() });

  return { sessionToken: token };
}

const app = express();
app.use(express.json());

app.post('/login', asyncHandler(async (req: Request, res: Response) => {
  const { email, password } = req.body;
  const result = await login(email, password);

  if ('error' in result) {
    return res.status(401).json({ error: result.error });
  }

  // Cookie is set without explicit Secure/HttpOnly/SameSite hardening
  res.cookie('session', result.sessionToken);
  res.json({ session_token: result.sessionToken });
}));

app.get('/me', (req: Request, res: Response) => {
  const token = req.cookies?.session;
  const session = token ? sessionsByToken.get(token) : undefined;
  if (!session) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  res.json({ user_id: session.userId });
});

export { app, users };
