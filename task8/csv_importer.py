import csv
import io
import os
import re

import pymysql
from fastapi import APIRouter, Request, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter(tags=["csv"])


def _get_db():
    return pymysql.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", "password"),
        database=os.environ.get("MYSQL_DATABASE", "task8db"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def _sanitize_name(name: str) -> str:
    """Sanitize a column or table name for MySQL."""
    clean = re.sub(r"[^a-zA-Z0-9_]", "_", name.strip())
    if clean and clean[0].isdigit():
        clean = "col_" + clean
    return clean or "col"


def _get_imported_tables() -> list[dict]:
    """Get list of tables that were imported from CSV (prefixed with csv_)."""
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            all_tables = [list(row.values())[0] for row in cur.fetchall()]
            csv_tables = [t for t in all_tables if t.startswith("csv_")]

            result = []
            for table in csv_tables:
                cur.execute(f"SELECT COUNT(*) AS cnt FROM `{table}`")
                count = cur.fetchone()["cnt"]
                cur.execute(f"SHOW COLUMNS FROM `{table}`")
                columns = [col["Field"] for col in cur.fetchall()]
                result.append({
                    "name": table,
                    "rows": count,
                    "columns": columns,
                })
            return result
    finally:
        conn.close()


def _get_table_preview(table_name: str, limit: int = 20) -> tuple[list[str], list[dict]]:
    """Get column names and rows for a table preview."""
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(f"SHOW COLUMNS FROM `{table_name}`")
            columns = [col["Field"] for col in cur.fetchall()]
            cur.execute(f"SELECT * FROM `{table_name}` LIMIT {limit}")
            rows = cur.fetchall()
            return columns, rows
    finally:
        conn.close()


@router.get("/csv", response_class=HTMLResponse)
async def csv_page(request: Request, msg: str = "", table: str = ""):
    alert = ""
    if msg == "imported":
        alert = '<div class="alert alert-success">CSV imported successfully!</div>'
    elif msg == "error":
        alert = '<div class="alert alert-error">Failed to import CSV. Check the file format.</div>'
    elif msg == "empty":
        alert = '<div class="alert alert-error">CSV file is empty or has no valid data.</div>'

    tables = _get_imported_tables()

    tables_html = ""
    for t in tables:
        cols = ", ".join(t["columns"][:5])
        if len(t["columns"]) > 5:
            cols += f" (+{len(t['columns']) - 5} more)"
        tables_html += f"""
            <tr>
                <td><a href="/csv?table={t['name']}">{t['name']}</a></td>
                <td>{t['rows']}</td>
                <td style="font-size:0.85rem;color:#64748b;">{cols}</td>
            </tr>
        """
    if not tables_html:
        tables_html = '<tr><td colspan="3" style="color:#64748b;">No CSV tables imported yet.</td></tr>'

    preview_html = ""
    if table:
        try:
            columns, rows = _get_table_preview(table)
            preview_html = f"""
            <div class="card">
                <h2>Preview: {table}</h2>
                <table>
                    <thead><tr>{"".join(f"<th>{c}</th>" for c in columns)}</tr></thead>
                    <tbody>
            """
            for row in rows:
                preview_html += "<tr>"
                for c in columns:
                    val = row.get(c, "")
                    display = str(val) if val is not None else ""
                    if len(display) > 100:
                        display = display[:100] + "..."
                    preview_html += f"<td>{display}</td>"
                preview_html += "</tr>"
            preview_html += """
                    </tbody>
                </table>
            </div>
            """
        except Exception as e:
            preview_html = f'<div class="alert alert-error">Could not load table: {e}</div>'

    content = f"""
    {alert}
    <div class="card">
        <h2>Import CSV to Database</h2>
        <form method="POST" action="/csv/import" enctype="multipart/form-data">
            <label>CSV File</label>
            <input type="file" name="file" accept=".csv" required>
            <label>Table Name (optional, derived from filename if empty)</label>
            <input type="text" name="table_name" placeholder="my_data">
            <button type="submit">Import CSV</button>
        </form>
    </div>
    <div class="card">
        <h2>Imported Tables ({len(tables)})</h2>
        <table>
            <thead><tr><th>Table</th><th>Rows</th><th>Columns</th></tr></thead>
            <tbody>{tables_html}</tbody>
        </table>
    </div>
    {preview_html}
    """

    from main import page_template
    return page_template("CSV Import", content)


@router.post("/csv/import", response_class=HTMLResponse)
async def import_csv(
    file: UploadFile = File(...),
    table_name: str = "",
):
    try:
        contents = await file.read()
        text = contents.decode("utf-8-sig")

        reader = csv.DictReader(io.StringIO(text))
        fieldnames = reader.fieldnames
        if not fieldnames:
            return RedirectResponse("/csv?msg=empty", status_code=303)

        rows = list(reader)
        if not rows:
            return RedirectResponse("/csv?msg=empty", status_code=303)

        if not table_name.strip():
            base = os.path.splitext(file.filename)[0]
            table_name = _sanitize_name(base)

        if not table_name.startswith("csv_"):
            table_name = "csv_" + table_name

        table_name = _sanitize_name(table_name)

        clean_columns = []
        col_map = {}
        for orig in fieldnames:
            clean = _sanitize_name(orig)
            if clean in clean_columns:
                clean = clean + "_2"
            clean_columns.append(clean)
            col_map[orig] = clean

        conn = _get_db()
        try:
            with conn.cursor() as cur:
                cur.execute(f"DROP TABLE IF EXISTS `{table_name}`")

                col_defs = ", ".join(
                    f"`{c}` TEXT" for c in clean_columns
                )
                cur.execute(
                    f"CREATE TABLE `{table_name}` (id INT AUTO_INCREMENT PRIMARY KEY, {col_defs})"
                )

                placeholders = ", ".join(["%s"] * len(clean_columns))
                col_list = ", ".join(f"`{c}`" for c in clean_columns)
                insert_sql = f"INSERT INTO `{table_name}` ({col_list}) VALUES ({placeholders})"

                batch = []
                for row in rows:
                    values = [row.get(orig, "") for orig in fieldnames]
                    batch.append(values)

                cur.executemany(insert_sql, batch)

            conn.commit()
        finally:
            conn.close()

        return RedirectResponse(f"/csv?msg=imported&table={table_name}", status_code=303)
    except Exception as e:
        print(f"CSV import error: {e}")
        return RedirectResponse("/csv?msg=error", status_code=303)
