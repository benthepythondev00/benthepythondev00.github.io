"""Unit & artifact verification tests for SaaS Onboarding & Billing Ops Pack Pinterest Rich Pins & 2:3 Visual Catalog."""
from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.build_saas_onboarding_pinterest_catalog import (
    DHASH_MIN_DISTANCE,
    GUMROAD_PERMALINK,
    GUMROAD_URL,
    GTM_ID,
    GUIDE_DIR,
    KNOWN_REGISTRY_DHASHES,
    MAX_PINS_PER_ACCOUNT_PER_DAY,
    OUT_DIR,
    PIN_HEIGHT,
    PIN_SPECS,
    PIN_WIDTH,
    PINS_DIR,
    PRICE_STR,
    PUBLIC_BASE,
    compute_dhash,
    hamming_distance,
    read_png_dimensions,
    verify_all,
)


class TestSaasOnboardingPinterestCatalog(unittest.TestCase):
    def test_verify_all_passes(self) -> None:
        errors = verify_all(check_live_gumroad=False)
        self.assertEqual(errors, [], f"Verification errors: {errors}")

    def test_all_four_2x3_pins_dimensions_ratio_and_unique_dhashes(self) -> None:
        dhashes: dict[str, str] = {}
        for spec in PIN_SPECS:
            path = PINS_DIR / spec["filename"]
            self.assertTrue(path.is_file(), f"Missing pin image: {path}")
            w, h = read_png_dimensions(path)
            self.assertEqual((w, h), (PIN_WIDTH, PIN_HEIGHT))
            self.assertAlmostEqual(w / h, 2 / 3, places=4)
            self.assertGreaterEqual(h, 2000)
            self.assertLess(path.stat().st_size, 2_500_000)
            dhashes[spec["filename"]] = compute_dhash(path)

        names = list(dhashes.keys())
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                dist = hamming_distance(dhashes[names[i]], dhashes[names[j]])
                self.assertGreater(
                    dist,
                    DHASH_MIN_DISTANCE,
                    f"Pins {names[i]} and {names[j]} too visually similar (dHash={dist})",
                )
            for reg_name, reg_hash in KNOWN_REGISTRY_DHASHES.items():
                dist = hamming_distance(dhashes[names[i]], reg_hash)
                self.assertGreater(
                    dist,
                    DHASH_MIN_DISTANCE,
                    f"Pin {names[i]} collides with registry {reg_name} (dHash={dist})",
                )

    def test_product_rich_pin_opengraph_schema_and_attribution(self) -> None:
        html_text = (OUT_DIR / "index.html").read_text(encoding="utf-8")
        for marker in (
            'property="og:type" content="product"',
            f'property="product:price:amount" content="{PRICE_STR}"',
            'property="product:price:currency" content="USD"',
            'property="og:availability" content="instock"',
            f'property="product:retailer_item_id" content="{GUMROAD_PERMALINK}"',
            f'href="{PUBLIC_BASE}/"',
            GTM_ID,
            GUMROAD_URL,
            "data-gumroad-checkout",
            "60-day",
        ):
            self.assertIn(marker, html_text, f"Missing marker on product page: {marker}")

        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        types = {node["@type"] for node in graph}
        self.assertTrue({"Product", "SoftwareApplication", "BreadcrumbList", "ImageObject"}.issubset(types))

        prod = next(n for n in graph if n["@type"] == "Product")
        self.assertEqual(prod["sku"], GUMROAD_PERMALINK)
        self.assertEqual(prod["offers"]["price"], PRICE_STR)
        self.assertEqual(prod["offers"]["url"], GUMROAD_URL)
        self.assertEqual(len(prod["image"]), 4)

    def test_article_rich_pin_guide_opengraph_and_schema(self) -> None:
        html_text = (GUIDE_DIR / "index.html").read_text(encoding="utf-8")
        for marker in (
            'property="og:type" content="article"',
            'property="article:published_time"',
            'property="article:author" content="Ben"',
            f'href="{PUBLIC_BASE}/guide/"',
            GTM_ID,
            GUMROAD_URL,
        ):
            self.assertIn(marker, html_text, f"Missing marker on guide page: {marker}")

        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
        self.assertEqual(len(blocks), 1)
        graph = json.loads(blocks[0])["@graph"]
        types = {node["@type"] for node in graph}
        self.assertTrue({"Article", "BreadcrumbList"}.issubset(types))

    def test_pinterest_catalog_rss_xml_and_json_manifest(self) -> None:
        root = ET.fromstring((OUT_DIR / "catalog.xml").read_text(encoding="utf-8"))
        ns = {"g": "http://base.google.com/ns/1.0"}
        items = root.findall("./channel/item")
        self.assertEqual(len(items), 4)
        for item in items:
            self.assertEqual(item.findtext("g:price", namespaces=ns), f"{PRICE_STR} USD")
            self.assertEqual(item.findtext("g:availability", namespaces=ns), "in stock")
            self.assertTrue((item.findtext("g:link", namespaces=ns) or "").startswith(GUMROAD_URL))
            self.assertTrue((item.findtext("g:image_link", namespaces=ns) or "").startswith(f"{PUBLIC_BASE}/pins/"))

        manifest = json.loads((OUT_DIR / "pinterest-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["product"]["gumroad_url"], GUMROAD_URL)
        self.assertEqual(manifest["syndication_policy"]["max_pins_per_account_per_day"], MAX_PINS_PER_ACCOUNT_PER_DAY)
        self.assertEqual(len(manifest["pins"]), 4)

    def test_js_attribution_capture_keys(self) -> None:
        js_text = (OUT_DIR / "app.js").read_text(encoding="utf-8")
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, js_text)


if __name__ == "__main__":
    unittest.main()
