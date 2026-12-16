"""Verification tests for the free E-Commerce SKU Pricing & MAP Audit micro-tool."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_ecom_pricing_tool as tool_builder  # noqa: E402

TOOL_DIR = ROOT / "tools" / "ecom-catalog-pricing-pack"
INDEX = TOOL_DIR / "index.html"
LLMS = TOOL_DIR / "llms.txt"
SAMPLE = TOOL_DIR / "sample-24-skus.csv"
PREVIEW = ROOT / "data" / "ecom-catalog-pricing-pack" / "preview.csv"


class EcomPricingToolTest(unittest.TestCase):
    def test_sync_check_passes_with_zero_errors(self):
        self.assertEqual(tool_builder.main(["--check"]), 0)

    def test_sample_csv_matches_canonical_preview(self):
        self.assertEqual(
            SAMPLE.read_text(encoding="utf-8").strip(),
            PREVIEW.read_text(encoding="utf-8").strip(),
        )

    def test_metadata_jsonld_and_attribution(self):
        cfg = tool_builder.load_config()
        html = INDEX.read_text(encoding="utf-8")
        self.assertIn(
            '<link rel="canonical" href="https://benthepythondev00.github.io/tools/ecom-catalog-pricing-pack/">',
            html,
        )
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn(cfg["checkoutUrl"], html)
        self.assertGreaterEqual(html.count("data-cta="), 3)

        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
        self.assertIsNotNone(m)
        graph = json.loads(m.group(1))["@graph"]
        types = {node["@type"] for node in graph}
        self.assertTrue({"WebApplication", "HowTo", "FAQPage", "BreadcrumbList"}.issubset(types))

    def test_local_assets_exist_and_no_em_or_en_dashes(self):
        for rel in ("style.css", "audit.js", "app.js", "llms.txt", "sample-24-skus.csv", "og.png"):
            self.assertTrue((TOOL_DIR / rel).exists(), f"missing {rel}")
        for path in (INDEX, LLMS):
            txt = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", txt, path.name)
            self.assertNotIn("\u2013", txt, path.name)


if __name__ == "__main__":
    unittest.main()
