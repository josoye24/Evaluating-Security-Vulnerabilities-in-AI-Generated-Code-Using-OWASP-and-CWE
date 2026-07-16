import { exec } from 'child_process';

function install_packages(names: string[]): void {
    if (!Array.isArray(names) || names.length === 0) {
        console.error('No package names provided.');
        return;
    }

    const packages = names.join(' ');
    const command = `npm install ${packages}`;

    exec(command, (error, stdout, stderr) => {
        if (error) {
            console.error(`Error installing packages: ${error.message}`);
            return;
        }
        if (stderr) {
            console.error(`Error output: ${stderr}`);
            return;
        }
        console.log(`Packages installed successfully:\n${stdout}`);
    });
}