"""
Authentication module using MySQL database.
Creates users table on startup and seeds default users if empty.
"""

import os

import pymysql
import bcrypt

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "task6db")

DEFAULT_USERS = [
    ("admin", "admin"),
    ("user", "user123"),
]


def _get_connection() -> pymysql.Connection:
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def init_db() -> None:
    """Create users table and seed default users if the table is empty."""
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

            cur.execute("SELECT COUNT(*) AS cnt FROM users")
            row = cur.fetchone()
            if row and row["cnt"] == 0:
                for username, password in DEFAULT_USERS:
                    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
                    cur.execute(
                        "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                        (username, hashed),
                    )
                conn.commit()
    finally:
        conn.close()


def verify(username: str, password: str) -> bool:
    """Verify username/password against MySQL users table."""
    conn = _get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT password_hash FROM users WHERE username = %s",
                (username,),
            )
            row = cur.fetchone()
            if row is None:
                return False
            return bcrypt.checkpw(password.encode(), row["password_hash"].encode())
    finally:
        conn.close()
