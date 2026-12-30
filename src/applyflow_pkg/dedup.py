"""Domain normalization and duplicate lookup helpers."""

from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3
from urllib.parse import urlparse

from .db import connect_db


def normalize_domain(raw: str) -> str:
    """Normalize a bare domain, email address, or URL to a lowercase host."""
    value = raw.strip().lower()
    if "@" in value and "://" not in value:
        value = value.rsplit("@", 1)[1]
    if "://" in value:
        host = urlparse(value).netloc
    else:
        host = value.split("/", 1)[0]
    host = host.split(":", 1)[0].strip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def find_by_domain(db_path: Path, raw_domain: str) -> list[sqlite3.Row]:
    domain = normalize_domain(raw_domain)
    with closing(connect_db(db_path)) as conn:
        return list(
            conn.execute(
                "SELECT * FROM applications WHERE domain = ? ORDER BY applied_date DESC, id DESC",
                (domain,),
            )
        )
