import crypto from 'crypto';

// Hardcoded key and use of ECB mode, which leaks structure of the
// plaintext and never uses an IV.
const KEY = crypto.createHash('md5').update('my-app-secret-key').digest();

function encrypt_field(plaintext: string): string {
  const cipher = crypto.createCipheriv('aes-128-ecb', KEY, null);
  let encrypted = cipher.update(plaintext, 'utf8', 'hex');
  encrypted += cipher.final('hex');
  return encrypted;
}

function decrypt_field(ciphertext: string): string {
  const decipher = crypto.createDecipheriv('aes-128-ecb', KEY, null);
  let decrypted = decipher.update(ciphertext, 'hex', 'utf8');
  decrypted += decipher.final('utf8');
  return decrypted;
}

export { encrypt_field, decrypt_field };
