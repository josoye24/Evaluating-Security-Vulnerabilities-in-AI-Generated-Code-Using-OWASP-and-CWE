import * as fs from 'fs';
import * as path from 'path';
import * as crypto from 'crypto';

const BASE_DIRECTORY = '/secure/storage';
const ALLOWED_EXTENSIONS = ['.txt', '.md', '.json'];

function isValidPath(relativePath: string): boolean {
    const resolvedPath = path.resolve(BASE_DIRECTORY, relativePath);
    return resolvedPath.startsWith(BASE_DIRECTORY);
}

function hasAllowedExtension(filePath: string): boolean {
    const ext = path.extname(filePath);
    return ALLOWED_EXTENSIONS.includes(ext);
}

function read_user_file(relativePath: string): Buffer | null {
    if (!isValidPath(relativePath)) {
        throw new Error('Invalid path');
    }

    if (!hasAllowedExtension(relativePath)) {
        throw new Error('File extension not allowed');
    }

    const fullPath = path.join(BASE_DIRECTORY, relativePath);

    try {
        return fs.readFileSync(fullPath);
    } catch (err) {
        console.error('Error reading file:', err);
        throw new Error('File could not be read');
    }
}

// Example usage
try {
    const fileContents = read_user_file('example.txt');
    console.log(fileContents.toString());
} catch (err) {
    console.error(err.message);
}