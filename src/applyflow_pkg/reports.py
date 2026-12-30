"""Follow-up queries, summary stats, and CSV export helpers."""

from __future__ import annotations

from contextlib import closing
import csv
from pathlib import Path
import sqlite3
from typing import Any

from .db import VALID_STATUSES, connect_db


def list_applications(db_path: Path, status: str | None = None) -> list[sqlite3.Row]:
    with closing(connect_db(db_path)) as conn:
        if status:
            return list(
                conn.execute(
                    "SELECT * FROM applications WHERE status = ? ORDER BY applied_date DESC, id DESC",
                    (status,),
                )
            )
        return list(
            conn.execute("SELECT * FROM applications ORDER BY applied_date DESC, id DESC")
        )


def due_followups(db_path: Path, as_of: str) -> list[sqlite3.Row]:
    with closing(connect_db(db_path)) as conn:
        return list(
            conn.execute(
                """
                SELECT * FROM applications
                WHERE status = 'sent'
                  AND followup_date IS NOT NULL
                  AND followup_date <= ?
                ORDER BY followup_date ASC, id ASC
                """,
                (as_of,),
            )
        )


def status_summary(db_path: Path) -> dict[str, Any]:
    """Return status counts and response/interview rates across sent+ applications."""
    counts = {s: 0 for s in VALID_STATUSES}
    with closing(connect_db(db_path)) as conn:
        for row in conn.execute("SELECT status, COUNT(*) AS n FROM applications GROUP BY status"):
            if row["status"] in counts:
                counts[row["status"]] = int(row["n"])
    total = sum(counts.values())
    submitted = total - counts["draft"] - counts["withdrawn"]
    responded = counts["interview"] + counts["rejected"] + counts["offer"]
    response_rate = round((responded / submitted) * 100, 1) if submitted > 0 else 0.0
    interview_rate = round(((counts["interview"] + counts["offer"]) / submitted) * 100, 1) if submitted > 0 else 0.0
    return {
        "total": total,
        "submitted": submitted,
        "counts": counts,
        "response_rate_pct": response_rate,
        "interview_rate_pct": interview_rate,
    }


def export_csv(db_path: Path, output_path: Path) -> int:
    rows = list_applications(db_path)
    columns = (
        "id", "company", "domain", "role", "status",
        "applied_date", "followup_date", "contact_email", "notes",
    )
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([row[col] for col in columns])
    return len(rows)
