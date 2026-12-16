"""Checks for the Federal and SLED Grant Pipeline OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "federal-sled-grant-pipeline-ops-pack" / "index.html"
LLMS = ROOT / "federal-sled-grant-pipeline-ops-pack" / "llms.txt"
OG = ROOT / "federal-sled-grant-pipeline-ops-pack" / "og.png"
STARTER = "https://github.com/benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/cjbfx"
LANDING = "https://benthepythondev00.github.io/federal-sled-grant-pipeline-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter/main"


class FederalSledGrantOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn('<title>Federal &amp; SLED Grant Pipeline CLI, Free Fit-Weighted Analyzer</title>', self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("Federal and SLED grant pipeline", desc.group(1))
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
        self.assertIn(f"{RAW}/openapi-3.1.json", self.html)
        self.assertIn(f"{RAW}/postman_collection.json", self.html)
        self.assertIn("https://www.postman.com/benthepythondev0/federal-and-sled-grant-pipeline-starter/overview", self.html)
        self.assertIn(f"{RAW}/SKILL.md", self.html)
        self.assertIn(f"{RAW}/context7.json", self.html)
        self.assertIn(f"{RAW}/apis.json", self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$89", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_verified_sample_numbers_are_published(self):
        for value in ("$7,595,000.00", "$4,314,000.00", "$1,250,000.00",
                      "$2,650,000.00", "$1,125,000.00", "$539,000.00", "12"):
            self.assertIn(value, self.html)

    def test_design_anti_slop_guards(self):
        self.assertNotIn("backdrop-filter", self.html)
        self.assertNotIn("border-radius:999px", self.html)
        self.assertNotIn("class=\"card", self.html)
        self.assertNotIn("eyebrow", self.html)
        self.assertNotIn("01 /", self.html)
        self.assertNotIn("02 /", self.html)
        self.assertNotIn("03 /", self.html)
        self.assertNotIn("class=\"dot", self.html)
        self.assertNotIn("pack-box", self.html)
        self.assertNotIn("gradient", self.html)
        self.assertNotIn("HIGH (weight 1.0)", self.html)
        for label in ("HIGH (1.0)", "MEDIUM (0.5)", "LOW (0.2)"):
            self.assertIn(label, self.html)

    def test_code_block_is_preserved_pre_with_three_lines(self):
        self.assertIn('<pre class="code-block"><code>', self.html)
        self.assertIn("white-space:pre", self.html)
        block = re.search(r'<pre class="code-block"><code>(.*?)</code></pre>', self.html, re.S)
        self.assertIsNotNone(block)
        lines = [line for line in block.group(1).splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(line.startswith("$ ") for line in lines))

    def test_dark_mode_tokens_exist(self):
        self.assertIn("@media (prefers-color-scheme: dark)", self.html)
        dark = re.search(r"@media \(prefers-color-scheme: dark\)\{(.*?)\n  \}", self.html, re.S)
        self.assertIsNotNone(dark)
        self.assertIn("--bg:#0C1524", dark.group(1))
        self.assertIn("--ink:#E8EEF7", dark.group(1))
        self.assertIn("--accent:#7FA8FF", dark.group(1))

    def test_calculator_fit_column_can_hold_selected_label(self):
        self.assertIn("grid-template-columns:minmax(0,1fr) minmax(0,1.5fr) minmax(0,.75fr)", self.html)
        self.assertIn("align-items:end", self.html)

    def test_mobile_header_keeps_page_gutter(self):
        self.assertIn(".site-inner{flex-wrap:wrap;padding:10px var(--gutter)}", self.html)

    def test_responsive_tables_and_stat_values_never_clip(self):
        self.assertNotIn(".ledger figcaption{white-space:nowrap", self.html)
        self.assertIn("td:nth-child(2) code{overflow-wrap:anywhere}", self.html)
        self.assertIn("grid-template-columns:repeat(auto-fit,minmax(125px,1fr))", self.html)
        self.assertIn(".ledger th,.ledger td{padding:5px 4px}", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in ("grant-calc", "calc-award", "calc-fit", "calc-days",
                      "out-weighted", "out-bucket", "out-flag", "out-verdict"):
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
        self.assertIn("# Federal and SLED Grant Pipeline Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$89", self.llms)
        self.assertIn("12 fictional opportunities", self.llms)
        self.assertIn("$4,314,000.00", self.llms)

    def test_og_image_exists_and_is_png(self):
        self.assertTrue(OG.is_file())
        self.assertTrue(OG.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(OG.stat().st_size, 20000)


if __name__ == "__main__":
    unittest.main()
