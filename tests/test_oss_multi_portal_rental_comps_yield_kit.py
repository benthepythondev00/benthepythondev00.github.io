"""Checks the public OSS Multi-Portal Rental Comps & Yield Kit starter bundle."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-multi-portal-rental-comps-yield-kit"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/yphvuz"
STARTER = "https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit"
POSTMAN = "https://www.postman.com/benthepythondev0/multi-portal-rental-comps-yield-kit-starter/overview"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit/main/"


class MultiPortalRentalCompsYieldStarterTest(unittest.TestCase):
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
            "skills/multi-portal-rental-comps-yield-kit/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "rental_comps_ops.py",
            "examples/rental_readings.csv",
            "examples/rental_comps.csv",
            "examples/yield_inputs.csv",
            "examples/pack_schema_sample.csv",
            "tests/test_rental_comps_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/rental-comps-review.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        for pattern in ("*.html", "*.htm", "*.css", "*.scss", "*.jsx", "*.tsx", "*.vue", "*.svelte", "*.astro", "*.woff", "*.woff2"):
            self.assertEqual(list(ASSET.rglob(pattern)), [], pattern)

    def test_docs_link_live_product_starter_and_bundled_postman_collection(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "multi-portal-rental-comps-yield-kit" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$99", text)
            self.assertNotIn("benthepythondev00.github.io", text)
            self.assertIn("postman_collection.json", text)
            self.assertNotIn("Public Postman workspace", text)
            self.assertNotIn("A public copy", text)
            self.assertIn("not yet verified for anonymous access", text)
        self.assertIn(STARTER, readme)
        self.assertIn(STARTER, skill)
        self.assertIn(STARTER, llms)
        self.assertIn(POSTMAN, readme)
        self.assertIn(POSTMAN, llms)
        self.assertIn(
            "python3 rental_comps_ops.py review examples/rental_readings.csv --min-percent 10",
            readme,
        )
        self.assertTrue(skill.startswith("---\nname: multi-portal-rental-comps-yield-kit\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)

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
                "/comps",
                "/comps/{id}",
                "/duplicates",
                "/yield",
                "/yield/{id}",
            },
        )
        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw = json.dumps(postman)
        for route in (
            "/observations",
            "/observations/{{readingId}}",
            "/changes",
            "/series",
            "/summary",
            "/comps",
            "/comps/{{compId}}",
            "/duplicates",
            "/yield",
            "/yield/{{propertyId}}",
            "/schema",
            "/health",
        ):
            self.assertIn(route, raw)
        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        self.assertIn(RAW + "openapi-3.1.json", prop_urls)
        self.assertIn(RAW + "postman_collection.json", prop_urls)
        self.assertNotIn(POSTMAN, prop_urls)
        self.assertNotIn("Postman Workspace", {prop["type"] for prop in api["properties"]})
        self.assertNotIn("benthepythondev00.github.io", json.dumps(apis))
        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["projectTitle"], "Multi-Portal Rental Comps & Yield CLI")
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("rental_comps_ops.py", " ".join(context7["rules"]))
        self.assertIn("MIT", (ASSET / "LICENSE").read_text(encoding="utf-8"))

    def test_workflow_push_paths_watch_example_inputs(self):
        workflow = (ASSET / ".github" / "workflows" / "rental-comps-review.yml").read_text(encoding="utf-8")
        for path in (
            "examples/rental_readings.csv",
            "examples/rental_comps.csv",
            "examples/yield_inputs.csv",
        ):
            self.assertIn(f'- "{path}"', workflow)
        for stale in ("- \"rental_readings.csv\"", "- \"rental_comps.csv\"", "- \"yield_inputs.csv\""):
            self.assertNotIn(stale, workflow)

    def test_no_em_or_en_dashes_in_asset_prose_and_metadata(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_sample_csv_and_verified_cli_summary(self):
        readings = (ASSET / "examples" / "rental_readings.csv").read_text(encoding="utf-8")
        self.assertEqual(len(readings.strip().splitlines()), 14)
        self.assertTrue(readings.startswith("id,entity_name,metric_value,currency,captured_at,"))
        comps = (ASSET / "examples" / "rental_comps.csv").read_text(encoding="utf-8")
        self.assertEqual(len(comps.strip().splitlines()), 9)
        yield_csv = (ASSET / "examples" / "yield_inputs.csv").read_text(encoding="utf-8")
        self.assertEqual(len(yield_csv.strip().splitlines()), 6)
        pack = (ASSET / "examples" / "pack_schema_sample.csv").read_text(encoding="utf-8")
        self.assertTrue(pack.startswith("id,entity_name,metric_value,currency,captured_at\n"))
        self.assertEqual(len(pack.strip().splitlines()), 5)

        result = subprocess.run(
            [
                sys.executable,
                str(ASSET / "rental_comps_ops.py"),
                "review",
                str(ASSET / "examples" / "rental_readings.csv"),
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
            "- Duplicate observations skipped: 1",
            "- Largest increase: r-001 USD +20.00% (2026-12-05T09:00:00Z)",
            "- Largest decrease: r-001 USD -25.00% (2026-12-20T09:00:00Z)",
        ):
            self.assertIn(line, result.stdout)

        comps_result = subprocess.run(
            [
                sys.executable,
                str(ASSET / "rental_comps_ops.py"),
                "comps",
                str(ASSET / "examples" / "rental_comps.csv"),
                "--subject-sqft",
                "850",
                "--bedrooms",
                "2",
                "--lease-months",
                "12",
            ],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(comps_result.returncode, 0, comps_result.stderr)
        for line in (
            "- Comps included: 4",
            "- Syndicated duplicates dropped: 1",
            "- Average rent per sqft: USD 2.48",
            "- Spread: 0.17 (6.80%)",
            "- Target rent at 850 sqft: average 2106.48, low 2040.00, high 2183.16",
            "- Average gross yield: 8.44%",
        ):
            self.assertIn(line, comps_result.stdout)

        yield_result = subprocess.run(
            [sys.executable, str(ASSET / "rental_comps_ops.py"), "yield", str(ASSET / "examples" / "yield_inputs.csv")],
            cwd=ASSET,
            capture_output=True,
            text=True,
        )
        self.assertEqual(yield_result.returncode, 0, yield_result.stderr)
        for line in (
            "- Properties: 5",
            "- Verdicts: healthy 1, thin 3, loss 1",
            "- Total monthly profit: 9067.50",
            "- Below break-even occupancy: 1",
            "- High rent-to-revenue: 4",
        ):
            self.assertIn(line, yield_result.stdout)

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
