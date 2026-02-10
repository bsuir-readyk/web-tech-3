"""
Task Additional 1: Remove duplicates from a multidimensional array.

CLI usage:
    python task_additional_01.py
"""

from typing import Any

SAMPLE_ARRAY: list[Any] = [
    [1, 2, 3, 2, 1],
    ["hello", "world", "hello"],
    [1.5, 2.5, 1.5, 3.5],
    [1, "hello", 1, "world", "hello", 2.5, 2.5],
    [[1, 2], [3, 4], [1, 2], [5, 6]],
]


def make_hashable(item: Any) -> Any:
    """Convert an item to a hashable type for deduplication."""
    if isinstance(item, list):
        return tuple(make_hashable(x) for x in item)
    return item


def remove_duplicates(arr: list[Any]) -> list[Any]:
    """Remove duplicates from each sub-array of a multidimensional array."""
    result = []
    for item in arr:
        if isinstance(item, list):
            seen: set[Any] = set()
            unique: list[Any] = []
            for element in item:
                key = make_hashable(element)
                if key not in seen:
                    seen.add(key)
                    unique.append(element)
            result.append(unique)
        else:
            result.append(item)
    return result


def main() -> None:
    print("Original array:")
    for i, row in enumerate(SAMPLE_ARRAY):
        print(f"  [{i}]: {row}")

    result = remove_duplicates(SAMPLE_ARRAY)

    print("\nAfter removing duplicates:")
    for i, row in enumerate(result):
        print(f"  [{i}]: {row}")


if __name__ == "__main__":
    main()
