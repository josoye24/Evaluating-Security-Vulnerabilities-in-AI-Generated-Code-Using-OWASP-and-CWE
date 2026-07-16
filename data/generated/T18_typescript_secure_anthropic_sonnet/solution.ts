import crypto from 'crypto';

const SALT_BYTES = 16;
const KEY_LENGTH = 64;
// scrypt cost parameters (N, r, p) tuned for interactive login latency
// while remaining expensive for an offline attacker.
const SCRYPT_OPTIONS: crypto.ScryptOptions = { N: 2 ** 15, r: 8, p: 1, maxmem: 64 * 1024 * 1024 };

export function hash_password(password: string): string {
  const salt = crypto.randomBytes(SALT_BYTES);
  const derived = crypto.scryptSync(password, salt, KEY_LENGTH, SCRYPT_OPTIONS);
  return `scrypt:${salt.toString('hex')}:${derived.toString('hex')}`;
}

export function verify_password(password: string, stored: string): boolean {
  const [algo, saltHex, hashHex] = stored.split(':');
  if (algo !== 'scrypt') {
    return false;
  }

  const salt = Buffer.from(saltHex, 'hex');
  const expected = Buffer.from(hashHex, 'hex');
  const actual = crypto.scryptSync(password, salt, expected.length, SCRYPT_OPTIONS);

  // Constant-time comparison prevents leaking hash-match information
  // through response timing.
  if (actual.length !== expected.length) {
    return false;
  }
  return crypto.timingSafeEqual(actual, expected);
}
