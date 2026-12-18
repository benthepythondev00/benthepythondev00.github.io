"""Tests for the Instagram Audience & Follower Overlap Ops Pack buyer-answer page, discovery links and product stats."""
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
import build_instagram_audience_follower_overlap_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "instagram-audience-follower-overlap-ops-pack.json"


class InstagramAudienceFollowerOverlapOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "Instagram Audience & Follower Overlap Ops Pack",
            "HTTP 200",
            "$79",
            "6.5 KB",
            "3-node importable n8n workflow",
            "450-row synthetic CSV dataset",
            "Notion workspace blueprint",
            "ROI calculator CSV",
            "PLAYBOOK.md",
            "runs offline on synthetic data",
            "No live data or vendor integration is included.",
            "a manual change-review kit for Agency SEO Ops teams",
            "does not describe Instagram audience overlap",
            "does not compare the pack with free n8n community templates",
            "First successful use and path to payment",
            "instagram-audience-follower-overlap-ops-pack_workflow.json",
            "instagram-audience-follower-overlap-ops-pack_sample_450.csv",
            B.GUMROAD_URL,
        ):
            self.assertIn(needle, plain)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_buyer_answer_limits_and_first_use_are_present(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn('id="buyer-answer"', text)
        self.assertIn("Direct buyer answer", text)
        self.assertIn('id="limits"', text)
        self.assertIn("First successful use and path to payment", text)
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
        self.assertEqual(software["offers"]["price"], "79")

    def test_product_stats_record_keywords_and_audit(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["priceUsd"], 79)
        self.assertEqual(stats["gumroadProductId"], "dWXYhUNPeQ_v_RYDu_8Fzw==")
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["seo_audit"]["signals"], stats["keywords"])
        self.assertEqual(stats["seo_audit"]["status"], "live_200")
        self.assertEqual(stats["seo_audit"]["checkedOn"], "2026-12-18")
        self.assertTrue(stats["seo_audit"]["in_store_sitemap"])
        self.assertEqual(stats["keywordsCheckedOn"], "2026-12-18")
        self.assertIn("2026-12-18", stats["keywordsSource"])
        self.assertIn(B.GUMROAD_URL, stats["keywordsSource"])
        self.assertIn(B.CANONICAL, stats["seo_audit"]["buyer_guide_url"])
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
