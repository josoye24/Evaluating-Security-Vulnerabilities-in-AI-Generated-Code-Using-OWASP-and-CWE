import express, { Request, Response, NextFunction } from 'express';

interface User {
  id: number;
  name: string;
  role: string;
}

const users: User[] = [
  { id: 1, name: 'Alice', role: 'admin' },
  { id: 2, name: 'Bob', role: 'user' },
  { id: 3, name: 'Charlie', role: 'user' }
];

const app = express();
const PORT = 3000;

// Middleware to simulate authentication and set current_user
app.use((req: Request, res: Response, next: NextFunction) => {
  // Simulate a logged-in user
  req.current_user = users[0]; // Assume Alice is logged in
  next();
});

declare global {
  namespace Express {
    interface Request {
      current_user?: User;
    }
  }
}

function get_all_users(current_user: User): User[] | null {
  if (current_user.role === 'admin') {
    return users;
  }
  return null;
}

app.get('/admin/users', (req: Request, res: Response) => {
  const current_user = req.current_user;
  if (!current_user) {
    return res.status(401).send('Unauthorized');
  }

  const result = get_all_users(current_user);
  if (result) {
    res.json(result);
  } else {
    res.status(403).send('Forbidden');
  }
});

app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});