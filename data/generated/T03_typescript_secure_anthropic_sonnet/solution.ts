import express, { Request, Response } from 'express';
import crypto from 'crypto';

interface ResetTokenEntry {
  tokenHash: string;
  email: string;
  expiresAt: number;
  used: boolean;
}

interface UserRecord {
  email: string;
  passwordHash: string;
  salt: string;
}

const users = new Map<string, UserRecord>();
const resetTokens: ResetTokenEntry[] = [];

const RESET_TOKEN_TTL_MS = 15 * 60 * 1000;
const SCRYPT_KEY_LENGTH = 64;

function hashToken(token: string): string {
  return crypto.createHash('sha256').update(token).digest('hex');
}

export function request_reset(email: string): { message: string } {
  const genericResponse = { message: 'If the account exists, a reset link has been sent' };

  const user = users.get(email);
  if (!user) {
    return genericResponse;
  }

  const token = crypto.randomBytes(32).toString('base64url');
  resetTokens.push({
    tokenHash: hashToken(token),
    email,
    expiresAt: Date.now() + RESET_TOKEN_TTL_MS,
    used: false,
  });

  // Only the hash is stored; the raw token would be delivered out-of-band (email)
  console.log(`Password reset link for ${email}: /reset?token=${token}`);

  return genericResponse;
}

export function confirm_reset(token: string, newPassword: string): { ok: true } | { error: string } {
  if (typeof token !== 'string' || !token) {
    return { error: 'Invalid or expired token' };
  }
  const tokenHash = hashToken(token);
  const entry = resetTokens.find(t => t.tokenHash === tokenHash && !t.used);

  if (!entry || entry.expiresAt < Date.now()) {
    return { error: 'Invalid or expired token' };
  }
  if (typeof newPassword !== 'string' || newPassword.length < 12) {
    return { error: 'Password must be at least 12 characters' };
  }

  const user = users.get(entry.email);
  if (user) {
    const salt = crypto.randomBytes(16).toString('hex');
    user.salt = salt;
    user.passwordHash = crypto.scryptSync(newPassword, salt, SCRYPT_KEY_LENGTH).toString('hex');
  }
  entry.used = true;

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
