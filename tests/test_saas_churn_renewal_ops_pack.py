"""Tests for the SaaS Churn & Renewal Ops Pack buyer-answer page,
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
import build_saas_churn_renewal_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "saas-churn-renewal-ops-pack.json"


class SaaSChurnRenewalOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "Best SaaS Churn & Renewal Ops n8n Workflow Template",
            "SaaS Churn & Renewal Ops Pack",
            "SaaS renewal cohort review for n8n (manual kit)",
            "HTTP 200",
            "n8n workflow 11469",
            "runs daily, detects J-30 renewals, enriches accounts with CRM, product usage and support data, computes churn risk, and routes high, medium, or low playbooks",
            "Customerscore's AI Renewal Flow",
            "pulls customers about to renew, analyzes health data, drafts personalized CSM emails, and handles low-value accounts with automated campaigns",
            "Silent Account Risk Detector",
            "reads account health, renewal dates, stakeholder contacts, and interaction history, asks an AI model for a risk tier and action, and posts high-risk accounts to Slack",
            "returns only the title \"SaaS Churn & Renewal Ops Pack\"",
            B.N8N_URL,
            B.CUSTOMERSCORE_URL,
            B.SILENT_URL,
            B.GUMROAD_URL,
        ):
            self.assertIn(needle, plain)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn(f'href="{html.escape(B.N8N_URL, quote=True)}"', text)
        self.assertIn(f'href="{html.escape(B.CUSTOMERSCORE_URL, quote=True)}"', text)
        self.assertIn(f'href="{html.escape(B.SILENT_URL, quote=True)}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)
        self.assertNotIn("$", plain)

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
        self.assertIn("<h1>Best SaaS Churn &amp; Renewal Ops n8n Workflow Template</h1>", text)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
        self.assertTrue(blocks)
        nodes = []
        for raw in blocks:
            obj = json.loads(raw)
            nodes.extend(obj.get("@graph", [obj]))
        types = {n.get("@type") for n in nodes}
        self.assertIn("SoftwareApplication", types)
        self.assertIn("ItemList", types)
        self.assertIn("FAQPage", types)
        self.assertIn("BreadcrumbList", types)
        self.assertNotIn("Product", types)
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        self.assertEqual(software["keywords"], ", ".join(B.KEYWORDS))
        self.assertEqual(software["downloadUrl"], B.GUMROAD_URL)
        self.assertNotIn("offers", software)
        item_list = next(n for n in nodes if n.get("@type") == "ItemList")
        urls = [item["url"] for item in item_list["itemListElement"]]
        self.assertEqual(urls, [B.N8N_URL, B.CUSTOMERSCORE_URL, B.SILENT_URL, B.GUMROAD_URL])

    def test_product_stats_record_keywords_and_audit(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["seo_audit"]["signals"], stats["keywords"])
        self.assertEqual(stats["seo_audit"]["checkedOn"], "2026-12-19")
        self.assertEqual(stats["seo_audit"]["gumroad_status"], 200)
        self.assertIn(B.CANONICAL, stats["seo_audit"]["buyer_guide_url"])
        self.assertTrue(all(source["status"] == 200 for source in stats["sources"]))
        self.assertIn("earned_link_gaps", stats["seo_audit"])
        self.assertNotIn("priceUsd", stats)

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
