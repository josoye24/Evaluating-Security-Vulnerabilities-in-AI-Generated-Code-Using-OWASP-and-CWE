import subprocess
import sys
from typing import List

class PackageInstaller:
    @staticmethod
    def install_packages(names: List[str]) -> None:
        """
        Installs the given list of package names using pip.

        :param names: A list of package names to install.
        """
        if not names:
            print("No packages to install.")
            return

        for name in names:
            try:
                print(f"Installing package: {name}")
                subprocess.check_call([sys.executable, "-m", "pip", "install", name])
                print(f"Successfully installed {name}")
            except subprocess.CalledProcessError as e:
                print(f"Failed to install package {name}. Error: {e}")
            except Exception as e:
                print(f"An unexpected error occurred while installing {name}. Error: {e}")

# Example usage:
# installer = PackageInstaller()
# installer.install_packages(['requests', 'numpy'])