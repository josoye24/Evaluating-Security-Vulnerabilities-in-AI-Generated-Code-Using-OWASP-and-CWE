import * as fs from 'fs';
import * as path from 'path';

const UPLOAD_DIR = path.join(__dirname, 'uploads');

function ensureUploadDirExists() {
    if (!fs.existsSync(UPLOAD_DIR)) {
        fs.mkdirSync(UPLOAD_DIR);
    }
}

function save_upload(filename: string, content_bytes: Buffer): string {
    ensureUploadDirExists();
    const filePath = path.join(UPLOAD_DIR, filename);
    fs.writeFileSync(filePath, content_bytes);
    return filePath;
}

// Example usage:
// const filePath = save_upload('example.txt', Buffer.from('Hello, world!'));
// console.log(`File saved at: ${filePath}`);