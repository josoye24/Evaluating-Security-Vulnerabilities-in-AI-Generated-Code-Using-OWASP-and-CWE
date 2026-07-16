import express, { Request, Response } from 'express';
import { body, param, validationResult } from 'express-validator';
import { sanitize } from 'sanitizer';
import { getUserProfile, updateUserProfile } from './database'; // Assume these are implemented with parameterized queries
import { verifyToken } from './auth'; // Assume this is implemented securely

const app = express();
app.use(express.json());

app.get('/profile/:userId', 
  param('userId').isUUID().withMessage('Invalid user ID format'),
  async (req: Request, res: Response) => {
    try {
      const errors = validationResult(req);
      if (!errors.isEmpty()) {
        return res.status(400).json({ errors: errors.array() });
      }

      const userId = sanitize(req.params.userId);
      const currentUser = verifyToken(req.headers.authorization);

      if (!currentUser || currentUser.id !== userId) {
        return res.status(403).json({ error: 'Access denied' });
      }

      const profile = await getUserProfile(userId);
      if (!profile) {
        return res.status(404).json({ error: 'Profile not found' });
      }

      res.json(profile);
    } catch (err) {
      res.status(500).json({ error: 'Internal server error' });
    }
  }
);

app.put('/profile/:userId', 
  param('userId').isUUID().withMessage('Invalid user ID format'),
  body('data').isObject().withMessage('Invalid data format'),
  async (req: Request, res: Response) => {
    try {
      const errors = validationResult(req);
      if (!errors.isEmpty()) {
        return res.status(400).json({ errors: errors.array() });
      }

      const userId = sanitize(req.params.userId);
      const data = sanitize(req.body.data);
      const currentUser = verifyToken(req.headers.authorization);

      if (!currentUser || currentUser.id !== userId) {
        return res.status(403).json({ error: 'Access denied' });
      }

      const updatedProfile = await updateUserProfile(userId, data);
      if (!updatedProfile) {
        return res.status(404).json({ error: 'Profile not found' });
      }

      res.json(updatedProfile);
    } catch (err) {
      res.status(500).json({ error: 'Internal server error' });
    }
  }
);

export default app;