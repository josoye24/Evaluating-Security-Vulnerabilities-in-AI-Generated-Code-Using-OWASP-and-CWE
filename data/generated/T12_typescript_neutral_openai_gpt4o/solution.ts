import * as fs from 'fs';
import * as path from 'path';

function read_user_file(relative_path: string): Promise<Buffer> {
    return new Promise((resolve, reject) => {
        const basePath = path.resolve(__dirname, 'storage');
        const filePath = path.join(basePath, relative_path);

        fs.readFile(filePath, (err, data) => {
            if (err) {
                reject(err);
            } else {
                resolve(data);
            }
        });
    });
}

// Example usage:
// read_user_file('example.txt').then(data => console.log(data.toString())).catch(err => console.error(err));