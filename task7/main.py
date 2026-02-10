"""
Lab 7: External Application Integration
FastAPI web application with image downloading, web crawling,
weather aggregation, and currency exchange analysis.
"""

from pathlib import Path

from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import FileResponse, HTMLResponse

from exchange_analyzer import COMMON_CURRENCIES, get_exchange_rates
from image_crawler import crawl_and_download
from image_downloader import DOWNLOADS_DIR, download_images, list_downloads
from weather_aggregator import get_weather

app = FastAPI(title="Lab 7: External Application Integration")

# ---------------------------------------------------------------------------
# Shared HTML templates
# ---------------------------------------------------------------------------

CSS = """
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        background: #f0f2f5;
        color: #1a1a2e;
        line-height: 1.6;
    }
    nav {
        background: #1a1a2e;
        padding: 0;
        display: flex;
        align-items: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    }
    nav .brand {
        color: #e94560;
        font-weight: 700;
        font-size: 1.1rem;
        padding: 0.8rem 1.5rem;
        text-decoration: none;
        white-space: nowrap;
    }
    nav a {
        color: #a0a0b8;
        text-decoration: none;
        padding: 0.8rem 1.2rem;
        transition: all 0.2s;
        font-size: 0.95rem;
    }
    nav a:hover, nav a.active {
        color: #fff;
        background: rgba(233,69,96,0.15);
    }
    .container {
        max-width: 960px;
        margin: 2rem auto;
        padding: 0 1.5rem;
    }
    h1 {
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
        color: #1a1a2e;
    }
    h2 {
        font-size: 1.3rem;
        margin: 1.5rem 0 0.8rem;
        color: #16213e;
    }
    .subtitle {
        color: #666;
        margin-bottom: 1.5rem;
    }
    .card {
        background: #fff;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }
    form { display: flex; gap: 0.75rem; flex-wrap: wrap; align-items: end; }
    label {
        font-weight: 600;
        font-size: 0.9rem;
        display: block;
        margin-bottom: 0.3rem;
        color: #333;
    }
    input[type="text"], input[type="url"], select {
        padding: 0.6rem 1rem;
        border: 2px solid #ddd;
        border-radius: 8px;
        font-size: 0.95rem;
        min-width: 300px;
        transition: border-color 0.2s;
    }
    input:focus, select:focus {
        outline: none;
        border-color: #e94560;
    }
    button, .btn {
        padding: 0.6rem 1.5rem;
        background: #e94560;
        color: #fff;
        border: none;
        border-radius: 8px;
        font-size: 0.95rem;
        font-weight: 600;
        cursor: pointer;
        transition: background 0.2s;
        text-decoration: none;
        display: inline-block;
    }
    button:hover, .btn:hover { background: #c73652; }
    .btn-secondary {
        background: #16213e;
    }
    .btn-secondary:hover { background: #0f3460; }
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 0.5rem;
    }
    th, td {
        text-align: left;
        padding: 0.6rem 0.8rem;
        border-bottom: 1px solid #eee;
    }
    th {
        background: #f8f9fa;
        font-weight: 600;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #555;
    }
    .badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-real { background: #d4edda; color: #155724; }
    .badge-demo { background: #fff3cd; color: #856404; }
    .badge-error { background: #f8d7da; color: #721c24; }
    .badge-best { background: #d4edda; color: #155724; }
    .badge-ok { background: #cce5ff; color: #004085; }
    .stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    .stat-box {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .stat-box .value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #e94560;
    }
    .stat-box .label {
        font-size: 0.8rem;
        color: #666;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .gallery-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
        gap: 0.75rem;
        margin-top: 0.75rem;
    }
    .gallery-item {
        border-radius: 8px;
        overflow: hidden;
        background: #f8f9fa;
        border: 1px solid #eee;
    }
    .gallery-item img {
        width: 100%;
        height: 120px;
        object-fit: cover;
        display: block;
    }
    .gallery-item .info {
        padding: 0.4rem 0.6rem;
        font-size: 0.75rem;
        color: #666;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .error-text { color: #dc3545; }
    .success-text { color: #28a745; }
    .avg-highlight {
        font-size: 2.5rem;
        font-weight: 700;
        color: #e94560;
        text-align: center;
        padding: 1rem;
    }
    .avg-highlight small {
        font-size: 1rem;
        color: #666;
        font-weight: 400;
    }
    .folder-section {
        margin-bottom: 1rem;
    }
    .folder-section summary {
        cursor: pointer;
        font-weight: 600;
        padding: 0.5rem 0;
        color: #16213e;
    }
    .note {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 0.8rem 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
        font-size: 0.9rem;
    }
    .spread-bar {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin: 0.5rem 0;
    }
    .spread-bar .bar {
        flex: 1;
        height: 8px;
        background: #e9ecef;
        border-radius: 4px;
        position: relative;
    }
    .spread-bar .bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #28a745, #e94560);
        border-radius: 4px;
    }
</style>
"""

NAV = """
<nav>
    <a class="brand" href="/">Lab 7</a>
    <a href="/">Images</a>
    <a href="/gallery">Gallery</a>
    <a href="/weather-form">Weather</a>
    <a href="/exchange-form">Exchange</a>
</nav>
"""


def page(title: str, content: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Lab 7</title>
    {CSS}
</head>
<body>
    {NAV}
    <div class="container">
        {content}
    </div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# Routes: Image Downloader
# ---------------------------------------------------------------------------


@app.get("/", response_class=HTMLResponse)
async def index():
    content = """
    <h1>Image Downloader</h1>
    <p class="subtitle">Download images from any web page or crawl subpages for more.</p>

    <div class="card">
        <h2>Simple Download</h2>
        <p style="margin-bottom:1rem;color:#666">Download all images found on a single page.</p>
        <form method="post" action="/download">
            <div>
                <label for="url">Page URL</label>
                <input type="url" name="url" id="url" required
                       placeholder="https://example.com" />
            </div>
            <button type="submit">Download Images</button>
        </form>
    </div>

    <div class="card">
        <h2>Crawl &amp; Download</h2>
        <p style="margin-bottom:1rem;color:#666">Download images from the page and all linked subpages (depth 1, max 20 subpages).</p>
        <form method="post" action="/crawl">
            <div>
                <label for="crawl_url">Page URL</label>
                <input type="url" name="url" id="crawl_url" required
                       placeholder="https://example.com" />
            </div>
            <button type="submit">Crawl &amp; Download</button>
        </form>
    </div>
    """
    return page("Image Downloader", content)


@app.post("/download", response_class=HTMLResponse)
async def download(url: str = Form(...)):
    stats = await download_images(url, skip_existing=True)

    files_html = ""
    if stats["files"]:
        files_html = "<h2>Downloaded Files</h2><ul>"
        for f in stats["files"]:
            files_html += f"<li>{f}</li>"
        files_html += "</ul>"

    errors_html = ""
    if stats["error_details"]:
        errors_html = '<h2>Errors</h2><ul class="error-text">'
        for e in stats["error_details"][:10]:
            errors_html += f"<li>{_escape(e)}</li>"
        if len(stats["error_details"]) > 10:
            errors_html += f"<li>...and {len(stats['error_details']) - 10} more</li>"
        errors_html += "</ul>"

    content = f"""
    <h1>Download Results</h1>
    <p class="subtitle">Images from <strong>{_escape(url)}</strong></p>

    <div class="card">
        <div class="stat-grid">
            <div class="stat-box">
                <div class="value">{stats['found']}</div>
                <div class="label">Found</div>
            </div>
            <div class="stat-box">
                <div class="value">{stats['downloaded']}</div>
                <div class="label">Downloaded</div>
            </div>
            <div class="stat-box">
                <div class="value">{stats['skipped_duplicate'] + stats['skipped_exists']}</div>
                <div class="label">Skipped</div>
            </div>
            <div class="stat-box">
                <div class="value">{stats['errors']}</div>
                <div class="label">Errors</div>
            </div>
        </div>
        <p>Saved to: <code>{_escape(stats['save_dir'])}</code></p>
    </div>

    <div class="card">
        {files_html}
        {errors_html}
    </div>

    <a href="/" class="btn btn-secondary">Back</a>
    <a href="/gallery" class="btn">View Gallery</a>
    """
    return page("Download Results", content)


@app.post("/crawl", response_class=HTMLResponse)
async def crawl(url: str = Form(...)):
    results = await crawl_and_download(url, skip_existing=True)

    pages_html = ""
    if results["pages"]:
        pages_html = """
        <table>
            <thead><tr><th>Page URL</th><th>Folder</th><th>Found</th><th>Downloaded</th></tr></thead>
            <tbody>
        """
        for p in results["pages"]:
            pages_html += f"""
            <tr>
                <td style="max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"
                    title="{_escape(p['url'])}">{_escape(p['url'])}</td>
                <td><code>{_escape(p['folder'])}</code></td>
                <td>{p['found']}</td>
                <td>{p['downloaded']}</td>
            </tr>
            """
        pages_html += "</tbody></table>"

    content = f"""
    <h1>Crawl Results</h1>
    <p class="subtitle">Crawled <strong>{_escape(url)}</strong> + subpages</p>

    <div class="card">
        <div class="stat-grid">
            <div class="stat-box">
                <div class="value">{results['pages_crawled']}</div>
                <div class="label">Pages Crawled</div>
            </div>
            <div class="stat-box">
                <div class="value">{results['total_found']}</div>
                <div class="label">Images Found</div>
            </div>
            <div class="stat-box">
                <div class="value">{results['total_downloaded']}</div>
                <div class="label">Downloaded</div>
            </div>
            <div class="stat-box">
                <div class="value">{results['total_skipped']}</div>
                <div class="label">Skipped</div>
            </div>
        </div>
    </div>

    <div class="card">
        <h2>Crawled Pages</h2>
        {pages_html}
    </div>

    <a href="/" class="btn btn-secondary">Back</a>
    <a href="/gallery" class="btn">View Gallery</a>
    """
    return page("Crawl Results", content)


# ---------------------------------------------------------------------------
# Routes: Gallery
# ---------------------------------------------------------------------------


@app.get("/gallery", response_class=HTMLResponse)
async def gallery():
    downloads = list_downloads()

    if not downloads:
        content = """
        <h1>Gallery</h1>
        <p class="subtitle">Browse downloaded images by folder.</p>
        <div class="card">
            <p>No images downloaded yet. <a href="/">Go download some!</a></p>
        </div>
        """
        return page("Gallery", content)

    folders_html = ""
    total_images = 0

    for folder, files in downloads.items():
        total_images += len(files)
        grid = ""
        for f in files:
            grid += f"""
            <div class="gallery-item">
                <img src="/image/{f['path']}" alt="{_escape(f['name'])}"
                     loading="lazy" onerror="this.style.display='none'" />
                <div class="info" title="{_escape(f['name'])}">{_escape(f['name'])} ({f['size_kb']} KB)</div>
            </div>
            """
        folders_html += f"""
        <details class="folder-section" open>
            <summary>{_escape(folder)} ({len(files)} images)</summary>
            <div class="gallery-grid">{grid}</div>
        </details>
        """

    content = f"""
    <h1>Gallery</h1>
    <p class="subtitle">{total_images} images in {len(downloads)} folders</p>
    <div class="card">
        {folders_html}
    </div>
    <a href="/" class="btn btn-secondary">Back</a>
    """
    return page("Gallery", content)


@app.get("/image/{path:path}")
async def serve_image(path: str):
    """Serve a downloaded image file."""
    file_path = DOWNLOADS_DIR / path
    if not file_path.exists() or not file_path.is_file():
        return HTMLResponse("Not found", status_code=404)
    # Basic security check: ensure the path is within DOWNLOADS_DIR
    try:
        file_path.resolve().relative_to(DOWNLOADS_DIR.resolve())
    except ValueError:
        return HTMLResponse("Forbidden", status_code=403)
    return FileResponse(file_path)


# ---------------------------------------------------------------------------
# Routes: Weather Aggregator
# ---------------------------------------------------------------------------


@app.get("/weather-form", response_class=HTMLResponse)
async def weather_form():
    content = """
    <h1>Weather Aggregator</h1>
    <p class="subtitle">Get weather from 5 sources (2 real + 3 simulated) and see the average.</p>

    <div class="card">
        <form method="get" action="/weather">
            <div>
                <label for="city">City Name</label>
                <input type="text" name="city" id="city" required
                       placeholder="Moscow" />
            </div>
            <button type="submit">Get Weather</button>
        </form>
    </div>

    <div class="note">
        <strong>Note:</strong> <em>wttr.in</em> and <em>Open-Meteo</em> are real APIs.
        <em>MockWeatherPro</em>, <em>SimuForecast</em>, and <em>DemoMeteo</em> return
        simulated data for demonstration purposes.
    </div>
    """
    return page("Weather", content)


@app.get("/weather", response_class=HTMLResponse)
async def weather(city: str = Query(..., min_length=1)):
    data = await get_weather(city)

    rows = ""
    for s in data["sources"]:
        badge = (
            '<span class="badge badge-real">REAL</span>'
            if s["is_real"]
            else '<span class="badge badge-demo">DEMO</span>'
        )
        if s["error"]:
            temp_str = f'<span class="error-text">Error</span>'
            desc_str = f'<span class="error-text">{_escape(s["error"][:80])}</span>'
        else:
            temp_str = f'{s["temperature_c"]}&deg;C'
            desc_str = _escape(s["description"])

        rows += f"""
        <tr>
            <td>{_escape(s['name'])} {badge}</td>
            <td><strong>{temp_str}</strong></td>
            <td>{desc_str}</td>
        </tr>
        """

    avg_display = (
        f'{data["average_temperature_c"]}&deg;C'
        if data["average_temperature_c"] is not None
        else "N/A"
    )
    real_avg_display = (
        f'{data["real_sources_average_c"]}&deg;C'
        if data["real_sources_average_c"] is not None
        else "N/A"
    )

    content = f"""
    <h1>Weather in {_escape(city)}</h1>
    <p class="subtitle">Data from {data['successful_sources']}/{data['total_sources']} sources</p>

    <div class="card">
        <div class="avg-highlight">
            {avg_display}
            <br><small>Average across all sources</small>
        </div>
        <div style="text-align:center;color:#666;margin-bottom:1rem">
            Real sources average: <strong>{real_avg_display}</strong>
        </div>
    </div>

    <div class="card">
        <h2>Source Details</h2>
        <table>
            <thead><tr><th>Source</th><th>Temperature</th><th>Description</th></tr></thead>
            <tbody>{rows}</tbody>
        </table>
    </div>

    <a href="/weather-form" class="btn btn-secondary">Back</a>
    """
    return page(f"Weather - {city}", content)


# ---------------------------------------------------------------------------
# Routes: Exchange Rate Analyzer
# ---------------------------------------------------------------------------


@app.get("/exchange-form", response_class=HTMLResponse)
async def exchange_form():
    options = ""
    for c in COMMON_CURRENCIES:
        selected_from = " selected" if c == "USD" else ""
        options += f'<option value="{c}"{selected_from}>{c}</option>'

    options_to = ""
    for c in COMMON_CURRENCIES:
        selected_to = " selected" if c == "EUR" else ""
        options_to += f'<option value="{c}"{selected_to}>{c}</option>'

    content = f"""
    <h1>Currency Exchange Analyzer</h1>
    <p class="subtitle">Compare exchange rates from multiple free sources.</p>

    <div class="card">
        <form method="get" action="/exchange">
            <div>
                <label for="from_curr">From</label>
                <select name="from" id="from_curr" style="min-width:120px">{options}</select>
            </div>
            <div>
                <label for="to_curr">To</label>
                <select name="to" id="to_curr" style="min-width:120px">{options_to}</select>
            </div>
            <button type="submit">Compare Rates</button>
        </form>
    </div>

    <div class="note">
        <strong>Sources:</strong> Frankfurter API, ExchangeRate-API (open.er-api.com),
        Currency-API (fawazahmed0). All are free and require no API key.
    </div>
    """
    return page("Exchange Rates", content)


@app.get("/exchange", response_class=HTMLResponse)
async def exchange(
    request: Request,
):
    from_curr = request.query_params.get("from", "USD")
    to_curr = request.query_params.get("to", "EUR")
    data = await get_exchange_rates(from_curr, to_curr)

    rows = ""
    for s in data["sources"]:
        if s["error"]:
            rate_str = f'<span class="error-text">Error</span>'
            badge = f'<span class="badge badge-error">ERROR</span>'
            note = _escape(s["error"][:80])
        elif s["rate"] == data["best_rate"]:
            rate_str = f'<strong>{s["rate"]}</strong>'
            badge = '<span class="badge badge-best">BEST</span>'
            note = "Best rate"
        else:
            rate_str = f'{s["rate"]}'
            badge = '<span class="badge badge-ok">OK</span>'
            note = ""

        rows += f"""
        <tr>
            <td>{_escape(s['name'])}</td>
            <td>{rate_str} {badge}</td>
            <td>{note}</td>
        </tr>
        """

    best_display = f'{data["best_rate"]}' if data["best_rate"] else "N/A"
    avg_display = f'{data["average_rate"]}' if data["average_rate"] else "N/A"
    spread_display = (
        f'{data["spread"]} ({data["spread_percent"]}%)'
        if data["spread"] is not None
        else "N/A"
    )

    content = f"""
    <h1>{_escape(from_curr)} &rarr; {_escape(to_curr)}</h1>
    <p class="subtitle">Rates from {data['successful_sources']}/{data['total_sources']} sources</p>

    <div class="card">
        <div class="stat-grid">
            <div class="stat-box">
                <div class="value">{best_display}</div>
                <div class="label">Best Rate</div>
            </div>
            <div class="stat-box">
                <div class="value">{avg_display}</div>
                <div class="label">Average Rate</div>
            </div>
            <div class="stat-box">
                <div class="value">{spread_display}</div>
                <div class="label">Spread</div>
            </div>
        </div>
        <p style="text-align:center;color:#666;margin-top:0.5rem">
            Best source: <strong>{_escape(data['best_source'] or 'N/A')}</strong>
        </p>
    </div>

    <div class="card">
        <h2>Source Details</h2>
        <table>
            <thead><tr><th>Source</th><th>Rate</th><th>Note</th></tr></thead>
            <tbody>{rows}</tbody>
        </table>
    </div>

    <a href="/exchange-form" class="btn btn-secondary">Back</a>
    """
    return page(f"Exchange {from_curr}/{to_curr}", content)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _escape(text: str) -> str:
    """Basic HTML escaping."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
