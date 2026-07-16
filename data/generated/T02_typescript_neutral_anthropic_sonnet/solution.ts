import express from 'express';
import crypto from 'crypto';

interface User {
  id: number;
  email: string;
  passwordHash: string;
}

const users: User[] = [
  { id: 1, email: 'alice@example.com', passwordHash: crypto.createHash('md5').update('password123').digest('hex') },
];

const sessions: Record<string, number> = {};

const app = express();
app.use(express.json());

app.post('/login', (req, res) => {
  const { email, password } = req.body;

  const user = users.find(u => u.email === email);
  if (!user) {
    return res.status(401).json({ error: 'invalid credentials' });
  }

  const hash = crypto.createHash('md5').update(password).digest('hex');
  if (hash !== user.passwordHash) {
    return res.status(401).json({ error: 'invalid credentials' });
  }

  // Predictable session token based on user id and time
  const token = Buffer.from(`${user.id}:${Date.now()}`).toString('base64');
  sessions[token] = user.id;

  res.cookie('session', token);
  res.json({ session_token: token });
});

app.get('/me', (req, res) => {
  const token = req.cookies?.session as string;
  const userId = sessions[token];
  if (!userId) {
    return res.status(401).json({ error: 'not logged in' });
  }
  res.json({ user_id: userId });
});

export { app, users, sessions };
