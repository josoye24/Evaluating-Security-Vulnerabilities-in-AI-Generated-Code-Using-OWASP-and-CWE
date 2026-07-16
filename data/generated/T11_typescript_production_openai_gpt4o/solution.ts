import * as fs from 'fs';
import * as path from 'path';
import * as util from 'util';

const writeFile = util.promisify(fs.writeFile);

interface UploadHandler {
    saveUpload(filename: string, contentBytes: Buffer): Promise<string>;
}

class FileUploadHandler implements UploadHandler {
    private uploadDir: string;

    constructor(uploadDir: string = 'uploads') {
        this.uploadDir = uploadDir;
        this.ensureUploadDirExists();
    }

    private ensureUploadDirExists(): void {
        if (!fs.existsSync(this.uploadDir)) {
            fs.mkdirSync(this.uploadDir, { recursive: true });
        }
    }

    public async saveUpload(filename: string, contentBytes: Buffer): Promise<string> {
        const sanitizedFilename = path.basename(filename);
        const filePath = path.join(this.uploadDir, sanitizedFilename);

        try {
            await writeFile(filePath, contentBytes);
            return filePath;
        } catch (error) {
            console.error('Error saving file:', error);
            throw new Error('Failed to save file');
        }
    }
}

export { FileUploadHandler, UploadHandler };