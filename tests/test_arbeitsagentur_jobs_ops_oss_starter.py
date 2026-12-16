"""Truth checks for the free arbeitsagentur-jobs-ops-pack OSS starter (job-ops).

Runs the committed CLI on the committed examples and checks the counts, warnings,
files, monitor state and documentation that a reader is told to expect.
"""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "arbeitsagentur-jobs-ops-pack"
CLI = STARTER / "job_ops.py"
SAMPLE = STARTER / "examples" / "sample_jobs.csv"
JSON_SAMPLE = STARTER / "examples" / "sample_jobs.json"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
SAMPLE_RUN = STARTER / "examples" / "sample_run.json"
PAGE = STARTER / "index.html"
README = STARTER / "README.md"
SKILL = STARTER / "SKILL.md"
LLMS = STARTER / "llms.txt"
ATTRIB = STARTER / "attrib.js"
SAMPLE_JS = STARTER / "sample.js"
PACK_URL = "https://benthepythondev.gumroad.com/l/zepsx"


def load_module():
    spec = importlib.util.spec_from_file_location("job_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


job_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class NormalizeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        r = run_cli("normalize", str(SAMPLE), "--out", str(self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.records = [
            json.loads(line)
            for line in (self.out / "jobs.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.handoff = json.loads((self.out / "jobs_handoff.json").read_text(encoding="utf-8"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "accepted": 19,
            "duplicates": 1,
            "out": str(self.out),
            "rows_read": 20,
            "warnings_count": 10,
        })

    def test_counts_match_the_rows(self):
        self.assertEqual(self.report["warning_counts"], {
            "invalid_currency": 1,
            "invalid_date": 1,
            "invalid_remote": 2,
            "invalid_salary": 2,
            "invalid_timestamp": 1,
            "invalid_url": 1,
            "missing_job_id": 1,
            "negative_salary": 1,
        })
        self.assertEqual(self.report["city_counts"], {
            "Berlin": 6, "Bremen": 1, "Dresden": 1, "Hamburg": 5,
            "Hannover": 1, "Koeln": 1, "Leipzig": 1, "Muenchen": 2, "Rostock": 1,
        })
        self.assertEqual(self.report["currency_counts"], {"EUR": 18, "US": 1})
        self.assertEqual(self.report["remote_counts"], {"onsite": 13, "remote": 6})
        self.assertEqual(sum(self.report["city_counts"].values()), 19)
        self.assertEqual(self.report["accepted"], len(self.records))
        self.assertEqual(self.handoff["count"], 19)
        self.assertEqual(self.handoff["generated_by"], "job-ops 1.0.0")

    def test_duplicate_is_the_second_a_1001_row(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual([(r["row"], r["job_id"], r["duplicate_of_row"], r["reason"]) for r in rows], [
            ("20", "A-1001", "1", "job_id"),
        ])
        ids = [r["job_id"] for r in self.records]
        self.assertEqual(ids.count("A-1001"), 1)

    def test_bad_values_are_flagged_not_crashed(self):
        by_id = {r["job_id"]: r for r in self.records}
        self.assertEqual(by_id["A-1001"]["published_at"], "2026-12-10T07:30:00Z")
        self.assertTrue(by_id["A-1001"]["remote"])
        self.assertEqual(by_id["A-1001"]["salary"], "72000.00")
        self.assertEqual(by_id["A-1003"]["published_at"], "2026-12-08T00:00:00Z")
        self.assertFalse(by_id["A-1005"]["remote"])
        self.assertIsNone(by_id["A-1006"]["salary"])
        self.assertEqual(by_id["A-1007"]["url"], "")
        self.assertIsNone(by_id["A-1008"]["published_at"])
        self.assertEqual(by_id["A-1009"]["salary"], "-1000.00")
        self.assertIsNone(by_id["A-1010"]["entry_date"])
        self.assertEqual(by_id["A-1010"]["currency"], "US")
        self.assertEqual(by_id["A-1018"]["currency"], "EUR")
        self.assertFalse(by_id["A-1018"]["remote"])
        self.assertEqual(by_id["A-1019"]["title"], "")
        self.assertIsNone(by_id["A-1019"]["salary"])
        self.assertEqual(by_id["JOB-0012"]["title"], "Sachbearbeiter Buchhaltung")
        codes = {(w["row"], w["code"], w["field"]) for w in self.report["warnings"]}
        self.assertIn((5, "invalid_remote", "remote"), codes)
        self.assertIn((6, "invalid_salary", "salary"), codes)
        self.assertIn((7, "invalid_url", "url"), codes)
        self.assertIn((8, "invalid_timestamp", "published_at"), codes)
        self.assertIn((9, "negative_salary", "salary"), codes)
        self.assertIn((10, "invalid_date", "entry_date"), codes)
        self.assertIn((10, "invalid_currency", "currency"), codes)
        self.assertIn((12, "missing_job_id", "job_id"), codes)
        self.assertIn((18, "invalid_remote", "remote"), codes)
        self.assertIn((19, "invalid_salary", "salary"), codes)

    def test_sheets_csv_header_and_rows(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "sheets.csv").read_text(encoding="utf-8"))))
        self.assertEqual(rows[0].keys(), {
            "Job ID", "Title", "Occupation", "Employer", "City", "Region", "Remote",
            "Remote Type", "Full Time", "Salary", "Currency", "Published At", "Entry Date", "URL",
        })
        self.assertEqual(len(rows), 19)
        self.assertEqual(rows[0]["Job ID"], "A-1001")
        self.assertEqual(rows[0]["Remote"], "true")
        self.assertEqual(rows[0]["Salary"], "72000.00")

    def test_outputs_are_deterministic(self):
        out2 = Path(self.tmp.name) / "out2"
        r = run_cli("normalize", str(SAMPLE), "--out", str(out2))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("jobs.jsonl", "jobs_handoff.json", "sheets.csv", "duplicates.csv", "report.json"):
            self.assertEqual((self.out / name).read_bytes(), (out2 / name).read_bytes(), name)

    def test_strict_and_audit(self):
        r = run_cli("audit", str(SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["warnings_count"], 10)
        r = run_cli("audit", str(SAMPLE), "--strict")
        self.assertEqual(r.returncode, 1)
        r = run_cli("normalize", str(SAMPLE), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(json.loads(r.stdout)["strict_failed"])

    def test_json_input_and_alias_mapping(self):
        out = Path(self.tmp.name) / "json"
        r = run_cli("normalize", str(JSON_SAMPLE), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "accepted": 4, "duplicates": 0, "out": str(out), "rows_read": 4, "warnings_count": 1,
        })
        records = {j["job_id"]: j for j in map(json.loads, (out / "jobs.jsonl").read_text(encoding="utf-8").splitlines())}
        self.assertEqual(records["J-2001"]["published_at"], "2026-12-11T06:00:00Z")
        self.assertEqual(records["J-2002"]["salary"], "45000.50")
        self.assertEqual(records["J-2002"]["currency"], "EUR")
        self.assertFalse(records["J-2002"]["full_time"])
        self.assertTrue(records["J-2003"]["remote"])
        self.assertEqual(records["J-2003"]["published_at"], "2026-12-09T00:00:00Z")
        report = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["warning_counts"], {"invalid_full_time": 1})

    def test_pack_five_column_schema_maps_cleanly(self):
        r = run_cli("audit", str(PACK_SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["accepted"], 5)
        self.assertEqual(report["warnings_count"], 0)
        out = Path(self.tmp.name) / "pack"
        r = run_cli("normalize", str(PACK_SAMPLE), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr)
        record = json.loads((out / "jobs.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(record["job_id"], "pack-0001")
        self.assertEqual(record["employer"], "Nordwind Software GmbH")
        self.assertEqual(record["salary"], "72000.00")
        self.assertEqual(record["currency"], "EUR")
        self.assertEqual(record["captured_at"], "2026-12-01T09:00:00Z")

    def test_stdin_csv_and_bad_input(self):
        text = "id,title,employer,city\nS-1,Developer,Acme,Berlin\n"
        out = Path(self.tmp.name) / "stdin"
        r = run_cli("normalize", "-", "--out", str(out), stdin_text=text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["accepted"], 1)
        bad = Path(self.tmp.name) / "bad.json"
        bad.write_text('{"not": "a list"}', encoding="utf-8")
        r = run_cli("audit", str(bad))
        self.assertEqual(r.returncode, 2)
        self.assertIn("job-ops:", r.stderr)


class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.state = self.dir / "state.json"

    def tearDown(self):
        self.tmp.cleanup()

    def _write(self, name: str, rows) -> Path:
        path = self.dir / name
        path.write_text(json.dumps(rows), encoding="utf-8")
        return path

    def test_first_run_then_unchanged_then_new_and_changed(self):
        v1 = self._write("v1.json", [
            {"id": "J-1", "title": "Developer", "employer": "Acme", "city": "Berlin", "salary": "70000", "currency": "EUR", "captured_at": "2026-12-01T00:00:00Z"},
            {"id": "J-2", "title": "Analyst", "employer": "Beta", "city": "Hamburg", "salary": "60000", "currency": "EUR"},
            {"id": "J-3", "title": "Tester", "employer": "Gamma", "city": "Bremen", "salary": "50000", "currency": "EUR"},
        ])
        out1 = self.dir / "m1"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out1), "--monitor-id", "test-search", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {
            "accepted": 3, "changed": 0, "duplicates": 0, "monitor_id": "test-search",
            "new": 3, "out": str(out1), "rows_read": 3, "unchanged": 0, "warnings_count": 0,
        })
        self.assertEqual(len((out1 / "new_jobs.jsonl").read_text(encoding="utf-8").splitlines()), 3)
        self.assertEqual(json.loads((out1 / "new_jobs.json").read_text(encoding="utf-8"))["count"], 3)
        with (out1 / "new_jobs.csv").open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["Change Type"], "new")

        out2 = self.dir / "m2"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out2), "--monitor-id", "test-search", "--now", "2026-12-15T11:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["new"], 0)
        self.assertEqual(json.loads(r.stdout)["unchanged"], 3)
        self.assertEqual(json.loads((out2 / "new_jobs.json").read_text(encoding="utf-8"))["jobs"], [])

        v2 = self._write("v2.json", [
            {"id": "J-1", "title": "Developer", "employer": "Acme", "city": "Berlin", "salary": "70000", "currency": "EUR", "captured_at": "2026-12-16T00:00:00Z"},
            {"id": "J-2", "title": "Senior Analyst", "employer": "Beta", "city": "Hamburg", "salary": "64000", "currency": "EUR"},
            {"id": "J-3", "title": "Tester", "employer": "Gamma", "city": "Bremen", "salary": "50000", "currency": "EUR"},
            {"id": "J-4", "title": "Designer", "employer": "Delta", "city": "Koeln", "salary": "55000", "currency": "EUR"},
        ])
        out3 = self.dir / "m3"
        r = run_cli("monitor", str(v2), "--state", str(self.state), "--out", str(out3), "--monitor-id", "test-search", "--now", "2026-12-16T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual((summary["new"], summary["changed"], summary["unchanged"]), (1, 1, 2))
        emitted = [json.loads(line) for line in (out3 / "new_jobs.jsonl").read_text(encoding="utf-8").splitlines()]
        by_id = {row["job_id"]: row for row in emitted}
        self.assertEqual(set(by_id), {"J-2", "J-4"})
        self.assertEqual(by_id["J-2"]["change_type"], "changed")
        self.assertEqual(by_id["J-4"]["change_type"], "new")
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(state["monitor_id"], "test-search")
        self.assertEqual(state["jobs"]["J-1"]["first_seen"], "2026-12-15T10:00:00Z")
        self.assertEqual(state["jobs"]["J-1"]["last_seen"], "2026-12-16T10:00:00Z")
        self.assertEqual(state["jobs"]["J-2"]["last_changed"], "2026-12-16T10:00:00Z")

    def test_dry_run_leaves_state_untouched_and_wrong_monitor_id_fails(self):
        v1 = self._write("v1.json", [{"id": "J-1", "title": "Developer", "currency": "EUR"}])
        out = self.dir / "dry"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "one", "--dry-run", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(self.state.exists())
        self.assertEqual(len((out / "new_jobs.jsonl").read_text(encoding="utf-8").splitlines()), 1)

        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "one", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--monitor-id", "two", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 2)
        self.assertIn("belongs to monitor_id", r.stderr)

    def test_duplicate_rows_are_reported_by_monitor(self):
        v1 = self._write("dup.json", [
            {"id": "J-1", "title": "Developer", "salary": "70000"},
            {"id": "J-1", "title": "Developer", "salary": "71000"},
        ])
        out = self.dir / "dup"
        r = run_cli("monitor", str(v1), "--state", str(self.state), "--out", str(out), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual((summary["accepted"], summary["duplicates"], summary["new"]), (1, 1, 1))
        self.assertEqual(json.loads((out / "report.json").read_text(encoding="utf-8"))["duplicates"], 1)


class PaybackTest(unittest.TestCase):
    def test_default_model_matches_documented_values(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "1126.67")
        self.assertEqual(result["monthly_benefit_usd"], "1126.67")
        self.assertEqual(result["payback_days"], "2.67")
        self.assertEqual(result["first_year_net_usd"], "13421.04")
        self.assertEqual(result["inputs"]["pack_price_usd"], "99")

    def test_override_flags_change_the_model(self):
        r = run_cli("payback", "--hours-saved-weekly", "8", "--hourly-rate", "100", "--saas-monthly", "50", "--pack-price", "99")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "3466.67")
        self.assertEqual(result["monthly_benefit_usd"], "3516.67")
        self.assertNotEqual(result["payback_days"], "2.67")
        self.assertGreater(float(result["first_year_net_usd"]), 40000)

    def test_zero_benefit_has_no_payback_days(self):
        result = job_ops.compute_payback(
            job_ops.Decimal("0"), job_ops.Decimal("65"), job_ops.Decimal("0"), job_ops.Decimal("99")
        )
        self.assertIsNone(result["payback_days"])


class SampleRunTest(unittest.TestCase):
    def test_committed_sample_run_matches_a_fresh_normalize(self):
        committed = json.loads(SAMPLE_RUN.read_text(encoding="utf-8"))
        rows = job_ops.load_rows(str(SAMPLE))
        jobs, duplicates, warnings = job_ops.normalize_rows(rows)
        report = job_ops.build_report(rows, jobs, duplicates, warnings)
        self.assertEqual(committed["generated_by"], "job-ops 1.0.0")
        self.assertEqual(committed["source"], "examples/sample_jobs.csv")
        self.assertEqual(committed["summary"], {
            "accepted": 19, "duplicates": 1, "rows_read": 20, "warnings_count": 10,
        })
        self.assertEqual(committed["jobs"], jobs)
        self.assertEqual(committed["report"], report)
        self.assertEqual(len(committed["jobs"]), 19)


class DocsTest(unittest.TestCase):
    def test_version_flag(self):
        r = run_cli("--version")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "job-ops 1.0.0")

    def test_readme_skill_llms_state_commands_and_attribution(self):
        readme = README.read_text(encoding="utf-8")
        skill = SKILL.read_text(encoding="utf-8")
        llms = LLMS.read_text(encoding="utf-8")
        for needle in (
            "python3 job_ops.py normalize examples/sample_jobs.csv --out out",
            '"accepted": 19, "duplicates": 1',
            'rows_read": 20',
            'warnings_count": 10',
            "$1,126.67",
            "$13,421.04",
            "2.67 days",
            PACK_URL,
            "$99 one-time",
        ):
            self.assertIn(needle, readme)
        self.assertIn("python3 job_ops.py monitor", readme)
        self.assertIn("Free CLI and docs", skill)
        self.assertIn("https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/", skill)
        self.assertIn(PACK_URL, skill)
        self.assertIn("https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/", llms)
        self.assertIn(PACK_URL, llms)
        self.assertIn("MIT", llms)

    def test_page_metadata_schema_and_links(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("aggregateRating", html)
        self.assertNotIn('"ratingValue"', html)
        self.assertNotIn('"@type": "Product"', html)
        self.assertIn('<link rel="canonical" href="https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/">', html)
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertIn('href="https://benthepythondev.gumroad.com/l/zepsx?utm_source=github_oss&amp;utm_medium=docs_page&amp;utm_campaign=factory_bundles"', html)
        self.assertIn("https://listingrail.com/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/", html)
        self.assertEqual(html.count("<details>"), 5)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        nodes = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(set(nodes), {"WebPage", "SoftwareApplication", "HowTo", "FAQPage"})
        self.assertEqual(nodes["SoftwareApplication"]["offers"]["price"], "0")
        self.assertEqual(len(nodes["HowTo"]["step"]), 3)
        self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), 5)
        # Every relative file link on the page resolves to a committed file.
        for href in re.findall(r'href="([^"#:]+)"', html):
            if href.startswith("/"):
                continue
            self.assertTrue((STARTER / href).exists(), href)

    def test_page_has_self_hosted_type_dark_mode_and_interactive_preview(self):
        html = PAGE.read_text(encoding="utf-8")
        for needle in (
            '@font-face{font-family:"Space Grotesk"',
            '@font-face{font-family:"IBM Plex Sans"',
            '@font-face{font-family:"JetBrains Mono"',
            "fonts/space-grotesk-var.woff2",
            "fonts/ibm-plex-sans-var.woff2",
            "fonts/jetbrains-mono-var.woff2",
            "@media (prefers-color-scheme: dark)",
            'id="sample-list"',
            'id="sample-search"',
            'id="inspector-detail"',
            '<script src="sample.js" defer></script>',
        ):
            self.assertIn(needle, html)
        self.assertNotIn("system-ui", html)
        self.assertNotIn('class="tags"', html)
        for font in ("space-grotesk-var.woff2", "ibm-plex-sans-var.woff2", "jetbrains-mono-var.woff2"):
            self.assertGreater((STARTER / "fonts" / font).stat().st_size, 10000)
        # Both viewport CTAs and the guide carry attribution hooks.
        self.assertGreaterEqual(html.count("data-attrib"), 1)
        self.assertGreaterEqual(html.count("data-gumroad"), 3)

    def test_page_has_gtm_and_first_party_attribution(self):
        html = PAGE.read_text(encoding="utf-8")
        attrib = ATTRIB.read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn("googletagmanager.com/gtm.js", html)
        self.assertIn("googletagmanager.com/ns.html", html)
        self.assertIn('<script src="attrib.js" defer></script>', html)
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(f'"{key}"', attrib)
        for needle in (
            "localStorage",
            "document.cookie",
            "URLSearchParams",
            "decodeURIComponent",
            "pricing_view",
            "checkout_start",
            "session_id",
            "data-attrib",
            "data-gumroad",
            "dataLayer",
        ):
            self.assertIn(needle, attrib)

    def test_sample_inspector_script_fetches_the_committed_run(self):
        script = SAMPLE_JS.read_text(encoding="utf-8")
        for needle in ("examples/sample_run.json", "sample-list", "sample-search", "inspector-detail", "aria-pressed"):
            self.assertIn(needle, script)

    def test_no_em_or_en_dashes_in_any_starter_file(self):
        for path in (
            README, SKILL, LLMS, PAGE, ATTRIB, SAMPLE_JS,
            STARTER / "job_ops.py", STARTER / "examples" / "sample_jobs.csv",
        ):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, path.name)
            self.assertNotIn("\u2013", text, path.name)


if __name__ == "__main__":
    unittest.main()
