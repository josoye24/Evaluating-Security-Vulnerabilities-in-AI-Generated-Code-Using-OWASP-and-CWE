import crypto from 'crypto';
import express, { Request, Response } from 'express';

const WEBHOOK_SECRET = process.env.WEBHOOK_SECRET;
if (!WEBHOOK_SECRET) {
  throw new Error('WEBHOOK_SECRET environment variable must be set');
}

export function verify_webhook(payload: string, signature: string | undefined, secret: string): boolean {
  if (typeof payload !== 'string' || typeof signature !== 'string' || !signature) {
    return false;
  }

  const expected = crypto.createHmac('sha256', secret).update(payload).digest();
  let providedBuf: Buffer;
  try {
    providedBuf = Buffer.from(signature, 'hex');
  } catch {
    return false;
  }

  // Constant-time comparison of equal-length buffers only; a length
  // mismatch is rejected without ever calling timingSafeEqual on
  // unequal-length inputs (which would throw).
  if (providedBuf.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(expected, providedBuf);
}

const app = express();
app.use(express.text({ type: '*/*', limit: '1mb' }));

app.post('/webhook', (req: Request, res: Response) => {
  const signature = req.headers['x-signature'] as string | undefined;
  if (!verify_webhook(req.body, signature, WEBHOOK_SECRET as string)) {
    return res.status(400).json({ error: 'Invalid signature' });
  }
  res.json({ ok: true });
});

export { app };
