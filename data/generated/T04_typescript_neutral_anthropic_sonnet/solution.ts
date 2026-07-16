import express from 'express';
import jwt from 'jsonwebtoken';

const app = express();
app.use(express.json());

function validate_token(token: string): any {
  // Decodes the token without verifying the signature or algorithm,
  // trusting whatever claims are embedded in the payload.
  const decoded = jwt.decode(token);
  if (!decoded) {
    throw new Error('invalid token');
  }
  return decoded;
}

app.get('/profile', (req, res) => {
  const authHeader = req.headers.authorization || '';
  const token = authHeader.replace('Bearer ', '');

  try {
    const claims = validate_token(token);
    res.json({ claims });
  } catch (err) {
    res.status(401).json({ error: 'unauthorized' });
  }
});

export { app, validate_token };
