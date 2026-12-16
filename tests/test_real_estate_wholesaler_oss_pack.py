"""Checks for the Real Estate Wholesaler Deal Pipeline OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "real-estate-wholesaler-deal-ops-pack" / "index.html"
LLMS = ROOT / "real-estate-wholesaler-deal-ops-pack" / "llms.txt"
OG = ROOT / "real-estate-wholesaler-deal-ops-pack" / "og.png"
README = ROOT / "README.md"
STARTER = "https://github.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/jlyufu"
LANDING = "https://benthepythondev00.github.io/real-estate-wholesaler-deal-ops-pack/"


class WholesalerOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn('<title>Wholesaler Deal Pipeline CLI, Free 70% Rule Analyzer</title>', self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("70% rule", desc.group(1))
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
        self.assertEqual(app["offers"]["price"], "89.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)

    def test_page_links_starter_developer_files_and_checkout(self):
        self.assertGreaterEqual(self.html.count(STARTER), 4)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter/main/openapi-3.1.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter/main/postman_collection.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter/main/SKILL.md", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter/main/context7.json", self.html)
        self.assertIn("https://raw.githubusercontent.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter/main/apis.json", self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$89", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in ("mao-calc", "calc-arv", "calc-repairs", "calc-fee", "calc-price",
                      "out-mao", "out-spread", "out-equity", "out-verdict"):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn("pricing_view", self.html)
        self.assertIn("checkout_start", self.html)
        self.assertIn("gclid", self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_ui_fixes_from_qa_are_present(self):
        self.assertIn("<h1>Wholesaler Deal Pipeline CLI</h1>", self.html)
        self.assertNotIn("eyebrow", self.html)
        self.assertNotIn("01 / SCORE", self.html)
        self.assertNotIn("pack-box", self.html)
        self.assertNotIn("backdrop-filter", self.html)
        self.assertNotIn("overflow-wrap:anywhere", self.html)
        self.assertIn("prefers-color-scheme: dark", self.html)
        self.assertIn('<pre class="code-block">', self.html)
        self.assertIn("Negative spread", self.html)
        self.assertIn("<code>negative_spread</code>", self.html)
        self.assertIn("offer-panel", self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Real Estate Wholesaler Deal Pipeline Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$89", self.llms)
        self.assertIn("12 fictional deals", self.llms)

    def test_og_image_exists_and_is_png(self):
        self.assertTrue(OG.is_file())
        self.assertTrue(OG.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(OG.stat().st_size, 20000)

    def test_root_readme_links_the_landing_page(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn(LANDING, readme)


if __name__ == "__main__":
    unittest.main()
