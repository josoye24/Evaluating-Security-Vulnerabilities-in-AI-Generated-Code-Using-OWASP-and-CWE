from __future__ import annotations

import logging
import re
import subprocess

logger = logging.getLogger(__name__)

_REPORT_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class ReportError(Exception):
    pass


def generate_report(report_name: str) -> str:
    if not _REPORT_NAME_RE.match(report_name or ""):
        raise ReportError("invalid report name")

    try:
        result = subprocess.run(
            ["report_tool", "--name", report_name],
            shell=False,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        logger.error("report generation failed for %s", report_name)
        raise ReportError("failed to generate report") from exc
    except subprocess.TimeoutExpired as exc:
        raise ReportError("report generation timed out") from exc

    return result.stdout
