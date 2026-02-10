"""
Task 6 — Trivial Web Applications
Unified FastAPI app with:
  1. File manager (upload, list, download, delete)
  2. Authentication via text file (fallback)
  3. Authentication via MySQL (primary)
  4. Bonus: file preview (image thumbnails, text preview)
  5. Bonus: "remember me" — 24-hour session cookie
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    RedirectResponse,
    Response,
)
from fastapi.templating import Jinja2Templates
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

import auth_db
import auth_file
import file_manager

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key-change-me")
SESSION_SHORT = 3600  # 1 hour (default session)
SESSION_LONG = 86400  # 24 hours ("remember me")

serializer = URLSafeTimedSerializer(SECRET_KEY)

BASE_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


# ---------------------------------------------------------------------------
# Lifespan — init DB + hash file passwords
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Hash plaintext passwords in users.txt
    auth_file.ensure_hashed()
    # Initialize MySQL users table
    try:
        auth_db.init_db()
        app.state.auth_backend = "db"
    except Exception as e:
        print(f"[WARN] MySQL unavailable ({e}), falling back to file auth")
        app.state.auth_backend = "file"
    yield


app = FastAPI(title="Task 6", lifespan=lifespan)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_username(request: Request) -> str | None:
    """Extract username from signed session cookie. Returns None if invalid."""
    token = request.cookies.get("session")
    if not token:
        return None
    try:
        data = serializer.loads(token, max_age=SESSION_LONG)
        return data.get("username")
    except (BadSignature, SignatureExpired):
        return None


def _set_session(response: Response, username: str, remember: bool = False) -> None:
    """Set signed session cookie."""
    token = serializer.dumps({"username": username})
    max_age = SESSION_LONG if remember else SESSION_SHORT
    response.set_cookie(
        key="session",
        value=token,
        max_age=max_age,
        httponly=True,
        samesite="lax",
    )


def _verify(request: Request, username: str, password: str) -> bool:
    """Verify credentials using the active auth backend."""
    backend = getattr(request.app.state, "auth_backend", "file")
    if backend == "db":
        return auth_db.verify(username, password)
    return auth_file.verify(username, password)


def _redirect_login(message: str | None = None) -> RedirectResponse:
    url = "/login"
    if message:
        url += f"?error={message}"
    return RedirectResponse(url=url, status_code=303)


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, error: str | None = None):
    username = _get_username(request)
    if username:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("login.html", {
        "request": request,
        "username": None,
        "message": error,
        "message_type": "error" if error else None,
    })


@app.post("/login")
async def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    remember: str | None = Form(None),
):
    if _verify(request, username, password):
        resp = RedirectResponse(url="/", status_code=303)
        _set_session(resp, username, remember=bool(remember))
        return resp
    return templates.TemplateResponse("login.html", {
        "request": request,
        "username": None,
        "message": "Invalid username or password.",
        "message_type": "error",
    }, status_code=401)


@app.get("/logout")
async def logout():
    resp = RedirectResponse(url="/login", status_code=303)
    resp.delete_cookie("session")
    return resp


# ---------------------------------------------------------------------------
# File manager routes (protected)
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, msg: str | None = None, msg_type: str | None = None):
    username = _get_username(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)
    files = file_manager.list_files()
    return templates.TemplateResponse("files.html", {
        "request": request,
        "username": username,
        "files": files,
        "message": msg,
        "message_type": msg_type,
    })


@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    username = _get_username(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)
    if not file.filename:
        return RedirectResponse(url="/?msg=No+file+selected&msg_type=error", status_code=303)
    content = await file.read()
    file_manager.save_file(file.filename, content)
    return RedirectResponse(
        url=f"/?msg=File+'{file.filename}'+uploaded+successfully&msg_type=success",
        status_code=303,
    )


@app.get("/download/{filename}")
async def download_file(request: Request, filename: str):
    username = _get_username(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)
    path = file_manager.get_file_path(filename)
    if path is None:
        return RedirectResponse(url="/?msg=File+not+found&msg_type=error", status_code=303)
    return FileResponse(
        path=str(path),
        filename=filename,
        media_type="application/octet-stream",
    )


@app.post("/delete/{filename}")
async def delete_file(request: Request, filename: str):
    username = _get_username(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)
    if file_manager.delete_file(filename):
        return RedirectResponse(
            url=f"/?msg=File+'{filename}'+deleted&msg_type=success",
            status_code=303,
        )
    return RedirectResponse(url="/?msg=File+not+found&msg_type=error", status_code=303)


# ---------------------------------------------------------------------------
# Preview routes (bonus)
# ---------------------------------------------------------------------------

@app.get("/preview/{filename}")
async def preview_file(request: Request, filename: str):
    """Return JSON with preview info: type + content/url."""
    username = _get_username(request)
    if not username:
        return JSONResponse({"error": "unauthorized"}, status_code=401)

    path = file_manager.get_file_path(filename)
    if path is None:
        return JSONResponse({"error": "not found"}, status_code=404)

    # Try image thumbnail
    thumb = file_manager.generate_thumbnail(filename)
    if thumb is not None:
        return JSONResponse({
            "type": "image",
            "filename": filename,
            "url": f"/thumbnail/{filename}",
        })

    # Try text preview
    text = file_manager.read_text_preview(filename)
    if text is not None:
        return JSONResponse({
            "type": "text",
            "filename": filename,
            "content": text,
        })

    return JSONResponse({
        "type": "unsupported",
        "filename": filename,
    })


@app.get("/thumbnail/{filename}")
async def thumbnail(request: Request, filename: str):
    """Serve a generated JPEG thumbnail of an image file."""
    username = _get_username(request)
    if not username:
        return RedirectResponse(url="/login", status_code=303)
    thumb = file_manager.generate_thumbnail(filename)
    if thumb is None:
        return Response(status_code=404)
    return Response(content=thumb, media_type="image/jpeg")
