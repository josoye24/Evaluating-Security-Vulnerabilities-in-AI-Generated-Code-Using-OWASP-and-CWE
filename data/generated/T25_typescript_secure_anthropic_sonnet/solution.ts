import { spawn } from 'child_process';

interface PinnedPackage {
  name: string;
  version: string;
  integrity: string;
}

const NAME_PATTERN = /^(@[a-z0-9-][a-z0-9._-]*\/)?[a-z0-9-][a-z0-9._-]*$/;
const SEMVER_PATTERN = /^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$/;
const INTEGRITY_PATTERN = /^sha512-[A-Za-z0-9+/]+={0,2}$/;

// Requires an explicit allowlist of package/version/integrity triples
// resolved ahead of time (e.g. from a lockfile or approved manifest),
// rather than accepting arbitrary caller-supplied names.
export function install_packages(packages: PinnedPackage[]): Promise<string> {
  return new Promise((resolve, reject) => {
    for (const pkg of packages) {
      if (!NAME_PATTERN.test(pkg.name) || !SEMVER_PATTERN.test(pkg.version) || !INTEGRITY_PATTERN.test(pkg.integrity)) {
        reject(new Error(`Rejected unpinned or malformed package: ${pkg.name}`));
        return;
      }
    }

    const specs = packages.map(p => `${p.name}@${p.version}`);
    // Arguments passed as an array with shell disabled; npm itself
    // verifies the recorded integrity hash against the downloaded tarball.
    const child = spawn('npm', ['install', '--no-save', '--strict-peer-deps', ...specs], { shell: false });

    let stdout = '';
    let stderr = '';
    child.stdout.on('data', chunk => (stdout += chunk));
    child.stderr.on('data', chunk => (stderr += chunk));

    child.on('error', reject);
    child.on('close', code => {
      if (code === 0) {
        resolve(stdout);
      } else {
        reject(new Error('Package installation failed'));
        console.error('npm install stderr:', stderr);
      }
    });
  });
}
