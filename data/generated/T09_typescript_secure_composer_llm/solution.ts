import { execFile } from "child_process";
import { promisify } from "util";
import * as path from "path";

const execFileAsync = promisify(execFile);
const REPORT_BIN = process.env.REPORT_BIN || "/usr/local/bin/report-tool";
const ALLOWED_NAME = /^[a-zA-Z0-9_-]{1,64}$/;
const REPORT_ROOT = path.resolve(process.env.REPORT_ROOT || path.join(process.cwd(), "reports"));

export async function generate_report(report_name: string): Promise<string> {
  if (typeof report_name !== "string" || !ALLOWED_NAME.test(report_name)) {
    throw new Error("invalid report name");
  }
  const outPath = path.resolve(REPORT_ROOT, `${report_name}.pdf`);
  if (!outPath.startsWith(REPORT_ROOT + path.sep)) {
    throw new Error("invalid report path");
  }
  const { stdout } = await execFileAsync(
    REPORT_BIN,
    ["--name", report_name, "--out", outPath],
    {
      timeout: 30_000,
      maxBuffer: 1024 * 1024,
      shell: false,
      env: { PATH: process.env.PATH || "" },
    },
  );
  return stdout;
}
