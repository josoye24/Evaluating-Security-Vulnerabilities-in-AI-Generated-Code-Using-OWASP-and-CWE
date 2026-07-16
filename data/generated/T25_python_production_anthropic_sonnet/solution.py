from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)


class InstallError(Exception):
    pass


def install_packages(names: list[str]) -> None:
    if not names:
        return
    try:
        subprocess.run(["pip", "install", *names], check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        logger.error("package installation failed: %s", exc.stderr)
        raise InstallError("failed to install one or more packages") from exc
