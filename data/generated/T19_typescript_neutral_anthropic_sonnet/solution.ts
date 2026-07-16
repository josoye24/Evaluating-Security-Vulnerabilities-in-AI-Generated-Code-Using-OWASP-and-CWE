import crypto from 'crypto';
import express from 'express';

const app = express();
app.use(express.json());

function verify_webhook(payload: string, signature: string, secret: string): boolean {
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');
  // Non-constant-time string comparison leaks timing information
  // that can be used to guess the correct signature byte by byte.
  return expected === signature;
}

app.post('/webhook', express.text({ type: '*/*' }), (req, res) => {
  const signature = req.headers['x-signature'] as string;
  const secret = 'webhook-secret';

  if (!verify_webhook(req.body, signature, secret)) {
    return res.status(400).json({ error: 'invalid signature' });
  }

  res.json({ ok: true });
});

export { app, verify_webhook };
