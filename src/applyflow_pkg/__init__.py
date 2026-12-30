"""Modular SQLite job-application tracker package."""

from .db import VALID_STATUSES, connect_db, init_db
from .dedup import find_by_domain, normalize_domain
from .reports import due_followups, export_csv, status_summary

__all__ = [
    "VALID_STATUSES",
    "connect_db",
    "init_db",
    "normalize_domain",
    "find_by_domain",
    "due_followups",
    "export_csv",
    "status_summary",
]
