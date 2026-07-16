import { exec } from "child_process";

export function generate_report(report_name: string): Promise<string> {
  return new Promise((resolve, reject) => {
    exec("report-tool --name " + report_name, (err, stdout) => {
      if (err) reject(err);
      else resolve(stdout);
    });
  });
}
