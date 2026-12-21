"""Tests for the print-ready pet portrait resolution check workflow template
buyer-guide page, discovery links and sourced facts."""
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
import build_print_ready_pet_portrait_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "print-ready-pet-portrait-resolution-check-workflow-template.json"


class PrintReadyPetPortraitPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "Print-Ready Pet Portrait Resolution Check Workflow Template",
            "Instant-Preview AI Pet Portrait Studio Ops Pack",
            "Offline n8n print-readiness triage",
            "$79",
            "One-time digital kit",
            "Offline 3-node workflow for Print Resolution Readiness Check",
            "450",
            "order_id",
            "image_present",
            "image_width_px",
            "image_height_px",
            "print_width_in",
            "print_height_in",
            "min_ppi",
            "3 verified reference results",
            "print_ready",
            "insufficient_resolution",
            "manual_review",
            "absent_image",
            "300 PPI at 8x10 in",
            "2400x3000 px",
            "800x1000 px",
            "Evaluates pixel dimensions against print size only",
            "never infers blur",
            "no AI image generator",
            "no live data or vendor integration is included",
            "recorded search note",
            B.BRIEF_FACT,
            "HTTP 200",
            "GET and HEAD",
            B.GUMROAD_URL,
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn('data-gumroad-checkout', text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertIn(f'data-pack-price="{B.PACK_PRICE_USD}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_buyer_answer_limits_and_preview_are_present(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('id="buyer-answer"', text)
        self.assertIn("Direct buyer answer", text)
        self.assertIn('id="limits"', text)
        self.assertIn("Limits: what this page does not claim", text)
        self.assertIn("Sample preview", text)
        self.assertIn('id="sample-preview"', text)
        self.assertIn("How to use this guide", text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")

    def test_gtm_canonical_jsonld_and_clean_schema(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn(f"<h1>{html.escape(B.TITLE)}</h1>", text)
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
        self.assertEqual(software["offers"]["price"], "79.00")
        self.assertEqual(software["offers"]["priceCurrency"], "USD")
        self.assertEqual(software["offers"]["url"], B.GUMROAD_URL)
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(
            [item["name"] for item in faq["mainEntity"]],
            [q for q, _ in B.FAQS],
        )

    def test_product_stats_record_keywords_and_audit(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["slug"], B.SLUG)
        self.assertEqual(stats["productSlug"], B.PACK_SLUG)
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["priceUsd"], B.PACK_PRICE_USD)
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["keywordsCheckedOn"], B.TODAY)
        self.assertEqual(stats["briefFact"], B.BRIEF_FACT)
        self.assertEqual(stats["seo_audit"]["signals"], stats["keywords"])
        self.assertEqual(stats["seo_audit"]["checkedOn"], B.TODAY)
        self.assertEqual(stats["seo_audit"]["gumroad_status"], 200)
        self.assertEqual(stats["seo_audit"]["gumroad_methods"], ["GET", "HEAD"])
        self.assertEqual(stats["seo_audit"]["buyer_guide_url"], B.CANONICAL)
        self.assertTrue(all(source["status"] == 200 for source in stats["sources"]))
        self.assertIn("earned_link_gaps", stats["seo_audit"])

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
