"""Checks for the public OSS Marketplace Seller Fee & Margin Audit Pack starter bundle."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-marketplace-seller-fee-audit-pack"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/zsrqge"
STARTER = "https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter"
POSTMAN = "https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/5d389620-1fe4-4338-b796-f27afdfdb8d1"
RAW = "https://raw.githubusercontent.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter/main/"


class MarketplaceSellerFeeAuditOssBundleTest(unittest.TestCase):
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
            "skills/marketplace-seller-fee-audit-pack/SKILL.md",
            "llms.txt",
            "LICENSE",
            ".gitignore",
            "context7.json",
            "apis.json",
            "openapi-3.1.json",
            "postman_collection.json",
            "feeaudit.py",
            "examples/settlements.csv",
            "tests/test_feeaudit.py",
            ".github/workflows/ci.yml",
            ".github/workflows/fee-audit.yml",
        ):
            self.assertTrue((ASSET / rel).is_file(), rel)
        self.assertEqual(list(ASSET.rglob("*.html")), [])
        self.assertEqual(list(ASSET.rglob("*.css")), [])
        self.assertEqual(list(ASSET.rglob("*.woff2")), [])
        self.assertEqual(list(ASSET.rglob("*.png")), [])

    def test_docs_link_live_product_starter_and_public_postman_collection(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        nested = (ASSET / "skills" / "marketplace-seller-fee-audit-pack" / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("$79", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        for text in (readme, llms):
            self.assertIn(STARTER, text)
            self.assertIn(POSTMAN, text)
            self.assertIn("60-day money-back guarantee", text)
        for name in (
            "openapi-3.1.json",
            "postman_collection.json",
            "SKILL.md",
            "context7.json",
            "apis.json",
        ):
            self.assertIn(RAW + name, llms)

    def test_openapi_postman_apis_and_context7_manifests_are_valid(self):
        openapi = json.loads((ASSET / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        for route in ("/skus", "/skus/{sku_id}", "/summary", "/schema", "/health"):
            self.assertIn(route, openapi["paths"])

        postman = json.loads((ASSET / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertIn("schema.getpostman.com/json/collection/v2.1.0", postman["info"]["schema"])
        req_count = sum(len(folder.get("item", [folder])) for folder in postman["item"])
        self.assertGreaterEqual(req_count, 5)

        apis = json.loads((ASSET / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        prop_types = {p["type"] for p in apis["apis"][0]["properties"]}
        self.assertTrue({"OpenAPI", "GitHub", "Postman", "AI Skill"}.issubset(prop_types))

        c7 = json.loads((ASSET / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("projectTitle", c7)


if __name__ == "__main__":
    unittest.main()
