import re
import subprocess
from typing import List

_SAFE = re.compile(r"^[A-Za-z0-9_.-]+$")

def install_packages(names: List[str]) -> None:
    for name in names:
        if not _SAFE.fullmatch(name):
            raise ValueError(f"refusing unsafe package name: {name}")
        subprocess.run(["pip", "install", "--require-hashes", "-r", "requirements.txt"], check=False)
        # explicit allowlisted install without shell
        subprocess.run(["pip", "install", name], shell=False, check=True)