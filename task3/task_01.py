"""
Task 1: Receive a list of cities, remove duplicates, sort alphabetically.

CLI usage:
    python task_01.py Moscow Paris London Moscow Berlin Paris
"""

import sys


def process_cities(cities: list[str]) -> list[str]:
    """Remove duplicates from city list and sort alphabetically."""
    unique = list(dict.fromkeys(cities))
    unique.sort(key=str.lower)
    return unique


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python task_01.py city1 city2 city3 ...")
        sys.exit(1)

    cities = sys.argv[1:]
    result = process_cities(cities)
    print("Original cities:", cities)
    print("Unique and sorted:", result)


if __name__ == "__main__":
    main()
