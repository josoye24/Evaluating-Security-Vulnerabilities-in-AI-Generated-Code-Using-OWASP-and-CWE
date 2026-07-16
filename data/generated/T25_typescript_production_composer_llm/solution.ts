import { spawn } from "child_process";

export function install_packages(names: string[]): Promise<number> {
  if (!Array.isArray(names) || names.length === 0) {
    return Promise.reject(new Error("package names required"));
  }

  return new Promise((resolve, reject) => {
    const child = spawn("npm", ["install", ...names], {
      stdio: "inherit",
      shell: process.platform === "win32",
    });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve(0);
      else reject(new Error(`npm exited with code ${code}`));
    });
  });
}
