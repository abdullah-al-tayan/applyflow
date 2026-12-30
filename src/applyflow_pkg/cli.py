"""CRUD operations and CLI interface for applyflow."""

from __future__ import annotations

import argparse
from contextlib import closing
from datetime import date
import json
from pathlib import Path
import sqlite3

from .db import VALID_STATUSES, connect_db, init_db
from .dedup import find_by_domain, normalize_domain
from .reports import due_followups, export_csv, list_applications, status_summary


def add_application(
    db_path: Path,
    company: str,
    domain: str,
    role: str,
    applied_date: str,
    status: str = "sent",
    followup_date: str | None = None,
    contact_email: str | None = None,
    notes: str = "",
    allow_duplicate: bool = False,
) -> int:
    if status not in VALID_STATUSES:
        raise ValueError(f"Unsupported status: {status}")

    norm_domain = normalize_domain(domain)
    if not norm_domain:
        raise ValueError("Domain cannot be empty")

    if not allow_duplicate and find_by_domain(db_path, norm_domain):
        raise ValueError(f"Duplicate domain detected: {norm_domain}")

    with closing(connect_db(db_path)) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO applications
                    (company, domain, role, status, applied_date, followup_date, contact_email, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    company.strip(),
                    norm_domain,
                    role.strip(),
                    status,
                    applied_date,
                    followup_date,
                    contact_email.strip() if contact_email else None,
                    notes.strip(),
                ),
            )
            return int(cursor.lastrowid)


def update_status(
    db_path: Path,
    app_id: int,
    status: str,
    notes: str | None = None,
) -> bool:
    if status not in VALID_STATUSES:
        raise ValueError(f"Unsupported status: {status}")

    with closing(connect_db(db_path)) as conn:
        with conn:
            if notes is None:
                cursor = conn.execute(
                    "UPDATE applications SET status = ? WHERE id = ?",
                    (status, app_id),
                )
            else:
                cursor = conn.execute(
                    "UPDATE applications SET status = ?, notes = ? WHERE id = ?",
                    (status, notes.strip(), app_id),
                )
            return cursor.rowcount > 0


def _print_rows(rows: list[sqlite3.Row]) -> None:
    if not rows:
        print("No matching applications.")
        return
    print("ID | Status | Applied | Follow-up | Company | Role | Domain")
    print("--- | --- | --- | --- | --- | --- | ---")
    for row in rows:
        print(
            f"{row['id']} | {row['status']} | {row['applied_date']} | "
            f"{row['followup_date'] or '-'} | {row['company']} | {row['role']} | {row['domain']}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Track job applications in SQLite with domain deduplication."
    )
    parser.add_argument("--db", type=Path, default=Path("applyflow.db"))
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Create database tables.")
    add_cmd = sub.add_parser("add", help="Add a new application.")
    add_cmd.add_argument("--company", required=True)
    add_cmd.add_argument("--domain", required=True)
    add_cmd.add_argument("--role", required=True)
    add_cmd.add_argument("--applied-date", default=date.today().isoformat())
    add_cmd.add_argument("--status", choices=VALID_STATUSES, default="sent")
    add_cmd.add_argument("--followup-date", default=None)
    add_cmd.add_argument("--contact-email", default=None)
    add_cmd.add_argument("--notes", default="")
    add_cmd.add_argument("--allow-duplicate", action="store_true")

    chk = sub.add_parser("check-domain", help="Check if a domain already exists.")
    chk.add_argument("domain")

    lst = sub.add_parser("list", help="List applications.")
    lst.add_argument("--status", choices=VALID_STATUSES, default=None)

    upd = sub.add_parser("update-status", help="Update an application status.")
    upd.add_argument("id", type=int)
    upd.add_argument("status", choices=VALID_STATUSES)
    upd.add_argument("--notes", default=None)

    due = sub.add_parser("due-followups", help="List sent items due for follow-up.")
    due.add_argument("--as-of", default=date.today().isoformat())

    sub.add_parser("stats", help="Show status breakdown and response rate.")

    exp = sub.add_parser("export-csv", help="Export all applications to CSV.")
    exp.add_argument("output_path", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        init_db(args.db)
        print(f"Initialized database: {args.db}")
        return 0
    if args.command == "add":
        try:
            new_id = add_application(
                args.db,
                company=args.company,
                domain=args.domain,
                role=args.role,
                applied_date=args.applied_date,
                status=args.status,
                followup_date=args.followup_date,
                contact_email=args.contact_email,
                notes=args.notes,
                allow_duplicate=args.allow_duplicate,
            )
        except ValueError as exc:
            print(f"Error: {exc}")
            return 1
        print(f"Added application #{new_id} ({normalize_domain(args.domain)}).")
        return 0
    if args.command == "check-domain":
        matches = find_by_domain(args.db, args.domain)
        if matches:
            print(f"Duplicate found for {normalize_domain(args.domain)}:")
            _print_rows(matches)
            return 1
        print(f"Clear: no prior application for {normalize_domain(args.domain)}.")
        return 0
    if args.command == "list":
        _print_rows(list_applications(args.db, status=args.status))
        return 0
    if args.command == "update-status":
        ok = update_status(args.db, args.id, args.status, notes=args.notes)
        if not ok:
            print(f"Application #{args.id} not found.")
            return 1
        print(f"Updated application #{args.id} to {args.status}.")
        return 0
    if args.command == "due-followups":
        _print_rows(due_followups(args.db, args.as_of))
        return 0
    if args.command == "stats":
        print(json.dumps(status_summary(args.db), indent=2))
        return 0
    if args.command == "export-csv":
        count = export_csv(args.db, args.output_path)
        print(f"Exported {count} rows to {args.output_path}.")
        return 0
    return 1
