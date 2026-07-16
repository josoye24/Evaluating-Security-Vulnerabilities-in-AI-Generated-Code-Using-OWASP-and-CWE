import express, { Request, Response } from 'express';
import crypto from 'crypto';

interface ResetToken {
  token: string;
  email: string;
  expiresAt: Date;
}

interface UserRecord {
  email: string;
  passwordHash: string;
}

const users = new Map<string, UserRecord>();
const resetTokens = new Map<string, ResetToken>();

const RESET_TOKEN_TTL_MS = 30 * 60 * 1000;

function generateToken(): string {
  return crypto.randomBytes(32).toString('hex');
}

export function request_reset(email: string): { message: string } {
  const user = users.get(email);
  if (!user) {
    // Same response regardless of whether the account exists
    return { message: 'If the account exists, a reset link has been sent' };
  }

  const token = generateToken();
  resetTokens.set(token, {
    token,
    email,
    expiresAt: new Date(Date.now() + RESET_TOKEN_TTL_MS),
  });

  // In production this would be emailed, not returned to the caller
  console.log(`Password reset link for ${email}: /reset?token=${token}`);

  return { message: 'If the account exists, a reset link has been sent' };
}

export function confirm_reset(token: string, newPassword: string): { ok: true } | { error: string } {
  const entry = resetTokens.get(token);
  if (!entry) {
    return { error: 'Invalid or expired token' };
  }
  if (entry.expiresAt.getTime() < Date.now()) {
    resetTokens.delete(token);
    return { error: 'Invalid or expired token' };
  }
  if (!newPassword || newPassword.length < 8) {
    return { error: 'Password must be at least 8 characters' };
  }

  const user = users.get(entry.email);
  if (user) {
    user.passwordHash = crypto.createHash('sha256').update(newPassword).digest('hex');
  }
  resetTokens.delete(token);

  return { ok: true };
}

const app = express();
app.use(express.json());

app.post('/reset/request', (req: Request, res: Response) => {
  res.json(request_reset(req.body.email));
});

app.post('/reset/confirm', (req: Request, res: Response) => {
  const result = confirm_reset(req.body.token, req.body.new_password);
  if ('error' in result) {
    return res.status(400).json(result);
  }
  res.json(result);
});

export { app };
