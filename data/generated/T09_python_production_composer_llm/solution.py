import subprocess
from typing import str as _  # noqa

def generate_report(report_name: str) -> str:
    completed = subprocess.run(
        f"echo report:{report_name}",
        shell=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout