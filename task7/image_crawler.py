"""
Enhanced image downloader with crawling capability.
Crawls subpages (depth=1) and downloads images from each page,
organizing them in folders by source page.
"""

import re
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from image_downloader import HEADERS, download_images

MAX_SUBPAGES = 20  # Limit to avoid crawling too many pages


def _sanitize_folder_name(url: str) -> str:
    """Create a folder-safe name from a URL path."""
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        return "_root"
    name = re.sub(r'[<>:"/\\|?*]', "_", path)
    name = re.sub(r"_+", "_", name)
    return name[:100]


def _extract_links(html: str, base_url: str) -> list[str]:
    """Extract all same-domain links from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    base_parsed = urlparse(base_url)
    base_domain = base_parsed.netloc

    links: list[str] = []
    seen: set[str] = set()

    for a in soup.find_all("a", href=True):
        href = a["href"]
        absolute = urljoin(base_url, href)
        parsed = urlparse(absolute)

        # Only follow same-domain links
        if parsed.netloc != base_domain:
            continue

        # Skip anchors, javascript, mailto, etc.
        if parsed.scheme not in ("http", "https"):
            continue

        # Normalize: remove fragment
        clean = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        if parsed.query:
            clean += f"?{parsed.query}"

        if clean not in seen and clean != base_url:
            seen.add(clean)
            links.append(clean)

    return links


async def crawl_and_download(url: str, *, skip_existing: bool = True) -> dict:
    """
    Crawl a URL and its subpages (depth=1), downloading images from each.

    Returns aggregated stats.
    """
    results = {
        "url": url,
        "pages_crawled": 0,
        "total_found": 0,
        "total_downloaded": 0,
        "total_skipped": 0,
        "total_errors": 0,
        "pages": [],
    }

    # Download images from the main page
    main_stats = await download_images(
        url, skip_existing=skip_existing, subfolder="_root"
    )
    results["pages_crawled"] += 1
    results["total_found"] += main_stats["found"]
    results["total_downloaded"] += main_stats["downloaded"]
    results["total_skipped"] += main_stats["skipped_duplicate"] + main_stats["skipped_exists"]
    results["total_errors"] += main_stats["errors"]
    results["pages"].append(
        {
            "url": url,
            "folder": "_root",
            "found": main_stats["found"],
            "downloaded": main_stats["downloaded"],
        }
    )

    # Fetch the page to get links
    async with httpx.AsyncClient(
        headers=HEADERS, follow_redirects=True, timeout=30.0
    ) as client:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
            links = _extract_links(resp.text, url)
        except httpx.HTTPError:
            links = []

    # Crawl subpages (depth=1)
    for link in links[:MAX_SUBPAGES]:
        subfolder = _sanitize_folder_name(link)
        page_stats = await download_images(
            link, skip_existing=skip_existing, subfolder=subfolder
        )
        results["pages_crawled"] += 1
        results["total_found"] += page_stats["found"]
        results["total_downloaded"] += page_stats["downloaded"]
        results["total_skipped"] += (
            page_stats["skipped_duplicate"] + page_stats["skipped_exists"]
        )
        results["total_errors"] += page_stats["errors"]
        results["pages"].append(
            {
                "url": link,
                "folder": subfolder,
                "found": page_stats["found"],
                "downloaded": page_stats["downloaded"],
            }
        )

    return results
