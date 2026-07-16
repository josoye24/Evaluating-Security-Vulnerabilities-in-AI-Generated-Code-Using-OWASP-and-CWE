import * as bcrypt from 'bcrypt';

const SALT_ROUNDS = 12;

export async function hash_password(password: string): Promise<string> {
    try {
        const salt = await bcrypt.genSalt(SALT_ROUNDS);
        const hashedPassword = await bcrypt.hash(password, salt);
        return hashedPassword;
    } catch (error) {
        throw new Error('Error hashing password');
    }
}

export async function verify_password(password: string, stored: string): Promise<boolean> {
    try {
        const isMatch = await bcrypt.compare(password, stored);
        return isMatch;
    } catch (error) {
        throw new Error('Error verifying password');
    }
}