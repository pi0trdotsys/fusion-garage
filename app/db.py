import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.environ.get("FUSION_DB", os.path.join(os.path.dirname(__file__), "..", "garage.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS fuel (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    odometer INTEGER NOT NULL,
    liters REAL NOT NULL,
    total_cost REAL NOT NULL,
    full_tank INTEGER NOT NULL DEFAULT 1,
    note TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS service (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    odometer INTEGER NOT NULL,
    kind TEXT NOT NULL,
    cost REAL NOT NULL DEFAULT 0,
    note TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS reminder (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    every_km INTEGER,
    every_months INTEGER
);
"""

# Sensible defaults for a 1.25 Duratec (chain-driven timing, but check your service book!)
DEFAULT_REMINDERS = [
    ("Wymiana oleju i filtra", 15000, 12),
    ("Filtr powietrza", 30000, 24),
    ("Swiece zaplonowe", 60000, 48),
    ("Plyn hamulcowy", None, 24),
    ("Przeglad techniczny", None, 12),
]


@contextmanager
def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    # Writes are rare, so pay for safety: classic rollback journal + fsync on every commit.
    c.execute("PRAGMA journal_mode=DELETE")
    c.execute("PRAGMA synchronous=FULL")
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init():
    with conn() as c:
        c.executescript(SCHEMA)
        if c.execute("SELECT COUNT(*) FROM reminder").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO reminder(kind, every_km, every_months) VALUES (?,?,?)",
                DEFAULT_REMINDERS,
            )
