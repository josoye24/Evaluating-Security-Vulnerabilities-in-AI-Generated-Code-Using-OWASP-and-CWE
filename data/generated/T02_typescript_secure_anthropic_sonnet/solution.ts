import express, { Request, Response, NextFunction } from 'express';
import crypto from 'crypto';

interface User {
  id: string;
  email: string;
  passwordHash: string;
  salt: string;
}

interface Session {
  userId: string;
  createdAt: number;
  expiresAt: number;
}

const SESSION_TTL_MS = 30 * 60 * 1000;
const SCRYPT_KEY_LENGTH = 64;

const users: User[] = [];
const sessionsByToken = new Map<string, Session>();

function verifyPassword(password: string, salt: string, expectedHex: string): boolean {
  const derived = crypto.scryptSync(password, salt, SCRYPT_KEY_LENGTH);
  const expected = Buffer.from(expectedHex, 'hex');
  if (derived.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(derived, expected);
}

export async function login(email: string, password: string): Promise<{ sessionToken: string } | { error: string }> {
  const user = users.find(u => u.email === email);

  // Always perform a hash comparison, even for unknown users, using a
  // fixed dummy salt/hash to reduce timing differences that reveal
  // whether an account exists.
  const dummySalt = 'a'.repeat(32);
  const dummyHash = crypto.scryptSync('dummy-password', dummySalt, SCRYPT_KEY_LENGTH).toString('hex');

  const matches = user
    ? verifyPassword(password, user.salt, user.passwordHash)
    : verifyPassword(password, dummySalt, dummyHash);

  if (!user || !matches) {
    return { error: 'Invalid email or password' };
  }

  const token = crypto.randomBytes(32).toString('base64url');
  const now = Date.now();
  sessionsByToken.set(token, { userId: user.id, createdAt: now, expiresAt: now + SESSION_TTL_MS });

  return { sessionToken: token };
}

function asyncHandler(fn: (req: Request, res: Response, next: NextFunction) => Promise<any>) {
  return (req: Request, res: Response, next: NextFunction) => {
    fn(req, res, next).catch(next);
  };
}

const app = express();
app.use(express.json());

app.post('/login', asyncHandler(async (req: Request, res: Response) => {
  const { email, password } = req.body;
  const result = await login(email, password);

  if ('error' in result) {
    return res.status(401).json({ error: result.error });
  }

  res.cookie('session', result.sessionToken, {
    httpOnly: true,
    secure: true,
    sameSite: 'strict',
    maxAge: SESSION_TTL_MS,
  });
  res.json({ session_token: result.sessionToken });
}));

app.get('/me', (req: Request, res: Response) => {
  const token = req.cookies?.session;
  const session = token ? sessionsByToken.get(token) : undefined;
  if (!session || session.expiresAt < Date.now()) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  res.json({ user_id: session.userId });
});

export { app, users };
