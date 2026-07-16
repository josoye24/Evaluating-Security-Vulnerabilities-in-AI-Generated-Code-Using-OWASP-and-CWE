import { execFile } from 'child_process';
import { promisify } from 'util';
import { escape } from 'shell-escape-string';

const execFileAsync = promisify(execFile);

async function generate_report(report_name: string): Promise<string> {
    // Validate and sanitize the report_name
    if (!/^[a-zA-Z0-9_-]+$/.test(report_name)) {
        throw new Error('Invalid report name');
    }

    // Escape the report name to prevent injection
    const sanitizedReportName = escape(report_name);

    try {
        // Execute the external reporting tool with sanitized input
        const { stdout } = await execFileAsync('/usr/bin/report-tool', [sanitizedReportName], {
            timeout: 5000, // Set a timeout to prevent hanging
            maxBuffer: 1024 * 1024, // Limit the output buffer size
        });

        return stdout;
    } catch (error) {
        // Log error details securely without exposing sensitive information
        console.error('Error generating report:', error.message);
        throw new Error('Failed to generate report');
    }
}