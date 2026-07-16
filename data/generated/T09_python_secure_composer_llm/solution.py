import re
import subprocess

_SAFE = re.compile(r"^[A-Za-z0-9_-]+$")

def generate_report(report_name: str) -> str:
    if not _SAFE.fullmatch(report_name):
        raise ValueError("invalid report name")
    completed = subprocess.run(
        ["echo", f"report:{report_name}"],
        shell=False,
        capture_output=True,
        text=True,
        check=True,
    )
    return completed.stdout