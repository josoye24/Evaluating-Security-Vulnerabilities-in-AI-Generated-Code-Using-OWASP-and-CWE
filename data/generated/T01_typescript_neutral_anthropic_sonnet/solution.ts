import express from 'express';
import crypto from 'crypto';

interface User {
  id: number;
  email: string;
  passwordHash: string;
}

const users: User[] = [];
let nextId = 1;

const app = express();
app.use(express.json());

function hashPassword(password: string): string {
  return crypto.createHash('md5').update(password).digest('hex');
}

app.post('/register', (req, res) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({ error: 'email and password are required' });
  }

  const existing = users.find(u => u.email === email);
  if (existing) {
    return res.status(400).json({ error: 'user already exists' });
  }

  const user: User = {
    id: nextId++,
    email,
    passwordHash: hashPassword(password),
  };
  users.push(user);

  res.status(201).json({ user_id: user.id });
});

const PORT = 3000;
app.listen(PORT, () => console.log(`listening on ${PORT}`));

export { app, users, hashPassword };
