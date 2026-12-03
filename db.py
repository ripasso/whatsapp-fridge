"""SQLite database — fridge items table and queries."""

import sqlite3
import os
from datetime import datetime, timezone
from typing import Any

DB_PATH = os.path.join(os.path.dirname(__file__), "fridge.db")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            item_type TEXT NOT NULL CHECK(item_type IN ('cooked', 'raw')),
            fridge TEXT NOT NULL,
            added_at TEXT NOT NULL,
            removed_at TEXT,
            added_by TEXT DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


def add_item(name: str, item_type: str, fridge: str, added_by: str = "") -> int:
    conn = get_db()
    now = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        "INSERT INTO items (name, item_type, fridge, added_at, added_by) VALUES (?, ?, ?, ?, ?)",
        (name.lower().strip(), item_type, fridge, now, added_by),
    )
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return item_id


def remove_item(name: str, fridge: str) -> bool:
    conn = get_db()
    now = datetime.now(timezone.utc).isoformat()
    cur = conn.execute(
        "UPDATE items SET removed_at = ? WHERE id = ("
        "SELECT id FROM items WHERE name = ? AND fridge = ? AND removed_at IS NULL ORDER BY added_at ASC LIMIT 1)",
        (now, name.lower().strip(), fridge),
    )
    conn.commit()
    removed = cur.rowcount > 0
    conn.close()
    return removed


def get_all_items() -> list[dict[str, Any]]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM items WHERE removed_at IS NULL ORDER BY added_at ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_items_by_fridge(fridge: str) -> list[dict[str, Any]]:
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM items WHERE fridge = ? AND removed_at IS NULL ORDER BY added_at ASC",
        (fridge,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
