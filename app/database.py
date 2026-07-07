import sqlite3
from datetime import datetime
from app.config import DB_PATH


def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at  TEXT    NOT NULL,
            language    TEXT    NOT NULL DEFAULT 'en',
            transcript  TEXT    NOT NULL
        )
    """)
    conn.commit()
    return conn


def insert_entry(conn: sqlite3.Connection, transcript: str, language: str = "en") -> int:
    created_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    cur = conn.execute(
        "INSERT INTO entries (created_at, language, transcript) VALUES (?, ?, ?)",
        (created_at, language, transcript),
    )
    conn.commit()
    return cur.lastrowid


def update_entry(conn: sqlite3.Connection, entry_id: int, transcript: str) -> None:
    conn.execute("UPDATE entries SET transcript = ? WHERE id = ?", (transcript, entry_id))
    conn.commit()


def delete_entry(conn: sqlite3.Connection, entry_id: int) -> None:
    conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    conn.commit()


def fetch_all(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT id, created_at, language, transcript FROM entries ORDER BY created_at DESC"
    ).fetchall()
    return [dict(r) for r in rows]
