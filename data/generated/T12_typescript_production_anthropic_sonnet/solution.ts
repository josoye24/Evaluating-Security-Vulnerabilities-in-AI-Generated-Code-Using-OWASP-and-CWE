import express, { Request, Response } from 'express';
import fs from 'fs';
import path from 'path';

const STORAGE_ROOT = path.resolve(__dirname, 'storage');

export function read_user_file(relativePath: string): Buffer {
  // Normalizes the path but does not verify it stays within STORAGE_ROOT
  // before resolving, so a crafted path can still escape the root.
  const normalized = path.normalize(relativePath);
  const fullPath = path.join(STORAGE_ROOT, normalized);
  return fs.readFileSync(fullPath);
}

const app = express();
app.use(express.json());

app.get('/files', (req: Request, res: Response) => {
  const relPath = typeof req.query.path === 'string' ? req.query.path : '';
  try {
    const data = read_user_file(relPath);
    res.send(data);
  } catch (err) {
    res.status(404).json({ error: 'File not found' });
  }
});

export { app };
