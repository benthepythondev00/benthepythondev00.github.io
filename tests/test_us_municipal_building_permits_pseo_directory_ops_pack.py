"""Tests for the US Municipal Building Permits & pSEO Directory Ops Pack buyer-answer page
and discovery links."""
from __future__ import annotations

import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_us_municipal_building_permits_pseo_directory_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"


class UsMunicipalBuildingPermitsPseoDirectoryOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        for needle in (
            "US Municipal Building Permits &amp; pSEO Directory Ops Pack",
            "HTTP 200",
            "$119",
            "6.91 KB",
            "7,080 bytes",
            "3-node offline n8n workflow",
            "600-row synthetic permit CSV",
            "expected output JSON",
            "Notion workspace blueprint",
            "ROI calculator CSV",
            "PLAYBOOK.md",
            "No live data or vendor integration is included.",
            "no pSEO directory workflow",
            "permit_correction",
            "new_permit",
            "449 events",
            "299 new_permit",
            "150 permit_correction",
            "First successful use and path to payment",
            "us-municipal-building-permits-pseo-ops-pack_workflow.json",
            "us-municipal-building-permits-pseo-ops-pack_sample_600.csv",
            "us-municipal-building-permits-pseo-ops-pack_expected_output.json",
            B.GUMROAD_URL,
            B.SIBLING_GUIDE,
        ):
            self.assertIn(needle, text)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_buyer_answer_limits_and_first_use_are_present(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('id="buyer-answer"', text)
        self.assertIn("Direct buyer answer", text)
        self.assertIn('id="limits"', text)
        self.assertIn('id="first-use"', text)
        self.assertIn("Limits: what the listing does not include or claim", text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")

    def test_gtm_canonical_jsonld_and_clean_schema(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn('id="sample-preview"', text)
        self.assertIn(f"<h1>{B.esc(B.PRODUCT_NAME)}</h1>", text)
        self.assertEqual(text.count("<h1>"), 1)
        self.assertIn("<table>", text)
        self.assertNotIn('<pre id="sample-', text)
        self.assertEqual(set(re.findall(r"https://benthepythondev\.gumroad\.com/l/[a-z0-9]+", text)), {B.GUMROAD_URL})
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertTrue(blocks)
        nodes = []
        for raw in blocks:
            obj = json.loads(raw)
            nodes.extend(obj.get("@graph", [obj]))
        types = {n.get("@type") for n in nodes}
        self.assertIn("SoftwareApplication", types)
        self.assertIn("FAQPage", types)
        self.assertIn("BreadcrumbList", types)
        self.assertNotIn("Product", types)
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        self.assertEqual(software["keywords"], ", ".join(B.KEYWORDS))
        self.assertEqual(software["offers"]["price"], "119")

    def test_llms_sitemap_and_deploy_include_page(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertIn(B.GUMROAD_URL, llms)
        for keyword in B.KEYWORDS:
            self.assertIn(keyword, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())

    def test_no_em_or_en_dashes_in_page(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
