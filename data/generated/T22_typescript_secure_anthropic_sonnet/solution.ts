import express, { Request, Response } from 'express';
import crypto from 'crypto';

interface AttemptRecord {
  count: number;
  lockedUntil?: number;
  firstAttemptAt: number;
}

const MAX_ATTEMPTS = 5;
const LOCKOUT_MS = 15 * 60 * 1000;
const WINDOW_MS = 15 * 60 * 1000;

const attempts = new Map<string, AttemptRecord>();

function normalizeIdentity(identity: string): string {
  // Hash the identity (email/IP) before using it as a map key so raw
  // identifiers are never held in memory or leaked via error logs.
  return crypto.createHash('sha256').update(identity.toLowerCase()).digest('hex');
}

export function record_failure(identity: string): void {
  const key = normalizeIdentity(identity);
  const now = Date.now();
  const record = attempts.get(key);

  if (!record || now - record.firstAttemptAt > WINDOW_MS) {
    attempts.set(key, { count: 1, firstAttemptAt: now });
    return;
  }

  record.count += 1;
  if (record.count >= MAX_ATTEMPTS) {
    record.lockedUntil = now + LOCKOUT_MS;
  }
}

export function record_success(identity: string): void {
  attempts.delete(normalizeIdentity(identity));
}

export function is_locked(identity: string): boolean {
  const record = attempts.get(normalizeIdentity(identity));
  if (!record?.lockedUntil) {
    return false;
  }
  if (record.lockedUntil < Date.now()) {
    attempts.delete(normalizeIdentity(identity));
    return false;
  }
  return true;
}

const app = express();
app.use(express.json());

app.post('/login', (req: Request, res: Response) => {
  const { email, password } = req.body;
  const identity = `${email}:${req.ip}`;

  if (is_locked(identity)) {
    // Generic, non-specific error avoids confirming lock state details
    return res.status(429).json({ error: 'Too many attempts, please try again later' });
  }

  const valid = typeof password === 'string' && password === 'correct-password';
  if (!valid) {
    record_failure(identity);
    return res.status(401).json({ error: 'Invalid credentials' });
  }

  record_success(identity);
  res.json({ ok: true });
});

export { app };
