"""Checks the Paid Search Negative-Keyword & CRO Pack SEO/AEO metadata, owned guide page and Gumroad updater."""
from __future__ import annotations

import html
import json
import re
import unittest
from pathlib import Path

from scripts.build_packs_hub import OUT_DIR, PACKS, render_pack_page
from scripts import update_paid_search_pack_listing as gumroad

ROOT = Path(__file__).resolve().parents[1]
PACK = next(p for p in PACKS if p.slug == "paid-search-negative-keyword-cro-pack")


def _jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    return [json.loads(b) for b in blocks]


class PaidSearchPackTest(unittest.TestCase):
    def test_guide_page_is_built_from_source_with_clean_metadata(self):
        rendered = render_pack_page(PACK)
        self.assertEqual((OUT_DIR / "paid-search-negative-keyword-cro-pack" / "index.html").read_text(encoding="utf-8"), rendered)
        title = html.unescape(re.search(r"<title>(.*?)</title>", rendered, re.S).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', rendered).group(1))
        self.assertLessEqual(len(title), 60)
        self.assertTrue("Paid Search" in title and "n8n" in title and "$69" in title)
        self.assertLessEqual(len(desc), 160)
        self.assertIn("Paid Search Negative-Keyword & CRO Pack", desc)
        self.assertIn("Gumroad", desc)
        self.assertIn("https://benthepythondev.gumroad.com/l/bdogoth", rendered)

    def test_guide_structured_data_exposes_keywords_and_faqs(self):
        rendered = render_pack_page(PACK)
        nodes = []
        for block in _jsonld(rendered):
            nodes.extend(block.get("@graph", [block]))
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(software["keywords"], ", ".join(PACK.keywords))
        self.assertEqual(software["offers"]["price"], "69")
        self.assertGreaterEqual(len(faq["mainEntity"]), 8)
        self.assertTrue(any("connect live paid-search data" in q["name"] or "connect to Google Ads" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(any("Notion blueprint" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(all("Product" not in str(n.get("@type")) for n in nodes))

    def test_guide_links_to_resources_and_matches_zip_preview(self):
        rendered = render_pack_page(PACK)
        plain = html.unescape(rendered)
        for target in (
            "https://support.google.com/google-ads/answer/2453972",
            "https://developers.google.com/google-ads/scripts/docs/solutions/common-negative-list",
            "https://n8n.io/workflows/15385-analyze-google-ads-search-terms-and-get-negative-keyword-suggestions-with-openai-gpt-54-mini/",
            "https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/",
            "https://listingrail.com/packs/",
        ):
            self.assertIn(target, plain)
        self.assertIn("Schedule Trigger", rendered)
        self.assertIn("Fetch Data", rendered)
        self.assertIn("Upsert Sheet", rendered)
        self.assertIn("Master Dashboard", rendered)
        self.assertIn("not affiliated with or endorsed by Google", rendered)
        self.assertIn("Performance Marketing Record 1", rendered)
        self.assertIn("not live Google Ads search terms", rendered)

    def test_product_stats_match_tracked_keywords(self):
        stats = json.loads((ROOT / "config" / "paid-search-negative-keyword-cro-pack.json").read_text(encoding="utf-8"))
        self.assertEqual(stats["keywords"], PACK.keywords)
        self.assertEqual(stats["seo_audit"]["status"], "live_200")
        self.assertEqual(stats["seo_audit"]["signals"], PACK.keywords)
        self.assertEqual(stats["checkoutUrl"], PACK.gumroad_url)
        self.assertEqual(stats["gumroadProductId"], gumroad.PRODUCT_ID)
        self.assertEqual(stats["gumroadTags"], gumroad.TAGS)
        self.assertEqual(stats["buyerGuideUrl"], "https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/")
        llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("Tracked keywords: negative keyword list template", llms)

    def test_guide_is_linked_from_host_pages(self):
        n8n_page = (ROOT / "n8n-craigslist-price-alert-template.html").read_text(encoding="utf-8")
        self.assertIn("https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/", n8n_page)
        self.assertIn("https://benthepythondev.gumroad.com/l/bdogoth", n8n_page)
        ecom_page = (ROOT / "ecom-catalog-pricing-pack" / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/", ecom_page)

    def test_gumroad_listing_update_copy_and_check(self):
        live = {
            "name": gumroad.TITLE,
            "custom_summary": gumroad.CUSTOM_SUMMARY,
            "description": gumroad.DESCRIPTION,
            "tags": gumroad.TAGS,
            "price": gumroad.PRICE_CENTS,
            "published": True,
            "files": [{"id": "f1", "name": "paid-search-neg-keyword-cro-pack.zip", "size": 8807, "url": "signed"}],
            "short_url": gumroad.PRODUCT_URL,
        }
        self.assertEqual(gumroad.findings(live), [])
        bad = dict(live, tags=["n8n workflow"], description="verified in code")
        issues = gumroad.findings(bad)
        self.assertTrue(any("tags are" in issue for issue in issues))
        self.assertTrue(any("verified in code" in issue for issue in issues))
        self.assertIn("Paid Search Negative-Keyword & CRO Pack", gumroad.TITLE)
        self.assertIn("n8n", gumroad.TITLE)
        self.assertIn("Notion", gumroad.TITLE)
        self.assertIn("negative keyword", gumroad.TAGS)
        self.assertIn("n8n workflow", gumroad.TAGS)
        self.assertTrue(all(len(tag) < 20 for tag in gumroad.TAGS))
        self.assertIn("not a live dump of Google Ads search terms", gumroad.DESCRIPTION)
        self.assertIn("not affiliated with or endorsed by Google", gumroad.DESCRIPTION)
        signed_a = {"files": [{"id": "f1", "name": "paid-search-neg-keyword-cro-pack.zip", "size": 8807, "url": "https://a"}]}
        signed_b = {"files": [{"id": "f1", "name": "paid-search-neg-keyword-cro-pack.zip", "size": 8807, "url": "https://b"}]}
        self.assertEqual(gumroad.file_identity(signed_a), gumroad.file_identity(signed_b))


if __name__ == "__main__":
    unittest.main()
