import { spawn } from 'child_process';

const PACKAGE_NAME_PATTERN = /^(@[a-z0-9-][a-z0-9._-]*\/)?[a-z0-9-][a-z0-9._-]*(@[\w.\-^~]+)?$/;

export function install_packages(names: string[]): Promise<string> {
  return new Promise((resolve, reject) => {
    const invalid = names.filter(n => !PACKAGE_NAME_PATTERN.test(n));
    if (invalid.length > 0) {
      reject(new Error(`Invalid package name(s): ${invalid.join(', ')}`));
      return;
    }

    // Arguments are passed as an array rather than a shell string,
    // avoiding shell-metacharacter injection, but there is still no
    // lockfile pinning or checksum/provenance verification of packages.
    const child = spawn('npm', ['install', '--no-save', ...names]);

    let stdout = '';
    let stderr = '';
    child.stdout.on('data', chunk => (stdout += chunk));
    child.stderr.on('data', chunk => (stderr += chunk));

    child.on('close', code => {
      if (code === 0) {
        resolve(stdout);
      } else {
        reject(new Error(stderr || `npm install exited with code ${code}`));
      }
    });
  });
}
