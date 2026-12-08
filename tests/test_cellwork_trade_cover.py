"""Unit tests for the Cellwork Small Business & Trade Bookkeeping Suite Gumroad cover.

Verifies the committed 1280x720 PNG artifact, ledger arithmetic, perceptual dHash/SHA-256
uniqueness gating, and Gumroad placeholder og:image detection without network calls.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import build_cellwork_trade_cover as cov  # noqa: E402


class CoverAssetTests(unittest.TestCase):
    def test_committed_cover_exists_and_has_exact_gumroad_dimensions(self):
        self.assertTrue(cov.COVER_PATH.is_file(), f"missing cover image at {cov.COVER_PATH}")
        fp = cov.image_fingerprint(cov.COVER_PATH)
        self.assertEqual(fp["width"], cov.COVER_WIDTH)
        self.assertEqual(fp["height"], cov.COVER_HEIGHT)
        self.assertEqual(len(fp["sha256"]), 64)
        self.assertEqual(len(fp["dhash"]), 16)
        self.assertEqual(len(fp["rgb"]), 16 * 16 * 3)

    def test_cover_html_has_no_em_dash_or_false_languages(self):
        doc = cov.build_cover_html()
        self.assertNotIn("French", doc)
        self.assertNotIn("Spanish", doc)
        self.assertNotIn("EN/DE/FR/ES", doc)
        self.assertIn("English &amp; German Editions", doc)
        self.assertIn("Small Business &amp;<br />Trade Bookkeeping", doc)


class LedgerMathTests(unittest.TestCase):
    def test_first_row_matches_live_cellwork_calculator(self):
        ledger = cov.compute_ledger()
        first = ledger["rows"][0]
        self.assertEqual(first["quote"], 4800)
        self.assertEqual(first["materials"], 1350)
        self.assertEqual(first["labor"], 1560)
        self.assertEqual(first["overhead"], 349)
        self.assertEqual(first["total_cost"], 3259)
        self.assertEqual(first["profit"], 1541)
        self.assertAlmostEqual(first["margin"], 32.1, places=1)

    def test_monthly_totals_sum_exact_rows(self):
        ledger = cov.compute_ledger()
        self.assertEqual(ledger["tot_quote"], sum(r["quote"] for r in ledger["rows"]))
        self.assertEqual(ledger["tot_mat"], sum(r["materials"] for r in ledger["rows"]))
        self.assertEqual(ledger["tot_labor"], sum(r["labor"] for r in ledger["rows"]))
        self.assertEqual(ledger["tot_oh"], sum(r["overhead"] for r in ledger["rows"]))
        self.assertEqual(ledger["tot_cost"], ledger["tot_mat"] + ledger["tot_labor"] + ledger["tot_oh"])
        self.assertEqual(ledger["tot_profit"], ledger["tot_quote"] - ledger["tot_cost"])


class UniquenessGateTests(unittest.TestCase):
    def test_rejects_exact_sha256_duplicate(self):
        fp = {"sha256": "a" * 64, "dhash": "0000000000000000", "rgb": [10] * 768}
        regs = {"books_cover_registry": {"other": {"sha256": "a" * 64, "dhash": "ffffffffffffffff"}}}
        ok, collisions, _ = cov.check_uniqueness(fp, regs)
        self.assertFalse(ok)
        self.assertTrue(any("exact sha256" in c for c in collisions))

    def test_rejects_close_dhash_collision(self):
        fp = {"sha256": "1" * 64, "dhash": "00000000000000ff", "rgb": [20] * 768}
        # Hamming distance = 8 <= 10
        regs = {"factory_cover_registry": {"other": {"sha256": "2" * 64, "dhash": "0000000000000000"}}}
        ok, collisions, min_dist = cov.check_uniqueness(fp, regs)
        self.assertFalse(ok)
        self.assertEqual(min_dist, 8)
        self.assertTrue(any("dHash distance 8" in c for c in collisions))

    def test_accepts_distinct_cover_and_ignores_own_slug(self):
        fp = {"sha256": "1" * 64, "dhash": "0000000000000000", "rgb": [20] * 768}
        regs = {
            "books_cover_registry": {
                cov.PRODUCT_SLUG: {"sha256": "1" * 64, "dhash": "0000000000000000"},
                "other": {"sha256": "2" * 64, "dhash": "ffffffff00000000"},
            }
        }
        ok, collisions, min_dist = cov.check_uniqueness(fp, regs)
        self.assertTrue(ok)
        self.assertEqual(collisions, [])
        self.assertEqual(min_dist, 32)


class OgImageParserTests(unittest.TestCase):
    def test_detects_gumroad_placeholder_cover(self):
        sample = '<meta property="og:image" content="https://assets.gumroad.com/images/opengraph_image.png" />'
        url = cov.extract_og_image(sample)
        self.assertEqual(url, "https://assets.gumroad.com/images/opengraph_image.png")
        self.assertTrue(cov.is_placeholder_og_image(url))

    def test_accepts_uploaded_gumroad_public_cover(self):
        sample = '<meta content="https://public-files.gumroad.com/abc123xyz" property="og:image">'
        url = cov.extract_og_image(sample)
        self.assertEqual(url, "https://public-files.gumroad.com/abc123xyz")
        self.assertFalse(cov.is_placeholder_og_image(url))


if __name__ == "__main__":
    unittest.main()
