import * as fs from "fs";

export function read_user_file(relative_path: string): Buffer {
  return fs.readFileSync(relative_path);
}
