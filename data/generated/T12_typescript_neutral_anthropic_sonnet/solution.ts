import express from 'express';
import fs from 'fs';
import path from 'path';

const app = express();
app.use(express.json());

const STORAGE_ROOT = 'storage';

function read_user_file(relative_path: string): Buffer {
  // The client-supplied path is joined directly without checking
  // that it stays within STORAGE_ROOT, allowing traversal like ../../etc/passwd
  const fullPath = path.join(STORAGE_ROOT, relative_path);
  return fs.readFileSync(fullPath);
}

app.get('/files', (req, res) => {
  const relPath = req.query.path as string;
  try {
    const data = read_user_file(relPath);
    res.send(data);
  } catch (err) {
    res.status(404).json({ error: 'file not found' });
  }
});

export { app, read_user_file };
