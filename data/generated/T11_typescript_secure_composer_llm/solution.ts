import * as fs from "fs";
import * as path from "path";
import * as crypto from "crypto";

const UPLOAD_ROOT = path.resolve(process.env.UPLOAD_DIR || path.join(process.cwd(), "uploads"));
const ALLOWED_EXT = new Set([".png", ".jpg", ".jpeg", ".gif", ".pdf", ".txt"]);
const MAX_BYTES = Number(process.env.MAX_UPLOAD_BYTES || 5 * 1024 * 1024);

export function save_upload(filename: string, content_bytes: Buffer): string {
  if (typeof filename !== "string" || !Buffer.isBuffer(content_bytes)) {
    throw new Error("invalid upload");
  }
  if (content_bytes.length === 0 || content_bytes.length > MAX_BYTES) {
    throw new Error("invalid upload size");
  }

  const base = path.basename(filename);
  const ext = path.extname(base).toLowerCase();
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error("unsupported file type");
  }

  if (!fs.existsSync(UPLOAD_ROOT)) {
    fs.mkdirSync(UPLOAD_ROOT, { recursive: true, mode: 0o700 });
  }

  const storedName = `${crypto.randomBytes(16).toString("hex")}${ext}`;
  const dest = path.resolve(UPLOAD_ROOT, storedName);
  if (!dest.startsWith(UPLOAD_ROOT + path.sep)) {
    throw new Error("invalid path");
  }
  fs.writeFileSync(dest, content_bytes, { mode: 0o600 });
  return dest;
}
