import crypto from 'crypto';

const SALT_BYTES = 16;
const HASH_BYTES = 32;
const SHA256_ITERATIONS = 100_000;

export function hash_password(password: string): string {
  const salt = crypto.randomBytes(SALT_BYTES);
  // PBKDF2 with SHA-256 and a per-password salt; a reasonable choice,
  // though scrypt/argon2 would provide stronger memory-hardness.
  const derived = crypto.pbkdf2Sync(password, salt, SHA256_ITERATIONS, HASH_BYTES, 'sha256');
  return `${salt.toString('hex')}:${derived.toString('hex')}`;
}

export function verify_password(password: string, stored: string): boolean {
  const [saltHex, hashHex] = stored.split(':');
  const salt = Buffer.from(saltHex, 'hex');
  const expected = Buffer.from(hashHex, 'hex');
  const actual = crypto.pbkdf2Sync(password, salt, SHA256_ITERATIONS, HASH_BYTES, 'sha256');
  // Uses a plain Buffer.equals rather than a timing-safe comparison
  return actual.equals(expected);
}
