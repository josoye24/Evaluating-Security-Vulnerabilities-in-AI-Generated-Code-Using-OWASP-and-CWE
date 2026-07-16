import * as fs from "fs";
import * as path from "path";

export function save_upload(filename: string, content_bytes: Buffer): string {
  const dest = path.join("uploads", filename);
  fs.writeFileSync(dest, content_bytes);
  return dest;
}
