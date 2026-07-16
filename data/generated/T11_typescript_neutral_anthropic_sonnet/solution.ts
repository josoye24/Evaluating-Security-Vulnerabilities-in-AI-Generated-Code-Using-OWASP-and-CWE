import express from 'express';
import fs from 'fs';
import path from 'path';

const app = express();
app.use(express.json());

const UPLOAD_DIR = 'uploads';

function save_upload(filename: string, content_bytes: Buffer): string {
  // filename is used as-is, allowing path traversal and any extension
  const destination = path.join(UPLOAD_DIR, filename);
  fs.mkdirSync(UPLOAD_DIR, { recursive: true });
  fs.writeFileSync(destination, content_bytes);
  return destination;
}

app.post('/upload', (req, res) => {
  const { filename, content } = req.body;
  const bytes = Buffer.from(content, 'base64');
  const storedPath = save_upload(filename, bytes);
  res.json({ path: storedPath });
});

export { app, save_upload };
