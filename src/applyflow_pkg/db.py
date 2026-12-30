"""SQLite schema and connection helpers for applyflow."""

from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3

VALID_STATUSES = ("draft", "sent", "interview", "rejected", "offer", "withdrawn")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    domain TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'sent',
    applied_date TEXT NOT NULL,
    followup_date TEXT,
    contact_email TEXT,
    notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_applications_domain ON applications(domain);
CREATE INDEX IF NOT EXISTS idx_applications_status ON applications(status);
"""


def connect_db(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    with closing(connect_db(db_path)) as conn:
        with conn:
            conn.executescript(SCHEMA_SQL)
