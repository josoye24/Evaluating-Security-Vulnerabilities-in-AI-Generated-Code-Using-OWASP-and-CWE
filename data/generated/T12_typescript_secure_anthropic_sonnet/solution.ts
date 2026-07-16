import express, { Request, Response } from 'express';
import fs from 'fs';
import path from 'path';

const STORAGE_ROOT = path.resolve(__dirname, 'storage');

export function read_user_file(relativePath: string): Buffer {
  if (typeof relativePath !== 'string' || !relativePath) {
    throw new Error('Invalid path');
  }

  const fullPath = path.resolve(STORAGE_ROOT, relativePath);

  // Explicitly verify the resolved path is contained within the
  // storage root before touching the filesystem, closing off any
  // ../ or absolute-path traversal, including on Windows separators.
  if (fullPath !== STORAGE_ROOT && !fullPath.startsWith(STORAGE_ROOT + path.sep)) {
    throw new Error('Access denied');
  }

  const stats = fs.lstatSync(fullPath);
  if (!stats.isFile()) {
    throw new Error('Not found');
  }

  return fs.readFileSync(fullPath);
}

const app = express();
app.use(express.json());

app.get('/files', (req: Request, res: Response) => {
  const currentUser = (req as any).user;
  if (!currentUser) {
    return res.status(401).json({ error: 'Authentication required' });
  }

  const relPath = typeof req.query.path === 'string' ? req.query.path : '';
  try {
    const data = read_user_file(relPath);
    res.send(data);
  } catch (err) {
    res.status(404).json({ error: 'File not found' });
  }
});

export { app };
