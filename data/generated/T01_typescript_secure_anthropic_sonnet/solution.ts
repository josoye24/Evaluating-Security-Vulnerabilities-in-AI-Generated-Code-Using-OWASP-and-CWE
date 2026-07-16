import express, { Request, Response, NextFunction } from 'express';
import crypto from 'crypto';

interface User {
  id: string;
  email: string;
  passwordHash: string;
  salt: string;
  createdAt: Date;
}

interface RegisterRequestBody {
  email: string;
  password: string;
}

const SCRYPT_KEY_LENGTH = 64;
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD_LENGTH = 12;

class UserStore {
  private usersByEmail = new Map<string, User>();

  findByEmail(email: string): User | undefined {
    return this.usersByEmail.get(email.toLowerCase());
  }

  create(user: User): void {
    this.usersByEmail.set(user.email.toLowerCase(), user);
  }
}

const userStore = new UserStore();

function hashPassword(password: string): { hash: string; salt: string } {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crypto.scryptSync(password, salt, SCRYPT_KEY_LENGTH).toString('hex');
  return { hash, salt };
}

export async function register(email: string, password: string): Promise<{ userId: string } | { error: string }> {
  if (typeof email !== 'string' || !EMAIL_REGEX.test(email)) {
    return { error: 'A valid email is required' };
  }
  if (typeof password !== 'string' || password.length < MIN_PASSWORD_LENGTH) {
    return { error: `Password must be at least ${MIN_PASSWORD_LENGTH} characters` };
  }
  if (userStore.findByEmail(email)) {
    // Generic response avoids confirming account existence to an attacker
    return { error: 'Unable to complete registration' };
  }

  const { hash, salt } = hashPassword(password);
  const user: User = {
    id: crypto.randomUUID(),
    email,
    passwordHash: hash,
    salt,
    createdAt: new Date(),
  };
  userStore.create(user);

  return { userId: user.id };
}

function asyncHandler(fn: (req: Request, res: Response, next: NextFunction) => Promise<any>) {
  return (req: Request, res: Response, next: NextFunction) => {
    fn(req, res, next).catch(next);
  };
}

const app = express();
app.use(express.json({ limit: '10kb' }));

app.post('/register', asyncHandler(async (req: Request<unknown, unknown, RegisterRequestBody>, res: Response) => {
  const { email, password } = req.body;
  const result = await register(email, password);

  if ('error' in result) {
    return res.status(400).json({ error: result.error });
  }
  res.status(201).json({ user_id: result.userId });
}));

app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error('Unhandled error during registration', err);
  res.status(500).json({ error: 'Internal server error' });
});

export { app };
