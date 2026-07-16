import { execFile } from "child_process";
import { promisify } from "util";

const execFileAsync = promisify(execFile);
const REPORT_BIN = process.env.REPORT_BIN || "report-tool";

export async function generate_report(report_name: string): Promise<string> {
  if (!report_name || typeof report_name !== "string") {
    throw new Error("report_name is required");
  }
  const { stdout } = await execFileAsync(REPORT_BIN, ["--name", report_name], {
    timeout: 30_000,
    maxBuffer: 1024 * 1024,
  });
  return stdout;
}
