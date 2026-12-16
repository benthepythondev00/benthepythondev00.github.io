"""Checks for the Healthcare Clinic Patient Intake Ops Pack OSS funnel page and starter links."""

from __future__ import annotations

import json
import re
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "healthcare-clinic-intake-ops-pack" / "index.html"
LLMS = ROOT / "healthcare-clinic-intake-ops-pack" / "llms.txt"
OG = ROOT / "healthcare-clinic-intake-ops-pack" / "og.png"
README = ROOT / "README.md"
RETIRE = ROOT / "scripts" / "retire_stale_copies.py"
STARTER = "https://github.com/benthepythondev00/healthcare-clinic-intake-ops-pack-starter"
GUMROAD = "https://benthepythondev.gumroad.com/l/tmwpgw"
LANDING = "https://benthepythondev00.github.io/healthcare-clinic-intake-ops-pack/"
RAW = "https://raw.githubusercontent.com/benthepythondev00/healthcare-clinic-intake-ops-pack-starter/main/"


class HealthcareIntakeOssPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_head_and_metadata(self):
        self.assertTrue(self.html.startswith("<!DOCTYPE html>"))
        self.assertIn(f'<link rel="canonical" href="{LANDING}">', self.html)
        self.assertIn('<meta name="robots" content="noindex,follow">', self.html)
        self.assertIn("<title>Patient Intake Readiness CLI, Free Clinic Intake Scorer</title>", self.html)
        desc = re.search(r'<meta name="description" content="([^"]+)"', self.html)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc.group(1)), 160)
        self.assertIn("patient intake", desc.group(1))
        self.assertIn(f'<meta property="og:image" content="{LANDING}og.png">', self.html)
        self.assertIn('href="/favicon.ico"', self.html)
        self.assertIn(f'href="{LANDING}llms.txt"', self.html)

    def test_jsonld_graph_is_valid_and_matches_price(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        graph = data["@graph"]
        types = {node["@type"] for node in graph}
        self.assertEqual(types, {"BreadcrumbList", "SoftwareSourceCode", "SoftwareApplication", "FAQPage"})
        app = next(node for node in graph if node["@type"] == "SoftwareApplication")
        self.assertEqual(app["offers"]["price"], "119.00")
        self.assertEqual(app["offers"]["url"], GUMROAD)
        source = next(node for node in graph if node["@type"] == "SoftwareSourceCode")
        self.assertEqual(source["codeRepository"], STARTER)
        self.assertEqual(source["programmingLanguage"], "Python")
        faq = next(node for node in graph if node["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)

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
        self.assertGreaterEqual(self.html.count(GUMROAD), 4)
        self.assertGreaterEqual(self.html.count('data-cta="'), 3)
        self.assertIn("$119", self.html)
        self.assertIn("60-day money-back guarantee", self.html)

    def test_calculator_and_attribution_script_present(self):
        for el_id in (
            "readiness-calc",
            "calc-intake",
            "calc-insurance",
            "calc-consent",
            "calc-referral",
            "calc-records",
            "calc-charge",
            "calc-copay",
            "out-readiness",
            "out-ready",
            "out-gap",
            "out-verdict",
        ):
            self.assertIn(f'id="{el_id}"', self.html)
        self.assertIn("pricing_view", self.html)
        self.assertIn("checkout_start", self.html)
        self.assertIn("gclid", self.html)
        self.assertIn("GTM-PQG7BMFT", self.html)

    def test_design_removes_slop_patterns_and_supports_dark_mode(self):
        for banned in (
            'class="eyebrow"',
            "01 / SCORE",
            "02 / TRIAGE",
            "03 / AUTOMATE",
            "step-num",
            "backdrop-filter",
            "position:sticky",
            "pack-box",
            "td code{font-size:13.5px;background:var(--field);padding:2px 5px;border-radius:4px;overflow-wrap:anywhere}",
            "text-transform:uppercase",
            "{intake_id}",
        ):
            self.assertNotIn(banned, self.html)
        for present in (
            '@media (prefers-color-scheme: dark)',
            "--bg:#0B141B",
            '<meta name="color-scheme" content="light dark">',
            '<pre class="code-block"><code>',
            "white-space:nowrap",
            ".table-scroll td:not(:first-child) code",
            "minimumFractionDigits:2",
        ):
            self.assertIn(present, self.html)
        code_block = self.html.split('<pre class="code-block"><code>', 1)[1].split("</code></pre>", 1)[0]
        self.assertEqual(code_block.count("$</span>"), 3)
        self.assertEqual(len([line for line in code_block.splitlines() if line.strip()]), 3)

    def test_no_em_or_en_dashes_in_page_or_llms(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_llms_txt_lists_free_and_paid_paths(self):
        self.assertIn("# Healthcare Clinic Patient Intake Ops Pack", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn(GUMROAD, self.llms)
        self.assertIn(LANDING, self.llms)
        self.assertIn("openapi-3.1.json", self.llms)
        self.assertIn("postman_collection.json", self.llms)
        self.assertIn("$119", self.llms)
        self.assertIn("12 fictional intakes", self.llms)
        self.assertIn("not a HIPAA certification", self.llms)

    def test_og_image_exists_and_is_1200x630_png(self):
        self.assertTrue(OG.is_file())
        raw = OG.read_bytes()
        self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", raw[16:24])
        self.assertEqual((width, height), (1200, 630))
        self.assertGreater(len(raw), 20000)

    def test_root_readme_links_the_landing_page(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIn(LANDING, readme)

    def test_retire_script_marks_page_noindex(self):
        retire = RETIRE.read_text(encoding="utf-8")
        self.assertIn('"/healthcare-clinic-intake-ops-pack/"', retire)


if __name__ == "__main__":
    unittest.main()
