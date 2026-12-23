"""Tests for the Post-Stocky Purchase Order Replenishment Ops Pack buyer
guide, tested sample, discovery links and honesty limits."""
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
import build_post_stocky_purchase_order_replenishment_ops_pack_page as B  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"
HUB_HTML = ROOT / "packs" / "index.html"
HUB_MD = ROOT / "packs" / "index.md"
CONFIG = ROOT / "config" / "post-stocky-purchase-order-ops-pack.json"


class PostStockyPurchaseOrderOpsPackPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])
        self.assertEqual(B.discovery_issues(), [])

    def test_required_facts_sample_and_limits(self):
        text = PAGE.read_text(encoding="utf-8")
        plain = html.unescape(text)
        for needle in (
            B.PROMPT,
            B.PRODUCT_NAME,
            B.CANONICAL,
            B.GUMROAD_URL,
            B.PRICE_LABEL,
            B.ZIP_LABEL,
            "500 synthetic rows",
            "ceil(daily_velocity * (lead_time_days + safety_days))",
            "ceil(daily_velocity * (lead_time_days + 30))",
            "recommended_po_qty = max(0, target_stock - on_hand_units)",
            "SKU-7741",
            "SKU-7742",
            "SKU-7743",
            "315",
            "540",
            "210",
            "120",
            "320",
            "reorder_now",
            "healthy_cover",
            "stockout_urgent",
            "250 healthy_cover, 125 reorder_now and 125 stockout_urgent",
            "Require sku, supplier, non-negative on_hand_units, daily_velocity, lead_time_days, and safety_days",
            "negative lead_time_days or safety_days are accepted",
            "No live Shopify or Stocky API connection",
            "automated supplier PO email",
            "Gumroad acts as Merchant of Record",
            "no recurring billing fields",
            "without credentials",
            "post-stocky-purchase-order-ops-pack_expected_output.json",
            "HTTP 200 on both GET and HEAD",
            "Direct buyer answer",
            "First use and path to payment",
            "Limits and honesty notes",
            "Frequently asked questions",
            "Reorder Queue, Supplier Lead Times and Stockout Urgent Alerts",
        ):
            self.assertIn(needle, plain, f"missing: {needle}")
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertIn("data-gumroad-checkout", text)
        self.assertIn(f'data-pack-slug="{B.PACK_SLUG}"', text)
        self.assertNotIn("data-pack-price", text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)
        self.assertNotIn('"offers"', text)
        self.assertNotIn("benthepythondev00.github.io", text)
        self.assertNotIn(B.LEGACY_URL, text)

    def test_single_checkout_and_sample_preview_section(self):
        text = PAGE.read_text(encoding="utf-8")
        targets = set(re.findall(r"https://[a-z0-9.-]*gumroad\.com/l/[A-Za-z0-9_-]+", text))
        self.assertEqual(targets, {B.GUMROAD_URL})
        for match in re.finditer(r'<a\b[^>]*data-gumroad-checkout[^>]*>', text):
            self.assertIn(f'href="{B.GUMROAD_URL}"', match.group(0))
        preview = re.search(
            r'<section[^>]*id="sample-preview"[^>]*>(.*?)</section>', text, re.S
        )
        self.assertIsNotNone(preview)
        self.assertGreaterEqual(preview.group(1).count("<td"), 2)
        self.assertEqual(text.count("<h1"), 1)
        self.assertIn(f"<h1>{html.escape(B.PRODUCT_NAME)}</h1>", text)
        self.assertIn("<title>", text)
        self.assertIn('name="robots" content="index,follow"', text)

    def test_direct_answer_and_metadata_lengths(self):
        self.assertTrue(130 <= len(B.DIRECT_ANSWER.split()) <= 170)
        self.assertLessEqual(len(B.TITLE), 60)
        self.assertTrue(120 <= len(B.META_DESC) <= 160)
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(f"<title>{html.escape(B.TITLE)}</title>", text)
        self.assertIn(
            f'<meta name="description" content="{html.escape(B.META_DESC)}">', text
        )
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)

    def test_gtm_attribution_layout_and_jsonld(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn(
            '<link rel="alternate" type="text/markdown" href="https://listingrail.com/packs/llms.txt"',
            text,
        )
        blocks = re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', text, re.S
        )
        self.assertTrue(blocks)
        nodes = []
        for raw in blocks:
            obj = json.loads(raw)
            nodes.extend(obj.get("@graph", [obj]))
        types = {n.get("@type") for n in nodes}
        for expected in (
            "BreadcrumbList",
            "WebPage",
            "SoftwareApplication",
            "ItemList",
            "FAQPage",
        ):
            self.assertIn(expected, types)
        self.assertNotIn("Product", types)
        self.assertNotIn("Offer", types)
        web = next(n for n in nodes if n.get("@type") == "WebPage")
        self.assertEqual(web["about"], {"@id": B.SOFTWARE_ID})
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        self.assertEqual(software["name"], B.PRODUCT_NAME)
        self.assertEqual(software["downloadUrl"], B.GUMROAD_URL)
        self.assertEqual(software["keywords"], ", ".join(B.KEYWORDS))
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(
            [item["name"] for item in faq["mainEntity"]],
            [q for q, _ in B.FAQS],
        )
        item_list = next(n for n in nodes if n.get("@type") == "ItemList")
        self.assertEqual(
            [item["name"] for item in item_list["itemListElement"]],
            [name for name, _size, _description in B.FILES],
        )

    def test_discovery_links_and_live_url_registration(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertIn(B.GUMROAD_URL, llms)
        for keyword in B.KEYWORDS:
            self.assertIn(keyword, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertIn(B.CANONICAL, HUB_HTML.read_text(encoding="utf-8"))
        self.assertIn(B.CANONICAL, HUB_MD.read_text(encoding="utf-8"))
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.GUMROAD_URL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())
        merged = D.merge_llms_txt(
            "# Listingrail\n\n## Optional\n- [Other](https://listingrail.com/other/)\n"
        )
        self.assertIn(B.CANONICAL, merged)
        self.assertIn(B.GUMROAD_URL, merged)
        self.assertIn(
            "https://listingrail.com/sitemap-packs.xml",
            D.merge_sitemap_index(
                '<?xml version="1.0"?><sitemapindex></sitemapindex>'
            ),
        )

    def test_config_records_new_guide_as_pending_deploy(self):
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(config["buyerGuideUrl"], B.CANONICAL)
        self.assertEqual(config["buyerGuideStatus"], "pending_live_deploy")
        self.assertEqual(
            config["ownedGuideUrl"],
            f"https://benthepythondev00.github.io/packs/{B.SLUG}/",
        )
        self.assertEqual(config["ownedGuideStatus"], "pending_live_deploy")
        audit = config["seo_audit"]
        self.assertEqual(audit["buyer_guide_url"], B.CANONICAL)
        self.assertEqual(audit["buyer_guide_status"], "pending_live_deploy")
        urls = {source["url"] for source in audit["editorial_sources"]}
        self.assertIn(B.CANONICAL, urls)
        self.assertIn(
            f"https://benthepythondev00.github.io/packs/{B.SLUG}/", urls
        )

    def test_no_em_or_en_dashes(self):
        for path in (PAGE, Path(B.__file__), Path(__file__)):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, str(path))
            self.assertNotIn("\u2013", text, str(path))
        for path in (
            LLMS,
            SITEMAP,
            HUB_HTML,
            HUB_MD,
            ROOT / "scripts" / "deploy_packs_to_listingrail.py",
        ):
            added = [
                line
                for line in path.read_text(encoding="utf-8").splitlines()
                if B.CANONICAL in line or B.GUMROAD_URL in line
            ]
            self.assertTrue(added, str(path))
            for line in added:
                self.assertNotIn("\u2014", line, str(path))
                self.assertNotIn("\u2013", line, str(path))


if __name__ == "__main__":
    unittest.main()
