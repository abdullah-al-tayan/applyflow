"""Backwards-compatible entry point delegating to applyflow_pkg."""

from __future__ import annotations

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from applyflow_pkg.cli import add_application, build_parser, main, update_status
from applyflow_pkg.db import SCHEMA_SQL, VALID_STATUSES, connect_db, init_db
from applyflow_pkg.dedup import find_by_domain, normalize_domain
from applyflow_pkg.reports import due_followups, export_csv, list_applications, status_summary

__all__ = [
    "VALID_STATUSES",
    "SCHEMA_SQL",
    "normalize_domain",
    "connect_db",
    "init_db",
    "find_by_domain",
    "add_application",
    "list_applications",
    "update_status",
    "due_followups",
    "export_csv",
    "status_summary",
    "build_parser",
    "main",
]

if __name__ == "__main__":
    raise SystemExit(main())
