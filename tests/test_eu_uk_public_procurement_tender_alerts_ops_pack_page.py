"""Tests for the EU & UK Public Procurement Tender Alerts Ops Pack buyer-answer
page, threshold/sample facts, discovery links and config record."""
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
import build_eu_uk_public_procurement_tender_alerts_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "eu-uk-public-procurement-tender-alerts-ops-pack.json"


class EuUkPublicProcurementTenderAlertsOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_sources_and_thresholds(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "EU & UK Public Procurement Tender Alerts Ops Pack",
            "best eu uk public procurement tender alerts ops n8n workflow template",
            "HTTP 200",
            "0 indexed results in Google",
            "Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed on /l/*",
            "$119",
            "7.14 KB",
            "7,313 bytes",
            "3-node offline n8n workflow",
            "600 synthetic rows",
            "600-row",
            "tender_id",
            "authority",
            "cpv_code",
            "estimated_value",
            "currency",
            "days_open",
            "CPV prefix 72 or 48",
            "100,000",
            "7 days",
            "inclusive",
            "100000",
            "99999.99",
            "6.99",
            "72 or 48",
            "73 and 49",
            "pursue_qualified",
            "skip_cpv_mismatch",
            "skip_below_threshold",
            "skip_short_deadline",
            "TED-8821",
            "TED-8822",
            "TED-8823",
            "cpv_and_value_match",
            "below_min_value_100k",
            "non_target_cpv_prefix",
            "289",
            "150",
            "11",
            "eu-uk-public-procurement-tender-alerts-ops-pack_workflow.json",
            "eu-uk-public-procurement-tender-alerts-ops-pack_sample_600.csv",
            "eu-uk-public-procurement-tender-alerts-ops-pack_expected_output.json",
            "eu-uk-public-procurement-tender-alerts-ops-pack_calculator.csv",
            "NOTION_TEMPLATE.md",
            "Qualified Tenders Feed",
            "CPV Match Queue",
            "Bid Deadlines Calendar",
            "PLAYBOOK.md",
            "filters EU TED and UK Find a Tender exports offline",
            "does not fetch live notices or send live alerts",
            "no live TED EU or UK Find a Tender API connection, credentials, feed, scraper or vendor integration is included.",
            "no live data or vendor integration",
            "Run example",
            "Sample EU/UK tender notices",
            "Filter matching CPV tenders & deadlines",
            "run_n8n_code_node.mjs",
            "First successful use and path to payment",
            "Limits: what the listing does not include or claim",
            B.GUMROAD_URL,
            B.GUMROAD_ROBOTS_URL,
            B.GOOGLE_SITE_QUERY_URL,
            B.TENDERLEDGER_URL,
            B.TENDERLEDGER_PARSER_URL,
            B.TED_FTS_CLIENT_URL,
            B.CONSTRUCTION_GUIDE_URL,
            B.FEDERAL_GUIDE_URL,
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        for name, url, price, _covers, _diff in B.COMPETITORS:
            self.assertIn(name, plain)
            self.assertIn(url, text)
            self.assertIn(price, plain)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn("data-gumroad-checkout", text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertIn(f'data-pack-price="{B.PACK_PRICE_USD}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn("benthepythondev00.github.io", text)

    def test_direct_answer_sections_and_design_components(self):
        text = PAGE.read_text(encoding="utf-8")
        for marker in (
            'id="buyer-answer"',
            "Direct buyer answer",
            'id="visibility"',
            'id="facts"',
            'id="tested-example"',
            'id="sample-preview"',
            'id="compare"',
            'id="first-use"',
            'id="limits"',
            'id="related"',
            'id="faq-h"',
            "Related procurement templates checked on 2026-12-22",
            "Frequently asked questions",
        ):
            self.assertIn(marker, text)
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

    def test_product_stats_and_config_record(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["slug"], "eu-uk-public-procurement-tender-alerts-ops-pack")
        self.assertEqual(stats["name"], B.PRODUCT_NAME)
        self.assertEqual(stats["checkoutUrl"], B.GUMROAD_URL)
        self.assertEqual(stats["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(stats["priceUsd"], B.PACK_PRICE_USD)
        self.assertEqual(stats["keywords"], B.KEYWORDS)
        self.assertEqual(stats["seo_audit"]["signals"], B.KEYWORDS)
        self.assertEqual(stats["buyerGuideStatus"], "pending_live_deploy")
        self.assertEqual(stats["ownedGuideStatus"], "pending_live_deploy")
        self.assertEqual(stats["seo_audit"]["buyer_guide_status"], "pending_live_deploy")
        self.assertEqual(stats["seo_audit"]["owned_guide_status"], "pending_live_deploy")
        self.assertIn("Reported to AEO only", stats["seo_audit"]["earned_link_gaps"])
        self.assertIn("job_457f5d987adb4058", stats["seo_audit"]["earned_link_gaps"])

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

    def test_deploy_verifies_root_llms_and_sitemap_links(self):
        llms = D.merge_llms_txt(
            "# Listingrail\n\n## Optional\n- [Compare](https://listingrail.com/compare/)\n"
        )
        sitemap = D.merge_sitemap_index(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            "  <sitemap><loc>https://listingrail.com/sitemap-pages.xml</loc></sitemap>\n"
            "</sitemapindex>\n"
        )
        packs_sitemap = SITEMAP.read_text(encoding="utf-8")
        self.assertEqual(D.discovery_link_failures(llms, sitemap, packs_sitemap), [])
        self.assertTrue(D.discovery_link_failures("# Listingrail\n", sitemap, packs_sitemap))
        self.assertTrue(D.discovery_link_failures(llms, "<sitemapindex/>", packs_sitemap))
        self.assertTrue(D.discovery_link_failures(llms, sitemap, "<urlset/>"))

    def test_no_em_or_en_dashes_in_page_and_config(self):
        for path in (PAGE, STATS):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
