import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "tennis_tracker.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            rating REAL NOT NULL DEFAULT 5.0,
            notes TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            played_on TEXT NOT NULL,
            opponent_id INTEGER NOT NULL,
            result TEXT NOT NULL CHECK(result IN ('Win','Loss')),
            score TEXT NOT NULL,
            my_rating INTEGER NOT NULL CHECK(my_rating BETWEEN 1 AND 10),
            opponent_rating INTEGER NOT NULL CHECK(opponent_rating BETWEEN 1 AND 10),
            notes TEXT DEFAULT '',
            FOREIGN KEY(opponent_id) REFERENCES players(id)
        );
        """)
