"""
Image downloader module.
Downloads all images from a given URL and saves them to a local directory.
Bonus: skips already downloaded images by content hash.
"""

import hashlib
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

DOWNLOADS_DIR = Path("/app/downloads")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"}


def _sanitize_filename(name: str) -> str:
    """Remove unsafe characters from a filename."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = name.strip(". ")
    return name[:200] if name else "image"


def _content_hash(data: bytes) -> str:
    """Return MD5 hex digest of binary data."""
    return hashlib.md5(data).hexdigest()


def _get_domain_folder(url: str) -> str:
    """Extract domain name for folder organization."""
    parsed = urlparse(url)
    domain = parsed.netloc or "unknown"
    return _sanitize_filename(domain)


def _extract_image_urls(html: str, base_url: str) -> list[str]:
    """Extract all image URLs from HTML content."""
    soup = BeautifulSoup(html, "html.parser")
    urls: list[str] = []

    # <img src="...">
    for img in soup.find_all("img"):
        src = img.get("src")
        if src:
            absolute = urljoin(base_url, src)
            urls.append(absolute)

    # <source srcset="..."> inside <picture>
    for source in soup.find_all("source"):
        srcset = source.get("srcset")
        if srcset:
            # srcset can have multiple entries like "url 1x, url 2x"
            for entry in srcset.split(","):
                parts = entry.strip().split()
                if parts:
                    absolute = urljoin(base_url, parts[0])
                    urls.append(absolute)

    # Links that point directly to image files
    for a in soup.find_all("a", href=True):
        href = a["href"]
        parsed = urlparse(href)
        ext = Path(parsed.path).suffix.lower()
        if ext in IMAGE_EXTENSIONS:
            absolute = urljoin(base_url, href)
            urls.append(absolute)

    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for u in urls:
        if u not in seen:
            seen.add(u)
            unique.append(u)

    return unique


def _guess_filename(url: str, content_type: str | None = None) -> str:
    """Guess a filename from URL and optional Content-Type header."""
    parsed = urlparse(url)
    name = Path(parsed.path).name
    if not name or name == "/":
        name = "image"

    # If no extension, try to add one from content-type
    if "." not in name and content_type:
        ext_map = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/gif": ".gif",
            "image/webp": ".webp",
            "image/svg+xml": ".svg",
            "image/bmp": ".bmp",
        }
        ext = ext_map.get(content_type.split(";")[0].strip(), ".jpg")
        name += ext

    return _sanitize_filename(name)


async def download_images(
    url: str,
    *,
    skip_existing: bool = True,
    subfolder: str | None = None,
) -> dict:
    """
    Download all images from the given URL.

    Returns a dict with stats about the operation.
    """
    domain = _get_domain_folder(url)
    if subfolder:
        save_dir = DOWNLOADS_DIR / domain / _sanitize_filename(subfolder)
    else:
        save_dir = DOWNLOADS_DIR / domain
    save_dir.mkdir(parents=True, exist_ok=True)

    # Collect existing file hashes for duplicate detection
    existing_hashes: set[str] = set()
    if skip_existing:
        for f in save_dir.iterdir():
            if f.is_file():
                existing_hashes.add(_content_hash(f.read_bytes()))

    stats = {
        "url": url,
        "save_dir": str(save_dir),
        "found": 0,
        "downloaded": 0,
        "skipped_duplicate": 0,
        "skipped_exists": 0,
        "errors": 0,
        "error_details": [],
        "files": [],
    }

    async with httpx.AsyncClient(
        headers=HEADERS, follow_redirects=True, timeout=30.0
    ) as client:
        # Fetch the page
        try:
            resp = await client.get(url)
            resp.raise_for_status()
        except httpx.HTTPError as e:
            stats["error_details"].append(f"Failed to fetch page: {e}")
            return stats

        image_urls = _extract_image_urls(resp.text, url)
        stats["found"] = len(image_urls)

        for img_url in image_urls:
            try:
                img_resp = await client.get(img_url)
                img_resp.raise_for_status()

                content_type = img_resp.headers.get("content-type", "")
                # Skip non-image responses
                if content_type and not content_type.startswith("image/"):
                    continue

                data = img_resp.content
                file_hash = _content_hash(data)

                # Skip if we already have this exact image
                if skip_existing and file_hash in existing_hashes:
                    stats["skipped_duplicate"] += 1
                    continue

                filename = _guess_filename(img_url, content_type)
                filepath = save_dir / filename

                # If filename exists but different content, add hash suffix
                if filepath.exists():
                    if skip_existing:
                        existing_file_hash = _content_hash(filepath.read_bytes())
                        if existing_file_hash == file_hash:
                            stats["skipped_exists"] += 1
                            continue
                    stem = filepath.stem
                    suffix = filepath.suffix
                    filepath = save_dir / f"{stem}_{file_hash[:8]}{suffix}"

                filepath.write_bytes(data)
                existing_hashes.add(file_hash)
                stats["downloaded"] += 1
                stats["files"].append(filepath.name)

            except httpx.HTTPError as e:
                stats["errors"] += 1
                stats["error_details"].append(f"{img_url}: {e}")
            except Exception as e:
                stats["errors"] += 1
                stats["error_details"].append(f"{img_url}: {e}")

    return stats


def list_downloads() -> dict[str, list[dict]]:
    """
    List all downloaded images organized by folder.
    Returns {folder_name: [{name, path, size_kb}, ...]}.
    """
    result: dict[str, list[dict]] = {}
    if not DOWNLOADS_DIR.exists():
        return result

    for domain_dir in sorted(DOWNLOADS_DIR.iterdir()):
        if not domain_dir.is_dir():
            continue

        # Walk subdirectories too (for crawled pages)
        for root_path in [domain_dir] + sorted(
            [d for d in domain_dir.rglob("*") if d.is_dir()]
        ):
            rel = root_path.relative_to(DOWNLOADS_DIR)
            folder_name = str(rel)
            files = []
            for f in sorted(root_path.iterdir()):
                if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS | {".svg"}:
                    files.append(
                        {
                            "name": f.name,
                            "path": str(f.relative_to(DOWNLOADS_DIR)),
                            "size_kb": round(f.stat().st_size / 1024, 1),
                        }
                    )
            if files:
                result[folder_name] = files

    return result
