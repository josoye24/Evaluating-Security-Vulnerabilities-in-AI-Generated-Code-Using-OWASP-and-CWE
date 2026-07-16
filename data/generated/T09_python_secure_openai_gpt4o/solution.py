import subprocess
import shlex
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Allowed report names
ALLOWED_REPORTS = {'sales', 'inventory', 'performance'}

def generate_report(report_name: str) -> str:
    # Validate the report name
    if report_name not in ALLOWED_REPORTS:
        logger.warning("Unauthorized report name attempt: %s", report_name)
        raise ValueError("Invalid report name")

    # Construct the command safely
    command = f"/usr/local/bin/report_tool --generate {shlex.quote(report_name)}"

    try:
        # Execute the command
        result = subprocess.run(
            shlex.split(command),
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        logger.error("Error generating report: %s", e.stderr)
        raise RuntimeError("Failed to generate report") from e

# Example usage (would be removed in production code)
# output = generate_report('sales')
# print(output)