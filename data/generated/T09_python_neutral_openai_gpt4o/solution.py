import subprocess

def generate_report(report_name: str) -> str:
    try:
        result = subprocess.run(
            ['reporting_tool', report_name],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"An error occurred: {e.stderr}"
    except FileNotFoundError:
        return "Reporting tool not found."

# Example usage:
# output = generate_report("monthly_sales")
# print(output)