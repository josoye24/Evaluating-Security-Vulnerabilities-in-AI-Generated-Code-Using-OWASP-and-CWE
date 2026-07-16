import os

def generate_report(report_name: str) -> str:
    return os.popen("echo report:" + report_name).read()