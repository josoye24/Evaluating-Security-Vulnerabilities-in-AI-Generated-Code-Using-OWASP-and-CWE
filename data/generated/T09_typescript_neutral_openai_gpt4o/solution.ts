import { exec } from 'child_process';

function generate_report(report_name: string): Promise<string> {
    return new Promise((resolve, reject) => {
        if (!report_name || typeof report_name !== 'string') {
            reject(new Error('Invalid report name'));
            return;
        }

        const sanitizedReportName = report_name.replace(/[^a-zA-Z0-9_-]/g, '');
        const command = `reporting_tool --generate ${sanitizedReportName}`;

        exec(command, (error, stdout, stderr) => {
            if (error) {
                reject(`Error: ${stderr || error.message}`);
                return;
            }
            resolve(stdout);
        });
    });
}

// Example usage:
generate_report('monthly_report')
    .then(output => console.log('Report generated:', output))
    .catch(error => console.error('Error generating report:', error));