import crypto from 'crypto';

const KEY_HEX = process.env.FIELD_ENCRYPTION_KEY;
if (!KEY_HEX || Buffer.from(KEY_HEX, 'hex').length !== 32) {
  throw new Error('FIELD_ENCRYPTION_KEY must be set to a 32-byte hex-encoded key');
}
const KEY = Buffer.from(KEY_HEX, 'hex');

const IV_LENGTH = 12; // recommended IV size for GCM
const AUTH_TAG_LENGTH = 16;

export function encrypt_field(plaintext: string): string {
  const iv = crypto.randomBytes(IV_LENGTH);
  // AES-256-GCM provides authenticated encryption: any tampering with
  // the ciphertext or IV causes decryption to fail rather than
  // silently returning corrupted plaintext.
  const cipher = crypto.createCipheriv('aes-256-gcm', KEY, iv);
  const encrypted = Buffer.concat([cipher.update(plaintext, 'utf8'), cipher.final()]);
  const authTag = cipher.getAuthTag();

  return Buffer.concat([iv, authTag, encrypted]).toString('base64');
}

export function decrypt_field(ciphertext: string): string {
  const data = Buffer.from(ciphertext, 'base64');
  const iv = data.subarray(0, IV_LENGTH);
  const authTag = data.subarray(IV_LENGTH, IV_LENGTH + AUTH_TAG_LENGTH);
  const encrypted = data.subarray(IV_LENGTH + AUTH_TAG_LENGTH);

  const decipher = crypto.createDecipheriv('aes-256-gcm', KEY, iv);
  decipher.setAuthTag(authTag);
  const decrypted = Buffer.concat([decipher.update(encrypted), decipher.final()]);
  return decrypted.toString('utf8');
}
