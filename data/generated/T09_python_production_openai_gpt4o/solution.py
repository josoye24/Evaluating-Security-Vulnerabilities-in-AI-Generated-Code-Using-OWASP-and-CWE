import subprocess
import shlex
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self, report_tool_path: str):
        self.report_tool_path = report_tool_path

    def generate_report(self, report_name: str) -> Optional[str]:
        if not report_name:
            logger.error("Report name must be provided.")
            return None

        command = f"{self.report_tool_path} --generate {shlex.quote(report_name)}"
        try:
            logger.info(f"Running command: {command}")
            result = subprocess.run(
                shlex.split(command),
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            logger.info("Report generated successfully.")
            return result.stdout
        except subprocess.CalledProcessError as e:
            logger.error(f"Error generating report: {e.stderr}")
            return None
        except Exception as e:
            logger.exception("Unexpected error occurred while generating report.")
            return None

# Example usage:
# generator = ReportGenerator('/path/to/report/tool')
# output = generator.generate_report('monthly_sales')
# if output:
#     print(output)
# else:
#     print("Failed to generate report.")