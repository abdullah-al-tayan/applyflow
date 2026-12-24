"""Unit tests for ApplyFlow SQLite tracker."""

import csv
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from applyflow import (  # noqa: E402
    add_application,
    due_followups,
    export_csv,
    find_by_domain,
    init_db,
    list_applications,
    normalize_domain,
    update_status,
)


class TestApplyFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        init_db(self.db_path)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_normalize_domain(self) -> None:
        self.assertEqual(normalize_domain("https://www.Example-Tech.at/careers"), "example-tech.at")
        self.assertEqual(normalize_domain("hr@samplelab.org"), "samplelab.org")
        self.assertEqual(normalize_domain("sub.example.com:8080/jobs"), "sub.example.com")

    def test_add_and_duplicate_block(self) -> None:
        first_id = add_application(
            self.db_path,
            company="Example Tech GmbH",
            domain="https://www.example-tech.at/jobs",
            role="Working Student IT Support",
            applied_date="2026-12-24",
            followup_date="2027-01-07",
            contact_email="jobs@example-tech.at",
        )
        self.assertEqual(first_id, 1)
        self.assertEqual(len(find_by_domain(self.db_path, "example-tech.at")), 1)

        with self.assertRaises(ValueError):
            add_application(
                self.db_path,
                company="Example Tech GmbH",
                domain="hr@example-tech.at",
                role="Another Role",
                applied_date="2026-12-25",
            )

        second_id = add_application(
            self.db_path,
            company="Example Tech GmbH",
            domain="example-tech.at",
            role="Another Role",
            applied_date="2026-12-25",
            allow_duplicate=True,
        )
        self.assertEqual(second_id, 2)

    def test_status_and_followups(self) -> None:
        app1 = add_application(
            self.db_path,
            company="Sample Lab AT",
            domain="sample-lab.example",
            role="Student Assistant",
            applied_date="2026-12-20",
            followup_date="2027-01-03",
        )
        app2 = add_application(
            self.db_path,
            company="Example Data GmbH",
            domain="example-data.example",
            role="Data QA Student",
            applied_date="2026-12-24",
            followup_date="2027-01-10",
        )
        due = due_followups(self.db_path, "2027-01-05")
        self.assertEqual([row["id"] for row in due], [app1])

        updated = update_status(self.db_path, app1, "interview", notes="First call booked")
        self.assertTrue(updated)
        self.assertEqual(due_followups(self.db_path, "2027-01-05"), [])
        self.assertEqual(len(list_applications(self.db_path, status="interview")), 1)
        self.assertEqual(len(list_applications(self.db_path, status="sent")), 1)
        self.assertEqual(app2, 2)

    def test_export_csv(self) -> None:
        add_application(
            self.db_path,
            company="Example Tech GmbH",
            domain="example-tech.at",
            role="IT Support",
            applied_date="2026-12-24",
        )
        out_csv = Path(self.tmpdir.name) / "export.csv"
        count = export_csv(self.db_path, out_csv)
        self.assertEqual(count, 1)
        with out_csv.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0][1], "company")
        self.assertEqual(rows[1][2], "example-tech.at")


if __name__ == "__main__":
    unittest.main()
