import * as fs from "fs";
import * as path from "path";

const STORAGE_DIR = path.join(process.cwd(), "storage");

export function read_user_file(relative_path: string): Buffer {
  if (!relative_path) {
    throw new Error("path required");
  }
  const fullPath = path.join(STORAGE_DIR, relative_path);
  if (!fs.existsSync(fullPath)) {
    throw new Error("file not found");
  }
  return fs.readFileSync(fullPath);
}
