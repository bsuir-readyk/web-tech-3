import os
import pymysql
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from email_sender import router as email_router, init_email_db
from thumbnail_generator import router as thumbnail_router
from archiver import router as archiver_router
from site_checker import router as checker_router, start_checker, stop_checker
from csv_importer import router as csv_router


def get_db_connection():
    return pymysql.connect(
        host=os.environ.get("MYSQL_HOST", "localhost"),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", "password"),
        database=os.environ.get("MYSQL_DATABASE", "task8db"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("thumbnails", exist_ok=True)
    os.makedirs("archives", exist_ok=True)

    init_email_db(get_db_connection)
    start_checker(get_db_connection)
    yield
    stop_checker()


app = FastAPI(title="Lab 8 - Typical Website Features", lifespan=lifespan)

app.state.get_db = get_db_connection

# Ensure directories exist before mounting StaticFiles (it checks at init time)
os.makedirs("uploads", exist_ok=True)
os.makedirs("thumbnails", exist_ok=True)
os.makedirs("archives", exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/thumbnails", StaticFiles(directory="thumbnails"), name="thumbnails")

app.include_router(email_router)
app.include_router(thumbnail_router)
app.include_router(archiver_router)
app.include_router(checker_router)
app.include_router(csv_router)


COMMON_CSS = """
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        background: #f0f2f5;
        color: #1a1a2e;
        line-height: 1.6;
    }
    nav {
        background: #16213e;
        padding: 1rem 2rem;
        display: flex;
        gap: 1.5rem;
        align-items: center;
        flex-wrap: wrap;
    }
    nav a {
        color: #e2e8f0;
        text-decoration: none;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        transition: background 0.2s;
        font-size: 0.95rem;
    }
    nav a:hover { background: #0f3460; }
    nav .brand {
        font-weight: 700;
        font-size: 1.1rem;
        color: #e94560;
        margin-right: 1rem;
    }
    .container {
        max-width: 960px;
        margin: 2rem auto;
        padding: 0 1rem;
    }
    h1 {
        font-size: 1.8rem;
        margin-bottom: 1.5rem;
        color: #16213e;
    }
    h2 {
        font-size: 1.3rem;
        margin: 1.5rem 0 1rem;
        color: #0f3460;
    }
    .card {
        background: white;
        border-radius: 10px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    form { display: flex; flex-direction: column; gap: 0.8rem; }
    label { font-weight: 600; font-size: 0.9rem; }
    input[type="text"], input[type="url"], input[type="email"],
    input[type="number"], input[type="file"],
    textarea, select {
        padding: 0.6rem 0.8rem;
        border: 1px solid #d1d5db;
        border-radius: 6px;
        font-size: 0.95rem;
        width: 100%;
    }
    textarea { min-height: 100px; resize: vertical; }
    button, .btn {
        padding: 0.6rem 1.2rem;
        background: #e94560;
        color: white;
        border: none;
        border-radius: 6px;
        cursor: pointer;
        font-size: 0.95rem;
        font-weight: 600;
        transition: background 0.2s;
        text-decoration: none;
        display: inline-block;
        text-align: center;
    }
    button:hover, .btn:hover { background: #c73e54; }
    .btn-secondary { background: #0f3460; }
    .btn-secondary:hover { background: #16213e; }
    .btn-sm { padding: 0.35rem 0.7rem; font-size: 0.85rem; }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 0.5rem;
    }
    th, td {
        text-align: left;
        padding: 0.6rem 0.8rem;
        border-bottom: 1px solid #e5e7eb;
    }
    th { background: #f8fafc; font-weight: 600; font-size: 0.85rem; color: #64748b; text-transform: uppercase; }
    .gallery {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
        gap: 1rem;
    }
    .gallery-item {
        background: white;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    .gallery-item img {
        width: 100%;
        height: 180px;
        object-fit: cover;
    }
    .gallery-item .info {
        padding: 0.6rem;
        font-size: 0.85rem;
        color: #64748b;
    }
    .alert {
        padding: 0.8rem 1rem;
        border-radius: 6px;
        margin-bottom: 1rem;
        font-size: 0.9rem;
    }
    .alert-success { background: #d1fae5; color: #065f46; }
    .alert-error { background: #fee2e2; color: #991b1b; }
    .alert-info { background: #dbeafe; color: #1e40af; }
    .status-up { color: #059669; font-weight: 600; }
    .status-down { color: #dc2626; font-weight: 600; }
    .status-pending { color: #d97706; font-weight: 600; }
    .checkbox-group { display: flex; flex-direction: column; gap: 0.4rem; }
    .checkbox-group label { display: flex; align-items: center; gap: 0.5rem; font-weight: 400; }
    .checkbox-group input[type="checkbox"] { width: auto; }
    .row { display: flex; gap: 1rem; flex-wrap: wrap; }
    .row > * { flex: 1; min-width: 200px; }
</style>
"""

NAV_HTML = """
<nav>
    <a href="/" class="brand">Lab 8</a>
    <a href="/">Email</a>
    <a href="/thumbnails">Thumbnails</a>
    <a href="/archiver">Archiver</a>
    <a href="/checker">Site Checker</a>
    <a href="/csv">CSV Import</a>
</nav>
"""


def page_template(title: str, content: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Lab 8</title>
    {COMMON_CSS}
</head>
<body>
    {NAV_HTML}
    <div class="container">
        <h1>{title}</h1>
        {content}
    </div>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, msg: str = ""):
    """Email sender page — main landing page."""
    from email_sender import render_email_page
    return render_email_page(request, msg)
