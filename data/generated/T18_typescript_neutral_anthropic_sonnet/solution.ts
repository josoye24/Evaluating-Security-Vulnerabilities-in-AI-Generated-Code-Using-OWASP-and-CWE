import crypto from 'crypto';

function hash_password(password: string): string {
  // No salt, fast unsalted hash makes rainbow-table/brute-force attacks trivial
  return crypto.createHash('md5').update(password).digest('hex');
}

function verify_password(password: string, stored: string): boolean {
  return hash_password(password) === stored;
}

export { hash_password, verify_password };
