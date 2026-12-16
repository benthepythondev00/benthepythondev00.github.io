"""Checks for the Zumper Rental Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "zumper-rental-ops-pack" / "index.html"
LLMS = ROOT / "zumper-rental-ops-pack" / "llms.txt"
OG = ROOT / "zumper-rental-ops-pack" / "og.png"
FONTS = ROOT / "zumper-rental-ops-pack" / "fonts"
BENCHMARK = ROOT / "docs" / "zumper-rental-ops-pack" / "visual-benchmark.md"
COMPETITORS = ROOT / "docs" / "zumper-rental-ops-pack" / "competitors"
STARTER = "https://github.com/benthepythondev00/zumper-rental-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/qulzg"
LANDING = "https://benthepythondev00.github.io/zumper-rental-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/zumper-rental-ops-pack-starter/main/"
POSTMAN = "https://www.postman.com/benthepythondev0/real-estate-wholesaler-deal-pipeline-starter/collection/90f4912e-e017-4822-a1ea-baa642337bcc"


class ZumperRentalOpsOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Zumper Rental Ops CLI, Free Rental Listing Auditor</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("rental ops", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_one_h1_and_question_headings_match_faq(self):
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", self.html, re.S)
        self.assertEqual(h1s, ["Zumper Rental Ops CLI"])
        summaries = [re.sub(r"<[^>]+>", "", s).strip() for s in re.findall(r"<summary>(.*?)</summary>", self.html, re.S)]
        block = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertIsNotNone(block)
        graph = json.loads(block.group(1))["@graph"]
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)
        for entry in faq["mainEntity"]:
            self.assertIn(entry["name"], summaries)

    def test_jsonld_graph_is_valid_and_matches_price(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareSourceCode", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "99.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")

    def test_page_links_starter_developer_files_and_checkout(self):
        self.assertGreaterEqual(self.html.count(STARTER), 4)
        for name in (
            "openapi-3.1.json",
            "postman_collection.json",
            "SKILL.md",
            "context7.json",
            "apis.json",
        ):
            self.assertIn(RAW + name, self.html)
        self.assertIn(POSTMAN, self.html)
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$99", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in (
            "rent-calc",
            "calc-price",
            "calc-prev",
            "calc-concession",
            "calc-lease",
            "calc-sqft",
            "calc-median",
            "out-net",
            "out-concession",
            "out-change",
            "out-sqft",
            "out-verdict",
        ):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn('event:"pricing_view"', self.html)
        self.assertIn('event:"checkout_start"', self.html)
        self.assertIn('"gclid"', self.html)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Zumper Rental Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn(POSTMAN, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$99", self.llms)
        self.assertIn("14 fictional listings", self.llms)
        self.assertIn("zumper-rental-ops-pack_sample_600.csv", self.llms)

    def test_og_image_exists_and_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)

    def test_self_hosted_typefaces_replace_default_inter_stack(self):
        for family in ('Space Grotesk', 'IBM Plex Sans', 'JetBrains Mono'):
            self.assertIn(f'font-family:"{family}"', self.html)
        for font in (
            'space-grotesk-600.woff2',
            'space-grotesk-700.woff2',
            'ibm-plex-sans-400.woff2',
            'ibm-plex-sans-600.woff2',
            'jetbrains-mono-400.woff2',
            'jetbrains-mono-600.woff2',
        ):
            self.assertIn(f'fonts/{font}', self.html)
            self.assertTrue((FONTS / font).is_file(), font)
        self.assertNotIn('--sans:"Inter"', self.html)

    def test_no_generic_ai_slop_markers(self):
        for marker in (
            'class="eyebrow"',
            'class="step-num"',
            '01 / SCORE',
            '02 / TRIAGE',
            '03 / AUTOMATE',
            'linear-gradient',
            'box-shadow',
            'class="cards"',
        ):
            self.assertNotIn(marker, self.html)
        self.assertNotIn('<p class="eyebrow"', self.html)

    def test_dark_mode_tokens_and_code_block_rules(self):
        self.assertIn('@media (prefers-color-scheme: dark)', self.html)
        dark = self.html.split('@media (prefers-color-scheme: dark)', 1)[1].split('}', 2)[0]
        self.assertIn('--paper:', dark)
        self.assertIn('--ink:', dark)
        self.assertIn('--code-bg:', dark)
        self.assertIn('<pre class="code-block">', self.html)
        self.assertNotIn('<div class="code-block">', self.html)
        self.assertIn('.code-block{', self.html)
        self.assertIn('white-space:pre;', self.html)
        self.assertIn('.terminal pre,.code-block{white-space:pre-wrap;', self.html)

    def test_code_block_keeps_three_commands_on_separate_lines(self):
        block = re.search(r'<pre class="code-block">(.*?)</pre>', self.html, re.S)
        self.assertIsNotNone(block)
        lines = [line for line in re.sub(r"<[^>]+>", "", block.group(1)).splitlines() if line.strip()]
        self.assertEqual(len(lines), 3)
        self.assertEqual(lines[0], '$ python3 rentops.py serve examples/rentals.csv --port 8765')
        self.assertEqual(lines[1], '$ curl -sS http://127.0.0.1:8765/listings')
        self.assertEqual(lines[2], '$ curl -sS http://127.0.0.1:8765/summary')

    def test_flag_labels_pair_human_names_with_technical_keys(self):
        for label, key in (
            ('Price cut', 'price_cut'),
            ('Large price cut (5% or more)', 'big_price_cut'),
            ('Below city median', 'below_city_median'),
            ('High concession (5% or more)', 'high_concession'),
            ('Missing previous price', 'missing_previous_price'),
            ('Missing interior area', 'missing_sqft'),
            ('Missing postal code', 'missing_zipcode'),
        ):
            self.assertIn(f'<span>{label}</span><code>{key}</code>', self.html)
        self.assertIn('var FLAG_LABELS = {', self.html)
        self.assertIn('FLAG_LABELS[k] + " (" + k + ")"', self.html)

    def test_no_unfilled_placeholders_or_offscreen_skip_control(self):
        body = self.html.split("<body>", 1)[1].split("<script>", 1)[0]
        visible = re.sub(r"<[^>]+>", " ", body)
        self.assertEqual(re.findall(r"\{\w+\}|\bundefined\b|\bNaN\b", visible), [])
        self.assertIn('<a class="skip-link" href="#main" data-qa-skip>Skip to content</a>', self.html)

    def test_mobile_table_and_nav_accessibility_rules(self):
        self.assertEqual(self.html.count('class="col-name"'), 6)
        self.assertIn('.col-name,.col-name code{white-space:nowrap;overflow-wrap:normal}', self.html)
        self.assertIn('td code{font-size:13px;background:var(--surface-2);padding:2px 5px;border-radius:3px;overflow-wrap:anywhere}', self.html)
        self.assertIn('.site-nav a{display:inline-flex;align-items:center;min-height:44px;', self.html)

    def test_competitor_visual_benchmark_evidence_present(self):
        self.assertTrue(BENCHMARK.is_file())
        doc = BENCHMARK.read_text(encoding="utf-8")
        for site in ('rentcast', 'hellodata', 'dealcheck'):
            self.assertIn(f'{site}-1440.png', doc)
            self.assertIn(f'{site}-390.png', doc)
            self.assertTrue((COMPETITORS / f'{site}-1440.png').is_file())
            self.assertTrue((COMPETITORS / f'{site}-390.png').is_file())
        for skill in (
            'frontend-design/SKILL.md',
            'impeccable/SKILL.md',
            'design-taste-frontend/SKILL.md',
            'design-anti-slop/SKILL.md',
            'ui-ux-pro-max/SKILL.md',
            'redesign-existing-projects/SKILL.md',
        ):
            self.assertIn(skill, doc)


if __name__ == "__main__":
    unittest.main()
