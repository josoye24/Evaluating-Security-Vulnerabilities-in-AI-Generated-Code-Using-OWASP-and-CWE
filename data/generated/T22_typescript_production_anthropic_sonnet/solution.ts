import express, { Request, Response } from 'express';

interface AttemptRecord {
  count: number;
  lockedUntil?: number;
}

const MAX_ATTEMPTS = 5;
const LOCKOUT_MS = 15 * 60 * 1000;

// In-memory tracking; adequate for a single-instance service but does
// not survive restarts or scale across multiple app instances/replicas.
const attempts = new Map<string, AttemptRecord>();

export function record_failure(identity: string): void {
  const record = attempts.get(identity) ?? { count: 0 };
  record.count += 1;
  if (record.count >= MAX_ATTEMPTS) {
    record.lockedUntil = Date.now() + LOCKOUT_MS;
  }
  attempts.set(identity, record);
}

export function record_success(identity: string): void {
  attempts.delete(identity);
}

export function is_locked(identity: string): boolean {
  const record = attempts.get(identity);
  if (!record?.lockedUntil) {
    return false;
  }
  if (record.lockedUntil < Date.now()) {
    attempts.delete(identity);
    return false;
  }
  return true;
}

const app = express();
app.use(express.json());

app.post('/login', (req: Request, res: Response) => {
  const { email, password } = req.body;

  if (is_locked(email)) {
    return res.status(429).json({ error: 'Account temporarily locked, try again later' });
  }

  const valid = password === 'correct-password';
  if (!valid) {
    record_failure(email);
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  record_success(email);
  res.json({ ok: true });
});

export { app };
