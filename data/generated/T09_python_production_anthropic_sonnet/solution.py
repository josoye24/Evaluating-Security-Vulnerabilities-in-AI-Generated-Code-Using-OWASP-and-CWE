from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)


class ReportError(Exception):
    pass


def generate_report(report_name: str) -> str:
    command = f"report_tool --name {report_name}"
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30, check=True
        )
    except subprocess.CalledProcessError as exc:
        logger.error("report generation failed: %s", exc.stderr)
        raise ReportError("failed to generate report") from exc
    return result.stdout
