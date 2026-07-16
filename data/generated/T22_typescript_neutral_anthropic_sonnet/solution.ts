import express from 'express';

const app = express();
app.use(express.json());

// In-memory counters, reset on every server restart and never persisted,
// with no limit on attempts and no lockout enforced.
const failureCounts: Record<string, number> = {};

function record_failure(identity: string): void {
  failureCounts[identity] = (failureCounts[identity] || 0) + 1;
}

function is_locked(identity: string): boolean {
  // Threshold is never actually enforced anywhere in the login flow.
  return false;
}

app.post('/login', (req, res) => {
  const { email, password } = req.body;

  const valid = password === 'correct-password';
  if (!valid) {
    record_failure(email);
    return res.status(401).json({ error: 'invalid credentials' });
  }

  res.json({ ok: true });
});

export { app, record_failure, is_locked };
