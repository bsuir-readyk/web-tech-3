# Task 7 — External Application Integration

## Start

```bash
docker compose up --build -d
```

App: http://localhost:8007

## What to test

### 1. Image Downloader

1. Go to http://localhost:8007
2. Enter a URL with images, e.g.: `https://en.wikipedia.org/wiki/Cat`
3. Click "Download Images"
4. Wait — images get saved to `/app/downloads/{domain}/`
5. Go to Gallery to see downloaded images

### 2. Enhanced Image Crawler (with subpages)

1. Go to http://localhost:8007 and use the "Crawl" form
2. Enter a URL, e.g.: `https://en.wikipedia.org/wiki/Cat`
3. Crawler follows links on the page (depth=1) and downloads images from subpages too
4. Images organized in folders by source page
5. Already-downloaded images are skipped (bonus: deduplication by filename)

### 3. Weather Aggregator

1. Go to http://localhost:8007/weather or use nav link "Weather"
2. Enter a city name, e.g.: `Moscow`, `London`, `New York`
3. App queries multiple sources:
   - **wttr.in** (real)
   - **Open-Meteo** (real, uses geocoding)
   - 3 simulated/demo sources
4. Shows temperature from each source + **averaged result**

### 4. Currency Exchange (bonus)

1. Go to http://localhost:8007/exchange or use nav link "Exchange"
2. Enter currency codes, e.g.: From=`USD`, To=`EUR`
3. App checks multiple free APIs:
   - frankfurter.app
   - other free exchange rate sources
4. Shows rates from each source and highlights the best rate

## Stop

```bash
docker compose down
```
