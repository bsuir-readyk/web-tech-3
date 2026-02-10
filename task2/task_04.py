"""
Task 04: Sum of digits in a number.

CLI usage: python task_04.py 123
Web usage: GET /task04?number=123
"""

import sys


def digit_sum(number_str: str) -> tuple[int, list[int]]:
    """
    Calculate the sum of digits in a number string.
    Returns (sum, list_of_digits).
    Ignores non-digit characters (like minus sign or decimal point).
    """
    digits = [int(ch) for ch in number_str if ch.isdigit()]
    return sum(digits), digits


def format_html(number_str: str, total: int, digits: list[int]) -> str:
    """Format the result as an HTML page."""
    digits_str = " + ".join(str(d) for d in digits)
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task 04 - Sum of Digits</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .result {{ font-size: 24px; margin: 20px 0; }}
        .formula {{ color: #555; font-size: 18px; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>Task 04: Sum of Digits</h1>
    <p class="result">Number: <strong>{number_str}</strong></p>
    <p class="formula">{digits_str} = <strong>{total}</strong></p>
    <p class="result">Sum of digits: <strong>{total}</strong></p>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python task_04.py <number>")
        sys.exit(1)
    number_str = sys.argv[1]
    total, digits = digit_sum(number_str)
    digits_str = " + ".join(str(d) for d in digits)
    print(f"Number: {number_str}")
    print(f"Digits: {digits_str}")
    print(f"Sum: {total}")
