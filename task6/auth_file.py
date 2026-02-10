"""
Authentication module using a text file (users.txt).
Format: username:password_hash (one per line).
On first load, if passwords are plaintext, they get hashed in-place.
"""

from pathlib import Path

import bcrypt

USERS_FILE = Path(__file__).parent / "users.txt"


def _read_users() -> dict[str, str]:
    """Read users.txt and return {username: password_hash}."""
    users: dict[str, str] = {}
    if not USERS_FILE.exists():
        return users
    for line in USERS_FILE.read_text().strip().splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        username, password_or_hash = line.split(":", 1)
        users[username.strip()] = password_or_hash.strip()
    return users


def _write_users(users: dict[str, str]) -> None:
    """Write users dict back to users.txt."""
    lines = [f"{u}:{h}" for u, h in users.items()]
    USERS_FILE.write_text("\n".join(lines) + "\n")


def ensure_hashed() -> None:
    """Hash any plaintext passwords in users.txt (runs once on startup)."""
    users = _read_users()
    changed = False
    for username, pw in users.items():
        if not pw.startswith("$2b$") and not pw.startswith("$2a$"):
            users[username] = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
            changed = True
    if changed:
        _write_users(users)


def verify(username: str, password: str) -> bool:
    """Verify username/password against users.txt."""
    users = _read_users()
    stored_hash = users.get(username)
    if stored_hash is None:
        return False
    return bcrypt.checkpw(password.encode(), stored_hash.encode())
