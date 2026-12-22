"""Unit and CLI tests for takeoffops."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from takeoffops.core import (  # noqa: E402
    ValidationError,
    deadline_rows,
    load_config,
    pipeline,
    read_bids,
    takeoff_rows,
)
from takeoffops.render import json_text, pipeline_markdown, rows_csv, takeoff_table  # noqa: E402

AS_OF = date(2026, 12, 15)
SAMPLE = ROOT / "templates" / "bid-log.csv"
HEADER = "id,entity_name,metric_value,currency,captured_at,stage,due_date,probability_pct,estimator,takeoff_qty,unit,unit_cost,notes\n"


def write_csv(directory: Path, rows: list, header: str = HEADER) -> Path:
    path = directory / "bids.csv"
    path.write_text(header + "".join(rows), encoding="utf-8")
    return path


class SampleTest(unittest.TestCase):
    def setUp(self):
        self.bids = read_bids(SAMPLE, as_of=AS_OF)
        self.config = load_config()

    def test_sample_validates(self):
        self.assertEqual(len(self.bids), 20)
        self.assertEqual(sum(1 for bid in self.bids if bid.active), 16)

    def test_pipeline_metrics(self):
        result = pipeline(self.bids, AS_OF, self.config)
        self.assertEqual(result["active_bids"], 16)
        self.assertEqual(result["active_value"], 7957500.0)
        self.assertEqual(result["weighted_pipeline"], 2316025.0)
        self.assertEqual(result["due_soon_count"], 7)
        self.assertEqual(result["due_soon_value"], 3260000.0)
        self.assertEqual(result["overdue_count"], 4)
        self.assertEqual(result["overdue_value"], 2310000.0)
        self.assertEqual(result["awarded_count"], 2)
        self.assertEqual(result["awarded_value"], 526000.0)
        self.assertEqual(result["lost_count"], 2)
        self.assertEqual(result["lost_value"], 244500.0)
        self.assertEqual(result["win_rate_pct"], 50.0)
        self.assertEqual(result["missing_takeoff_count"], 2)
        stages = {row["stage"]: row for row in result["stage_breakdown"]}
        self.assertEqual(stages["invited"]["count"], 5)
        self.assertEqual(stages["takeoff"]["count"], 6)
        self.assertEqual(stages["submitted"]["count"], 5)

    def test_deadlines_window(self):
        result = deadline_rows(self.bids, AS_OF, self.config, days=30)
        self.assertEqual(result["count"], 16)
        self.assertEqual(result["value"], 7957500.0)
        self.assertEqual(result["rows"][0]["id"], "BID-419")
        self.assertEqual(result["rows"][0]["urgency"], "overdue")
        self.assertEqual(result["rows"][0]["days_left"], -4)
        narrow = deadline_rows(self.bids, AS_OF, self.config, days=0)
        # Overdue bids always show; today plus boundaries are included.
        self.assertEqual([row["id"] for row in narrow["rows"]], ["BID-419", "BID-410", "BID-425", "BID-417", "BID-422"])
        urgent = {row["id"]: row["urgency"] for row in result["rows"]}
        self.assertEqual(urgent["BID-413"], "critical")
        self.assertEqual(urgent["BID-411"], "critical")
        self.assertEqual(urgent["BID-416"], "soon")
        self.assertEqual(urgent["BID-415"], "scheduled")

    def test_deadlines_rejects_negative_days(self):
        with self.assertRaises(ValidationError):
            deadline_rows(self.bids, AS_OF, self.config, days=-1)

    def test_takeoff_rollup(self):
        result = takeoff_rows(self.bids)
        self.assertEqual(result["covered_count"], 18)
        self.assertEqual(result["missing_count"], 2)
        self.assertEqual(result["negative_margin_count"], 1)
        self.assertEqual(result["total_takeoff_cost"], 7040610.0)
        self.assertEqual(result["total_margin"], 1047890.0)
        self.assertEqual(result["margin_pct"], 12.96)
        first = result["rows"][0]
        self.assertEqual(first["id"], "BID-417")
        self.assertEqual(first["flag"], "negative_margin")
        self.assertEqual(first["margin"], -26500.0)
        self.assertEqual(first["margin_pct"], -10.69)
        self.assertEqual([row["id"] for row in result["rows"][1:3]], ["BID-414", "BID-426"])
        self.assertEqual(result["rows"][1]["flag"], "missing_breakdown")
        self.assertIsNone(result["rows"][1]["takeoff_cost"])

    def test_committed_examples_match_source(self):
        expected_pipeline = pipeline(self.bids, AS_OF, self.config)
        expected_deadlines = deadline_rows(self.bids, AS_OF, self.config, days=30)
        expected_takeoff = takeoff_rows(self.bids)
        expected_report = pipeline_markdown(expected_pipeline)
        self.assertEqual(json_text(expected_pipeline), (ROOT / "examples" / "sample-pipeline.json").read_text(encoding="utf-8"))
        self.assertEqual(json_text(expected_deadlines), (ROOT / "examples" / "sample-deadlines.json").read_text(encoding="utf-8"))
        self.assertEqual(json_text(expected_takeoff), (ROOT / "examples" / "sample-takeoff.json").read_text(encoding="utf-8"))
        self.assertEqual(expected_report, (ROOT / "examples" / "sample-report.md").read_text(encoding="utf-8"))
        self.assertIn("-$26,500.00", takeoff_table(expected_takeoff))
        self.assertNotIn("-$26,500.00", expected_report)

    def test_paid_pack_five_column_schema_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            header = "id,entity_name,metric_value,currency,captured_at\n"
            path = write_csv(
                Path(directory),
                [
                    "BID-410,Riverside Medical Wing - Mechanical,642000,USD,2026-12-01T09:00:00Z\n",
                    "BID-411,Oakridge School Roof Replacement,288500,USD,2026-12-01T09:15:00Z\n",
                ],
                header=header,
            )
            bids = read_bids(path, as_of=AS_OF)
            self.assertEqual(len(bids), 2)
            self.assertTrue(all(bid.stage == "invited" for bid in bids))
            result = pipeline(bids, AS_OF, self.config)
            self.assertEqual(result["weighted_pipeline"], 93050.0)
            self.assertEqual(takeoff_rows(bids)["missing_count"], 2)
            deadlines = deadline_rows(bids, AS_OF, self.config, days=30)
            self.assertEqual(deadlines["count"], 0)


class ValidationTest(unittest.TestCase):
    def test_missing_required_column(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(Path(directory), ["BID-1,Project,100,USD\n"], header="id,entity_name,metric_value,currency\n")
            with self.assertRaises(ValidationError) as ctx:
                read_bids(path, as_of=AS_OF)
            self.assertIn("missing required column", str(ctx.exception))

    def test_empty_file_and_no_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            empty = Path(directory) / "empty.csv"
            empty.write_text("", encoding="utf-8")
            with self.assertRaises(ValidationError):
                read_bids(empty, as_of=AS_OF)
            header_only = Path(directory) / "header.csv"
            header_only.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValidationError):
                read_bids(header_only, as_of=AS_OF)

    def test_invalid_rows_are_reported_together(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(
                Path(directory),
                [
                    "BID-1,Project A,not-a-number,USD,2026-12-01T09:00:00Z,invited,2026-12-20,,,1,SQFT,10,\n",
                    "BID-1,Project B,100,USD,2026-12-20T09:00:00Z,unknown,not-a-date,,,1,SQFT,,\n",
                    r"BID-3,Project C,100,USD,2026-12-01T09:00:00Z,submitted,,,,,,," + "\n",
                ],
            )
            with self.assertRaises(ValidationError) as ctx:
                read_bids(path, as_of=AS_OF)
            text = str(ctx.exception)
            self.assertIn("row 2 (BID-1)", text)
            self.assertIn("metric_value", text)
            self.assertIn("duplicate id", text)
            self.assertIn("captured_at", text)
            self.assertIn("stage", text)
            self.assertIn("due_date", text)
            self.assertIn("takeoff_qty and unit_cost must both be set", text)
            self.assertIn("due_date: required for stage 'submitted'", text)

    def test_probability_bounds_and_currency_shape(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(
                Path(directory),
                ["BID-1,Project,100,US,2026-12-01T09:00:00Z,invited,2026-12-20,120,,,,\n"],
            )
            with self.assertRaises(ValidationError) as ctx:
                read_bids(path, as_of=AS_OF)
            text = str(ctx.exception)
            self.assertIn("currency", text)
            self.assertIn("probability_pct", text)

    def test_mixed_currency_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_csv(
                Path(directory),
                [
                    "BID-1,Project,100,USD,2026-12-01T09:00:00Z,awarded,2026-12-10,,,,\n",
                    "BID-2,Project,200,EUR,2026-12-01T09:00:00Z,awarded,2026-12-10,,,,\n",
                ],
            )
            with self.assertRaises(ValidationError) as ctx:
                read_bids(path, as_of=AS_OF)
            self.assertIn("mixed currencies", str(ctx.exception))

    def test_missing_file(self):
        with self.assertRaises(ValidationError) as ctx:
            read_bids(Path("/nonexistent/bids.csv"), as_of=AS_OF)
        self.assertIn("not found", str(ctx.exception))


class ConfigTest(unittest.TestCase):
    def test_unknown_key_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"stage_probabilities": {"invited": 10, "takeoff": 25, "submitted": 50, "awarded": 100, "lost": 0}, "typo": 1}), encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                load_config(path)
            self.assertIn("unknown keys: typo", str(ctx.exception))

    def test_missing_stage_and_bad_values_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(
                json.dumps(
                    {
                        "stage_probabilities": {"invited": 10, "takeoff": 25, "submitted": 150, "awarded": 100, "extra": 1},
                        "due_soon_days": -1,
                        "critical_days": 5,
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValidationError) as ctx:
                load_config(path)
            text = str(ctx.exception)
            self.assertIn("unknown stages", text)
            self.assertIn("missing stage probabilities", text)
            self.assertIn("stage_probabilities.submitted", text)
            self.assertIn("due_soon_days", text)

    def test_critical_after_due_soon_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"critical_days": 9, "due_soon_days": 7}), encoding="utf-8")
            with self.assertRaises(ValidationError):
                load_config(path)

    def test_override_changes_weighted_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(
                json.dumps(
                    {
                        "stage_probabilities": {"invited": 20, "takeoff": 25, "submitted": 50, "awarded": 100, "lost": 0},
                        "due_soon_days": 3,
                        "critical_days": 1,
                    }
                ),
                encoding="utf-8",
            )
            config = load_config(path)
            bids = read_bids(SAMPLE, as_of=AS_OF)
            result = pipeline(bids, AS_OF, config)
            # Invited rows without an override gain 10 percentage points.
            invited_without_override = 415000 + 812000 + 295000 + 197500 + 263500
            self.assertEqual(result["weighted_pipeline"], 2316025.0 + invited_without_override * 0.10)
            self.assertEqual(result["due_soon_count"], 4)

    def test_bad_json_config(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text("{bad", encoding="utf-8")
            with self.assertRaises(ValidationError):
                load_config(path)
            with self.assertRaises(ValidationError):
                load_config(Path(directory) / "missing.json")


class CliTest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "takeoffops", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_validate_ok_and_failure_exit_code(self):
        ok = self.run_cli("validate", "templates/bid-log.csv", "--as-of", "2026-12-15")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("OK: 20 bids (16 active, 2 awarded, 2 lost)", ok.stdout)
        bad = self.run_cli("validate", "templates/bid-log.csv", "--as-of", "not-a-date")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("--as-of", bad.stderr)

    def test_pipeline_json_and_markdown(self):
        json_run = self.run_cli("pipeline", "templates/bid-log.csv", "--as-of", "2026-12-15", "--format", "json")
        self.assertEqual(json_run.returncode, 0, json_run.stderr)
        data = json.loads(json_run.stdout)
        self.assertEqual(data["weighted_pipeline"], 2316025.0)
        md_run = self.run_cli("pipeline", "templates/bid-log.csv", "--as-of", "2026-12-15")
        self.assertEqual(md_run.returncode, 0, md_run.stderr)
        self.assertIn("# Construction bid pipeline report (2026-12-15)", md_run.stdout)
        self.assertIn("$7,957,500.00", md_run.stdout)

    def test_deadlines_table_json_csv(self):
        table = self.run_cli("deadlines", "templates/bid-log.csv", "--as-of", "2026-12-15", "--days", "30")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("BID-419", table.stdout)
        self.assertIn("overdue", table.stdout)
        json_run = self.run_cli("deadlines", "templates/bid-log.csv", "--as-of", "2026-12-15", "--days", "30", "--format", "json")
        data = json.loads(json_run.stdout)
        self.assertEqual(data["count"], 16)
        csv_run = self.run_cli("deadlines", "templates/bid-log.csv", "--as-of", "2026-12-15", "--days", "0", "--format", "csv")
        rows = list(csv.DictReader(csv_run.stdout.splitlines()))
        self.assertEqual([row["id"] for row in rows], ["BID-419", "BID-410", "BID-425", "BID-417", "BID-422"])
        self.assertEqual(rows[0]["urgency"], "overdue")
        negative = self.run_cli("deadlines", "templates/bid-log.csv", "--as-of", "2026-12-15", "--days", "-1")
        self.assertEqual(negative.returncode, 2)

    def test_takeoff_table_json_csv(self):
        table = self.run_cli("takeoff", "templates/bid-log.csv", "--as-of", "2026-12-15")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("negative_margin", table.stdout)
        self.assertIn("-$26,500.00", table.stdout)
        json_run = self.run_cli("takeoff", "templates/bid-log.csv", "--as-of", "2026-12-15", "--format", "json")
        data = json.loads(json_run.stdout)
        self.assertEqual(data["negative_margin_count"], 1)
        csv_run = self.run_cli("takeoff", "templates/bid-log.csv", "--as-of", "2026-12-15", "--format", "csv")
        rows = list(csv.DictReader(csv_run.stdout.splitlines()))
        self.assertEqual(rows[0]["flag"], "negative_margin")
        self.assertEqual(rows[0]["margin"], "-26500.0")

    def test_scaffold_and_force(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "workspace"
            first = self.run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(sorted(p.name for p in target.iterdir()), ["README.md", "bid-config.json", "bid-log.csv"])
            again = self.run_cli("scaffold", str(target))
            self.assertEqual(again.returncode, 2)
            self.assertIn("not empty", again.stderr)
            forced = self.run_cli("scaffold", str(target), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "takeoffops 2.0.0")


if __name__ == "__main__":
    unittest.main()
