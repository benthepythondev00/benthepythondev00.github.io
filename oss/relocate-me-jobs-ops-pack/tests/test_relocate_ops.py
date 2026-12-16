"""Unit tests for the free relocate-ops CLI and its committed samples."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

STARTER = Path(__file__).resolve().parents[1]
CLI = STARTER / "relocate_ops.py"
SAMPLE = STARTER / "examples" / "sample_jobs.csv"
NEXT_SAMPLE = STARTER / "examples" / "sample_jobs_next.csv"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
SAMPLE_RUN = STARTER / "examples" / "sample_run.json"


def load_module():
    spec = importlib.util.spec_from_file_location("relocate_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


relocate_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        result = run_cli("audit", str(SAMPLE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.report = json.loads(result.stdout)
        self.summary = {
            key: self.report[key]
            for key in ("accepted", "duplicates", "rows_read", "warnings_count")
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_sample_summary_matches_docs(self):
        self.assertEqual(self.summary, {
            "accepted": 19,
            "duplicates": 1,
            "rows_read": 20,
            "warnings_count": 10,
        })

    def test_counts_match_the_rows(self):
        self.assertEqual(self.report["warning_counts"], {
            "invalid_currency": 1,
            "invalid_date": 1,
            "invalid_remote": 1,
            "invalid_salary": 1,
            "invalid_timestamp": 1,
            "invalid_url": 1,
            "invalid_visa": 1,
            "missing_job_id": 1,
            "missing_title": 1,
            "negative_salary": 1,
        })
        self.assertEqual(self.report["country_counts"], {
            "DE": 5, "ES": 2, "NL": 3, "PL": 3, "PT": 3, "SE": 3,
        })
        self.assertEqual(self.report["currency_counts"], {"EUR": 18, "US": 1})
        self.assertEqual(self.report["remote_counts"], {"onsite": 5, "remote": 14})
        self.assertEqual(self.report["visa_counts"], {"no_visa": 6, "visa": 13})
        self.assertEqual(sum(self.report["country_counts"].values()), 19)

    def test_duplicate_is_the_second_r1017_row(self):
        self.assertEqual(self.report["duplicate_rows"], [{
            "row": 21,
            "job_id": "R-1017",
            "duplicate_of_row": 18,
            "reason": "job_id",
        }])

    def test_bad_values_are_flagged_not_crashed(self):
        _, jobs, _ = relocate_ops.load_snapshot(str(SAMPLE))
        by_id = {job["job_id"]: job for job in jobs}
        self.assertEqual(by_id["R-1001"]["posted_at"], "2026-12-01T08:30:00Z")
        self.assertEqual(by_id["R-1001"]["salary"], "78000.00")
        self.assertTrue(by_id["R-1001"]["remote"])
        self.assertTrue(by_id["R-1001"]["visa_sponsorship"])
        self.assertEqual(by_id["R-1004"]["posted_at"], "2026-12-04T00:00:00Z")
        self.assertFalse(by_id["R-1003"]["visa_sponsorship"])
        self.assertFalse(by_id["R-1005"]["remote"])
        self.assertEqual(by_id["R-1006"]["salary"], "")
        self.assertEqual(by_id["R-1007"]["url"], "")
        self.assertEqual(by_id["R-1008"]["posted_at"], "")
        self.assertEqual(by_id["R-1009"]["salary"], "-5000.00")
        self.assertEqual(by_id["R-1009"]["currency"], "US")
        self.assertEqual(by_id["R-1009"]["closes_at"], "")
        self.assertEqual(by_id["ROLE-0015"]["title"], "Data Analyst")
        self.assertEqual(by_id["R-1018"]["title"], "")
        self.assertEqual(by_id["R-1019"]["salary"], "55000.50")
        rows = {(item["row"], item["code"], item["field"]) for item in self.report["warnings"]}
        self.assertIn((4, "invalid_visa", "visa_sponsorship"), rows)
        self.assertIn((6, "invalid_remote", "remote"), rows)
        self.assertIn((7, "invalid_salary", "salary"), rows)
        self.assertIn((8, "invalid_url", "url"), rows)
        self.assertIn((9, "invalid_timestamp", "posted_at"), rows)
        self.assertIn((10, "negative_salary", "salary"), rows)
        self.assertIn((10, "invalid_currency", "currency"), rows)
        self.assertIn((10, "invalid_date", "closes_at"), rows)
        self.assertIn((16, "missing_job_id", "job_id"), rows)
        self.assertIn((19, "missing_title", "title"), rows)

    def test_strict_and_pack_schema(self):
        result = run_cli("audit", str(SAMPLE), "--strict")
        self.assertEqual(result.returncode, 1)
        result = run_cli("audit", str(PACK_SAMPLE), "--strict")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["accepted"], 5)
        self.assertEqual(report["warnings_count"], 0)
        _, jobs, _ = relocate_ops.load_snapshot(str(PACK_SAMPLE))
        self.assertEqual(jobs[0]["job_id"], "pack-0001")
        self.assertEqual(jobs[0]["employer"], "Nordwind Labs")
        self.assertEqual(jobs[0]["salary"], "78000.00")
        self.assertEqual(jobs[1]["salary"], "72000.50")
        self.assertEqual(jobs[3]["currency"], "USD")
        self.assertEqual(jobs[0]["captured_at"], "2026-12-01T09:00:00Z")
        self.assertEqual(jobs[0]["currency"], "EUR")

    def test_json_input_and_aliases(self):
        payload = [
            {"id": "J-1", "job_title": "Backend Engineer", "company_name": "Acme", "destination_country": "de",
             "salary": "70000", "currency": "eur", "relocation": "yes", "work_from_home": "no",
             "link": "https://example.test/j-1", "published_at": "2026-12-10T08:00:00+01:00",
             "expires_at": "2027-01-10", "fetched_at": "2026-12-15T10:00:00Z"},
            {"id": "J-2", "title": "Analyst", "employer": "Beta", "visa_sponsorship": "maybe", "comp_amount": "55000,25"},
        ]
        path = self.dir / "jobs.json"
        path.write_text(json.dumps({"jobs": payload}), encoding="utf-8")
        result = run_cli("audit", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["accepted"], 2)
        self.assertEqual(report["warning_counts"], {"invalid_visa": 1})
        _, jobs, _ = relocate_ops.load_snapshot(str(path))
        first, second = jobs
        self.assertEqual(first["job_id"], "J-1")
        self.assertEqual(first["country"], "DE")
        self.assertEqual(first["currency"], "EUR")
        self.assertTrue(first["visa_sponsorship"])
        self.assertFalse(first["remote"])
        self.assertEqual(first["posted_at"], "2026-12-10T07:00:00Z")
        self.assertEqual(first["closes_at"], "2027-01-10")
        self.assertEqual(second["salary"], "55000.25")
        self.assertEqual(second["source"], "import")

    def test_stdin_csv_and_bad_inputs(self):
        text = "job_id,title,employer,country\ntest-1,Developer,Acme,DE\n"
        result = run_cli("audit", "-", stdin_text=text)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["accepted"], 1)
        missing = run_cli("audit", str(self.dir / "nope.csv"))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("relocate-ops:", missing.stderr)
        bad = self.dir / "bad.json"
        bad.write_text('{"not": "a list"}', encoding="utf-8")
        result = run_cli("audit", str(bad))
        self.assertEqual(result.returncode, 2)
        self.assertIn("relocate-ops:", result.stderr)

    def test_version_flag(self):
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "relocate-ops 1.0.0")


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sample_review_summary_and_changes(self):
        out = self.dir / "review"
        result = run_cli("review", "examples/sample_jobs.csv", "examples/sample_jobs_next.csv", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "added": 2, "changed": 2, "closed": 2, "out": str(out),
            "rows_new": 19, "rows_old": 20, "unchanged": 15, "warnings_count": 10,
        })
        payload = json.loads((out / "changes.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["generated_by"], "relocate-ops 1.0.0")
        self.assertEqual(payload["summary"], {"added": 2, "changed": 2, "closed": 2, "unchanged": 15})
        changes = payload["changes"]
        self.assertEqual([(item["job_id"], item["change_type"]) for item in changes], [
            ("R-1020", "new"), ("R-1021", "new"),
            ("R-1002", "changed"), ("R-1013", "changed"),
            ("R-1009", "closed"), ("R-1018", "closed"),
        ])
        by_id = {item["job_id"]: item for item in changes}
        self.assertEqual(by_id["R-1002"]["changed_fields"], {
            "title": {"from": "Data Engineer", "to": "Senior Data Engineer"},
            "salary": {"from": "72000.00", "to": "76000.00"},
        })
        self.assertEqual(by_id["R-1013"]["changed_fields"], {
            "visa_sponsorship": {"from": True, "to": False},
            "salary": {"from": "58000.00", "to": "61000.00"},
        })
        self.assertEqual(by_id["R-1009"]["salary"], "-5000.00")
        self.assertEqual(by_id["R-1018"]["title"], "")
        self.assertEqual(by_id["R-1020"]["country"], "DE")

    def test_review_files_and_determinism(self):
        first = self.dir / "one"
        second = self.dir / "two"
        for out in (first, second):
            result = run_cli("review", "examples/sample_jobs.csv", "examples/sample_jobs_next.csv", "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("changes.json", "changes.csv", "review.md", "report.json"):
            self.assertEqual((first / name).read_bytes(), (second / name).read_bytes(), name)
        rows = list(csv.DictReader(io.StringIO((first / "changes.csv").read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0].keys(), {
            "Job ID", "Change Type", "Title", "Employer", "Country", "City", "Remote",
            "Visa Sponsorship", "Salary", "Currency", "Changed Fields", "URL",
        })
        by_id = {row["Job ID"]: row for row in rows}
        self.assertEqual(by_id["R-1002"]["Changed Fields"], "title; salary")
        self.assertEqual(by_id["R-1013"]["Changed Fields"], "visa_sponsorship; salary")
        self.assertEqual(by_id["R-1009"]["Change Type"], "closed")
        report = json.loads((first / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["warnings_count"], 10)
        self.assertEqual(report["old_report"]["accepted"], 19)
        self.assertEqual(report["new_report"]["warnings_count"], 0)
        self.assertEqual(report["warning_counts"]["invalid_visa"], 1)
        markdown = (first / "review.md").read_text(encoding="utf-8")
        self.assertIn("| Added | 2 |", markdown)
        self.assertIn("| Changed | 2 |", markdown)
        self.assertIn("| Closed | 2 |", markdown)
        self.assertIn("| Unchanged | 15 |", markdown)
        self.assertIn("title: Data Engineer -> Senior Data Engineer", markdown)
        self.assertIn("visa_sponsorship: true -> false", markdown)

    def test_captured_at_does_not_trigger_a_change(self):
        old = self.dir / "old.csv"
        new = self.dir / "new.csv"
        old.write_text(
            "job_id,title,employer,country,salary,currency,captured_at\n"
            "J-1,Developer,Acme,DE,70000,EUR,2026-12-01T00:00:00Z\n",
            encoding="utf-8",
        )
        new.write_text(
            "job_id,title,employer,country,salary,currency,captured_at\n"
            "J-1,Developer,Acme,DE,70000,EUR,2026-12-02T00:00:00Z\n",
            encoding="utf-8",
        )
        out = self.dir / "same"
        result = run_cli("review", str(old), str(new), "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["changed"], 0)
        self.assertEqual(json.loads(result.stdout)["unchanged"], 1)

    def test_strict_review_fails_on_warnings(self):
        out = self.dir / "strict"
        result = run_cli("review", "examples/sample_jobs.csv", "examples/sample_jobs_next.csv", "--out", str(out), "--strict")
        self.assertEqual(result.returncode, 1)
        self.assertTrue((out / "review.md").is_file())


class ShortlistTest(unittest.TestCase):
    def test_shortlist_table_json_and_csv(self):
        result = run_cli(
            "shortlist", str(SAMPLE), "--country", "de", "--visa-only", "--min-salary", "70000", "--currency", "eur"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[0].split(), ["JOB", "ID", "COUNTRY", "VISA", "SALARY", "ROLE"])
        self.assertEqual(len(lines), 4)
        for job_id in ("R-1001", "R-1012", "R-1016"):
            self.assertIn(job_id, result.stdout)
        self.assertNotIn("R-1006", result.stdout)

        result = run_cli(
            "shortlist", str(SAMPLE), "--country", "de", "--visa-only", "--min-salary", "70000", "--currency", "EUR",
            "--format", "json",
        )
        data = json.loads(result.stdout)
        self.assertEqual(data["count"], 3)
        self.assertEqual([job["job_id"] for job in data["jobs"]], ["R-1001", "R-1012", "R-1016"])
        self.assertEqual(data["filters"]["country"], "de")

        result = run_cli("shortlist", str(SAMPLE), "--remote-only", "--format", "csv")
        rows = list(csv.DictReader(io.StringIO(result.stdout)))
        self.assertEqual(len(rows), 14)
        self.assertTrue(all(row["remote"] == "true" for row in rows))
        self.assertEqual(rows[0]["job_id"], "R-1001")

    def test_shortlist_empty_message(self):
        result = run_cli("shortlist", str(SAMPLE), "--country", "JP")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No roles match these filters.", result.stdout)


class PaybackTest(unittest.TestCase):
    def test_default_model_matches_documented_values(self):
        result = run_cli("payback")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["monthly_time_value_usd"], "975.00")
        self.assertEqual(data["monthly_benefit_usd"], "975.00")
        self.assertEqual(data["payback_days"], "2.43")
        self.assertEqual(data["first_year_net_usd"], "11621.00")
        self.assertEqual(data["inputs"]["pack_price_usd"], "79")
        self.assertIn("benthepythondev.gumroad.com/l/pnjpnt", data["pack_url"])

    def test_override_flags_change_the_model(self):
        result = run_cli(
            "payback", "--hours-saved-weekly", "8", "--hourly-rate", "100",
            "--saas-monthly", "50", "--pack-price", "79",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["monthly_time_value_usd"], "3466.67")
        self.assertEqual(data["monthly_benefit_usd"], "3516.67")
        self.assertNotEqual(data["payback_days"], "2.43")
        self.assertGreater(float(data["first_year_net_usd"]), 40000)

    def test_zero_benefit_has_no_payback_days(self):
        data = relocate_ops.compute_payback(
            relocate_ops.Decimal("0"), relocate_ops.Decimal("45"),
            relocate_ops.Decimal("0"), relocate_ops.Decimal("79"),
        )
        self.assertIsNone(data["payback_days"])


class SampleRunTest(unittest.TestCase):
    def test_committed_sample_run_matches_a_fresh_audit(self):
        committed = json.loads(SAMPLE_RUN.read_text(encoding="utf-8"))
        _, jobs, report = relocate_ops.load_snapshot(str(SAMPLE))
        self.assertEqual(committed["generated_by"], "relocate-ops 1.0.0")
        self.assertEqual(committed["source"], "examples/sample_jobs.csv")
        self.assertEqual(committed["summary"], {
            "accepted": 19, "duplicates": 1, "rows_read": 20, "warnings_count": 10,
        })
        self.assertEqual(committed["jobs"], jobs)
        self.assertEqual(committed["report"], report)

    def test_committed_review_outputs_match_fresh_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = run_cli("review", "examples/sample_jobs.csv", "examples/sample_jobs_next.csv", "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                (out / "changes.json").read_text(encoding="utf-8"),
                (STARTER / "examples" / "sample_review.json").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "changes.csv").read_text(encoding="utf-8"),
                (STARTER / "examples" / "sample_changes.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "review.md").read_text(encoding="utf-8"),
                (STARTER / "examples" / "sample_review.md").read_text(encoding="utf-8"),
            )

    def test_no_em_or_en_dashes_in_starter_files(self):
        for path in (
            STARTER / "README.md", STARTER / "SKILL.md", STARTER / "llms.txt",
            STARTER / "index.html", STARTER / "relocate_ops.py", STARTER / "attrib.js",
            STARTER / "sample.js", SAMPLE, NEXT_SAMPLE, PACK_SAMPLE,
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)


if __name__ == "__main__":
    unittest.main()
