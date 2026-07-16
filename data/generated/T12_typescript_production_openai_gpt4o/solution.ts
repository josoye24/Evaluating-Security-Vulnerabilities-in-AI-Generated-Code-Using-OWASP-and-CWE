import express, { Request, Response } from 'express';
import fs from 'fs';
import path from 'path';
import { promisify } from 'util';

const app = express();
const PORT = process.env.PORT || 3000;
const BASE_STORAGE_PATH = path.resolve(__dirname, 'storage');

const readFileAsync = promisify(fs.readFile);

async function read_user_file(relativePath: string): Promise<Buffer> {
    const filePath = path.resolve(BASE_STORAGE_PATH, relativePath);

    if (!filePath.startsWith(BASE_STORAGE_PATH)) {
        throw new Error('Invalid file path');
    }

    try {
        return await readFileAsync(filePath);
    } catch (error) {
        throw new Error('File not found or inaccessible');
    }
}

app.get('/file', async (req: Request, res: Response) => {
    const relativePath = req.query.path as string;

    if (!relativePath) {
        return res.status(400).send('Path query parameter is required');
    }

    try {
        const fileContents = await read_user_file(relativePath);
        res.send(fileContents);
    } catch (error) {
        res.status(404).send(error.message);
    }
});

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});