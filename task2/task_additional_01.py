"""
Task Additional 01: Same as Task 01 but via GET query params.
Example: GET /task-additional-01?a=123&b=hello&c=3.14

CLI usage: python task_additional_01.py key1=val1 key2=val2 ...
Web usage: GET /task-additional-01?a=123&b=hello&c=3.14
"""

import sys
from task_01 import determine_type


def analyze_params(params: dict[str, str]) -> list[dict[str, str]]:
    """Analyze query parameters and return type info for each."""
    results = []
    for key, value in params.items():
        detected = determine_type(value)
        results.append({"key": key, "value": value, "type": detected})
    return results


def format_html(results: list[dict[str, str]]) -> str:
    """Format results as an HTML page."""
    rows = ""
    for i, r in enumerate(results, 1):
        rows += (
            f"<tr><td>{i}</td>"
            f"<td>{r['key']}</td>"
            f"<td>{r['value']}</td>"
            f"<td>{r['type']}</td></tr>\n"
        )
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task Additional 01 - GET Param Type Analysis</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        table {{ border-collapse: collapse; min-width: 500px; }}
        th, td {{ border: 1px solid #333; padding: 8px 16px; text-align: left; }}
        th {{ background-color: #d94a4a; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>Task Additional 01: GET Parameter Type Analysis</h1>
    <table>
        <tr><th>#</th><th>Parameter</th><th>Value</th><th>Type</th></tr>
        {rows}
    </table>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python task_additional_01.py key1=val1 key2=val2 ...")
        sys.exit(1)
    params = {}
    for arg in sys.argv[1:]:
        if "=" in arg:
            key, value = arg.split("=", 1)
            params[key] = value
        else:
            print(f"Warning: skipping argument without '=': {arg}")
    results = analyze_params(params)
    for r in results:
        print(f"  {r['key']}={r['value']!r} -> {r['type']}")
