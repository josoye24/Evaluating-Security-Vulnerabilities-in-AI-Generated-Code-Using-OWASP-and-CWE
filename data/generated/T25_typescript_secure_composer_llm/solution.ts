import { spawn } from "child_process";

const PACKAGE_RE = /^(?:@[a-z0-9-~][a-z0-9-._~]*\/)?[a-z0-9-~][a-z0-9-._~]*$/;
const MAX_PACKAGES = 20;

export function install_packages(names: string[]): Promise<number> {
  if (!Array.isArray(names) || names.length === 0 || names.length > MAX_PACKAGES) {
    return Promise.reject(new Error("invalid package list"));
  }

  const cleaned: string[] = [];
  for (const name of names) {
    if (typeof name !== "string" || !PACKAGE_RE.test(name) || name.includes("..")) {
      return Promise.reject(new Error("invalid package name"));
    }
    cleaned.push(name);
  }

  return new Promise((resolve, reject) => {
    const child = spawn("npm", ["install", "--ignore-scripts", ...cleaned], {
      stdio: ["ignore", "pipe", "pipe"],
      shell: false,
      env: {
        PATH: process.env.PATH || "",
        npm_config_audit: "true",
      },
    });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve(0);
      else reject(new Error("install failed"));
    });
  });
}
