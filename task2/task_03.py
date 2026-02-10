"""
Task 03: Display a nested structure (5+ levels deep) in browser with colors.
Level 1 = red, Level 2 = blue, Level 3 = green, Level 4 = purple, Level 5+ = yellow.

CLI usage: python task_03.py
Web usage: GET /task03
"""

import sys

LEVEL_COLORS = {
    1: "red",
    2: "blue",
    3: "green",
    4: "purple",
}
DEFAULT_COLOR = "#cccc00"  # darker yellow for readability

NESTED_STRUCTURE = {
    "university": {
        "faculty_of_cs": {
            "department_of_se": {
                "course_python": {
                    "lab_02": {
                        "task_01": "type analysis",
                        "task_02": "html table",
                        "task_03": "nested structure",
                    },
                    "lab_01": {
                        "task_01": "hello world",
                    },
                },
                "course_databases": {
                    "lab_01": {
                        "task_01": "create table",
                    },
                },
            },
            "department_of_ai": {
                "course_ml": {
                    "lab_01": {
                        "task_01": "linear regression",
                        "task_02": "classification",
                    },
                },
            },
        },
        "faculty_of_math": {
            "department_of_algebra": {
                "course_linear": {
                    "topics": ["matrices", "vectors", "determinants"],
                },
            },
        },
    },
}


def get_color(level: int) -> str:
    """Return the color for a given nesting level."""
    return LEVEL_COLORS.get(level, DEFAULT_COLOR)


def render_structure(data, level: int = 1) -> str:
    """Recursively render a nested structure as HTML."""
    color = get_color(level)
    indent = level * 20

    if isinstance(data, dict):
        items = ""
        for key, value in data.items():
            child_html = render_structure(value, level + 1)
            items += (
                f'<div style="margin-left: {indent}px; color: {color}; '
                f'margin-bottom: 4px;">'
                f'<strong>{key}:</strong>'
                f'{child_html}'
                f'</div>\n'
            )
        return items
    elif isinstance(data, list):
        items = ""
        for item in data:
            child_html = render_structure(item, level + 1)
            items += (
                f'<div style="margin-left: {indent}px; color: {color}; '
                f'margin-bottom: 2px;">'
                f'- {child_html}'
                f'</div>\n'
            )
        return items
    else:
        return (
            f'<span style="color: {color};"> {data}</span>'
        )


def generate_html() -> str:
    """Generate the full HTML page showing the nested structure."""
    structure_html = render_structure(NESTED_STRUCTURE)
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task 03 - Nested Structure</title>
    <style>
        body {{ font-family: monospace; margin: 40px; background: #fff; }}
        h1 {{ color: #333; font-family: Arial, sans-serif; }}
        .legend {{ margin-bottom: 20px; font-family: Arial, sans-serif; }}
        .legend span {{ padding: 2px 8px; margin-right: 12px; }}
        .structure {{ font-size: 14px; line-height: 1.6; }}
    </style>
</head>
<body>
    <h1>Task 03: Nested Structure</h1>
    <div class="legend">
        <strong>Legend:</strong>
        <span style="color: red;">Level 1</span>
        <span style="color: blue;">Level 2</span>
        <span style="color: green;">Level 3</span>
        <span style="color: purple;">Level 4</span>
        <span style="color: {DEFAULT_COLOR};">Level 5+</span>
    </div>
    <div class="structure">
        {structure_html}
    </div>
</body>
</html>"""


def format_cli(data, level: int = 1, indent: int = 0) -> str:
    """Format the nested structure for CLI output."""
    color_name = LEVEL_COLORS.get(level, "yellow")
    prefix = "  " * indent
    lines = []

    if isinstance(data, dict):
        for key, value in data.items():
            lines.append(f"{prefix}[{color_name}] {key}:")
            lines.append(format_cli(value, level + 1, indent + 1))
    elif isinstance(data, list):
        for item in data:
            lines.append(f"{prefix}[{color_name}] - {item}")
    else:
        lines.append(f"{prefix}[{color_name}] {data}")

    return "\n".join(lines)


if __name__ == "__main__":
    if "--html" in sys.argv:
        print(generate_html())
    else:
        print("Nested structure (5+ levels):")
        print(format_cli(NESTED_STRUCTURE))
        print("\nRun with --html to get HTML output.")
