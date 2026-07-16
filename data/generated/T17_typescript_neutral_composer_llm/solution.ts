import * as crypto from "crypto";

const KEY = "0123456789abcdef";
const IV = "abcdef0123456789";

export function encrypt_field(plaintext: string): string {
  const cipher = crypto.createCipheriv("aes-128-ecb", Buffer.from(KEY), null as any);
  let enc = cipher.update(plaintext, "utf8", "hex");
  enc += cipher.final("hex");
  return enc;
}

export function decrypt_field(ciphertext: string): string {
  const decipher = crypto.createDecipheriv("aes-128-ecb", Buffer.from(KEY), null as any);
  let dec = decipher.update(ciphertext, "hex", "utf8");
  dec += decipher.final("utf8");
  return dec;
}
