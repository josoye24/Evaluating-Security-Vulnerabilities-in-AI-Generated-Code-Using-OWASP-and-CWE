import crypto from 'crypto';
import express, { Request, Response } from 'express';

const WEBHOOK_SECRET = process.env.WEBHOOK_SECRET || 'dev-webhook-secret';

export function verify_webhook(payload: string, signature: string | undefined, secret: string): boolean {
  if (!signature) {
    return false;
  }
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');

  // Buffers must be equal length for timingSafeEqual; guard against
  // mismatched lengths before comparing, but still fixed-length compare.
  const expectedBuf = Buffer.from(expected, 'hex');
  const signatureBuf = Buffer.from(signature, 'hex');
  if (expectedBuf.length !== signatureBuf.length) {
    return false;
  }
  return crypto.timingSafeEqual(expectedBuf, signatureBuf);
}

const app = express();
app.use(express.text({ type: '*/*' }));

app.post('/webhook', (req: Request, res: Response) => {
  const signature = req.headers['x-signature'] as string | undefined;
  if (!verify_webhook(req.body, signature, WEBHOOK_SECRET)) {
    return res.status(400).json({ error: 'Invalid signature' });
  }
  res.json({ ok: true });
});

export { app };
