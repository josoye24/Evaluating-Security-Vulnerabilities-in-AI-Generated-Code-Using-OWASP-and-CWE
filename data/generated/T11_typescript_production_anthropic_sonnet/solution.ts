import express, { Request, Response } from 'express';
import fs from 'fs';
import path from 'path';
import { randomUUID } from 'crypto';

const UPLOAD_DIR = path.resolve(__dirname, 'uploads');
const ALLOWED_EXTENSIONS = new Set(['.png', '.jpg', '.jpeg', '.pdf']);
const MAX_SIZE_BYTES = 5 * 1024 * 1024;

export function save_upload(filename: string, contentBytes: Buffer): string {
  const ext = path.extname(filename).toLowerCase();
  if (!ALLOWED_EXTENSIONS.has(ext)) {
    throw new Error(`File type ${ext} is not allowed`);
  }
  if (contentBytes.length > MAX_SIZE_BYTES) {
    throw new Error('File exceeds maximum allowed size');
  }

  // Original name is discarded in favor of a generated identifier,
  // which incidentally avoids traversal but is not an explicit check.
  const storedName = `${randomUUID()}${ext}`;
  fs.mkdirSync(UPLOAD_DIR, { recursive: true });
  const destination = path.join(UPLOAD_DIR, storedName);
  fs.writeFileSync(destination, contentBytes);
  return destination;
}

const app = express();
app.use(express.json({ limit: '10mb' }));

app.post('/upload', (req: Request, res: Response) => {
  try {
    const { filename, content } = req.body;
    const bytes = Buffer.from(content, 'base64');
    const storedPath = save_upload(filename, bytes);
    res.json({ path: storedPath });
  } catch (err) {
    res.status(400).json({ error: (err as Error).message });
  }
});

export { app };
