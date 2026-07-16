import os

def install_packages(names):
    for name in names:
        os.system("pip install " + name)