import os


def install_packages(names):
    package_list = " ".join(names)
    os.system(f"pip install {package_list}")
