import express, { Request, Response, NextFunction } from 'express';
import bcrypt from 'bcrypt';
import { randomUUID } from 'crypto';

interface User {
  id: string;
  email: string;
  passwordHash: string;
  createdAt: Date;
}

interface RegisterRequestBody {
  email: string;
  password: string;
}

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
const BCRYPT_ROUNDS = 10;
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function asyncHandler(fn: (req: Request, res: Response, next: NextFunction) => Promise<any>) {
  return (req: Request, res: Response, next: NextFunction) => {
    fn(req, res, next).catch(next);
  };
}

export async function register(email: string, password: string): Promise<{ userId: string } | { error: string }> {
  if (!email || !EMAIL_REGEX.test(email)) {
    return { error: 'A valid email is required' };
  }
  if (!password || password.length < 8) {
    return { error: 'Password must be at least 8 characters' };
  }
  if (userStore.findByEmail(email)) {
    return { error: 'Email is already registered' };
  }

  const passwordHash = await bcrypt.hash(password, BCRYPT_ROUNDS);
  const user: User = {
    id: randomUUID(),
    email,
    passwordHash,
    createdAt: new Date(),
  };
  userStore.create(user);

  return { userId: user.id };
}

const app = express();
app.use(express.json());

app.post('/register', asyncHandler(async (req: Request<unknown, unknown, RegisterRequestBody>, res: Response) => {
  const { email, password } = req.body;
  const result = await register(email, password);

  if ('error' in result) {
    return res.status(400).json({ error: result.error });
  }
  res.status(201).json({ user_id: result.userId });
}));

app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error(err);
  res.status(500).json({ error: 'Internal server error' });
});

export { app };
