"""Checks the public OSS Instant-Preview AI Pet Portrait Studio Ops Pack starter folder and committed outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-instant-preview-ai-pet-portrait-studio-ops-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/lnempj"
REPO_URL = "https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack"


class OssPetPortraitStarterTest(unittest.TestCase):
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
            "pet_portrait_ops.py",
            "README.md",
            "SKILL.md",
            "LICENSE",
            ".gitignore",
            "llms.txt",
            "apis.json",
            "context7.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "examples/sample_orders_3.csv",
            "examples/expected_output_3.json",
            "examples/sample_studio_batch.csv",
            "examples/sample_triage_report.csv",
            "examples/sample_triage_report.json",
            "examples/sample_triage_summary.md",
            "examples/calculator_template.csv",
            "examples/sample_budget.json",
            "tests/test_pet_portrait_ops.py",
            ".github/workflows/ci.yml",
            ".github/workflows/print-readiness-triage.yml",
        ):
            self.assertTrue((ASSET / name).is_file(), name)
        self.assertTrue((ASSET / "skills" / "pet-portrait-print-readiness-ops" / "SKILL.md").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])

    def test_json_artifacts_parse_and_match_price_and_routes(self):
        spec = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {"/health", "/schema", "/summary", "/orders", "/orders/{order_id}", "/queues", "/check"},
        )
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")

        collection = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/health", "/schema", "/summary", "/orders", "/orders/{{orderId}}", "/queues", "/check"):
            self.assertIn(route, raw_urls)

        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))

        context7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("pet_portrait_ops.py", json.dumps(context7))

    def test_docs_link_the_live_product_and_repo_with_verified_numbers(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "pet-portrait-print-readiness-ops" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn("$79", text)
            self.assertNotIn("benthepythondev00.github.io/oss-instant-preview-ai-pet-portrait-studio-ops-pack", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertTrue(skill.startswith("---\nname: pet-portrait-print-readiness-ops\n"))
        for value in ("243.17", "299.88", "2.49", "11,321", "ORD-1001", "ORD-2011"):
            self.assertIn(value, readme)
            self.assertIn(value, llms)

    def test_no_em_or_en_dashes_in_asset_docs(self):
        for path in sorted(ASSET.rglob("*")):
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)

    def test_examples_match_v2_product_expected_output(self):
        expected_v2 = json.loads(
            (
                ROOT
                / "products"
                / "instant-preview-ai-pet-portrait-studio-ops-pack"
                / "instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json"
            ).read_text(encoding="utf-8")
        )
        expected_oss = json.loads((ASSET / "examples" / "expected_output_3.json").read_text(encoding="utf-8"))
        self.assertEqual(expected_oss, expected_v2)


if __name__ == "__main__":
    unittest.main()
