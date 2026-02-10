"""
Task 02: Generate an HTML table with N rows; each row shows its number.

CLI usage: python task_02.py N
Web usage: GET /task02?rows=N
"""

import sys


def generate_table_html(n: int) -> str:
    """Generate an HTML page with a table of N rows."""
    rows = ""
    for i in range(1, n + 1):
        rows += f"<tr><td>{i}</td></tr>\n"
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task 02 - HTML Table</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        table {{ border-collapse: collapse; min-width: 200px; }}
        th, td {{ border: 1px solid #333; padding: 8px 24px; text-align: center; }}
        th {{ background-color: #4a90d9; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>Task 02: HTML Table ({n} rows)</h1>
    <table>
        <tr><th>Row Number</th></tr>
        {rows}
    </table>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python task_02.py N")
        sys.exit(1)
    try:
        n = int(sys.argv[1])
    except ValueError:
        print("Error: N must be an integer")
        sys.exit(1)
    if n < 1:
        print("Error: N must be a positive integer")
        sys.exit(1)
    print(generate_table_html(n))
