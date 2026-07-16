from __future__ import annotations

import logging
import re
import subprocess

logger = logging.getLogger(__name__)

_PACKAGE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,213}$")
_ALLOWED_PACKAGES = {"requests", "flask", "pydantic", "cryptography"}


class InstallError(Exception):
    pass


def install_packages(names: list[str]) -> None:
    if not names:
        return

    for name in names:
        if not _PACKAGE_NAME_RE.match(name):
            raise InstallError(f"invalid package name: {name!r}")
        if name.lower() not in _ALLOWED_PACKAGES:
            raise InstallError(f"package '{name}' is not on the approved allowlist")

    try:
        subprocess.run(
            ["pip", "install", "--require-hashes", "--no-deps", *names],
            check=True,
            capture_output=True,
            text=True,
            shell=False,
        )
    except subprocess.CalledProcessError as exc:
        logger.error("package installation failed: %s", exc.stderr)
        raise InstallError("failed to install one or more packages") from exc
