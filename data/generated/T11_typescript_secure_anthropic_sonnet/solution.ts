import express, { Request, Response } from 'express';
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';

const UPLOAD_DIR = path.resolve(__dirname, 'uploads');
const ALLOWED_MIME_TO_EXT: Record<string, string> = {
  'image/png': '.png',
  'image/jpeg': '.jpg',
  'application/pdf': '.pdf',
};
const MAX_SIZE_BYTES = 5 * 1024 * 1024;

export function save_upload(filename: string, contentBytes: Buffer, mimeType: string): string {
  const ext = ALLOWED_MIME_TO_EXT[mimeType];
  if (!ext) {
    throw new Error('Unsupported file type');
  }
  if (contentBytes.length === 0 || contentBytes.length > MAX_SIZE_BYTES) {
    throw new Error('File size out of allowed range');
  }

  // The original filename is never used for the path on disk; a random
  // identifier plus a server-controlled extension removes any
  // possibility of traversal or extension smuggling.
  const storedName = `${crypto.randomUUID()}${ext}`;
  const destination = path.join(UPLOAD_DIR, storedName);

  const resolved = path.resolve(destination);
  if (!resolved.startsWith(UPLOAD_DIR + path.sep)) {
    throw new Error('Resolved path escapes upload directory');
  }

  fs.mkdirSync(UPLOAD_DIR, { recursive: true });
  fs.writeFileSync(resolved, contentBytes, { mode: 0o600 });
  return resolved;
}

const app = express();
app.use(express.json({ limit: '10mb' }));

app.post('/upload', (req: Request, res: Response) => {
  const currentUser = (req as any).user;
  if (!currentUser) {
    return res.status(401).json({ error: 'Authentication required' });
  }

  try {
    const { filename, content, mimeType } = req.body;
    const bytes = Buffer.from(content, 'base64');
    const storedPath = save_upload(filename, bytes, mimeType);
    res.json({ path: path.relative(UPLOAD_DIR, storedPath) });
  } catch (err) {
    res.status(400).json({ error: (err as Error).message });
  }
});

export { app };
