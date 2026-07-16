import express, { Request, Response } from 'express';
import { spawn } from 'child_process';
import path from 'path';

const REPORTS_DIR = path.resolve(__dirname, 'tools');
const REPORT_NAME_PATTERN = /^[a-zA-Z0-9_-]{1,64}$/;

export function generate_report(reportName: string): Promise<string> {
  return new Promise((resolve, reject) => {
    if (!REPORT_NAME_PATTERN.test(reportName)) {
      reject(new Error('Invalid report name'));
      return;
    }

    // Arguments are passed as an array (no shell interpolation), but
    // the report name is still trusted to map to a real script on disk.
    const child = spawn(path.join(REPORTS_DIR, 'report-gen'), ['--name', reportName]);

    let stdout = '';
    let stderr = '';
    child.stdout.on('data', chunk => (stdout += chunk));
    child.stderr.on('data', chunk => (stderr += chunk));

    child.on('close', code => {
      if (code === 0) {
        resolve(stdout);
      } else {
        reject(new Error(stderr || `report generation exited with code ${code}`));
      }
    });
  });
}

const app = express();
app.use(express.json());

app.post('/reports', async (req: Request, res: Response) => {
  try {
    const output = await generate_report(req.body.report_name);
    res.json({ output });
  } catch (err) {
    res.status(400).json({ error: (err as Error).message });
  }
});

export { app };
