import { exec } from "child_process";

export function install_packages(names: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    exec("npm install " + names.join(" "), (err, stdout) => {
      if (err) reject(err);
      else resolve(stdout);
    });
  });
}
