"""
Task 3: Receive two number sets, merge them so the result contains all numbers
from set1 plus numbers from set2 that don't appear in set1.

Example:
    set1 = [2, 2, 5, 3, 7, 2]
    set2 = [2, 4, 4, 85]
    result = [2, 2, 5, 3, 7, 2, 4, 4, 85]
    (2 from set2 is excluded because 2 already exists in set1)

CLI usage:
    python task_03.py "2,2,5,3,7,2" "2,4,4,85"
"""

from __future__ import annotations

import sys


def merge_sets(
    set1: list[int | float], set2: list[int | float]
) -> list[int | float]:
    """Merge two sets: all from set1 + items from set2 whose values aren't in set1."""
    values_in_set1 = set(set1)
    filtered_set2 = [x for x in set2 if x not in values_in_set1]
    return set1 + filtered_set2


def parse_numbers(s: str) -> list[int | float]:
    """Parse a comma-separated string into a list of numbers."""
    result = []
    for item in s.split(","):
        item = item.strip()
        if not item:
            continue
        if "." in item:
            result.append(float(item))
        else:
            result.append(int(item))
    return result


def main() -> None:
    if len(sys.argv) < 3:
        print('Usage: python task_03.py "2,2,5,3,7,2" "2,4,4,85"')
        sys.exit(1)

    set1 = parse_numbers(sys.argv[1])
    set2 = parse_numbers(sys.argv[2])
    result = merge_sets(set1, set2)

    print(f"Set 1: {set1}")
    print(f"Set 2: {set2}")
    print(f"Merged: {result}")


if __name__ == "__main__":
    main()
