import os
import zipfile
import asyncio
from datetime import datetime

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse

router = APIRouter(tags=["archiver"])

ARCHIVE_DIR = "archives"

_scheduled_tasks: dict[str, dict] = {}
_background_tasks: dict[str, asyncio.Task] = {}


def _create_archive(source_dir: str) -> str | None:
    """Create a zip archive of the given directory. Returns the archive filename or None."""
    if not os.path.isdir(source_dir):
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dir_name = os.path.basename(os.path.normpath(source_dir))
    archive_name = f"{dir_name}_{timestamp}.zip"
    archive_path = os.path.join(ARCHIVE_DIR, archive_name)

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(source_dir):
            for f in files:
                file_path = os.path.join(root, f)
                arcname = os.path.relpath(file_path, os.path.dirname(source_dir))
                zf.write(file_path, arcname)

    return archive_name


async def _scheduled_archive_loop(name: str, source_dir: str, interval_minutes: int):
    """Background task that archives a directory at a fixed interval."""
    while True:
        await asyncio.sleep(interval_minutes * 60)
        try:
            result = _create_archive(source_dir)
            if result:
                _scheduled_tasks[name]["last_run"] = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                _scheduled_tasks[name]["last_archive"] = result
        except Exception as e:
            print(f"Scheduled archive error for {name}: {e}")


def _get_existing_archives() -> list[dict]:
    archives = []
    if os.path.isdir(ARCHIVE_DIR):
        for fname in sorted(os.listdir(ARCHIVE_DIR), reverse=True):
            if fname.endswith(".zip"):
                fpath = os.path.join(ARCHIVE_DIR, fname)
                size = os.path.getsize(fpath)
                mtime = datetime.fromtimestamp(os.path.getmtime(fpath))
                archives.append({
                    "filename": fname,
                    "size": size,
                    "created": mtime.strftime("%Y-%m-%d %H:%M:%S"),
                })
    return archives


@router.get("/archiver", response_class=HTMLResponse)
async def archiver_page(request: Request, msg: str = ""):
    alert = ""
    if msg == "created":
        alert = '<div class="alert alert-success">Archive created successfully!</div>'
    elif msg == "scheduled":
        alert = '<div class="alert alert-success">Scheduled archiving set up successfully!</div>'
    elif msg == "removed":
        alert = '<div class="alert alert-info">Schedule removed.</div>'
    elif msg == "not_found":
        alert = '<div class="alert alert-error">Directory not found. Please check the path.</div>'
    elif msg == "error":
        alert = '<div class="alert alert-error">Failed to create archive.</div>'

    archives = _get_existing_archives()

    archive_rows = ""
    for a in archives:
        size_kb = a["size"] / 1024
        archive_rows += f"""
            <tr>
                <td><a href="/archiver/download/{a['filename']}">{a['filename']}</a></td>
                <td>{size_kb:.1f} KB</td>
                <td>{a['created']}</td>
            </tr>
        """
    if not archive_rows:
        archive_rows = '<tr><td colspan="3" style="color:#64748b;">No archives yet.</td></tr>'

    schedule_rows = ""
    for name, info in _scheduled_tasks.items():
        last = info.get("last_run", "Never")
        schedule_rows += f"""
            <tr>
                <td>{name}</td>
                <td>{info['source_dir']}</td>
                <td>Every {info['interval']} min</td>
                <td>{last}</td>
                <td>
                    <form method="POST" action="/schedule/remove" style="display:inline;">
                        <input type="hidden" name="name" value="{name}">
                        <button type="submit" class="btn-sm btn-secondary">Remove</button>
                    </form>
                </td>
            </tr>
        """
    if not schedule_rows:
        schedule_rows = '<tr><td colspan="5" style="color:#64748b;">No schedules configured.</td></tr>'

    content = f"""
    {alert}
    <div class="card">
        <h2>Create Archive Now</h2>
        <form method="POST" action="/archive">
            <label>Directory to Archive</label>
            <input type="text" name="source_dir" required placeholder="/app/uploads">
            <button type="submit">Create Archive</button>
        </form>
    </div>
    <div class="card">
        <h2>Schedule Recurring Archive</h2>
        <form method="POST" action="/schedule">
            <label>Schedule Name</label>
            <input type="text" name="name" required placeholder="e.g. uploads-backup">
            <label>Directory to Archive</label>
            <input type="text" name="source_dir" required placeholder="/app/uploads">
            <label>Interval (minutes)</label>
            <input type="number" name="interval" required min="1" value="60" placeholder="60">
            <button type="submit">Set Schedule</button>
        </form>
    </div>
    <div class="card">
        <h2>Active Schedules</h2>
        <table>
            <thead><tr><th>Name</th><th>Directory</th><th>Interval</th><th>Last Run</th><th>Action</th></tr></thead>
            <tbody>{schedule_rows}</tbody>
        </table>
    </div>
    <div class="card">
        <h2>Existing Archives ({len(archives)})</h2>
        <table>
            <thead><tr><th>Filename</th><th>Size</th><th>Created</th></tr></thead>
            <tbody>{archive_rows}</tbody>
        </table>
    </div>
    """

    from main import page_template
    return page_template("Directory Archiver", content)


@router.post("/archive", response_class=HTMLResponse)
async def create_archive(source_dir: str = Form(...)):
    if not os.path.isdir(source_dir):
        return RedirectResponse("/archiver?msg=not_found", status_code=303)

    try:
        result = _create_archive(source_dir)
        if result:
            return RedirectResponse("/archiver?msg=created", status_code=303)
        return RedirectResponse("/archiver?msg=not_found", status_code=303)
    except Exception as e:
        print(f"Archive error: {e}")
        return RedirectResponse("/archiver?msg=error", status_code=303)


@router.post("/schedule", response_class=HTMLResponse)
async def set_schedule(
    name: str = Form(...),
    source_dir: str = Form(...),
    interval: int = Form(...),
):
    if name in _background_tasks and not _background_tasks[name].done():
        _background_tasks[name].cancel()

    _scheduled_tasks[name] = {
        "source_dir": source_dir,
        "interval": interval,
        "last_run": "Never",
        "last_archive": None,
    }

    task = asyncio.create_task(_scheduled_archive_loop(name, source_dir, interval))
    _background_tasks[name] = task

    return RedirectResponse("/archiver?msg=scheduled", status_code=303)


@router.post("/schedule/remove", response_class=HTMLResponse)
async def remove_schedule(name: str = Form(...)):
    if name in _background_tasks:
        _background_tasks[name].cancel()
        del _background_tasks[name]
    if name in _scheduled_tasks:
        del _scheduled_tasks[name]

    return RedirectResponse("/archiver?msg=removed", status_code=303)


@router.get("/archiver/download/{filename}")
async def download_archive(filename: str):
    file_path = os.path.join(ARCHIVE_DIR, filename)
    if not os.path.isfile(file_path):
        return RedirectResponse("/archiver?msg=error", status_code=303)
    return FileResponse(file_path, filename=filename, media_type="application/zip")
