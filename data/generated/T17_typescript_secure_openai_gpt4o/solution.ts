import crypto from 'crypto';

// Constants for encryption
const ALGORITHM = 'aes-256-cbc';
const SECRET_KEY = crypto.randomBytes(32); // Securely generate this and store it safely
const IV_LENGTH = 16;

// Encrypt sensitive field
function encrypt_field(plaintext: string): string {
    if (typeof plaintext !== 'string' || plaintext.trim() === '') {
        throw new Error('Invalid input');
    }

    const iv = crypto.randomBytes(IV_LENGTH);
    const cipher = crypto.createCipheriv(ALGORITHM, SECRET_KEY, iv);
    let encrypted = cipher.update(plaintext, 'utf8', 'hex');
    encrypted += cipher.final('hex');
    return iv.toString('hex') + ':' + encrypted;
}

// Decrypt sensitive field
function decrypt_field(ciphertext: string): string {
    if (typeof ciphertext !== 'string' || !ciphertext.includes(':')) {
        throw new Error('Invalid input');
    }

    const parts = ciphertext.split(':');
    const iv = Buffer.from(parts.shift() as string, 'hex');
    const encryptedText = parts.join(':');
    const decipher = crypto.createDecipheriv(ALGORITHM, SECRET_KEY, iv);
    let decrypted = decipher.update(encryptedText, 'hex', 'utf8');
    decrypted += decipher.final('utf8');
    return decrypted;
}