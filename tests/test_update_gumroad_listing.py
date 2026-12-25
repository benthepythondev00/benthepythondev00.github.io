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

    def test_wedding_description_states_buyer_license_and_keeps_guarantee(self):
        text = u.WEDDING_DESCRIPTION
        self.assertIn("personal and single-business use", text)
        self.assertIn("no resale or redistribution", text)
        self.assertIn("LICENSE", text)
        self.assertIn("one-time purchase", text)
        self.assertIn(u.GUARANTEE, text)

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

    def test_free_calculators_use_the_only_scheme_that_answers(self):
        for text in u.DESCRIPTIONS.values():
            self.assertNotIn("https://cellwork.45-81-7-108.nip.io", text)
        self.assertIn(u.WEDDING_CALC, u.WEDDING_DESCRIPTION)
        self.assertIn(u.TRADE_CALC, u.BOOKKEEPING_DESCRIPTION)
        self.assertIn(u.DEBT_CALC, u.DEBT_DESCRIPTION)


class Links(unittest.TestCase):
    """A link in the copy is a promise: it answered 502 for months while every listing still offered it."""

    def test_every_description_link_is_extracted(self):
        found = u.links(u.BUNDLE_DESCRIPTION)
        for url in (u.VERTEX42_WEDDING_URL, u.VERTEX42_DEBT_URL, u.TILLER_URL, u.MONSTERONE_URL,
                    u.MINTDOWNLOADS_URL, u.WEDDING_CALC, u.BUNDLE_URL):
            self.assertIn(url, found)

    def test_trailing_punctuation_is_not_part_of_the_link(self):
        self.assertEqual(u.links("See https://example.com/page."), ["https://example.com/page"])

    def test_the_calculators_are_pages_this_repo_ships(self):
        for key, url in (("wedding", u.WEDDING_CALC), ("trade", u.TRADE_CALC), ("debt", u.DEBT_CALC)):
            page = u.site_file(url)
            self.assertIsNotNone(page, key)
            self.assertTrue(page.is_file(), f"{url} has no {page.name} in this repo")

    def test_no_description_links_a_plain_http_page(self):
        for key, text in u.DESCRIPTIONS.items():
            self.assertEqual([x for x in u.links(text) if x.startswith("http://")], [], key)

    def test_a_live_502_is_a_dead_link(self):
        status = lambda url: 502  # noqa: E731
        found = u.link_problems({"bundle": u.BUNDLE_DESCRIPTION}, status)
        self.assertTrue(any("dead link" in p for p in found["bundle"]))

    def test_a_404_is_a_dead_link(self):
        self.assertTrue(u.dead_link(404))
        self.assertTrue(u.dead_link(410))
        self.assertTrue(u.dead_link(0))

    def test_a_bot_wall_is_not_a_dead_page(self):
        self.assertFalse(u.dead_link(403))
        self.assertFalse(u.dead_link(429))
        self.assertFalse(u.dead_link(200))

    def test_the_descriptions_pass_when_every_link_answers(self):
        self.assertEqual(u.link_problems(u.DESCRIPTIONS, lambda url: 200), {})

    def test_a_site_link_to_a_missing_page_fails_its_own_check(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.WEDDING_CALC, f"{u.SITE}/cellwork/calculators/gone/")
        problems = u.verify(text, "bundle", u.BUNDLE_CENTS)
        self.assertTrue(any("does not ship" in p for p in problems))

    def test_an_http_link_fails_its_own_check(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.WEDDING_CALC, u.WEDDING_CALC.replace("https://", "http://"))
        problems = u.verify(text, "bundle", u.BUNDLE_CENTS)
        self.assertTrue(any("insecure link" in p for p in problems))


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
