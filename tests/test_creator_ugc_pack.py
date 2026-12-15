"""Checks the Creator UGC Sponsorship & Rate-Card Ops Pack SEO/AEO metadata, guide page and Gumroad updater."""
from __future__ import annotations

import html
import json
import re
import unittest
from pathlib import Path

from scripts.build_packs_hub import OUT_DIR, PACKS, render_pack_page
from scripts import update_creator_ugc_pack_listing as gumroad

ROOT = Path(__file__).resolve().parents[1]
UGC = next(p for p in PACKS if p.slug == "creator-ugc-sponsorship-rate-card")


def _jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    return [json.loads(b) for b in blocks]


class CreatorUgcPackTest(unittest.TestCase):
    def test_ugc_guide_page_is_built_from_source_with_clean_metadata(self):
        rendered = render_pack_page(UGC)
        self.assertEqual((OUT_DIR / "creator-ugc-sponsorship-rate-card" / "index.html").read_text(encoding="utf-8"), rendered)
        title = html.unescape(re.search(r"<title>(.*?)</title>", rendered, re.S).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', rendered).group(1))
        self.assertLessEqual(len(title), 60)
        self.assertTrue("UGC" in title and "Rate-Card" in title and "n8n" in title and "Notion" in title)
        self.assertLessEqual(len(desc), 160)
        self.assertIn("Creator UGC Rate-Card Ops Pack", desc)
        self.assertIn("Gumroad", desc)
        self.assertIn("https://benthepythondev.gumroad.com/l/scekld", rendered)


    def test_ugc_guide_structured_data_exposes_keywords_and_faqs(self):
        rendered = render_pack_page(UGC)
        nodes = []
        for block in _jsonld(rendered):
            nodes.extend(block.get("@graph", [block]))
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(software["keywords"], ", ".join(UGC.keywords))
        self.assertEqual(software["offers"]["price"], "59")
        self.assertGreaterEqual(len(faq["mainEntity"]), 8)
        self.assertTrue(any("influencer discovery" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(any("Notion blueprint" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(all("Product" not in str(n.get("@type")) for n in nodes))


    def test_ugc_guide_links_to_data_sources_and_matches_zip_preview(self):
        rendered = render_pack_page(UGC)
        for target in (
            "https://benthepythondev00.github.io/creator-stats-feed/",
            "https://benthepythondev00.github.io/stat-card/",
            "https://benthepythondev00.github.io/socialblade-mcp.html",
            "https://listingrail.com/packs/",
        ):
            self.assertIn(target, rendered)
        self.assertIn("Upsert Sheet", rendered)
        self.assertIn("Schedule Trigger", rendered)
        self.assertNotIn("Pull Creator Metrics Endpoint", rendered)
        self.assertIn("Master Dashboard", rendered)
        feed = (ROOT / "creator-stats-feed" / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/", feed)


    def test_ugc_product_stats_match_tracked_keywords(self):
        stats = json.loads((ROOT / "config" / "creator-ugc-sponsorship-rate-card-pack.json").read_text(encoding="utf-8"))
        self.assertEqual(stats["keywords"], UGC.keywords)
        self.assertEqual(stats["seo_audit"]["status"], "live_200")
        self.assertEqual(stats["checkoutUrl"], UGC.gumroad_url)
        self.assertEqual(stats["gumroadProductId"], gumroad.PRODUCT_ID)
        self.assertEqual(stats["gumroadTags"], gumroad.TAGS)
        llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("Tracked keywords: UGC creator rate card template", llms)


    def test_gumroad_listing_update_copy_and_check(self):
        live = {
            "name": gumroad.TITLE,
            "custom_summary": gumroad.CUSTOM_SUMMARY,
            "description": gumroad.DESCRIPTION,
            "tags": gumroad.TAGS,
            "price": gumroad.PRICE_CENTS,
            "published": True,
            "files": [{"id": "f1", "name": "creator-ugc-sponsorship-ops-pack.zip", "size": 5442, "url": "signed"}],
            "short_url": gumroad.PRODUCT_URL,
        }
        self.assertEqual(gumroad.findings(live), [])
        bad = dict(live, tags=["n8n workflow"], description="verified in code")
        issues = gumroad.findings(bad)
        self.assertTrue(any("tags are" in issue for issue in issues))
        self.assertTrue(any("verified in code" in issue for issue in issues))
        self.assertIn("UGC", gumroad.TITLE)
        self.assertIn("n8n", gumroad.TITLE)
        self.assertIn("Notion", gumroad.TITLE)
        self.assertIn("ugc rate card", gumroad.TAGS)
        self.assertIn("n8n workflow", gumroad.TAGS)
        self.assertTrue(all(len(tag) < 20 for tag in gumroad.TAGS))
        self.assertIn("not a live creator database", gumroad.DESCRIPTION)
        self.assertIn("influencer discovery", gumroad.DESCRIPTION)


if __name__ == "__main__":
    unittest.main()
