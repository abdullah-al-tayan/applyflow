# ApplyFlow

**Live Interactive Demo:** https://abdullah-al-tayan.github.io/applyflow/

Lightweight Python + SQLite command-line job application tracker and domain deduplicator, inspired by a prototype built during Codex Community Build: Vienna (TU Wien).

It helps prevent duplicate outreach to the same company domain, tracks application statuses and follow-up dates, and exports clean CSV summaries. Uses only the Python 3.13 standard library (`sqlite3`, `argparse`, `csv`).

## Features

- SQLite database schema with normalized domain indexing
- Duplicate-domain check before sending a new application
- Status updates (`draft`, `sent`, `interview`, `rejected`, `offer`)
- Follow-up queue query (`due-followups`)
- CSV export for spreadsheets

## Schema

```sql
CREATE TABLE applications (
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
```

## Quick Start

Requires Python 3.10 or newer. No external packages required.

```bash
python src/applyflow.py --db applyflow.db init

python src/applyflow.py --db applyflow.db add \
  --company "Example Tech GmbH" \
  --domain "example-tech.at" \
  --role "Working Student IT Support (20h)" \
  --applied-date 2026-12-24 \
  --followup-date 2027-01-07 \
  --contact-email "jobs@example-tech.at"

python src/applyflow.py --db applyflow.db check-domain "https://www.example-tech.at/careers"
python src/applyflow.py --db applyflow.db list
python src/applyflow.py --db applyflow.db due-followups --as-of 2027-01-08
python src/applyflow.py --db applyflow.db update-status 1 interview --notes "Phone screen scheduled"
python src/applyflow.py --db applyflow.db export-csv applications_export.csv
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Privacy Note

All examples in this repository use synthetic placeholder names (`Example Tech GmbH`, `Sample Lab AT`). Never commit personal databases, private notes, or employer correspondence.
