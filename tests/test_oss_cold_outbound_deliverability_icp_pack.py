"""Checks the public OSS Cold Outbound Deliverability & ICP Ops Pack starter bundle."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-cold-outbound-deliverability-icp-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/pnyxfw"
STARTER = "https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/cold-outbound-deliverability-icp-ops-pack-starter/overview"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-cold-outbound-deliverability-icp-pack/cold-outbound-deliverability-icp-ops"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack/main/"


class ColdOutboundDeliverabilityStarterTest(unittest.TestCase):
    def test_starter_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_bundle_contains_cli_docs_schemas_and_examples_without_web_ui(self):
        for rel in (
            "README.md",
            "SKILL.md",
            "skills/cold-outbound-deliverability-icp-ops/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "outbound_review.py",
            "examples/observations.csv",
            "examples/partner_cohort.csv",
            "examples/expected_flags.csv",
            "examples/pack_schema_sample.csv",
            "examples/sample-report.md",
            "examples/sample-review.json",
            "examples/sample-review.csv",
            "templates/partner_cohort.csv",
            "templates/expected_flags.csv",
            "templates/README.md",
            "tests/test_outbound_review.py",
            ".github/workflows/ci.yml",
            ".github/workflows/outbound-review.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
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
            "*.ttf",
            "*.otf",
            "*.eot",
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

    def test_docs_link_live_product_starter_and_public_postman_workspace(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "cold-outbound-deliverability-icp-ops" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$99", text)
            self.assertNotIn("benthepythondev00.github.io", text)
        self.assertIn(STARTER, readme)
        self.assertIn(STARTER, skill)
        self.assertIn(STARTER, llms)
        self.assertIn(POSTMAN, readme)
        self.assertIn(POSTMAN, skill)
        self.assertIn(POSTMAN, llms)
        self.assertIn(SKILLS, readme)
        self.assertIn(SKILLS, skill)
        self.assertIn(SKILLS, llms)
        self.assertIn("npx skills add benthepythondev00/oss-cold-outbound-deliverability-icp-pack", readme)
        self.assertIn("npx skills add benthepythondev00/oss-cold-outbound-deliverability-icp-pack", llms)
        self.assertIn(
            "python3 outbound_review.py review examples/partner_cohort.csv --min-percent 10",
            readme,
        )
        self.assertTrue(skill.startswith("---\nname: cold-outbound-deliverability-icp-ops\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)
        self.assertIn("650 synthetic observations", readme)
        self.assertIn("four built-in observations that run without credentials", readme)

    def test_schemas_and_manifests_parse_and_match_routes(self):
        openapi = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(
            set(openapi["paths"]),
            {
                "/health",
                "/schema",
                "/summary",
                "/observations",
                "/observations/{id}",
                "/changes",
                "/series",
            },
        )
        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw = json.dumps(postman)
        for route in (
            "/health",
            "/schema",
            "/summary",
            "/observations",
            "/observations/{{seriesId}}",
            "/changes",
            "/series",
        ):
            self.assertIn(route, raw)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertIn(STARTER, prop_urls)
        self.assertIn(POSTMAN, prop_urls)
        self.assertIn(RAW + "SKILL.md", prop_urls)
        self.assertNotIn("benthepythondev00.github.io", json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["projectTitle"], "Cold Outbound Delivery Review CLI")
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("outbound_review.py", " ".join(context7["rules"]))
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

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

    def test_sample_csv_and_verified_cli_summary(self):
        observations = (ASSET / "examples" / "observations.csv").read_text(encoding="utf-8")
        self.assertEqual(len(observations.strip().splitlines()), 14)
        self.assertTrue(observations.startswith("id,entity_name,unit,metric_value,captured_at,"))
        partner = (ASSET / "examples" / "partner_cohort.csv").read_text(encoding="utf-8")
        self.assertEqual(len(partner.strip().splitlines()), 5)
        expected = (ASSET / "examples" / "expected_flags.csv").read_text(encoding="utf-8")
        self.assertEqual(len(expected.strip().splitlines()), 3)
        pack = (ASSET / "examples" / "pack_schema_sample.csv").read_text(encoding="utf-8")
        self.assertTrue(pack.startswith("id,entity_name,metric_value,currency,captured_at\n"))
        self.assertEqual(len(pack.strip().splitlines()), 5)
        self.assertEqual(
            (ASSET / "templates" / "partner_cohort.csv").read_text(encoding="utf-8"), partner
        )
        self.assertEqual(
            (ASSET / "templates" / "expected_flags.csv").read_text(encoding="utf-8"), expected
        )

        result = subprocess.run(
            [
                sys.executable,
                str(ASSET / "outbound_review.py"),
                "review",
                str(ASSET / "examples" / "observations.csv"),
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in (
            "- Observations: 12",
            "- Series: 5",
            "- Changes reviewed: 7",
            "- Material changes (abs >= 10%): 3",
            "- Within threshold: 4",
            "- Baselines: 5",
            "- Duplicate observations skipped: 1",
            "- Units: complaints, hard_bounces, soft_bounces",
            "- Largest increase: send.brightpath.example hard_bounces +20.00% (2026-12-05T09:00:00Z)",
            "- Largest decrease: send.brightpath.example hard_bounces -8.33% (2026-12-15T09:00:00Z)",
        ):
            self.assertIn(line, result.stdout)

        partner_result = subprocess.run(
            [
                sys.executable,
                str(ASSET / "outbound_review.py"),
                "review",
                str(ASSET / "examples" / "partner_cohort.csv"),
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(partner_result.returncode, 0, partner_result.stderr)
        for line in (
            "- Observations: 4",
            "- Series: 1",
            "- Changes reviewed: 3",
            "- Material changes (abs >= 10%): 2",
            "- Within threshold: 1",
            "- Largest increase: cohort-1 hard_bounces +20.00% (2026-12-02T09:00:00Z)",
            "- Largest decrease: cohort-1 hard_bounces -25.00% (2026-12-04T09:00:00Z)",
        ):
            self.assertIn(line, partner_result.stdout)

    def test_committed_sample_outputs_match_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = subprocess.run(
                [
                    sys.executable,
                    str(ASSET / "outbound_review.py"),
                    "review",
                    str(ASSET / "examples" / "observations.csv"),
                    "--min-percent",
                    "10",
                    "--csv",
                    str(out / "sample-review.csv"),
                    "--md",
                    str(out / "sample-report.md"),
                    "--json",
                    str(out / "sample-review.json"),
                    "--quiet",
                ],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                (out / "sample-report.md").read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample-report.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "sample-review.csv").read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample-review.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "sample-review.json").read_text(encoding="utf-8"),
                (ASSET / "examples" / "sample-review.json").read_text(encoding="utf-8"),
            )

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
