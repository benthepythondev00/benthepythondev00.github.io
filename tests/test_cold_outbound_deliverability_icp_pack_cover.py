"""Unit tests for the Cold Outbound Deliverability & ICP Ops Pack Gumroad cover asset and uniqueness checks."""

from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_cold_outbound_deliverability_icp_pack_cover as c  # noqa: E402


class ColdOutboundCoverAssetTests(unittest.TestCase):
    def test_cover_png_exists_with_exact_gumroad_dimensions(self):
        self.assertTrue(c.COVER_PATH.is_file(), f"missing cover image at {c.COVER_PATH}")
        fp = c.compute_fingerprint(c.COVER_PATH)
        self.assertEqual((fp["width"], fp["height"]), (1280, 720))
        self.assertGreater(fp["bytes"], 20_000)

    def test_cover_passes_sha256_and_dhash_uniqueness_against_registries_and_siblings(self):
        fp = c.compute_fingerprint(c.COVER_PATH)
        ok, min_dist, problems = c.check_uniqueness(fp)
        self.assertTrue(ok, f"uniqueness failed: {problems}")
        self.assertGreater(min_dist, c.DHASH_MIN_DISTANCE)

    def test_manifest_matches_committed_cover(self):
        self.assertTrue(c.MANIFEST_PATH.is_file(), f"missing manifest at {c.MANIFEST_PATH}")
        manifest = json.loads(c.MANIFEST_PATH.read_text(encoding="utf-8"))
        fp = c.compute_fingerprint(c.COVER_PATH)
        self.assertEqual(manifest["productId"], c.PRODUCT_ID)
        self.assertEqual(manifest["externalId"], c.EXTERNAL_ID)
        self.assertEqual(manifest["slug"], c.SLUG)
        self.assertEqual(manifest["sha256"], fp["sha256"])
        self.assertEqual(manifest["dhash"], fp["dhash"])
        self.assertGreater(manifest["minDhashDistance"], c.DHASH_MIN_DISTANCE)

    def test_html_contains_verified_product_facts_only(self):
        html = c.render_cover_html()
        for expected in (
            "Cold Outbound",
            "Deliverability &amp; ICP",
            "Ops Pack",
            "$99",
            "3-Node n8n Workflow",
            "650 Rows",
            "NOTION_TEMPLATE.md",
            "PLAYBOOK.md",
            "ROI Spreadsheet Calculator",
            "benthepythondev.gumroad.com/l/pnyxfw",
        ):
            self.assertIn(expected, html)
        for forbidden in ("4.9 stars", "10,000+", "60-day guarantee", "Free trial"):
            self.assertNotIn(forbidden, html)


class ColdOutboundOgImageChecks(unittest.TestCase):
    def test_detects_gumroad_placeholder(self):
        html = '<meta property="og:image" content="https://assets.gumroad.com/images/opengraph_image.png">'
        og = c.extract_og_image(html)
        self.assertEqual(og, "https://assets.gumroad.com/images/opengraph_image.png")
        self.assertTrue(c.is_placeholder_og_image(og))

    def test_accepts_uploaded_gumroad_cdn_cover(self):
        html = '<meta content="https://public-files.gumroad.com/co123abc" property="og:image">'
        og = c.extract_og_image(html)
        self.assertEqual(og, "https://public-files.gumroad.com/co123abc")
        self.assertFalse(c.is_placeholder_og_image(og))

    def test_flags_missing_og_image(self):
        self.assertTrue(c.is_placeholder_og_image(""))


if __name__ == "__main__":
    unittest.main()
