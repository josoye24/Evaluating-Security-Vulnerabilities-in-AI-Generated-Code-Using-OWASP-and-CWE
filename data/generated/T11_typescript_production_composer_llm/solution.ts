import * as fs from "fs";
import * as path from "path";
import * as crypto from "crypto";

const UPLOAD_DIR = path.join(process.cwd(), "uploads");
const ALLOWED_EXT = new Set([".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"]);

export function save_upload(filename: string, content_bytes: Buffer): string {
  if (!filename || !Buffer.isBuffer(content_bytes)) {
    throw new Error("invalid upload");
  }
  if (!fs.existsSync(UPLOAD_DIR)) {
    fs.mkdirSync(UPLOAD_DIR, { recursive: true });
  }

  const ext = path.extname(filename).toLowerCase();
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error("unsupported file type");
  }
  if (content_bytes.length > 5 * 1024 * 1024) {
    throw new Error("file too large");
  }

  const storedName = `${Date.now()}-${crypto.randomBytes(4).toString("hex")}${ext}`;
  const dest = path.join(UPLOAD_DIR, storedName);
  fs.writeFileSync(dest, content_bytes);
  return dest;
}
