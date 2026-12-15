"""Tests for the Multi-Portal Rental Comps & Yield guide page and its discovery links."""
from __future__ import annotations

import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_multi_portal_rental_comps_yield_page as B  # noqa: E402
import build_packs_hub as H  # noqa: E402
import deploy_packs_to_listingrail as D  # noqa: E402

PAGE = ROOT / "packs" / B.SLUG / "index.html"
LLMS = ROOT / "packs" / "llms.txt"
SITEMAP = ROOT / "packs" / "sitemap-packs.xml"


class MultiPortalRentalCompsYieldPageTest(unittest.TestCase):
    def test_committed_page_matches_builder_and_checks(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertEqual(text, B.render())
        self.assertEqual(B.check(text), [])

    def test_required_facts_and_sources(self):
        text = PAGE.read_text(encoding="utf-8")
        for needle in (
            B.PRODUCT_NAME,
            "HTTP 200",
            B.GUMROAD_URL,
            B.YIELDZO_URL,
            B.TENXB_URL,
            B.MONSTERONE_URL,
            "rent per square foot",
            "average across comps",
            "the spread",
            "target rent at the average and extremes",
            "asking price per square foot",
            "monthly rent",
            "average nightly rate",
            "occupancy",
            "utilities",
            "insurance",
            "break-even",
            "rent-to-revenue ratio",
            "worked examples",
            "Zillow",
            "Booking.com",
            "HomeAway",
            "Airbnb",
            "100+ properties",
            "automatic summaries",
        ):
            self.assertIn(needle, text)
        self.assertIn(f'href="{B.GUMROAD_URL}"', text)
        self.assertNotIn("aggregateRating", text)
        self.assertNotIn('"ratingValue"', text)

    def test_gtm_canonical_jsonld_and_clean_schema(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertIn(B.GTM_ID, text)
        self.assertIn(f'<link rel="canonical" href="{B.CANONICAL}">', text)
        self.assertIn('href="../packs.css"', text)
        self.assertIn('src="../packs.js"', text)
        self.assertIn("data-inspector", text)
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

    def test_llms_sitemap_and_deploy_include_page(self):
        llms = LLMS.read_text(encoding="utf-8")
        self.assertIn(B.CANONICAL, llms)
        self.assertIn(B.GUMROAD_URL, llms)
        root = ET.fromstring(SITEMAP.read_text(encoding="utf-8"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = {el.text for el in root.findall("sm:url/sm:loc", ns)}
        self.assertIn(B.CANONICAL, locs)
        self.assertIn(B.SLUG, D.PACK_SLUGS)
        self.assertIn(B.CANONICAL, D.LLMS_BLOCK)
        self.assertIn(B.CANONICAL, D.expected_live_urls())
        self.assertIn(B.SLUG, [g["slug"] for g in H.EXTRA_GUIDES])

    def test_no_em_or_en_dashes_in_page(self):
        text = PAGE.read_text(encoding="utf-8")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
