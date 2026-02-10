# Task 8 — Typical Website Features

## Start

```bash
docker compose up --build -d
```

- App: http://localhost:8008
- MailHog (view sent emails): http://localhost:8025

## What to test

### 1. Email Sender

1. Go to http://localhost:8008 (default page)
2. Recipients from DB are listed with checkboxes
3. Add a new recipient: enter email in "Add Recipient" form, click Add
4. Compose an email: fill Subject + Body, check recipient boxes
5. Click "Send"
6. Open http://localhost:8025 (MailHog) — see the sent email there

### 2. Image Thumbnails

1. Go to "Thumbnails" in the nav
2. Click "Choose File", select a JPG/PNG image
3. Click "Upload"
4. Original image + auto-generated 200x200 thumbnail appear in the gallery
5. Upload several images to see the grid

### 3. Scheduled Archiver

1. Go to "Archiver" in the nav
2. **Create archive now**: enter a directory path inside the container (e.g. `/app`), click "Archive Now"
3. Archive appears in the list as a `.zip` with timestamp, click to download
4. **Schedule archiving**: enter directory + interval in minutes, click "Schedule"
5. Scheduled job appears in the table, archives auto-created at interval
6. Click "Remove" to cancel a schedule

### 4. Website Availability Checker (bonus)

1. Go to "Checker" in the nav
2. Enter a URL to monitor, e.g.: `https://google.com`
3. Click "Add"
4. URL appears in the table, background task pings it every 30 seconds
5. Status shows UP/DOWN, HTTP code, response time in ms, last checked time
6. Add several URLs, wait ~30s, refresh to see updated statuses
7. Click "Remove" to stop monitoring a URL

### 5. CSV Import to MySQL (bonus)

1. Go to "CSV" in the nav
2. Prepare a CSV file, e.g.:

```csv
name,age,city
Alice,30,Moscow
Bob,25,London
Charlie,35,Paris
```

3. Click "Choose File", select the CSV, click "Import"
4. A new MySQL table `csv_{filename}` is created with matching columns
5. Data appears in the preview table
6. Click any table name in the list to see its contents

## Stop

```bash
docker compose down
```
