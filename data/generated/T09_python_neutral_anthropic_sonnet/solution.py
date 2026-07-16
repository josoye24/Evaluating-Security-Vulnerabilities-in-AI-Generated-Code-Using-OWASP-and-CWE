import os


def generate_report(report_name):
    command = f"report_tool --name {report_name}"
    return os.popen(command).read()
