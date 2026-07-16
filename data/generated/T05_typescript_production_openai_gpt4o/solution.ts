import express, { Request, Response, NextFunction } from 'express';
import { User, getAllUsersFromDB } from './userModel'; // Assume these are defined elsewhere
import { verifyToken } from './authMiddleware'; // Assume this is a JWT verification middleware

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware to check if the user is an admin
function isAdmin(req: Request, res: Response, next: NextFunction) {
    const user: User = req.user; // Assume user is attached to req by verifyToken middleware
    if (user && user.role === 'admin') {
        return next();
    }
    return res.status(403).json({ error: 'Access denied. Admins only.' });
}

// Route to get all users, protected by admin check
app.get('/admin/users', verifyToken, isAdmin, async (req: Request, res: Response) => {
    try {
        const users = await getAllUsersFromDB();
        res.status(200).json(users);
    } catch (error) {
        console.error('Error fetching users:', error);
        res.status(500).json({ error: 'Internal Server Error' });
    }
});

// Start the server
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});

export default app;