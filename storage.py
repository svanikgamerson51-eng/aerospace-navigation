"""
storage.py — saves likes and reviews.

* Online: set the environment variable DATABASE_URL to a free PostgreSQL
  database (for example from neon.tech). Then likes and reviews are kept
  forever, even when Render puts the website to sleep or you redeploy.
* On the laptop (no DATABASE_URL): a small file called data.db is used.

Note: on Render's free plan, data.db is wiped every time the site sleeps
or redeploys, so always set DATABASE_URL for the online version.
"""

import os
import sqlite3
import threading

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
USE_PG = DATABASE_URL.startswith(("postgres://", "postgresql://"))
SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")
_lock = threading.Lock()

if USE_PG:
    import psycopg


def _connect():
    if USE_PG:
        return psycopg.connect(DATABASE_URL, autocommit=True, connect_timeout=8)
    return sqlite3.connect(SQLITE_PATH, timeout=10)


def _q(sql):
    """Use the right placeholder: %s for PostgreSQL, ? for SQLite."""
    return sql if USE_PG else sql.replace("%s", "?")


def init():
    if USE_PG:
        review_table = """CREATE TABLE IF NOT EXISTS reviews (
            id SERIAL PRIMARY KEY,
            created_at TIMESTAMPTZ DEFAULT now(),
            name TEXT, rating INTEGER, suggestion TEXT, experience TEXT)"""
    else:
        review_table = """CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            name TEXT, rating INTEGER, suggestion TEXT, experience TEXT)"""
    with _lock:
        conn = _connect()
        try:
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS counters (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
            cur.execute(review_table)
            cur.execute(_q("INSERT INTO counters (name, value) VALUES (%s, 0) ON CONFLICT (name) DO NOTHING"),
                        ("likes",))
            conn.commit()
        finally:
            conn.close()


def add_like():
    with _lock:
        conn = _connect()
        try:
            cur = conn.cursor()
            cur.execute(_q("UPDATE counters SET value = value + 1 WHERE name = %s"), ("likes",))
            conn.commit()
        finally:
            conn.close()
    return stats()


def add_review(name, rating, suggestion, experience):
    with _lock:
        conn = _connect()
        try:
            cur = conn.cursor()
            cur.execute(_q("INSERT INTO reviews (name, rating, suggestion, experience) VALUES (%s, %s, %s, %s)"),
                        (name, rating, suggestion, experience))
            conn.commit()
        finally:
            conn.close()
    return stats()


def stats():
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(_q("SELECT value FROM counters WHERE name = %s"), ("likes",))
        row = cur.fetchone()
        likes = int(row[0]) if row else 0
        cur.execute("SELECT COUNT(*), AVG(rating) FROM reviews")
        count, avg = cur.fetchone()
    finally:
        conn.close()
    return {
        "likes": likes,
        "reviews": int(count or 0),
        "avg_rating": round(float(avg), 1) if avg is not None else None,
    }


def list_reviews(limit=500):
    conn = _connect()
    try:
        cur = conn.cursor()
        cur.execute(_q("SELECT created_at, name, rating, suggestion, experience FROM reviews "
                       "ORDER BY id DESC LIMIT %s"), (int(limit),))
        rows = cur.fetchall()
    finally:
        conn.close()
    return [{"when": str(r[0])[:16], "name": r[1], "rating": r[2],
             "suggestion": r[3], "experience": r[4]} for r in rows]
