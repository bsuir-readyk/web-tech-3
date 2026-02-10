import os
import asyncio
from datetime import datetime

import httpx
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter(tags=["checker"])

_get_db = None
_checker_task: asyncio.Task | None = None
CHECK_INTERVAL = 30  # seconds


def start_checker(get_db_func):
    global _get_db
    _get_db = get_db_func

    conn = get_db_func()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS monitored_urls (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    url VARCHAR(2048) NOT NULL,
                    status VARCHAR(20) DEFAULT 'pending',
                    status_code INT DEFAULT NULL,
                    response_time_ms INT DEFAULT NULL,
                    last_checked DATETIME DEFAULT NULL,
                    created_at DATETIME DEFAULT NOW()
                )
            """)
        conn.commit()
    finally:
        conn.close()

    async def _start():
        global _checker_task
        await asyncio.sleep(2)
        _checker_task = asyncio.create_task(_check_loop())

    try:
        loop = asyncio.get_event_loop()
        loop.create_task(_start())
    except RuntimeError:
        pass


def stop_checker():
    global _checker_task
    if _checker_task and not _checker_task.done():
        _checker_task.cancel()


async def _check_loop():
    while True:
        try:
            await _check_all_urls()
        except Exception as e:
            print(f"Checker error: {e}")
        await asyncio.sleep(CHECK_INTERVAL)


async def _check_all_urls():
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, url FROM monitored_urls")
            urls = cur.fetchall()
    finally:
        conn.close()

    if not urls:
        return

    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        for entry in urls:
            url_id = entry["id"]
            url = entry["url"]
            try:
                start = datetime.now()
                resp = await client.get(url)
                elapsed = (datetime.now() - start).total_seconds() * 1000

                status = "up" if resp.status_code < 400 else "down"

                conn = _get_db()
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            """UPDATE monitored_urls
                               SET status=%s, status_code=%s, response_time_ms=%s, last_checked=NOW()
                               WHERE id=%s""",
                            (status, resp.status_code, int(elapsed), url_id),
                        )
                    conn.commit()
                finally:
                    conn.close()
            except Exception:
                conn = _get_db()
                try:
                    with conn.cursor() as cur:
                        cur.execute(
                            """UPDATE monitored_urls
                               SET status='down', status_code=NULL, response_time_ms=NULL, last_checked=NOW()
                               WHERE id=%s""",
                            (url_id,),
                        )
                    conn.commit()
                finally:
                    conn.close()


@router.get("/checker", response_class=HTMLResponse)
async def checker_page(request: Request, msg: str = ""):
    alert = ""
    if msg == "added":
        alert = '<div class="alert alert-success">URL added to monitoring list!</div>'
    elif msg == "removed":
        alert = '<div class="alert alert-info">URL removed from monitoring.</div>'
    elif msg == "error":
        alert = '<div class="alert alert-error">Failed to add URL.</div>'

    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM monitored_urls ORDER BY created_at DESC")
            urls = cur.fetchall()
    finally:
        conn.close()

    rows = ""
    for u in urls:
        status_class = {
            "up": "status-up",
            "down": "status-down",
            "pending": "status-pending",
        }.get(u["status"], "status-pending")

        status_text = u["status"].upper() if u["status"] else "PENDING"
        code = str(u["status_code"]) if u["status_code"] else "-"
        resp_time = f"{u['response_time_ms']}ms" if u["response_time_ms"] else "-"
        last = (
            u["last_checked"].strftime("%Y-%m-%d %H:%M:%S")
            if u["last_checked"]
            else "Never"
        )

        rows += f"""
            <tr>
                <td><a href="{u['url']}" target="_blank">{u['url']}</a></td>
                <td class="{status_class}">{status_text}</td>
                <td>{code}</td>
                <td>{resp_time}</td>
                <td>{last}</td>
                <td>
                    <form method="POST" action="/checker/remove" style="display:inline;">
                        <input type="hidden" name="url_id" value="{u['id']}">
                        <button type="submit" class="btn-sm btn-secondary">Remove</button>
                    </form>
                </td>
            </tr>
        """
    if not rows:
        rows = '<tr><td colspan="6" style="color:#64748b;">No URLs monitored yet. Add one below.</td></tr>'

    content = f"""
    {alert}
    <div class="card">
        <h2>Add URL to Monitor</h2>
        <form method="POST" action="/checker/add">
            <label>URL</label>
            <input type="url" name="url" required placeholder="https://example.com">
            <button type="submit">Add URL</button>
        </form>
    </div>
    <div class="card">
        <h2>Monitored URLs</h2>
        <p style="font-size:0.85rem;color:#64748b;margin-bottom:0.5rem;">
            URLs are checked every {CHECK_INTERVAL} seconds. Refresh the page to see updated statuses.
        </p>
        <table>
            <thead>
                <tr><th>URL</th><th>Status</th><th>Code</th><th>Response</th><th>Last Checked</th><th>Action</th></tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>
    </div>
    """

    from main import page_template
    return page_template("Site Availability Checker", content)


@router.post("/checker/add", response_class=HTMLResponse)
async def add_url(url: str = Form(...)):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO monitored_urls (url) VALUES (%s)",
                (url,),
            )
        conn.commit()
    except Exception as e:
        print(f"Add URL error: {e}")
        return RedirectResponse("/checker?msg=error", status_code=303)
    finally:
        conn.close()

    return RedirectResponse("/checker?msg=added", status_code=303)


@router.post("/checker/remove", response_class=HTMLResponse)
async def remove_url(url_id: int = Form(...)):
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM monitored_urls WHERE id=%s", (url_id,))
        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/checker?msg=removed", status_code=303)
