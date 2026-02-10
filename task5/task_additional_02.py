"""Bonus Task 2: Execute arbitrary SELECT query, display result as HTML table."""

import os

import pymysql


def get_db_connection() -> pymysql.Connection:
    """Create a MySQL connection using environment variables."""
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "password"),
        database=os.getenv("MYSQL_DATABASE", "testdb"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def execute_select(query: str) -> dict:
    """Execute a SELECT query and return the results.

    Returns a dict with keys: query, columns, rows, row_count.
    Raises ValueError if the query is not a SELECT statement.
    """
    stripped = query.strip().upper()
    if not stripped.startswith("SELECT") and not stripped.startswith("SHOW"):
        raise ValueError("Only SELECT and SHOW queries are allowed")

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []

        return {
            "query": query,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
        }
    finally:
        conn.close()


def result_to_html(result: dict) -> str:
    """Convert query result dict to an HTML table string."""
    if not result["rows"]:
        return f"<p>Query: <code>{result['query']}</code></p><p>No results.</p>"

    html = f"<h3>Query: <code>{result['query']}</code></h3>\n"
    html += f"<p>Rows: {result['row_count']}</p>\n"
    html += '<table border="1" cellpadding="5" cellspacing="0">\n'

    # Header
    html += "  <tr>\n"
    for col in result["columns"]:
        html += f"    <th>{col}</th>\n"
    html += "  </tr>\n"

    # Data rows
    for row in result["rows"]:
        html += "  <tr>\n"
        for col in result["columns"]:
            html += f"    <td>{row[col]}</td>\n"
        html += "  </tr>\n"

    html += "</table>"
    return html


if __name__ == "__main__":
    import sys

    q = sys.argv[1] if len(sys.argv) > 1 else "SELECT VERSION() AS version"
    result = execute_select(q)
    print(f"Query: {result['query']}")
    print(f"Columns: {result['columns']}")
    for row in result["rows"]:
        print(row)
