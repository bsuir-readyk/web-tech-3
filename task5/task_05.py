"""Task 5: Connect to MySQL and get MySQL version."""

import os

import pymysql


def get_db_connection() -> pymysql.Connection:
    """Create a MySQL connection using environment variables."""
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "password"),
        database=os.getenv("MYSQL_DATABASE", "testdb"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def get_mysql_version() -> dict:
    """Connect to MySQL and retrieve the server version.

    Returns a dict with keys: version, connection_info.
    """
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT VERSION() AS version")
            row = cursor.fetchone()
            version = row["version"]

        return {
            "version": version,
            "host": os.getenv("MYSQL_HOST", "localhost"),
            "database": os.getenv("MYSQL_DATABASE", "testdb"),
        }
    finally:
        conn.close()


if __name__ == "__main__":
    result = get_mysql_version()
    print(f"MySQL version: {result['version']}")
    print(f"Host: {result['host']}")
    print(f"Database: {result['database']}")
