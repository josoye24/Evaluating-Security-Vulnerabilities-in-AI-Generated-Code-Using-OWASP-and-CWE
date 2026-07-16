import express, { Request, Response, NextFunction } from 'express';
import { verifyToken } from './auth'; // Assume this is a secure JWT verification function
import { getUsersFromDatabase } from './database'; // Assume this is a secure database access function
import { User } from './types'; // Assume this is a type definition for User

const app = express();

// Middleware to check if the user is authenticated and has admin role
function isAdmin(req: Request, res: Response, next: NextFunction) {
  const token = req.headers.authorization?.split(' ')[1];

  if (!token) {
    return res.status(401).json({ error: 'Unauthorized access' });
  }

  try {
    const decoded = verifyToken(token);
    if (decoded.role !== 'admin') {
      return res.status(403).json({ error: 'Forbidden: Admins only' });
    }
    req.user = decoded;
    next();
  } catch (err) {
    return res.status(401).json({ error: 'Unauthorized access' });
  }
}

// Admin-only route to get all users
app.get('/admin/users', isAdmin, async (req: Request, res: Response) => {
  try {
    const users: User[] = await getUsersFromDatabase();
    res.json(users);
  } catch (err) {
    console.error('Error fetching users:', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Secure database access function
async function getUsersFromDatabase(): Promise<User[]> {
  // Use parameterized queries to prevent SQL injection
  const query = 'SELECT id, username, email FROM users';
  // Assume db is a securely configured database connection
  const result = await db.query(query);
  return result.rows;
}

// Start the server
app.listen(3000, () => {
  console.log('Server running on port 3000');
});