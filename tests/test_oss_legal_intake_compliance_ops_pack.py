"""Checks the public OSS Legal Intake & Compliance Ops Pack starter folder and its committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-legal-intake-compliance-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/umnkgs"
REPO_URL = "https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/legal-intake-compliance-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-legal-intake-compliance-ops-pack/main/"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-legal-intake-compliance-ops-pack/legal-intake-compliance-ops"


class OssLegalIntakeStarterTest(unittest.TestCase):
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
            "intakeops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/intake_team_sample.csv",
            "examples/expected_flags.csv",
            "examples/sample_observations.csv",
            "examples/pack_schema_sample.csv",
            "examples/intake_worksheet.csv",
            "examples/expected_queues.csv",
            "examples/time_budget_template.csv",
            "examples/sample_flags.csv",
            "examples/sample_review.json",
            "examples/sample_review_summary.md",
            "examples/sample_route_report.json",
            "examples/sample_route_summary.md",
            "tests/test_intakeops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/legal-intake-review.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "legal-intake-compliance-ops" / "SKILL.md").is_file())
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
                "/observations",
                "/observations/{id}",
                "/series",
                "/changes",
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
            "/observations",
            "/observations/{{id}}",
            "/series",
            "/changes",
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
        self.assertIn("intakeops.py", json.dumps(context7))
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_docs_link_live_product_repo_postman_and_skills(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "legal-intake-compliance-ops" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn(POSTMAN, text)
            self.assertIn(SKILLS, text)
            self.assertIn("$129", text)
            self.assertIn("400 synthetic observations", text)
            self.assertNotIn("benthepythondev00.github.io/oss-legal-intake-compliance-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn("utm_source=agent-skill", skill)
        self.assertIn(
            "python3 intakeops.py review examples/intake_team_sample.csv --threshold 10",
            readme,
        )
        self.assertIn("python3 intakeops.py route examples/intake_worksheet.csv", readme)
        self.assertIn(
            "npx skills add benthepythondev00/oss-legal-intake-compliance-ops-pack --skill legal-intake-compliance-ops",
            readme,
        )
        self.assertTrue(skill.startswith("---\nname: legal-intake-compliance-ops\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_examples_are_consistent_with_cli(self):
        sample = (ASSET / "examples" / "intake_team_sample.csv").read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 5)
        expected = (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8")
        self.assertEqual(
            expected,
            "id,entity_name,metric_value,unit,captured_at,previous,change_percent\n"
            "intake-team-1,Intake team 1,72,cases,2026-12-02T09:00:00Z,60,20\n"
            "intake-team-1,Intake team 1,54,cases,2026-12-04T09:00:00Z,72,-25\n",
        )
        report = json.loads((ASSET / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["observations"], 11)
        self.assertEqual(report["summary"]["series"], 3)
        self.assertEqual(report["summary"]["comparisons"], 8)
        self.assertEqual(report["summary"]["material_changes"], 5)
        self.assertEqual(report["summary"]["within_threshold"], 3)
        self.assertEqual(report["summary"]["duplicates_skipped"], 1)
        self.assertEqual(report["attribution"]["price_usd"], "129.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])
        route = json.loads(
            (ASSET / "examples" / "sample_route_report.json").read_text(encoding="utf-8")
        )
        self.assertEqual(route["summary"]["submissions"], 4)
        self.assertEqual(route["summary"]["matters"], 3)
        self.assertEqual(route["summary"]["shared_matters"], 1)
        self.assertEqual(route["summary"]["expected_mismatches"], 0)
        self.assertEqual(
            route["summary"]["queues"],
            {"Duplicate": 1, "Form": 1, "Assign": 1, "Review": 1},
        )
        self.assertEqual(
            (ASSET / "examples" / "expected_queues.csv").read_text(encoding="utf-8"),
            "submission,matter_ref,duplicate,form_complete,owner_assigned,queue,expected_queue,flags\n"
            "S01,M01,0,1,1,Review,Review,shared_matter\n"
            "S02,M01,1,1,0,Duplicate,Duplicate,\"duplicate_submission,unassigned_owner,shared_matter\"\n"
            "S03,M02,0,0,1,Form,Form,incomplete_form\n"
            "S04,M03,0,1,0,Assign,Assign,unassigned_owner\n",
        )

    def test_cli_matches_expected_flags_route_and_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            flags = Path(directory) / "flags.csv"
            review = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "intakeops.py"),
                    "review",
                    str(ASSET / "examples" / "intake_team_sample.csv"),
                    "--threshold",
                    "10",
                    "--csv",
                    str(flags),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(review.returncode, 0, review.stderr)
            self.assertEqual(
                flags.read_text(encoding="utf-8"),
                (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8"),
            )
            queues = Path(directory) / "queues.csv"
            route = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "intakeops.py"),
                    "route",
                    str(ASSET / "examples" / "intake_worksheet.csv"),
                    "--csv",
                    str(queues),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(route.returncode, 0, route.stderr)
            self.assertEqual(
                queues.read_text(encoding="utf-8"),
                (ASSET / "examples" / "expected_queues.csv").read_text(encoding="utf-8"),
            )
        budget = subprocess.run(
            [
                sys.executable,
                str(ASSET / "intakeops.py"),
                "budget",
                str(ASSET / "examples" / "time_budget_template.csv"),
                "--set",
                "minutes_saved=5",
                "--set",
                "monthly_expenses_usd=50",
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(budget.returncode, 0, budget.stderr)
        payload = json.loads(budget.stdout)
        self.assertEqual(payload["values"]["net_usd"], 250.0)
        self.assertEqual(payload["formula"], "=B2*B3/60*B4-B5")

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
