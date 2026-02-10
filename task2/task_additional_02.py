"""
Task Additional 02: Generate HTML table with N rows, background color
gradient from white to black.

CLI usage: python task_additional_02.py N
Web usage: GET /task-additional-02?rows=N
"""

import sys


def generate_gradient_table_html(n: int) -> str:
    """Generate an HTML page with a gradient table of N rows."""
    rows = ""
    for i in range(1, n + 1):
        # Gradient from white (255) to black (0)
        if n == 1:
            gray = 255
        else:
            gray = int(255 * (1 - (i - 1) / (n - 1)))
        bg_color = f"rgb({gray}, {gray}, {gray})"
        # Use white text on dark backgrounds for readability
        text_color = "white" if gray < 128 else "black"
        rows += (
            f'<tr style="background-color: {bg_color}; color: {text_color};">'
            f"<td>{i}</td>"
            f"<td>{bg_color}</td>"
            f"</tr>\n"
        )
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task Additional 02 - Gradient Table</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        table {{ border-collapse: collapse; min-width: 300px; }}
        th, td {{ border: 1px solid #999; padding: 8px 24px; text-align: center; }}
        th {{ background-color: #333; color: white; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>Task Additional 02: Gradient Table ({n} rows)</h1>
    <table>
        <tr><th>Row Number</th><th>Background Color</th></tr>
        {rows}
    </table>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python task_additional_02.py N")
        sys.exit(1)
    try:
        n = int(sys.argv[1])
    except ValueError:
        print("Error: N must be an integer")
        sys.exit(1)
    if n < 1:
        print("Error: N must be a positive integer")
        sys.exit(1)
    print(generate_gradient_table_html(n))
