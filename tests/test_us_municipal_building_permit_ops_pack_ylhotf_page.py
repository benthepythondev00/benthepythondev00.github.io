"""Tests for the US Municipal Building Permit Ops Pack (/l/ylhotf) buyer-answer page,
discovery links and sourced facts."""
from __future__ import annotations

import html
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_us_municipal_building_permit_ops_pack_ylhotf_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
ENRICHED_PAGE = (
    ROOT
    / "packs"
    / "best-us-municipal-building-permit-ops-n8n-workflow-template"
    / "index.html"
)
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "us-municipal-building-permit-ops-pack.json"


class UsMunicipalBuildingPermitOpsPackYlhotfPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "US Municipal Building Permit Ops Pack",
            "US Municipal Building Permit Ops Pack ($119 n8n Workflow)",
            "$119",
            "6.82 KB",
            "6,987 bytes",
            "HTTP 200",
            "GET and HEAD",
            "3-node offline workflow",
            "600",
            "permit_id",
            "authority",
            "address_key",
            "issue_date",
            "status",
            "snapshot_date",
            "us-municipal-building-permit-ops-pack_workflow.json",
            "us-municipal-building-permit-ops-pack_sample_600.csv",
            "us-municipal-building-permit-ops-pack_expected_output.json",
            "us-municipal-building-permit-ops-pack_calculator.csv",
            "NOTION_TEMPLATE.md",
            "PLAYBOOK.md",
            "2 verified",
            "PRM-101",
            "PRM-102",
            "permit_correction",
            "new_permit",
            "new_permit_count",
            "correction_count",
            "449 events",
            "299 new_permit",
            "150 permit_correction",
            "Conflicting permit revision",
            "Need at least two permit snapshots",
            "No live municipal portal connection or enrichment API is included.",
            "No live data or vendor integration is included.",
            "Separate new permits from corrections",
            "run_n8n_code_node.mjs",
            B.GUMROAD_URL,
            B.ENRICHED_GUIDE_URL,
            B.ACTOR_URL,
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn('data-gumroad-checkout', text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertIn(f'data-pack-price="{B.PACK_PRICE_USD}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_buyer_answer_limits_and_tested_example_are_present(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('id="buyer-answer"', text)
        self.assertIn("Direct buyer answer", text)
        self.assertIn('id="tested-example"', text)
        self.assertIn("Tested example: separating new permits from corrections", text)
        self.assertIn('id="sample-preview"', text)
        self.assertIn('id="first-use"', text)
        self.assertIn('id="limits"', text)
        self.assertIn("Limits: what this page does not claim", text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")

    def test_gtm_canonical_jsonld_and_clean_schema(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn(f"<h1>{html.escape(B.PRODUCT_NAME)}</h1>", text)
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
        self.assertEqual(software["downloadUrl"], B.GUMROAD_URL)
        self.assertEqual(software["offers"]["price"], "119.00")
        self.assertEqual(software["offers"]["priceCurrency"], "USD")
        self.assertEqual(software["offers"]["url"], B.GUMROAD_URL)
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(
            [item["name"] for item in faq["mainEntity"]],
            [q for q, _ in B.FAQS],
        )

    def test_product_stats_record_buyer_guide(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["seo_audit"]["buyer_guide_url"], B.CANONICAL)
        self.assertEqual(stats["seo_audit"]["buyer_guide_status"], "pending_live_deploy")

    def test_llms_sitemap_deploy_and_cross_link_include_page(self):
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
        enriched = ENRICHED_PAGE.read_text(encoding="utf-8")
        self.assertIn(f'href="{B.CANONICAL}"', enriched)

    def test_no_em_or_en_dashes_in_page(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
