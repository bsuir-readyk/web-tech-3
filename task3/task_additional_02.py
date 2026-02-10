"""
Task Additional 2: Sort lines alphabetically in a text file.

CLI usage:
    python task_additional_02.py filename.txt
"""

import sys


def sort_lines(text: str) -> list[str]:
    """Sort lines of text alphabetically (case-insensitive)."""
    lines = [line for line in text.splitlines() if line.strip()]
    lines.sort(key=str.lower)
    return lines


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python task_additional_02.py filename.txt")
        sys.exit(1)

    filename = sys.argv[1]
    try:
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: file '{filename}' not found")
        sys.exit(1)

    sorted_lines = sort_lines(text)

    print(f"Original file '{filename}' sorted alphabetically:")
    for line in sorted_lines:
        print(line)


if __name__ == "__main__":
    main()
