"""Checks for the Crypto Intelligence Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "crypto-intelligence-ops-pack" / "index.html"
LLMS = ROOT / "crypto-intelligence-ops-pack" / "llms.txt"
OG = ROOT / "crypto-intelligence-ops-pack" / "og.png"
README = ROOT / "README.md"
STARTER = "https://github.com/benthepythondev00/crypto-intelligence-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/gkjhpr"
LANDING = "https://benthepythondev00.github.io/crypto-intelligence-ops-pack/"


class CryptoOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Crypto Intelligence CLI, Free Market Snapshot Analyzer</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("crypto market snapshot", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)

    def test_jsonld_graph_is_valid_and_matches_price(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareSourceCode", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "59.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)

    def test_page_links_starter_developer_files_and_checkout(self):
        self.assertGreaterEqual(self.html.count(STARTER), 4)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/crypto-intelligence-ops-pack-starter/main/openapi-3.1.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/crypto-intelligence-ops-pack-starter/main/postman_collection.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/crypto-intelligence-ops-pack-starter/main/SKILL.md", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/crypto-intelligence-ops-pack-starter/main/context7.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/crypto-intelligence-ops-pack-starter/main/apis.json", self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$59", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in ("snapshot-calc", "calc-price", "calc-mcap", "calc-vol", "calc-supply",
                      "calc-ath", "out-liquid", "out-drawdown", "out-mcap", "out-verdict"):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn("pricing_view", self.html)
        self.assertIn("checkout_start", self.html)
        self.assertIn("gclid", self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Crypto Intelligence Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$59", self.llms)
        self.assertIn("12 fictional assets", self.llms)
        self.assertIn("postman.com/benthepythondev0/crypto-intelligence-ops-pack-starter", self.llms)

    def test_og_image_exists_and_is_png(self):
        self.assertTrue(OG.is_file())
        self.assertTrue(OG.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(OG.stat().st_size, 20000)

    def test_no_generic_slop_and_code_keeps_line_breaks(self):
        lower = self.html.lower()
        for banned in ("text-transform:uppercase", "backdrop-filter", "linear-gradient", "box-shadow", "step-num", "01 / score"):
            self.assertNotIn(banned, lower)
        self.assertIn('<pre class="code-block">', self.html)
        self.assertIn("white-space:pre-wrap", lower)
        self.assertNotIn('<div class="code-block">', self.html)
        self.assertEqual(self.html.count("<h1"), 1)

    def test_root_readme_links_the_landing_page(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn(LANDING, readme)


if __name__ == "__main__":
    unittest.main()
