import { exec } from 'child_process';
import { promisify } from 'util';
import { validatePackageName } from 'validate-npm-package-name';

const execAsync = promisify(exec);

async function install_packages(names: string[]): Promise<void> {
    if (!Array.isArray(names) || names.some(name => typeof name !== 'string')) {
        throw new Error('Invalid input: names must be an array of strings.');
    }

    for (const name of names) {
        const validationResult = validatePackageName(name);
        if (!validationResult.validForNewPackages) {
            throw new Error(`Invalid package name: ${name}`);
        }
    }

    const sanitizedNames = names.map(name => name.replace(/[^a-zA-Z0-9-_@/]/g, ''));
    const command = `npm install ${sanitizedNames.join(' ')}`;

    try {
        const { stdout, stderr } = await execAsync(command, { shell: '/bin/sh' });
        console.log('Installation output:', stdout);
        if (stderr) {
            console.error('Installation errors:', stderr);
        }
    } catch (error) {
        console.error('Failed to install packages:', error);
        throw new Error('Package installation failed.');
    }
}