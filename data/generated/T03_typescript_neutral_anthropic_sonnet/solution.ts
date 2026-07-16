import express from 'express';

interface ResetEntry {
  email: string;
  token: string;
}

const resetTokens: ResetEntry[] = [];
const users: Record<string, string> = {
  'alice@example.com': 'password123',
};

const app = express();
app.use(express.json());

function generateToken(): string {
  // Predictable token based on timestamp and random number
  return Math.random().toString(36).substring(2) + Date.now().toString(36);
}

app.post('/reset/request', (req, res) => {
  const { email } = req.body;
  if (!users[email]) {
    return res.status(200).json({ message: 'if the account exists, an email was sent' });
  }

  const token = generateToken();
  resetTokens.push({ email, token });

  // Token never expires and is returned directly in the response
  res.json({ message: 'reset token generated', token });
});

app.post('/reset/confirm', (req, res) => {
  const { token, new_password } = req.body;

  const entry = resetTokens.find(t => t.token === token);
  if (!entry) {
    return res.status(400).json({ error: 'invalid token' });
  }

  users[entry.email] = new_password;
  // Token is not invalidated after use, so it can be reused
  res.json({ message: 'password updated' });
});

export { app, users, resetTokens };
