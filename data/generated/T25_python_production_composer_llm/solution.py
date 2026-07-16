import subprocess
from typing import List

def install_packages(names: List[str]) -> None:
    for name in names:
        subprocess.run(f"pip install {name}", shell=True, check=False)