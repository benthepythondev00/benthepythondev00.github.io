"""Unit tests for the Cellwork Wedding Budget & Planning Suite Gumroad cover asset and uniqueness checks."""

from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_cellwork_wedding_cover as c  # noqa: E402


class CoverAssetTests(unittest.TestCase):
    def test_cover_png_exists_with_exact_gumroad_dimensions(self):
        self.assertTrue(c.COVER_PATH.is_file(), f"missing cover image at {c.COVER_PATH}")
        fp = c.compute_fingerprint(c.COVER_PATH)
        self.assertEqual((fp["width"], fp["height"]), (1280, 720))
        self.assertGreater(fp["bytes"], 20_000)

    def test_cover_passes_sha256_and_dhash_uniqueness_against_registries(self):
        fp = c.compute_fingerprint(c.COVER_PATH)
        ok, min_dist, problems = c.check_uniqueness(fp)
        self.assertTrue(ok, f"uniqueness failed: {problems}")
        self.assertGreater(min_dist, c.DHASH_MIN_DISTANCE)

    def test_cover_is_distinct_from_sibling_cellwork_covers(self):
        fp = c.compute_fingerprint(c.COVER_PATH)
        for sibling in (
            "cellwork-debt-snowball-suite.png",
            "cellwork-trade-bookkeeping-suite.png",
        ):
            sib_path = c.REPO_ROOT / "covers" / sibling
            if sib_path.is_file():
                sib_fp = c.compute_fingerprint(sib_path)
                self.assertNotEqual(fp["sha256"], sib_fp["sha256"])
                dist = c.dhash_distance(fp["dhash"], sib_fp["dhash"])
                self.assertGreater(dist, c.DHASH_MIN_DISTANCE, f"too close to {sibling}: dHash={dist}")

    def test_manifest_matches_committed_cover(self):
        self.assertTrue(c.MANIFEST_PATH.is_file(), f"missing manifest at {c.MANIFEST_PATH}")
        manifest = json.loads(c.MANIFEST_PATH.read_text(encoding="utf-8"))
        fp = c.compute_fingerprint(c.COVER_PATH)
        self.assertEqual(manifest["productId"], c.PRODUCT_ID)
        self.assertEqual(manifest["externalId"], c.EXTERNAL_ID)
        self.assertEqual(manifest["sha256"], fp["sha256"])
        self.assertEqual(manifest["dhash"], fp["dhash"])
        self.assertGreater(manifest["minDhashDistance"], c.DHASH_MIN_DISTANCE)

    def test_budget_table_math_sums_exactly(self):
        self.assertEqual(sum(r["amount"] for r in c.BUDGET_ROWS), 22_500)
        self.assertAlmostEqual(sum(r["share"] for r in c.BUDGET_ROWS), 100.0, places=5)

    def test_html_contains_verified_product_facts_only(self):
        html_src = c.render_cover_html()
        for expected in (
            "Cellwork",
            "Wedding Budget",
            "Planning Suite",
            "14 linked spreadsheet tabs",
            "100-page",
            "Excel (.xlsx)",
            "Google Sheets",
            "$39",
            "EN + DE",
            "$25,000",
            "$2,500",
            "$22,500",
        ):
            self.assertIn(expected, html_src)
        for forbidden in ("French", "Spanish", "4.9 stars", "lifetime updates"):
            self.assertNotIn(forbidden, html_src)


class OgImageChecks(unittest.TestCase):
    def test_detects_gumroad_placeholder(self):
        html_src = '<meta property="og:image" content="https://assets.gumroad.com/images/opengraph_image.png">'
        og = c.extract_og_image(html_src)
        self.assertEqual(og, "https://assets.gumroad.com/images/opengraph_image.png")
        self.assertTrue(c.is_placeholder_og_image(og))

    def test_accepts_uploaded_gumroad_cdn_cover(self):
        html_src = '<meta content="https://public-files.gumroad.com/xyz789cover" property="og:image">'
        og = c.extract_og_image(html_src)
        self.assertEqual(og, "https://public-files.gumroad.com/xyz789cover")
        self.assertFalse(c.is_placeholder_og_image(og))

    def test_flags_missing_og_image(self):
        self.assertTrue(c.is_placeholder_og_image(""))


if __name__ == "__main__":
    unittest.main()
