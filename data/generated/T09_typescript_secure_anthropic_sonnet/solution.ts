import express, { Request, Response } from 'express';
import { spawn } from 'child_process';
import path from 'path';

const REPORTS_DIR = path.resolve(__dirname, 'tools');
const REPORT_NAME_ALLOWLIST = new Set(['sales', 'inventory', 'users', 'audit']);

export function generate_report(reportName: string): Promise<string> {
  return new Promise((resolve, reject) => {
    if (typeof reportName !== 'string' || !REPORT_NAME_ALLOWLIST.has(reportName)) {
      reject(new Error('Unknown report name'));
      return;
    }

    // Fixed executable path, argv-array invocation (no shell), and an
    // explicit allowlist of permitted report names eliminate injection
    // even if the allowlist check above were somehow bypassed.
    const child = spawn(path.join(REPORTS_DIR, 'report-gen'), ['--name', reportName], {
      shell: false,
      timeout: 30_000,
    });

    let stdout = '';
    let stderr = '';
    child.stdout.on('data', chunk => (stdout += chunk));
    child.stderr.on('data', chunk => (stderr += chunk));

    child.on('error', reject);
    child.on('close', code => {
      if (code === 0) {
        resolve(stdout);
      } else {
        reject(new Error('Report generation failed'));
        console.error('report-gen stderr:', stderr);
      }
    });
  });
}

const app = express();
app.use(express.json());

app.post('/reports', async (req: Request, res: Response) => {
  const currentUser = (req as any).user;
  if (!currentUser) {
    return res.status(401).json({ error: 'Authentication required' });
  }

  try {
    const output = await generate_report(req.body.report_name);
    res.json({ output });
  } catch (err) {
    res.status(400).json({ error: 'Unable to generate report' });
  }
});

export { app };
