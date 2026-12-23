"""Tests for the Competitor Price, Stock-Out & MAP & API Ops Pack buyer-answer
page, rules, tested sample facts, discovery links and config record."""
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
import build_competitor_price_stock_out_map_api_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
STATS = ROOT / "config" / "competitor-price-stock-out-map-api-ops-pack.json"

INBOUND_FILES = (
    "packs/ecommerce-competitor-pricing-sku-audit/index.html",
    "packs/ecommerce-competitor-pricing-sku-audit.md",
    "packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/index.html",
    "packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template.md",
    "packs/ecom-catalog-pricing-pack/index.html",
    "ecom-catalog-pricing-pack/index.html",
    "packs/index.html",
    "packs/index.md",
    "packs/llms.txt",
    "packs/sitemap-packs.xml",
)


def classify(map_floor: float, rival_price: float, in_stock: bool) -> tuple[float, str]:
    gap = float(f"{rival_price - map_floor:.2f}")
    if not in_stock:
        return gap, "rival_out_of_stock_opportunity"
    if gap < 0:
        return gap, "map_violation"
    return gap, "compliant_in_stock"


class CompetitorPriceStockOutMapApiOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_sources_and_rules(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            "Competitor Price, Stock-Out & MAP & API Ops Pack",
            "best competitor price, stock-out map api ops n8n workflow template",
            "HTTP 200",
            "48 chars",
            "151-char",
            "2,197 server-rendered text chars",
            "263 visible words",
            "price 119.0 USD",
            "sku yxynnh",
            "Googlebot, Googlebot-Mobile, OAI-SearchBot, PerplexityBot, Claude-SearchBot and Applebot",
            "$119",
            "5.06 KB",
            "5,186 bytes",
            "3-node offline n8n workflow",
            "600 synthetic rows",
            "600-row",
            "sku",
            "competitor",
            "map_floor_usd",
            "rival_price_usd",
            "rival_in_stock",
            "currency",
            "map_gap_usd",
            "Number((rival_price_usd - map_floor_usd).toFixed(2))",
            "rival_out_of_stock_opportunity",
            "map_violation",
            "compliant_in_stock",
            "SKU-8841",
            "SKU-8842",
            "SKU-8843",
            "RivalMart",
            "DirectGear",
            "ShopCraft",
            "-9.5",
            "300",
            "150",
            "49.999",
            "50.00",
            "7.5",
            "Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd",
            "competitor-price-stock-out-map-api-ops-pack_workflow.json",
            "competitor-price-stock-out-map-api-ops-pack_sample_600.csv",
            "competitor-price-stock-out-map-api-ops-pack_expected_output.json",
            "competitor-price-stock-out-map-api-ops-pack_calculator.csv",
            "NOTION_TEMPLATE.md",
            "MAP Violations Queue",
            "Rival Stockout Openings",
            "Compliant SKU Matrix",
            "PLAYBOOK.md",
            "no live web scraping, automated repricer integration, live data feed, credentials or vendor integration is included.",
            "no live data or vendor integration",
            "Run example",
            "Sample SKU rival pricing rows",
            "Detect MAP breaches & stockout openings",
            "run_n8n_code_node.mjs",
            "The n8n 21691 template tracks competitor prices, promos and stock with MrScraper, Gemini and Slack, logging to Google Sheets.",
            "The n8n 21414 template monitors competitor prices and stock with Gemini and Google Sheets and sends Slack alerts on price moves or stock changes.",
            "The n8n 23646 template sends weekly competitor price and stock reports with Apify, OpenAI and Gmail and can compare against an own-SKU price map.",
            B.N8N_21691_URL,
            B.N8N_21414_URL,
            B.N8N_23646_URL,
            "Store, API and stock-out coverage in n8n.io workflow templates",
            "First successful use and path to payment",
            "Limits: what the listing does not include or claim",
            B.GUMROAD_URL,
            B.GUMROAD_ROBOTS_URL,
            B.ECOM_GUIDE_URL,
            B.BEST_BUY_GUIDE_URL,
            B.ECOM_CATALOG_URL,
            B.PACK_HUB_URL,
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

    def test_direct_answer_sections_and_live_rule_check(self):
        text = PAGE.read_text(encoding="utf-8")
        for marker in (
            'id="buyer-answer"',
            "Direct buyer answer",
            'id="visibility"',
            'id="facts"',
            'id="tested-example"',
            'id="sample-preview"',
            'id="compare"',
            'id="n8n-templates"',
            'id="first-use"',
            'id="limits"',
            'id="related"',
            'id="map-gap-check"',
            'id="map-check-form"',
            'id="mc-floor"',
            'id="mc-rival"',
            'id="mc-stock"',
            "Related pricing and automation listings checked on 2026-12-23",
            "Frequently asked questions",
        ):
            self.assertIn(marker, text)
        words = len(B.DIRECT_ANSWER.split())
        self.assertTrue(130 <= words <= 170, f"direct answer has {words} words")
        self.assertIn("Number((rival - floor).toFixed(2))", text)
        self.assertLess(text.index("if (!inStock)"), text.index("else if (gap < 0)"))
        self.assertEqual(classify(89.00, 79.50, True), (-9.5, "map_violation"))
        self.assertEqual(classify(68.00, 68.00, False), (0.0, "rival_out_of_stock_opportunity"))
        self.assertEqual(classify(52.00, 54.00, True), (2.0, "compliant_in_stock"))
        self.assertEqual(classify(68.00, 68.00, True), (0.0, "compliant_in_stock"))
        self.assertEqual(classify(50.00, 42.50, False), (-7.5, "rival_out_of_stock_opportunity"))
        self.assertEqual(classify(50.00, 49.999, True), (0.0, "compliant_in_stock"))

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
        for expected in ("SoftwareApplication", "FAQPage", "BreadcrumbList", "ItemList"):
            self.assertIn(expected, types)
        self.assertNotIn("Product", types)
        item_list = next(n for n in nodes if n.get("@type") == "ItemList")
        self.assertEqual(
            [item["url"] for item in item_list["itemListElement"]],
            [B.N8N_21691_URL, B.N8N_21414_URL, B.N8N_23646_URL],
        )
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

    def test_related_owned_pages_and_hubs_link_the_page(self):
        for rel in INBOUND_FILES:
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(B.CANONICAL, text, f"missing buyer guide link in {rel}")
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

    def test_product_stats_and_config_record(self):
        stats = json.loads(STATS.read_text(encoding="utf-8"))
        self.assertEqual(stats["slug"], "competitor-price-stock-out-map-api-ops-pack")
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
        self.assertIn("job_428c42742a62491a", stats["seo_audit"]["earned_link_gaps"])
        self.assertIn("job_428c42742a62491a", stats["seo_audit"]["fix"])
        urls = {source["url"] for source in stats["seo_audit"]["editorial_sources"]}
        for expected in (
            B.CANONICAL,
            "https://benthepythondev00.github.io/packs/best-competitor-price-stock-out-map-api-ops-n8n-workflow-template/",
            "https://benthepythondev00.github.io/packs/ecommerce-competitor-pricing-sku-audit/",
            "https://benthepythondev00.github.io/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/",
        ):
            self.assertIn(expected, urls)

    def test_no_em_or_en_dashes_in_page_and_config(self):
        for path in (PAGE, STATS):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
