"""Tests for the Best US Municipal Building Permit Ops n8n Workflow Template page,
the /l/ylhotf listing visibility facts, the free n8n.io #16374 comparison and
discovery links."""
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
import build_us_municipal_building_permit_ops_n8n_template_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"


class UsMunicipalBuildingPermitOpsN8nTemplatePageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "US Municipal Building Permit Ops Pack",
            "US Municipal Building Permit Ops n8n Template ($119)",
            "$119",
            "6.82 KB",
            "6,987 bytes",
            "HTTP 200",
            "GET and HEAD",
            "zero indexed results",
            "only the product name",
            "/purchases/",
            B.COMPETITOR_URL,
            "Rahul Joshi",
            "Free",
            "Quick Overview",
            "How it works",
            "Setup instructions",
            "last-update timestamp",
            "2026-12-03T12:38:40.145Z",
            "16374",
            "3-node offline",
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
            "NOTION_TEMPLATE.md",
            "PLAYBOOK.md",
            "PRM-101",
            "PRM-102",
            "permit_correction",
            "new_permit",
            "new_permit_count",
            "correction_count",
            "449 events",
            "299 new_permit",
            "150 permit_correction",
            "No live municipal portal connection or enrichment API is included.",
            "No live data or vendor integration is included.",
            B.GUMROAD_URL,
            B.GUMROAD_ROBOTS_URL,
            B.GOOGLE_SITE_QUERY_URL,
            B.DEEP_GUIDE_URL,
            B.ENRICHED_GUIDE_URL,
            B.ACTOR_URL,
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertNotIn('href="https://benthepythondev.gumroad.com/l/otfdxn"', text)
        self.assertIn("data-gumroad-checkout", text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertIn(f'data-pack-price="{B.PACK_PRICE_USD}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_answer_sections_and_brief_facts(self):
        text = PAGE.read_text(encoding="utf-8")
        for marker in (
            'id="buyer-answer"',
            "Direct buyer answer",
            'id="visibility"',
            'id="compare"',
            'id="tested-example"',
            'id="sample-preview"',
            'id="first-use"',
            'id="limits"',
            "First successful use and path to payment",
            "Limits: what this page does not claim",
            "Free n8n.io template #16374 vs the $119 Gumroad pack",
        ):
            self.assertIn(marker, text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")
        self.assertIn("best us municipal building permit ops n8n workflow template", html.unescape(text).lower())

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
        for expected in ("SoftwareApplication", "FAQPage", "BreadcrumbList"):
            self.assertIn(expected, types)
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

    def test_llms_sitemap_and_deploy_include_pages(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertIn(B.GUMROAD_URL, llms)
        for keyword in B.KEYWORDS:
            self.assertIn(keyword, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertIn(B.ENRICHED_GUIDE_URL, locs)
        self.assertIn(B.DEEP_GUIDE_URL, locs)
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn("us-municipal-building-permit-enriched-ops-pack", D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.ENRICHED_GUIDE_URL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())

    def test_no_em_or_en_dashes_in_page(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
