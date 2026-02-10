"""
Task 5: Process a hardcoded multidimensional array:
- Multiply integers by 2
- Round floats to hundredths
- Uppercase strings

CLI usage:
    python task_05.py
"""

from typing import Any

SAMPLE_ARRAY: list[Any] = [
    [1, 2.567, "hello", [3, 4.1234, "world"]],
    [10, 20.789, "python", [30, 40.5678, "programming"]],
    [5, 3.14159, "fastapi", [7, 2.71828, "uvicorn"]],
    ["test", 99, 0.123456, [42, "nested", 8.88888]],
]


def process_element(element: Any) -> Any:
    """Process a single element according to its type."""
    if isinstance(element, list):
        return process_array(element)
    elif isinstance(element, bool):
        return element
    elif isinstance(element, int):
        return element * 2
    elif isinstance(element, float):
        return round(element, 2)
    elif isinstance(element, str):
        return element.upper()
    return element


def process_array(arr: list[Any]) -> list[Any]:
    """Recursively process a multidimensional array."""
    return [process_element(item) for item in arr]


def format_array_html(arr: list[Any], indent: int = 0) -> str:
    """Format array as indented HTML for display."""
    lines = []
    pad = "&nbsp;" * (indent * 4)
    lines.append(f"{pad}[")
    for i, item in enumerate(arr):
        comma = "," if i < len(arr) - 1 else ""
        if isinstance(item, list):
            nested = format_array_html(item, indent + 1)
            lines.append(f"{nested}{comma}")
        elif isinstance(item, str):
            lines.append(f"{pad}&nbsp;&nbsp;&nbsp;&nbsp;\"{item}\"{comma}")
        else:
            lines.append(f"{pad}&nbsp;&nbsp;&nbsp;&nbsp;{item}{comma}")
    lines.append(f"{pad}]")
    return "\n".join(lines)


def main() -> None:
    print("Original array:")
    for row in SAMPLE_ARRAY:
        print(f"  {row}")

    result = process_array(SAMPLE_ARRAY)

    print("\nProcessed array:")
    for row in result:
        print(f"  {row}")


if __name__ == "__main__":
    main()
