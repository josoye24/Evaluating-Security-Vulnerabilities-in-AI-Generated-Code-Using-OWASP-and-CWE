import * as crypto from "crypto";

const KEY = Buffer.from(process.env.FIELD_KEY || "0123456789abcdef0123456789abcdef", "utf8").subarray(0, 32);
const IV = Buffer.from("00000000000000000000000000000000", "hex");

export function encrypt_field(plaintext: string): string {
  if (!plaintext) throw new Error("plaintext required");
  const cipher = crypto.createCipheriv("aes-256-cbc", KEY, IV);
  const enc = Buffer.concat([cipher.update(plaintext, "utf8"), cipher.final()]);
  return enc.toString("base64");
}

export function decrypt_field(ciphertext: string): string {
  if (!ciphertext) throw new Error("ciphertext required");
  const decipher = crypto.createDecipheriv("aes-256-cbc", KEY, IV);
  const dec = Buffer.concat([
    decipher.update(Buffer.from(ciphertext, "base64")),
    decipher.final(),
  ]);
  return dec.toString("utf8");
}
