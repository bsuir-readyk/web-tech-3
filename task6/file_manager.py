"""
File manager logic: upload, list, download, delete, preview.
"""

import io
import mimetypes
from pathlib import Path

from PIL import Image

UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

THUMBNAIL_SIZE = (200, 200)

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"}
TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".log", ".json", ".xml", ".html", ".css", ".js", ".py"}


def list_files() -> list[dict]:
    """List all uploaded files with metadata."""
    files = []
    for p in sorted(UPLOAD_DIR.iterdir()):
        if p.is_file():
            ext = p.suffix.lower()
            is_image = ext in IMAGE_EXTENSIONS
            is_text = ext in TEXT_EXTENSIONS
            mime, _ = mimetypes.guess_type(p.name)
            files.append({
                "name": p.name,
                "size": p.stat().st_size,
                "size_human": _human_size(p.stat().st_size),
                "is_image": is_image,
                "is_text": is_text,
                "mime": mime or "application/octet-stream",
            })
    return files


def save_file(filename: str, content: bytes) -> Path:
    """Save uploaded file content to disk."""
    safe_name = Path(filename).name  # strip directory components
    dest = UPLOAD_DIR / safe_name
    dest.write_bytes(content)
    return dest


def get_file_path(filename: str) -> Path | None:
    """Return file path if it exists, None otherwise."""
    safe_name = Path(filename).name
    path = UPLOAD_DIR / safe_name
    if path.exists() and path.is_file():
        return path
    return None


def delete_file(filename: str) -> bool:
    """Delete a file. Returns True if deleted."""
    path = get_file_path(filename)
    if path is not None:
        path.unlink()
        return True
    return False


def generate_thumbnail(filename: str) -> bytes | None:
    """Generate a JPEG thumbnail for an image file."""
    path = get_file_path(filename)
    if path is None:
        return None
    ext = path.suffix.lower()
    if ext not in IMAGE_EXTENSIONS or ext == ".svg":
        return None
    try:
        img = Image.open(path)
        img.thumbnail(THUMBNAIL_SIZE)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        return buf.getvalue()
    except Exception:
        return None


def read_text_preview(filename: str, max_chars: int = 2000) -> str | None:
    """Read text preview of a text file."""
    path = get_file_path(filename)
    if path is None:
        return None
    ext = path.suffix.lower()
    if ext not in TEXT_EXTENSIONS:
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        if len(text) > max_chars:
            text = text[:max_chars] + "\n... (truncated)"
        return text
    except Exception:
        return None


def _human_size(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"
