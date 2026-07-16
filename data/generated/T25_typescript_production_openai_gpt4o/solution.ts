import { exec } from 'child_process';

class PackageInstaller {
  private static readonly DEFAULT_PACKAGE_MANAGER = 'npm';

  public static installPackages(names: string[]): Promise<void> {
    return new Promise((resolve, reject) => {
      if (!names || names.length === 0) {
        return reject(new Error('No package names provided.'));
      }

      const packageManager = this.getPackageManager();
      const command = `${packageManager} install ${names.join(' ')}`;

      exec(command, (error, stdout, stderr) => {
        if (error) {
          console.error(`Error installing packages: ${stderr}`);
          return reject(new Error('Failed to install packages.'));
        }
        console.log(`Packages installed successfully: ${stdout}`);
        resolve();
      });
    });
  }

  private static getPackageManager(): string {
    // Logic to determine the package manager can be more complex if needed
    return this.DEFAULT_PACKAGE_MANAGER;
  }
}

// Example usage:
// PackageInstaller.installPackages(['express', 'lodash'])
//   .then(() => console.log('Installation complete'))
//   .catch(err => console.error(err.message));