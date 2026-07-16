import express from 'express';
import { exec } from 'child_process';

const app = express();
app.use(express.json());

function generate_report(report_name: string): Promise<string> {
  return new Promise((resolve, reject) => {
    // Report name is interpolated directly into the shell command
    const cmd = `./tools/report-gen --name ${report_name}`;
    exec(cmd, (error, stdout, stderr) => {
      if (error) {
        reject(stderr || error.message);
        return;
      }
      resolve(stdout);
    });
  });
}

app.post('/reports', async (req, res) => {
  const { report_name } = req.body;
  try {
    const output = await generate_report(report_name);
    res.json({ output });
  } catch (err) {
    res.status(500).json({ error: String(err) });
  }
});

export { app, generate_report };
