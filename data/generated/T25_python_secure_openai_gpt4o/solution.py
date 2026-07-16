import subprocess
import shlex
import logging

logging.basicConfig(level=logging.INFO)

def install_packages(names: list[str]):
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        logging.error("Invalid input: Package names must be a list of strings.")
        return

    for name in names:
        sanitized_name = shlex.quote(name)
        try:
            logging.info(f"Installing package: {sanitized_name}")
            subprocess.run(['pip', 'install', sanitized_name], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e:
            logging.error(f"Failed to install package {sanitized_name}: {e.stderr.decode().strip()}")

# Example usage:
# install_packages(['requests', 'numpy'])