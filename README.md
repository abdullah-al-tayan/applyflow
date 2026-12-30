# applyflow

Simple SQLite CLI (plus a static browser tracker) for logging job applications without losing track of duplicate domains or follow-up dates. I built it while applying for part-time student jobs in Vienna.

Live browser version: https://abdullah-al-tayan.github.io/applyflow/

## What it does

- Normalizes URLs, `www.` prefixes, and email addresses down to bare domains before checking for duplicates.
- Stores applications, statuses (`draft`, `sent`, `interview`, `rejected`, `offer`, `withdrawn`), follow-up dates, and notes in SQLite.
- Lists overdue follow-ups (`due-followups`) and computes response and interview rates (`stats`).
- Exports everything to CSV (`export-csv`).

## Quick start

Requires Python 3.10 or newer. No external packages needed.

```bash
python3 src/applyflow.py --db jobs.db init
python3 src/applyflow.py --db jobs.db add --company "Example GmbH" --domain "jobs@example.at" --role "IT Working Student" --followup-date 2027-01-10
python3 src/applyflow.py --db jobs.db check-domain https://www.example.at/careers
python3 src/applyflow.py --db jobs.db stats
python3 src/applyflow.py --db jobs.db export-csv jobs.csv
```

## Project layout

- `src/applyflow_pkg/db.py`: SQLite schema and connection helpers.
- `src/applyflow_pkg/dedup.py`: domain normalization and duplicate checks.
- `src/applyflow_pkg/reports.py`: listing, follow-up queries, status summary, and CSV export.
- `src/applyflow_pkg/cli.py`: CRUD commands and `argparse` CLI.
- `src/applyflow.py`: compatibility entry point.
- `docs/index.html`: static browser version hosted on GitHub Pages.
- `tests/test_applyflow.py`: `unittest` suite.

## Running tests

```bash
python3 -m unittest discover -s tests -v
```

## Known limitations

- Subdomains such as `careers.example.com` and `example.com` are currently treated as distinct domains during deduplication.
- The browser demo uses `localStorage` and does not sync automatically with the local SQLite database.
