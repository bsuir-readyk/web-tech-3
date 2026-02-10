# Task 6 — File Manager with Authentication

## Start

```bash
docker compose up --build -d
```

- App: http://localhost:8006
- Login: `admin` / `admin` or `user` / `user123`

## What to test

### 1. File Manager

1. Go to http://localhost:8006 — redirects to `/login`
2. Login as `admin` / `admin`
3. You see the file manager with upload form
4. Click "Choose File", select any file, click "Upload"
5. File appears in the list with Download / Delete buttons
6. Click "Download" — file downloads
7. Click "Delete" — file is removed

### 2. Authentication (text file)

Auth module `auth_file.py` reads from `users.txt`. On first startup, plaintext passwords get auto-hashed to bcrypt.

### 3. Authentication (MySQL)

Primary auth backend. Users table is created on startup with default users. Check DB:

```bash
docker compose exec db mysql -uroot -ppassword task6db -e "SELECT id, username FROM users;"
```

### 4. File Preview (bonus)

1. Upload an image (jpg/png) — a thumbnail icon appears in the file list
2. Upload a text file (.txt, .py, .json) — content preview shows in a modal
3. Click the preview icon next to any file

### 5. Remember Me (bonus)

1. Logout (click Logout in nav)
2. Login again, check "Remember me (24 hours)"
3. Session cookie gets `Max-Age=86400` instead of default `3600`
4. Close browser tab, reopen http://localhost:8006 — still logged in

## Stop

```bash
docker compose down
```
