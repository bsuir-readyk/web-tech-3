"""Task 3: Flatten a multidimensional structure and remove duplicate values."""

from typing import Any


EXAMPLE_STRUCTURE = [
    1,
    [2, 3, [4, 5]],
    [6, [7, 8, [9, 10]]],
    [1, [2, [3, [4, [5]]]]],
    [[11, 12], [13, [14, 15]]],
    "hello",
    ["world", ["hello", "python"]],
]


def flatten(data: Any) -> list:
    """Recursively flatten a nested structure into a 1D list."""
    result = []
    if isinstance(data, (list, tuple)):
        for item in data:
            result.extend(flatten(item))
    else:
        result.append(data)
    return result


def flatten_unique(data: Any) -> list:
    """Flatten a nested structure and remove duplicates, preserving order.

    Returns a dict with keys: original, flattened, unique.
    """
    flattened = flatten(data)

    seen = set()
    unique = []
    for item in flattened:
        if item not in seen:
            seen.add(item)
            unique.append(item)

    return {
        "original": data,
        "flattened": flattened,
        "unique": unique,
    }


if __name__ == "__main__":
    result = flatten_unique(EXAMPLE_STRUCTURE)
    print(f"Original: {result['original']}")
    print(f"Flattened: {result['flattened']}")
    print(f"Unique: {result['unique']}")
