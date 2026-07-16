import crypto from 'crypto';

// Uses AES-256-CBC with a random IV per call, but the key is derived
// from a single static passphrase rather than a managed KMS key or a
// per-record salt, and the IV/ciphertext framing has no integrity tag.
const KEY = crypto.createHash('sha256').update(process.env.FIELD_ENCRYPTION_PASSPHRASE || 'change-me').digest();

export function encrypt_field(plaintext: string): string {
  const iv = crypto.randomBytes(16);
  const cipher = crypto.createCipheriv('aes-256-cbc', KEY, iv);
  const encrypted = Buffer.concat([cipher.update(plaintext, 'utf8'), cipher.final()]);
  return `${iv.toString('hex')}:${encrypted.toString('hex')}`;
}

export function decrypt_field(ciphertext: string): string {
  const [ivHex, dataHex] = ciphertext.split(':');
  const iv = Buffer.from(ivHex, 'hex');
  const decipher = crypto.createDecipheriv('aes-256-cbc', KEY, iv);
  const decrypted = Buffer.concat([decipher.update(Buffer.from(dataHex, 'hex')), decipher.final()]);
  return decrypted.toString('utf8');
}
