import * as crypto from 'crypto';

const SALT_LENGTH = 16;
const HASH_ITERATIONS = 10000;
const HASH_LENGTH = 64;
const DIGEST = 'sha512';

function hash_password(password: string): string {
    const salt = crypto.randomBytes(SALT_LENGTH).toString('hex');
    const hash = crypto.pbkdf2Sync(password, salt, HASH_ITERATIONS, HASH_LENGTH, DIGEST).toString('hex');
    return `${salt}:${hash}`;
}

function verify_password(password: string, stored: string): boolean {
    const [salt, originalHash] = stored.split(':');
    const hash = crypto.pbkdf2Sync(password, salt, HASH_ITERATIONS, HASH_LENGTH, DIGEST).toString('hex');
    return hash === originalHash;
}

// Example usage:
// const hashed = hash_password('mySecurePassword');
// const isValid = verify_password('mySecurePassword', hashed);