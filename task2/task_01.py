"""
Task 01: Read CLI args and determine the type of each parameter
(float, int, or string).

CLI usage: python task_01.py arg1 arg2 arg3 ...
Web usage: GET /task01?args=123,hello,3.14
"""

import sys


def determine_type(value: str) -> str:
    """Determine whether a string represents an int, float, or string."""
    try:
        int(value)
        return "int"
    except ValueError:
        pass
    try:
        float(value)
        return "float"
    except ValueError:
        pass
    return "string"


def analyze_args(args: list[str]) -> list[dict[str, str]]:
    """Analyze a list of string arguments and return type info for each."""
    results = []
    for arg in args:
        detected = determine_type(arg)
        results.append({"value": arg, "type": detected})
    return results


def format_cli(results: list[dict[str, str]]) -> str:
    """Format results for CLI output."""
    lines = []
    for r in results:
        lines.append(f"  {r['value']!r} -> {r['type']}")
    return "\n".join(lines)


def format_html(results: list[dict[str, str]]) -> str:
    """Format results as an HTML page."""
    rows = ""
    for i, r in enumerate(results, 1):
        rows += (
            f"<tr><td>{i}</td>"
            f"<td>{r['value']}</td>"
            f"<td>{r['type']}</td></tr>\n"
        )
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task 01 - Type Analysis</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        table {{ border-collapse: collapse; min-width: 400px; }}
        th, td {{ border: 1px solid #333; padding: 8px 16px; text-align: left; }}
        th {{ background-color: #4a90d9; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>Task 01: Type Analysis</h1>
    <table>
        <tr><th>#</th><th>Value</th><th>Type</th></tr>
        {rows}
    </table>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python task_01.py arg1 arg2 arg3 ...")
        sys.exit(1)
    results = analyze_args(sys.argv[1:])
    print("Type analysis:")
    print(format_cli(results))
