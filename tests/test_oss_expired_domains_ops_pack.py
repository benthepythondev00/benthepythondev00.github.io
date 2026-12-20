"""Checks the public OSS Expired Domains Ops Pack starter folder and its committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-expired-domains-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/yvjml"
REPO_URL = "https://github.com/benthepythondev00/oss-expired-domains-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-expired-domains-ops-pack/main/"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops"
STALE = (
    "price change",
    "price-change",
    "Flag material",
    "+10%",
    "-25.45%",
    "metric_value",
    "captured_at",
    "minimumPercent",
    "onlyPriceDrops",
    "maxMetricValue",
    "START-HERE",
)


class OssExpiredDomainsStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_folder_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for name in (
            "domain_ops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/reference_sample.csv",
            "examples/expected_reference.json",
            "examples/expected_reference.csv",
            "examples/sample_snapshots.csv",
            "examples/sample_domains.csv",
            "examples/sample_report.json",
            "examples/sample_summary.md",
            "examples/time_budget_template.csv",
            "tests/test_domain_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/expiry-split.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "expired-domains-ops" / "SKILL.md").is_file())
        for pattern in (
            "*.html",
            "*.htm",
            "*.css",
            "*.scss",
            "*.jsx",
            "*.tsx",
            "*.vue",
            "*.svelte",
            "*.astro",
            "*.woff",
            "*.woff2",
            "*.png",
        ):
            self.assertEqual(list(ASSET.rglob(pattern)), [], pattern)
        tracked = subprocess.run(
            ["git", "ls-files", str(ASSET.relative_to(ROOT))],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines()
        banned = (".html", ".htm", ".css", ".scss", ".woff", ".woff2", ".ttf", ".otf", ".eot")
        self.assertFalse([p for p in tracked if p.lower().endswith(banned)])

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {
                "/health",
                "/schema",
                "/summary",
                "/domains",
                "/domains/{domain}",
                "/buckets",
                "/snapshots",
            },
        )
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")
        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in (
            "/health",
            "/schema",
            "/summary",
            "/domains",
            "/domains/{{domain}}",
            "/buckets",
            "/snapshots",
        ):
            self.assertIn(route, raw_urls)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertIn(RAW + "SKILL.md", prop_urls)
        self.assertIn(REPO_URL, prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        self.assertIn(SKILLS, prop_urls)
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("domain_ops.py", json.dumps(context7))
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_docs_link_live_product_repo_postman_and_skills(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "expired-domains-ops" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn(POSTMAN, text)
            self.assertIn(SKILLS, text)
            self.assertIn("$59", text)
            self.assertIn("400 synthetic rows", text)
            self.assertIn("available_confirmed", text)
            self.assertIn("upcoming_expiry", text)
            self.assertIn("status_changed", text)
            self.assertIn("past_expiry_status_unconfirmed", text)
            self.assertNotIn("benthepythondev00.github.io/expired-domains-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn("utm_source=agent-skill", skill)
        self.assertIn(
            "python3 domain_ops.py split examples/reference_sample.csv --upcoming-days 30",
            readme,
        )
        self.assertIn("python3 domain_ops.py budget examples/time_budget_template.csv", readme)
        self.assertIn(
            "npx skills add benthepythondev00/oss-expired-domains-ops-pack --skill expired-domains-ops",
            readme,
        )
        self.assertTrue(skill.startswith("---\nname: expired-domains-ops\n"))
        for heading in (
            "## When to use",
            "## Run it",
            "## Input schema",
            "## What it computes",
            "## Limits",
        ):
            self.assertIn(heading, skill)
        request = urllib.request.Request(
            SKILLS,
            headers={"User-Agent": "Mozilla/5.0 (compatible; oss-funnel-link-check/1.0)"},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            self.assertEqual(response.status, 200)
            body = response.read().decode("utf-8", "replace")
        lower_body = body.lower()
        self.assertIn("expired-domains-ops", body)
        self.assertIn("domain expiry and status split", lower_body)
        self.assertNotIn("available in this repository", lower_body)
        self.assertNotIn("isn’t available", lower_body)
        self.assertNotIn("isn't available", lower_body)

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)
                if not str(path.relative_to(ASSET)).startswith("tests/"):
                    lower = text.lower()
                    for stale in STALE:
                        self.assertNotIn(stale.lower(), lower)
                    self.assertNotIn("benthepythondev00.github.io/expired-domains-ops-pack", lower)

    def test_examples_are_consistent_with_cli(self):
        sample = (ASSET / "examples" / "reference_sample.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 6)
        expected = (ASSET / "examples" / "expected_reference.csv").read_text(encoding="utf-8")
        self.assertEqual(
            expected,
            "domain,bucket,previous_status,current_status,expiry_date,days_to_expiry,available_confirmed,availability_note\n"
            "alpha.example,upcoming_expiry,active,active,2026-12-25,6,false,Expiration date alone never establishes registration availability.\n"
            "beta.example,status_changed,active,pending_delete,2026-12-10,-9,false,Expiration date alone never establishes registration availability.\n"
            "gamma.example,past_expiry_status_unconfirmed,,active,2026-12-01,-18,false,Expiration date alone never establishes registration availability.\n",
        )
        expected_json = json.loads(
            (ASSET / "examples" / "expected_reference.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(expected_json), 3)
        self.assertEqual(
            [item["bucket"] for item in expected_json],
            ["upcoming_expiry", "status_changed", "past_expiry_status_unconfirmed"],
        )
        self.assertTrue(all(item["available_confirmed"] is False for item in expected_json))
        report = json.loads((ASSET / "examples" / "sample_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["rows_read"], 17)
        self.assertEqual(report["summary"]["snapshots"], 16)
        self.assertEqual(report["summary"]["domains"], 9)
        self.assertEqual(report["summary"]["duplicates_skipped"], 1)
        self.assertEqual(report["summary"]["needs_review"], 7)
        self.assertEqual(
            report["summary"]["buckets"],
            {
                "upcoming_expiry": 3,
                "status_changed": 2,
                "past_expiry_status_unconfirmed": 2,
                "monitored_unchanged": 2,
            },
        )
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])
        self.assertEqual(report["summary"]["available_confirmed_true"], 0)

    def test_cli_matches_expected_reference_split_and_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            domains = Path(directory) / "domains.csv"
            report = Path(directory) / "report.json"
            split = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "domain_ops.py"),
                    "split",
                    str(ASSET / "examples" / "reference_sample.csv"),
                    "--csv",
                    str(domains),
                    "--json",
                    str(report),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(split.returncode, 0, split.stderr)
            self.assertEqual(
                domains.read_text(encoding="utf-8"),
                (ASSET / "examples" / "expected_reference.csv").read_text(encoding="utf-8"),
            )
            payload = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(
                payload["domains"],
                json.loads((ASSET / "examples" / "expected_reference.json").read_text(encoding="utf-8")),
            )
            sample_domains = Path(directory) / "sample_domains.csv"
            sample_summary = Path(directory) / "sample_summary.md"
            sample_report = Path(directory) / "sample_report.json"
            sample = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "domain_ops.py"),
                    "split",
                    str(ASSET / "examples" / "sample_snapshots.csv"),
                    "--csv",
                    str(sample_domains),
                    "--md",
                    str(sample_summary),
                    "--json",
                    str(sample_report),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(sample.returncode, 0, sample.stderr)
            self.assertEqual(
                sample_domains.read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample_domains.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                sample_summary.read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample_summary.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                sample_report.read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample_report.json").read_text(encoding="utf-8"),
            )
        budget = subprocess.run(
            [
                sys.executable,
                str(ASSET / "domain_ops.py"),
                "budget",
                str(ASSET / "examples" / "time_budget_template.csv"),
                "--set",
                "monthly_records=600",
                "--set",
                "minutes_saved_per_record=1",
                "--set",
                "monthly_cost_usd=50",
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(budget.returncode, 0, budget.stderr)
        payload = json.loads(budget.stdout)
        self.assertEqual(payload["values"]["hours_saved_per_month"], 10.0)
        self.assertEqual(payload["values"]["net_monthly_savings_usd"], 600.0)
        self.assertEqual(payload["formula"], "=C6*C3-C5")
        self.assertEqual(payload["hours_formula"], "=C2*C4/60")

    def test_mirror_folder_is_repo_only_source_sync(self):
        note = (ROOT / "changes" / "job_be1e38adb63d42d7.md").read_text(encoding="utf-8")
        self.assertIn("source sync only", note.lower())
        self.assertIn("no hosted html", note.lower())
        self.assertNotIn("deploys with this PR on merge", note)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("oss-expired-domains-ops-pack/", readme)
        self.assertNotIn("oss-expired-domains-ops-pack/", (ROOT / "llms.txt").read_text(encoding="utf-8"))

    def test_retired_host_guard_passes(self):
        result = subprocess.run(
            [sys.executable, "scripts/retire_stale_copies.py", "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
