"""Checks the Cars.com Ops Pack SEO/AEO metadata, owned guide page and Gumroad updater."""
from __future__ import annotations

import html
import json
import re
import unittest
from pathlib import Path

from scripts.build_packs_hub import OUT_DIR, PACKS, render_pack_page
from scripts import update_cars_com_ops_listing as gumroad

ROOT = Path(__file__).resolve().parents[1]
CARS = next(p for p in PACKS if p.slug == "cars-com-ops")


def _jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    return [json.loads(b) for b in blocks]


class CarsComOpsPackTest(unittest.TestCase):
    def test_cars_guide_page_is_built_from_source_with_clean_metadata(self):
        rendered = render_pack_page(CARS)
        self.assertEqual((OUT_DIR / "cars-com-ops" / "index.html").read_text(encoding="utf-8"), rendered)
        title = html.unescape(re.search(r"<title>(.*?)</title>", rendered, re.S).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', rendered).group(1))
        self.assertLessEqual(len(title), 60)
        self.assertTrue("Cars.com" in title and "n8n" in title and "Notion" in title)
        self.assertLessEqual(len(desc), 160)
        self.assertIn("Cars.com Ops Pack", desc)
        self.assertIn("Gumroad", desc)
        self.assertIn("https://benthepythondev.gumroad.com/l/bcqxup", rendered)


    def test_cars_guide_structured_data_exposes_keywords_and_faqs(self):
        rendered = render_pack_page(CARS)
        nodes = []
        for block in _jsonld(rendered):
            nodes.extend(block.get("@graph", [block]))
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(software["keywords"], ", ".join(CARS.keywords))
        self.assertEqual(software["offers"]["price"], "59")
        self.assertGreaterEqual(len(faq["mainEntity"]), 8)
        self.assertTrue(any("connect live Cars.com listing data" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(any("Notion blueprint" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(all("Product" not in str(n.get("@type")) for n in nodes))


    def test_cars_guide_links_to_data_sources_and_matches_zip_preview(self):
        rendered = render_pack_page(CARS)
        plain = html.unescape(rendered)
        for target in (
            "https://apify.com/benthepythondev/cars-com-scraper?utm_source=listingrail&utm_medium=packs_cars_com_ops",
            "https://benthepythondev00.github.io/skills/apify-cars-com/SKILL.md",
            "https://benthepythondev00.github.io/",
            "https://listingrail.com/packs/",
        ):
            self.assertIn(target, plain)
        self.assertIn("Upsert Sheet", rendered)
        self.assertIn("Schedule Trigger", rendered)
        self.assertNotIn("Pull Vehicle Listings Endpoint", rendered)
        self.assertIn("Master Dashboard", rendered)
        self.assertIn("not affiliated with or endorsed by Cars.com", rendered)


    def test_cars_product_stats_match_tracked_keywords(self):
        stats = json.loads((ROOT / "config" / "cars-com-ops-pack.json").read_text(encoding="utf-8"))
        self.assertEqual(stats["keywords"], CARS.keywords)
        self.assertEqual(stats["seo_audit"]["status"], "live_200")
        self.assertEqual(stats["checkoutUrl"], CARS.gumroad_url)
        self.assertEqual(stats["gumroadProductId"], gumroad.PRODUCT_ID)
        self.assertEqual(stats["gumroadTags"], gumroad.TAGS)
        llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("Tracked keywords: Cars.com scraper, Cars.com API alternative", llms)


    def test_gumroad_listing_update_copy_and_check(self):
        live = {
            "name": gumroad.TITLE,
            "custom_summary": gumroad.CUSTOM_SUMMARY,
            "description": gumroad.DESCRIPTION,
            "tags": gumroad.TAGS,
            "price": gumroad.PRICE_CENTS,
            "published": True,
            "files": [{"id": "f1", "name": "cars-com-ops-pack.zip", "size": 5523, "url": "signed"}],
            "short_url": gumroad.PRODUCT_URL,
        }
        self.assertEqual(gumroad.findings(live), [])
        bad = dict(live, tags=["n8n workflow"], description="verified in code")
        issues = gumroad.findings(bad)
        self.assertTrue(any("tags are" in issue for issue in issues))
        self.assertTrue(any("verified in code" in issue for issue in issues))
        self.assertIn("Cars.com", gumroad.TITLE)
        self.assertIn("n8n", gumroad.TITLE)
        self.assertIn("Notion", gumroad.TITLE)
        self.assertIn("cars.com scraper", gumroad.TAGS)
        self.assertIn("n8n workflow", gumroad.TAGS)
        self.assertTrue(all(len(tag) < 20 for tag in gumroad.TAGS))
        self.assertIn("not a live dump", gumroad.DESCRIPTION)
        self.assertIn("not affiliated with or endorsed by Cars.com", gumroad.DESCRIPTION)
        signed_a = {"files": [{"id": "f1", "name": "cars-com-ops-pack.zip", "size": 5523, "url": "https://a"}]}
        signed_b = {"files": [{"id": "f1", "name": "cars-com-ops-pack.zip", "size": 5523, "url": "https://b"}]}
        self.assertEqual(gumroad.file_identity(signed_a), gumroad.file_identity(signed_b))


if __name__ == "__main__":
    unittest.main()
