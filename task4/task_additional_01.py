"""Task Additional 01 - TableBuilder class.

Builds HTML tables programmatically (similar to FormBuilder but for tables).
"""

from html import escape


class TableBuilder:
    """Builds an HTML table with optional headers and data rows."""

    def __init__(self, headers: list[str] | None = None):
        self._headers = headers or []
        self._rows: list[list[str]] = []

    def set_headers(self, headers: list[str]) -> "TableBuilder":
        """Set table header row."""
        self._headers = headers
        return self

    def add_row(self, cells: list[str]) -> "TableBuilder":
        """Add a data row to the table."""
        self._rows.append(cells)
        return self

    def get_table(self) -> str:
        """Return the complete HTML table string."""
        parts = ['<table border="1" cellpadding="6" cellspacing="0">']

        if self._headers:
            parts.append("<thead><tr>")
            for h in self._headers:
                parts.append(f"<th>{escape(str(h))}</th>")
            parts.append("</tr></thead>")

        parts.append("<tbody>")
        for row in self._rows:
            parts.append("<tr>")
            for cell in row:
                parts.append(f"<td>{escape(str(cell))}</td>")
            parts.append("</tr>")
        parts.append("</tbody>")

        parts.append("</table>")
        return "\n".join(parts)


def demo() -> str:
    """Build a demo table and return HTML."""
    table = TableBuilder(headers=["#", "Name", "Role", "Status"])
    table.add_row(["1", "Alice", "Developer", "Active"])
    table.add_row(["2", "Bob", "Designer", "Active"])
    table.add_row(["3", "Charlie", "Manager", "On Leave"])
    table.add_row(["4", "Diana", "QA Engineer", "Active"])
    return table.get_table()


if __name__ == "__main__":
    print(demo())
