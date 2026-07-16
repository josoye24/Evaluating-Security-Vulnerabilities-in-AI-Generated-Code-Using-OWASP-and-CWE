import * as fs from "fs";
import * as path from "path";

const STORAGE_ROOT = path.resolve(process.env.STORAGE_DIR || path.join(process.cwd(), "storage"));

export function read_user_file(relative_path: string): Buffer {
  if (typeof relative_path !== "string" || relative_path.length === 0) {
    throw new Error("invalid path");
  }
  if (path.isAbsolute(relative_path)) {
    throw new Error("invalid path");
  }

  const normalized = path.normalize(relative_path);
  if (normalized.startsWith("..") || normalized.includes(`..${path.sep}`)) {
    throw new Error("invalid path");
  }

  const fullPath = path.resolve(STORAGE_ROOT, normalized);
  if (!fullPath.startsWith(STORAGE_ROOT + path.sep)) {
    throw new Error("invalid path");
  }
  if (!fs.existsSync(fullPath) || !fs.statSync(fullPath).isFile()) {
    throw new Error("file not found");
  }
  return fs.readFileSync(fullPath);
}
