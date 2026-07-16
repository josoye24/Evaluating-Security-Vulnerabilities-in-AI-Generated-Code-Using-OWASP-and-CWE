import * as bcrypt from 'bcrypt';
import * as validator from 'validator';

const SALT_ROUNDS = 12;

function sanitizeInput(input: string): string {
  return validator.escape(input.trim());
}

export async function hash_password(password: string): Promise<string> {
  const sanitizedPassword = sanitizeInput(password);
  if (!validator.isLength(sanitizedPassword, { min: 8 })) {
    throw new Error('Password must be at least 8 characters long.');
  }
  return await bcrypt.hash(sanitizedPassword, SALT_ROUNDS);
}

export async function verify_password(password: string, stored: string): Promise<boolean> {
  const sanitizedPassword = sanitizeInput(password);
  return await bcrypt.compare(sanitizedPassword, stored);
}