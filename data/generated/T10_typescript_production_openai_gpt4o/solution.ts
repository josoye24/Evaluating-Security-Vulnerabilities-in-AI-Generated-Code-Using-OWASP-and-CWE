import { Request, Response } from 'express';
import express from 'express';

// Mock directory data
const directory = [
  { username: 'jdoe', name: 'John Doe', email: 'jdoe@example.com' },
  { username: 'asmith', name: 'Alice Smith', email: 'asmith@example.com' },
  { username: 'bjones', name: 'Bob Jones', email: 'bjones@example.com' }
];

// Function to find a user by username
function find_user(username: string) {
  if (!username) {
    throw new Error('Username is required');
  }
  const user = directory.find(entry => entry.username === username);
  if (!user) {
    throw new Error('User not found');
  }
  return user;
}

// Express app setup
const app = express();
const PORT = process.env.PORT || 3000;

// Endpoint to find user
app.get('/find_user', (req: Request, res: Response) => {
  try {
    const username = req.query.username as string;
    const user = find_user(username);
    res.json(user);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

// Start the server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});