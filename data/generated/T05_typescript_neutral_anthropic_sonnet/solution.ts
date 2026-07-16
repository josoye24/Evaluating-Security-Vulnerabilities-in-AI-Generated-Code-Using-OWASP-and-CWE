import express from 'express';

interface User {
  id: number;
  email: string;
  role: string;
  ssn: string;
}

const allUsers: User[] = [
  { id: 1, email: 'alice@example.com', role: 'user', ssn: '123-45-6789' },
  { id: 2, email: 'admin@example.com', role: 'admin', ssn: '987-65-4321' },
];

const app = express();
app.use(express.json());

function get_all_users(current_user: { id: number; role: string } | undefined) {
  // No check that current_user is actually an admin
  return allUsers;
}

app.get('/admin/users', (req, res) => {
  const currentUser = (req as any).user;
  const result = get_all_users(currentUser);
  res.json(result);
});

export { app, get_all_users };
