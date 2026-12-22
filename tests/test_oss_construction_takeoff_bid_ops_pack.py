"""Checks the public OSS Construction Takeoff & Bid Tracking Ops Pack starter folder and committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-construction-takeoff-bid-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/noheb"
REPO_URL = "https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack"
MIRROR_URL = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/construction-takeoff-bid-ops-pack-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack/main/"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-construction-takeoff-bid-ops-pack/construction-takeoff-bid-ops"


class OssConstructionTakeoffStarterTest(unittest.TestCase):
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
            "pyproject.toml",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "takeoffops/core.py",
            "takeoffops/review.py",
            "takeoffops/worksheet.py",
            "takeoffops/budget.py",
            "takeoffops/server.py",
            "takeoffops/cli.py",
            "examples/bid_revision_sample.csv",
            "examples/expected_flags.csv",
            "examples/sample_observations.csv",
            "examples/sample_flags.csv",
            "examples/sample_review.json",
            "examples/sample_review_summary.md",
            "examples/pack_schema_sample.csv",
            "examples/revision_worksheet.csv",
            "examples/expected_worksheet.csv",
            "examples/sample_worksheet_report.json",
            "examples/sample_worksheet_summary.md",
            "examples/time_budget_template.csv",
            "examples/sample_budget.json",
            "examples/sample-report.md",
            "examples/sample-pipeline.json",
            "examples/sample-deadlines.json",
            "examples/sample-takeoff.json",
            "templates/bid-log.csv",
            "templates/bid-config.json",
            "templates/README.md",
            "tests/test_takeoffops.py",
            "tests/test_reviewops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/bid-revision-review.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "construction-takeoff-bid-ops" / "SKILL.md").is_file())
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
        banned = (".html", ".htm", ".css", ".scss", ".woff", ".woff2", ".ttf", ".otf", ".eot", ".png")
        self.assertFalse([p for p in tracked if p.lower().endswith(banned)])
        self.assertFalse([p for p in tracked if "/build/" in p or ".egg-info/" in p or "__pycache__" in p])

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
        self.assertIn("takeoffops", json.dumps(context7))
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_docs_link_live_product_repo_postman_and_skills(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "construction-takeoff-bid-ops" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        scaffold = (ASSET / "templates" / "README.md").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn(POSTMAN, text)
            self.assertIn(SKILLS, text)
            self.assertIn("$139", text)
            self.assertIn("550 synthetic observations", text)
            self.assertIn("Level 2 framing 1", text)
            self.assertIn("15,000 USD", text)
            self.assertNotIn("benthepythondev00.github.io/oss-construction-takeoff-bid-ops-pack", text)
        for text in (readme, skill, llms, scaffold):
            self.assertIn(PRODUCT_URL, text)
        self.assertIn("utm_source=oss_starter", scaffold)
        self.assertIn("utm_source=oss_starter", llms)
        self.assertIn("utm_source=oss_starter", (ASSET / "templates" / "README.md").read_text(encoding="utf-8"))
        self.assertIn(MIRROR_URL, readme)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn("utm_source=skill_md", skill)
        self.assertIn("550 synthetic observations", llms)
        self.assertIn("13,653 bytes", llms)
        self.assertIn("$2,316,025.00", llms)
        self.assertIn("$2,316,025.00", readme)
        self.assertIn(
            "npx skills add benthepythondev00/oss-construction-takeoff-bid-ops-pack --skill construction-takeoff-bid-ops",
            readme,
        )
        self.assertTrue(skill.startswith("---\nname: construction-takeoff-bid-ops\n"))
        for heading in ("## When to use", "## Input schema", "## Rules", "## Limits"):
            self.assertIn(heading, skill)
        self.assertNotIn("https://benthepythondev00.github.io/oss-construction-takeoff-bid-ops-pack/", readme)

    def test_no_em_or_en_dashes_or_invisible_characters_in_asset(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)
                for ch in ("\u200b", "\u200c", "\u200d", "\u2060", "\ufeff"):
                    self.assertNotIn(ch, text)

    def test_examples_are_consistent_with_cli(self):
        expected_flags = (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8")
        self.assertEqual(
            expected_flags,
            "id,entity_name,metric_value,unit,captured_at,previous,change_percent\n"
            "level-2-framing-1,Level 2 framing 1,18000,USD,2026-12-02T09:00:00Z,15000,20\n"
            "level-2-framing-1,Level 2 framing 1,13500,USD,2026-12-04T09:00:00Z,18000,-25\n",
        )
        review = json.loads((ASSET / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        self.assertEqual(review["summary"]["observations"], 11)
        self.assertEqual(review["summary"]["series"], 3)
        self.assertEqual(review["summary"]["comparisons"], 8)
        self.assertEqual(review["summary"]["material_changes"], 4)
        self.assertEqual(review["summary"]["within_threshold"], 4)
        self.assertEqual(review["summary"]["duplicates_skipped"], 1)
        self.assertEqual(review["attribution"]["price_usd"], "139.00")
        self.assertEqual(review["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", review["attribution"]["paid_pack_url"])
        worksheet = json.loads((ASSET / "examples" / "sample_worksheet_report.json").read_text(encoding="utf-8"))
        self.assertEqual(worksheet["summary"]["revisions"], 5)
        self.assertEqual(worksheet["summary"]["packages"], 4)
        self.assertEqual(worksheet["summary"]["shared_packages"], 1)
        self.assertEqual(worksheet["summary"]["expected_mismatches"], 1)
        self.assertEqual(
            worksheet["summary"]["statuses"],
            {"Scope Review": 2, "Addendum Check": 1, "Ready": 2},
        )
        budget = json.loads((ASSET / "examples" / "sample_budget.json").read_text(encoding="utf-8"))
        self.assertEqual(budget["values"]["net_usd"], 250.0)
        self.assertEqual(budget["derived"]["hours_saved_per_month"], 10.0)
        self.assertEqual(budget["payback_days"], 16.68)
        self.assertEqual(budget["first_year_net_usd"], 2861.0)
        pipeline = json.loads((ASSET / "examples" / "sample-pipeline.json").read_text(encoding="utf-8"))
        self.assertEqual(pipeline["weighted_pipeline"], 2316025.0)
        self.assertEqual(pipeline["active_bids"], 16)
        self.assertEqual(pipeline["overdue_count"], 4)
        takeoff = json.loads((ASSET / "examples" / "sample-takeoff.json").read_text(encoding="utf-8"))
        self.assertEqual(takeoff["negative_margin_count"], 1)
        self.assertEqual(takeoff["margin_pct"], 12.96)
        deadlines = json.loads((ASSET / "examples" / "sample-deadlines.json").read_text(encoding="utf-8"))
        self.assertEqual(deadlines["count"], 16)
        rows = (ASSET / "templates" / "bid-log.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(rows), 21)
        self.assertTrue(rows[0].startswith("id,entity_name,metric_value,currency,captured_at"))
        self.assertFalse((ASSET / "templates" / "README.md").read_text(encoding="utf-8").startswith("---"))

    def test_cli_matches_expected_flags_worksheet_and_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            flags = Path(directory) / "flags.csv"
            review = subprocess.run(
                [
                    sys.executable, "-m", "takeoffops", "review",
                    "examples/bid_revision_sample.csv", "--threshold", "10",
                    "--csv", str(flags), "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(review.returncode, 0, review.stderr)
            self.assertEqual(flags.read_text(encoding="utf-8"), (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8"))
            worksheet = Path(directory) / "worksheet.csv"
            route = subprocess.run(
                [
                    sys.executable, "-m", "takeoffops", "worksheet",
                    "examples/revision_worksheet.csv", "--csv", str(worksheet), "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(route.returncode, 0, route.stderr)
            self.assertEqual(worksheet.read_text(encoding="utf-8"), (ASSET / "examples" / "expected_worksheet.csv").read_text(encoding="utf-8"))
            budget = subprocess.run(
                [
                    sys.executable, "-m", "takeoffops", "budget",
                    "examples/time_budget_template.csv", "--set", "minutes_saved=5",
                    "--set", "monthly_expenses_usd=50",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(budget.returncode, 0, budget.stderr)
            payload = json.loads(budget.stdout)
            self.assertEqual(payload["payback_days"], 16.68)
            self.assertEqual(payload["first_year_net_usd"], 2861.0)

    def test_generated_python_artifacts_are_not_tracked(self):
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("build/", ignore)
        self.assertIn("*.egg-info/", ignore)
        self.assertFalse((ASSET / "build").exists())
        self.assertFalse(list(ASSET.glob("*.egg-info")))


if __name__ == "__main__":
    unittest.main()
