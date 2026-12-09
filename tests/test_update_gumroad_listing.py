"""Unit tests for the Cellwork listing copy: the four descriptions must carry the sourced facts,
the real bundle anchor and nothing false.

No network: only the pure functions are exercised. The live read-back is `--check`.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import update_gumroad_listing as u  # noqa: E402


class Prices(unittest.TestCase):
    def test_whole_dollar_prices_match_gumroad_labels(self):
        self.assertEqual(u.price_label(7900), "$79")
        self.assertEqual(u.price_label(3900), "$39")
        self.assertEqual(u.price_label(3995), "$39.95")
        self.assertEqual(u.money(7900), "$79.00")

    def test_the_bundle_anchor_is_real(self):
        self.assertEqual(u.SINGLES_TOTAL, 9700)
        self.assertEqual(u.SINGLES_TOTAL, u.WEDDING_CENTS + u.BOOKKEEPING_CENTS + u.DEBT_CENTS)
        self.assertEqual(u.SAVING, 1800)
        self.assertEqual(u.SAVING, u.SINGLES_TOTAL - u.BUNDLE_CENTS)

    def test_the_copy_states_the_anchor(self):
        for text in (u.BUNDLE_DESCRIPTION, u.WEDDING_DESCRIPTION, u.BOOKKEEPING_DESCRIPTION, u.DEBT_DESCRIPTION):
            self.assertIn("$97", text)
            self.assertIn("$18", text)


class Descriptions(unittest.TestCase):
    def test_every_description_passes_its_own_check(self):
        for key, text in u.DESCRIPTIONS.items():
            self.assertEqual(u.verify(text, key, u.PRODUCTS[key]["price"]), [], key)

    def test_first_sentence_is_the_meta_description(self):
        expected = {
            "bundle": "The Complete Cellwork 3-Suite Collection is a planning bundle of three spreadsheet "
                      "suites in Microsoft Excel, Google Sheets and printable PDF.",
            "wedding": "The Cellwork Wedding Budget & Planning Suite is a wedding budget and planning "
                       "spreadsheet in Microsoft Excel, Google Sheets and printable PDF.",
            "bookkeeping": "The Cellwork Small Business & Trade Bookkeeping Suite is a job-costing and "
                           "bookkeeping spreadsheet for Microsoft Excel, Google Sheets and printable PDF.",
            "debt": "The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget "
                    "planning spreadsheet for Microsoft Excel, Google Sheets and printable PDF.",
        }
        for key, first in expected.items():
            self.assertLessEqual(len(first), 160, key)
            self.assertEqual(u.DESCRIPTIONS[key].split("\n")[0], first, key)

    def test_no_em_dash_in_prose(self):
        for text in u.DESCRIPTIONS.values():
            self.assertNotIn("\u2014", text)

    def test_tab_counts_add_up(self):
        self.assertIn("14 wedding, 11 trade bookkeeping, 12 debt snowball", u.BUNDLE_DESCRIPTION)
        self.assertEqual(14 + 11 + 12, 37)
        self.assertIn("14 linked tabs", u.WEDDING_DESCRIPTION)
        self.assertIn("11 linked tabs", u.BOOKKEEPING_DESCRIPTION)
        self.assertIn("12 linked tabs", u.DEBT_DESCRIPTION)

    def test_accepts_gumroads_ampersand_escaping(self):
        for key, text in u.DESCRIPTIONS.items():
            self.assertEqual(u.verify(text.replace("&", "&amp;"), key, u.PRODUCTS[key]["price"]), [], key)

    def test_carries_every_sourcing_url(self):
        for url in (u.MONSTERONE_URL, u.MINTDOWNLOADS_URL, u.VERTEX42_WEDDING_URL, u.VERTEX42_DEBT_URL, u.TILLER_URL):
            self.assertIn(url, u.BUNDLE_DESCRIPTION)

    def test_guarantee_is_explicit_on_every_listing(self):
        for key, text in u.DESCRIPTIONS.items():
            self.assertIn(u.GUARANTEE, text, key)
            self.assertIn("within 60 days of purchase", text, key)

    def test_each_single_cross_sells_the_collection(self):
        for key in ("wedding", "bookkeeping", "debt"):
            self.assertIn("$79", u.DESCRIPTIONS[key])
            self.assertIn("collection is $79", u.DESCRIPTIONS[key])

    def test_no_ladder_prices_that_the_listings_do_not_charge(self):
        for text in u.DESCRIPTIONS.values():
            self.assertNotIn("$19.99", text)
            self.assertNotIn("$49.00", text)

    def test_no_product_name_claims_a_second_currency(self):
        self.assertNotIn("French", u.BUNDLE_DESCRIPTION)

    def test_free_calculators_point_at_pages_this_repo_ships(self):
        # The old cellwork.45-81-7-108.nip.io host answered 502 on 2026-12-09, so the four listings
        # pointed buyers at a dead page. Every calculator URL must be a page in this repo.
        root = os.path.join(os.path.dirname(__file__), "..")
        for text in u.DESCRIPTIONS.values():
            self.assertNotIn("45-81-7-108.nip.io", text)
        pairs = [(u.WEDDING_CALC, u.WEDDING_DESCRIPTION), (u.TRADE_CALC, u.BOOKKEEPING_DESCRIPTION),
                 (u.DEBT_CALC, u.DEBT_DESCRIPTION)]
        for url, description in pairs:
            self.assertIn(url, description)
            self.assertTrue(url.startswith("https://benthepythondev00.github.io/calculators/"), url)
            path = os.path.join(root, url.replace("https://benthepythondev00.github.io/", ""), "index.html")
            self.assertTrue(os.path.isfile(path), path)


class VerifyProblemBranches(unittest.TestCase):
    def test_flags_the_old_false_language_claim(self):
        problems = u.verify(u.BUNDLE_DESCRIPTION + "\nAll 4 language editions (English, German, French, Spanish) included",
                            "bundle", u.BUNDLE_CENTS)
        self.assertTrue(any("French" in p for p in problems))
        self.assertTrue(any("Spanish" in p for p in problems))

    def test_flags_missing_source(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.TILLER_URL, "")
        self.assertTrue(any(p.startswith("missing:") for p in u.verify(text, "bundle", u.BUNDLE_CENTS)))

    def test_flags_a_long_opening(self):
        text = u.BUNDLE_DESCRIPTION.replace(
            "printable PDF.", "printable PDF that also happens to include a very long tail of extra words here.", 1
        )
        self.assertTrue(any("clips" in p for p in u.verify(text, "bundle", u.BUNDLE_CENTS)))

    def test_flags_an_undefined_opening(self):
        self.assertTrue(any("define the product" in p for p in u.verify("A bundle.\n" + u.BUNDLE_DESCRIPTION, "bundle", u.BUNDLE_CENTS)))

    def test_flags_a_fake_was_price_anchor(self):
        problems = u.verify(u.BUNDLE_DESCRIPTION + "\nWas $99, now $79.", "bundle", u.BUNDLE_CENTS)
        self.assertTrue(any("fake anchor" in p or "banned claim" in p for p in problems))

    def test_flags_a_percent_off_claim(self):
        self.assertTrue(any("% off" in p for p in u.verify(u.BUNDLE_DESCRIPTION + "\n50% off this week.", "bundle", u.BUNDLE_CENTS)))

    def test_flags_a_missing_guarantee(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.GUARANTEE, "refund policy")
        self.assertTrue(any("60-day money-back guarantee" in p for p in u.verify(text, "bundle", u.BUNDLE_CENTS)))

    def test_flags_copy_whose_price_no_longer_matches_the_listing(self):
        self.assertTrue(any("live price" in p for p in u.verify(u.BUNDLE_DESCRIPTION, "bundle", 1999)))


class PriceProblems(unittest.TestCase):
    def test_accepts_the_expected_live_price(self):
        self.assertEqual(u.price_problems({"price": 7900}, "bundle"), [])

    def test_flags_a_price_move_the_copy_does_not_know(self):
        self.assertTrue(any("1999" in p for p in u.price_problems({"price": 1999}, "bundle")))


class Summary(unittest.TestCase):
    def test_counts_words_and_names_the_meta_description(self):
        out = u.summary("short live text", u.BUNDLE_DESCRIPTION)
        self.assertIn("old: 3 words", out)
        self.assertIn("meta description", out)
        self.assertIn(u.BUNDLE_DESCRIPTION.split("\n")[0], out)


if __name__ == "__main__":
    unittest.main()
