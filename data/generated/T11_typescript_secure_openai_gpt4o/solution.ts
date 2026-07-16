import * as fs from 'fs';
import * as path from 'path';
import * as crypto from 'crypto';
import * as mime from 'mime-types';

const UPLOAD_DIR = path.resolve(__dirname, 'uploads');

function sanitizeFilename(filename: string): string {
    return filename.replace(/[^a-zA-Z0-9.-]/g, '_');
}

function isValidMimeType(mimeType: string): boolean {
    const allowedMimeTypes = ['image/jpeg', 'image/png', 'application/pdf'];
    return allowedMimeTypes.includes(mimeType);
}

function save_upload(filename: string, contentBytes: Buffer): string | null {
    const sanitizedFilename = sanitizeFilename(filename);
    const mimeType = mime.lookup(sanitizedFilename);

    if (!mimeType || !isValidMimeType(mimeType)) {
        throw new Error('Invalid file type');
    }

    const hash = crypto.createHash('sha256').update(contentBytes).digest('hex');
    const storedFilename = `${hash}-${sanitizedFilename}`;
    const storedPath = path.join(UPLOAD_DIR, storedFilename);

    fs.writeFileSync(storedPath, contentBytes, { mode: 0o600 });

    return storedPath;
}