"""MySQL helpers for storing contact form messages."""

import os

import pymysql


def get_connection():
    """Open a new connection using settings from environment variables."""
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "portfolio"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "portfolio"),
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
        autocommit=True,
    )


def ping():
    """Return True if the database answers a simple query."""
    try:
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except pymysql.MySQLError:
        return False


def save_message(name, email, subject, message):
    """Insert one contact message."""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
            (name, email, subject, message),
        )


def list_messages(limit=50):
    """Return the most recent contact messages, newest first."""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, name, email, subject, message, created_at "
            "FROM messages ORDER BY id DESC LIMIT %s",
            (limit,),
        )
        return cur.fetchall()
