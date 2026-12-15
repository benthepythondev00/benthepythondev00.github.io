"""Checks the Casa.it Ops Pack SEO/AEO metadata, owned guide page and Gumroad updater."""
from __future__ import annotations

import json
import re
import unittest
from html import unescape
from pathlib import Path

from scripts.build_packs_hub import OUT_DIR, PACKS, render_pack_page
from scripts import update_casa_it_ops_listing as gumroad

ROOT = Path(__file__).resolve().parents[1]
CASA = next(p for p in PACKS if p.slug == "casa-it-ops")


def _jsonld(html_text: str) -> list[dict]:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    return [json.loads(b) for b in blocks]


class CasaItOpsPackTest(unittest.TestCase):
    def test_casa_guide_page_is_built_from_source_with_clean_metadata(self):
        rendered = render_pack_page(CASA)
        self.assertEqual((OUT_DIR / "casa-it-ops" / "index.html").read_text(encoding="utf-8"), rendered)
        title = re.search(r"<title>(.*?)</title>", rendered, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]*)"', rendered).group(1)
        self.assertLessEqual(len(title), 63)
        self.assertIn("Italy Real Estate", title)
        self.assertIn("n8n", title)
        self.assertIn("Notion", title)
        self.assertLessEqual(len(desc), 160)
        self.assertIn("Casa.it Ops Pack", desc)
        self.assertIn("Gumroad", desc)
        self.assertIn("https://benthepythondev.gumroad.com/l/eueaqv", rendered)

    def test_casa_guide_structured_data_exposes_keywords_and_faqs(self):
        rendered = render_pack_page(CASA)
        nodes = []
        for block in _jsonld(rendered):
            nodes.extend(block.get("@graph", [block]))
        software = next(n for n in nodes if n.get("@type") == "SoftwareApplication")
        faq = next(n for n in nodes if n.get("@type") == "FAQPage")
        self.assertEqual(software["keywords"], ", ".join(CASA.keywords))
        self.assertEqual(software["offers"]["price"], "99")
        self.assertGreaterEqual(len(faq["mainEntity"]), 7)
        self.assertTrue(any("connect live Casa.it listing data" in q["name"] for q in faq["mainEntity"]))
        self.assertTrue(all("Product" not in str(n.get("@type")) for n in nodes))

    def test_casa_guide_links_to_data_sources_and_guide(self):
        rendered = render_pack_page(CASA)
        plain = unescape(rendered)
        for target in (
            "https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html",
            "https://apify.com/benthepythondev/casa-it-scraper?utm_source=listingrail&utm_medium=packs_casa_it_ops",
            "https://listingrail.com/feeds/",
            "https://listingrail.com/packs/",
        ):
            self.assertIn(target, plain)
        guide = (ROOT / "casa-it-api-alternative-python-mcp.html").read_text(encoding="utf-8")
        self.assertIn("https://listingrail.com/packs/casa-it-ops/", guide)
        self.assertIn("https://benthepythondev.gumroad.com/l/eueaqv", guide)

    def test_casa_product_stats_match_tracked_keywords(self):
        stats = json.loads((ROOT / "config" / "casa-it-ops-pack.json").read_text(encoding="utf-8"))
        self.assertEqual(stats["keywords"], CASA.keywords)
        self.assertEqual(stats["seo_audit"]["status"], "live_200")
        self.assertEqual(stats["checkoutUrl"], CASA.gumroad_url)
        self.assertEqual(stats["gumroadProductId"], gumroad.PRODUCT_ID)
        self.assertEqual(stats["gumroadTags"], gumroad.TAGS)
        llms = (OUT_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("Tracked keywords: Casa.it n8n workflow, Casa.it Ops Pack", llms)

    def test_gumroad_listing_update_copy_and_check(self):
        live = {
            "name": gumroad.TITLE,
            "custom_summary": gumroad.CUSTOM_SUMMARY,
            "description": gumroad.DESCRIPTION,
            "tags": gumroad.TAGS,
            "price": gumroad.PRICE_CENTS,
            "published": True,
            "files": [{"name": "casa-it-ops-pack.zip", "size": 7340}],
            "short_url": gumroad.PRODUCT_URL,
        }
        self.assertEqual(gumroad.findings(live), [])
        bad = dict(live, tags=["n8n workflow"], description="verified in code")
        issues = gumroad.findings(bad)
        self.assertTrue(any("tags are" in issue for issue in issues))
        self.assertTrue(any("verified in code" in issue for issue in issues))
        self.assertIn("Casa.it", gumroad.TITLE)
        self.assertIn("n8n", gumroad.TITLE)
        self.assertIn("Notion", gumroad.TITLE)
        self.assertIn("casa.it", gumroad.TAGS)
        self.assertIn("n8n workflow", gumroad.TAGS)
        self.assertIn("notion template", gumroad.TAGS)
        self.assertIn("not a live dump", gumroad.DESCRIPTION)
        signed_a = {"files": [{"id": "f1", "name": "casa-it-ops-pack.zip", "size": 7340, "url": "https://a"}]}
        signed_b = {"files": [{"id": "f1", "name": "casa-it-ops-pack.zip", "size": 7340, "url": "https://b"}]}
        self.assertEqual(gumroad.file_identity(signed_a), gumroad.file_identity(signed_b))


if __name__ == "__main__":
    unittest.main()
