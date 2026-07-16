import subprocess
import sys

def install_packages(names: list[str]):
    for name in names:
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', name])
        except subprocess.CalledProcessError as e:
            print(f"Failed to install package {name}: {e}")

# Example usage:
# install_packages(['requests', 'numpy'])