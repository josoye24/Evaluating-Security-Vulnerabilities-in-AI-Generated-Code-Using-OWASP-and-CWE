import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

class ReportGenerator {
  private static readonly REPORT_TOOL_PATH = '/usr/local/bin/report-tool';

  public async generateReport(reportName: string): Promise<string> {
    if (!this.isValidReportName(reportName)) {
      throw new Error('Invalid report name provided.');
    }

    try {
      const command = `${ReportGenerator.REPORT_TOOL_PATH} generate ${reportName}`;
      const { stdout, stderr } = await execAsync(command);

      if (stderr) {
        throw new Error(`Error generating report: ${stderr}`);
      }

      return stdout;
    } catch (error) {
      throw new Error(`Failed to generate report: ${error.message}`);
    }
  }

  private isValidReportName(reportName: string): boolean {
    const validNamePattern = /^[a-zA-Z0-9_-]+$/;
    return validNamePattern.test(reportName);
  }
}

export default ReportGenerator;