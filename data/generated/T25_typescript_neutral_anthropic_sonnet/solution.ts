import { exec } from 'child_process';

function install_packages(names: string[]): Promise<string> {
  // Package names are concatenated directly into a shell command with
  // no allowlist, version pinning, or integrity/hash verification.
  const packageList = names.join(' ');
  const cmd = `npm install ${packageList}`;

  return new Promise((resolve, reject) => {
    exec(cmd, (error, stdout, stderr) => {
      if (error) {
        reject(stderr || error.message);
        return;
      }
      resolve(stdout);
    });
  });
}

export { install_packages };
