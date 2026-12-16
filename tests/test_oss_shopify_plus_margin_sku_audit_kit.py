"""Checks the public OSS marginop starter, its docs page and committed outputs."""

from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "oss-shopify-plus-margin-sku-audit-kit"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/rshzfi"
DOCS_URL = "https://benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit/"


class OssStarterTest(unittest.TestCase):
    def test_asset_unit_tests_pass(self):
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(ASSET / "tests")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_docs_page_is_noindex_and_has_required_discovery(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("Shopify margin and SKU audit from a product CSV", html)
        self.assertIn('"@type": "SoftwareSourceCode"', html)
        self.assertIn('"@type": "FAQPage"', html)
        self.assertIn(DOCS_URL, html)
        self.assertIn(PRODUCT_URL + "?utm_source=oss_starter", html)
        self.assertIn("$41,180.50", html)
        self.assertIn("57.8%", html)
        self.assertIn("$972.22", html)
        self.assertTrue((ASSET / "og.png").is_file())
        self.assertTrue((ASSET / "llms.txt").is_file())
        self.assertTrue((ASSET / "SKILL.md").is_file())
        self.assertTrue((ASSET / "LICENSE").is_file())
        self.assertEqual(list(ASSET.rglob("*.html")), [ASSET / "index.html"])

    def test_json_ld_parses_and_matches_docs(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = {node["@type"] for node in data["@graph"]}
        self.assertEqual(types, {"SoftwareSourceCode", "FAQPage"})
        source = next(node for node in data["@graph"] if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["license"], "https://opensource.org/licenses/MIT")
        self.assertIn("oss-shopify-plus-margin-sku-audit-kit", source["codeRepository"])
        self.assertEqual(source["programmingLanguage"], "Python")

    def test_readme_and_skill_link_the_live_product(self):
        readme = (ASSET / "README.md").read_text(encoding="utf-8")
        skill = (ASSET / "SKILL.md").read_text(encoding="utf-8")
        llms = (ASSET / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn(PRODUCT_URL, skill)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$79", readme)
        self.assertIn("$79", skill)
        self.assertIn("$79", llms)
        self.assertIn("utm_source=oss_starter", readme)
        self.assertTrue(skill.startswith("---\nname: shopify-plus-margin-sku-audit\n"))
        self.assertIn("## When to use", skill)
        self.assertIn("## Input schema", skill)
        self.assertIn("## Margin rules", skill)

    def test_copy_has_no_em_or_en_dashes(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "index.html"):
            text = (ASSET / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, name)
            self.assertNotIn("\u2013", text, name)

    def test_docs_page_has_fonts_dark_mode_and_attribution(self):
        html = (ASSET / "index.html").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn("prefers-color-scheme: dark", html)
        self.assertIn('@font-face{font-family:"Space Grotesk"', html)
        self.assertIn('@font-face{font-family:"IBM Plex Sans"', html)
        self.assertIn("pricing_view", html)
        self.assertIn("checkout_start", html)
        self.assertIn("client_reference_id", html)
        self.assertIn("gclid", html)
        self.assertNotIn("below_target_margin", html)
        self.assertNotIn("negative_margin", html)
        self.assertNotIn("zero_price", html)
        for font in (
            "space-grotesk-600.woff2",
            "space-grotesk-700.woff2",
            "ibm-plex-sans-400.woff2",
            "ibm-plex-sans-600.woff2",
            "jetbrains-mono-400.woff2",
        ):
            self.assertTrue((ASSET / "fonts" / font).is_file(), font)

    def test_competitor_screenshots_are_committed_and_well_formed(self):
        expected = {
            "prisync-pricing-1440.png": (1440, 900),
            "prisync-pricing-390.png": (390, 844),
            "priceva-pricing-1440.png": (1440, 900),
            "priceva-pricing-390.png": (390, 844),
            "beprofit-shopify-1440.png": (1440, 900),
            "beprofit-shopify-390.png": (390, 844),
        }
        for name, size in expected.items():
            path = ASSET / "benchmark" / name
            self.assertTrue(path.is_file(), name)
            data = path.read_bytes()
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n", name)
            self.assertEqual(struct.unpack(">II", data[16:24]), size, name)

    def test_e2e_spec_contains_live_tag(self):
        spec = (ROOT / "e2e" / "oss-shopify-plus-margin-sku-audit-kit.spec.ts").read_text(encoding="utf-8")
        self.assertIn("@live", spec)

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
