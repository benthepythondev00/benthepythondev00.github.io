"""Unit tests for the Cellwork listing and price ladder: the text and the plan must carry the
sourced facts and nothing false.

No network: only the pure functions are exercised. The live read-back is `--check`.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import update_gumroad_listing as u  # noqa: E402


class Money(unittest.TestCase):
    def test_cents_become_prices(self):
        self.assertEqual(u.money(999), "$9.99")
        self.assertEqual(u.money(1999), "$19.99")
        self.assertEqual(u.money(4900), "$49.00")

    def test_ladder_is_nine_ninety_nine_nineteen_ninety_nine_forty_nine(self):
        self.assertEqual((u.SINGLE_CENTS, u.BUNDLE_CENTS, u.COMMERCIAL_CENTS), (999, 1999, 4900))

    def test_license_variant_adds_the_difference(self):
        self.assertEqual(u.LICENSE_DIFF, 2901)
        self.assertEqual(u.BUNDLE_CENTS + u.LICENSE_DIFF, u.COMMERCIAL_CENTS)


class BundleDescription(unittest.TestCase):
    def test_bundle_text_passes_its_own_check(self):
        self.assertEqual(u.verify(u.BUNDLE_DESCRIPTION, "bundle"), [])

    def test_first_sentence_is_the_meta_description(self):
        first = u.BUNDLE_DESCRIPTION.split("\n")[0]
        self.assertLessEqual(len(first), 160)
        self.assertEqual(
            first,
            "The Complete Cellwork 3-Suite Collection is a planning bundle of three spreadsheet "
            "suites in Microsoft Excel, Google Sheets and printable PDF.",
        )

    def test_no_em_dash_in_prose(self):
        self.assertNotIn("\u2014", u.BUNDLE_DESCRIPTION)

    def test_tab_counts_add_up(self):
        self.assertIn("14 wedding, 11 trade bookkeeping, 12 debt snowball", u.BUNDLE_DESCRIPTION)
        self.assertEqual(14 + 11 + 12, 37)

    def test_accepts_gumroads_ampersand_escaping(self):
        self.assertEqual(u.verify(u.BUNDLE_DESCRIPTION.replace("&", "&amp;"), "bundle"), [])

    def test_both_bundle_languages_named(self):
        self.assertIn("Every suite comes in English and German", u.BUNDLE_DESCRIPTION)

    def test_carries_every_sourcing_url(self):
        for url in (
            u.MONSTERONE_URL,
            u.MINTDOWNLOADS_URL,
            u.VERTEX42_WEDDING_URL,
            u.VERTEX42_DEBT_URL,
            u.TILLER_URL,
        ):
            self.assertIn(url, u.BUNDLE_DESCRIPTION)

    def test_ladder_prices_all_present(self):
        for price in ("$9.99", "$19.99", "$49.00"):
            self.assertIn(price, u.BUNDLE_DESCRIPTION)

    def test_guarantee_is_explicit(self):
        self.assertIn(u.GUARANTEE, u.BUNDLE_DESCRIPTION)
        self.assertIn("within 60 days of purchase", u.BUNDLE_DESCRIPTION)

    def test_no_saving_claim_against_suites_that_are_not_listed(self):
        self.assertNotIn("saves", u.BUNDLE_DESCRIPTION)
        self.assertNotIn("$29.97", u.BUNDLE_DESCRIPTION)


class SuiteDescription(unittest.TestCase):
    def test_suite_text_passes_its_own_check(self):
        self.assertEqual(u.verify(u.SUITE_DESCRIPTION, "suite"), [])

    def test_first_sentence_is_the_meta_description(self):
        first = u.SUITE_DESCRIPTION.split("\n")[0]
        self.assertLessEqual(len(first), 160)
        self.assertEqual(
            first,
            "The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget "
            "planning spreadsheet for Microsoft Excel, Google Sheets and printable PDF.",
        )

    def test_no_em_dash_in_prose(self):
        self.assertNotIn("\u2014", u.SUITE_DESCRIPTION)

    def test_cross_sells_the_collection_and_the_license(self):
        self.assertIn("$19.99", u.SUITE_DESCRIPTION)
        self.assertIn("$49.00", u.SUITE_DESCRIPTION)
        self.assertIn(u.GUARANTEE, u.SUITE_DESCRIPTION)

    def test_free_calculator_uses_the_only_scheme_that_answers(self):
        self.assertIn(u.DEBT_CALCULATOR_URL, u.SUITE_DESCRIPTION)
        self.assertNotIn("https://cellwork.45-81-7-108.nip.io", u.SUITE_DESCRIPTION)


class VerifyProblemBranches(unittest.TestCase):
    def test_flags_the_old_false_language_claim(self):
        problems = u.verify(u.BUNDLE_DESCRIPTION + "\nAll 4 language editions (English, German, French, Spanish) included", "bundle")
        self.assertTrue(any("French" in p for p in problems))
        self.assertTrue(any("Spanish" in p for p in problems))

    def test_flags_en_de_fr_es_codes(self):
        self.assertTrue(any("EN/DE/FR/ES" in p for p in u.verify(u.BUNDLE_DESCRIPTION + "\nEN/DE/FR/ES", "bundle")))

    def test_flags_missing_source(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.TILLER_URL, "")
        self.assertTrue(any(p.startswith("missing:") for p in u.verify(text, "bundle")))

    def test_flags_a_long_opening(self):
        text = u.BUNDLE_DESCRIPTION.replace(
            "printable PDF.", "printable PDF that also happens to include a very long tail of extra words here.", 1
        )
        self.assertTrue(any("clips" in p for p in u.verify(text, "bundle")))

    def test_flags_an_undefined_opening(self):
        self.assertTrue(any("define the product" for p in u.verify("A bundle.\n" + u.BUNDLE_DESCRIPTION, "bundle")))

    def test_flags_a_return_of_the_old_seventy_nine_dollar_price(self):
        problems = u.verify(u.BUNDLE_DESCRIPTION + "\nThe collection is $79.", "bundle")
        self.assertTrue(any("stale price" in p for p in problems))

    def test_flags_a_return_of_the_old_twenty_nine_dollar_single_price(self):
        problems = u.verify(u.SUITE_DESCRIPTION + "\nThis suite is $29.", "suite")
        self.assertTrue(any("stale price" in p for p in problems))

    def test_a_real_three_suite_total_is_not_a_stale_price(self):
        self.assertFalse(any("stale price" in p for p in u.verify(u.BUNDLE_DESCRIPTION + "\nThree suites come to $29.97.", "bundle")))

    def test_flags_a_fake_was_price_anchor(self):
        problems = u.verify(u.BUNDLE_DESCRIPTION + "\nWas $99, now $19.99.", "bundle")
        self.assertTrue(any("fake anchor" in p or "banned claim" in p for p in problems))

    def test_flags_a_percent_off_claim(self):
        self.assertTrue(any("% off" in p for p in u.verify(u.BUNDLE_DESCRIPTION + "\n50% off this week.", "bundle")))

    def test_flags_a_missing_guarantee(self):
        text = u.BUNDLE_DESCRIPTION.replace(u.GUARANTEE, "refund policy")
        self.assertTrue(any("60-day money-back guarantee" in p for p in u.verify(text, "bundle")))

    def test_flags_a_missing_commercial_license(self):
        text = u.BUNDLE_DESCRIPTION.replace("Commercial License", "pro tier")
        self.assertTrue(any("Commercial License" in p for p in u.verify(text, "bundle")))


class PriceProblems(unittest.TestCase):
    def test_accepts_the_ladder_price(self):
        self.assertEqual(u.price_problems({"price": 1999}, "bundle"), [])

    def test_flags_a_stale_price(self):
        self.assertTrue(any("7900" in p for p in u.price_problems({"price": 7900}, "bundle")))


class VariantPlan(unittest.TestCase):
    def test_fresh_product_needs_both_variants_created(self):
        plan = u.plan_variants([])
        self.assertEqual([o["op"] for o in plan["ops"]], ["create", "create"])
        self.assertEqual([o["name"] for o in plan["ops"]], [u.PERSONAL_VARIANT, u.COMMERCIAL_VARIANT])
        self.assertEqual(plan["extra"], [])

    def test_existing_variants_with_the_right_prices_need_nothing(self):
        plan = u.plan_variants([
            {"name": u.PERSONAL_VARIANT, "price_difference_cents": 0},
            {"name": u.COMMERCIAL_VARIANT, "price_difference_cents": u.LICENSE_DIFF},
        ])
        self.assertEqual([o["op"] for o in plan["ops"]], ["keep", "keep"])

    def test_a_wrong_license_price_is_updated(self):
        plan = u.plan_variants([
            {"name": u.PERSONAL_VARIANT, "price_difference_cents": 0},
            {"name": u.COMMERCIAL_VARIANT, "price_difference_cents": 3000},
        ])
        self.assertEqual([o["op"] for o in plan["ops"]], ["keep", "update"])

    def test_an_extra_variant_is_reported_not_touched(self):
        plan = u.plan_variants([
            {"name": u.PERSONAL_VARIANT, "price_difference_cents": 0},
            {"name": u.COMMERCIAL_VARIANT, "price_difference_cents": u.LICENSE_DIFF},
            {"name": "Student", "price_difference_cents": 500},
        ])
        self.assertEqual(plan["extra"], ["Student"])

    def test_variant_problems_flags_an_incomplete_plan(self):
        self.assertTrue(u.variant_problems([]))
        self.assertEqual(
            u.variant_problems([
                {"name": u.PERSONAL_VARIANT, "price_difference_cents": 0},
                {"name": u.COMMERCIAL_VARIANT, "price_difference_cents": u.LICENSE_DIFF},
            ]),
            [],
        )


class Summary(unittest.TestCase):
    def test_counts_words_and_names_the_meta_description(self):
        out = u.summary("short live text", u.BUNDLE_DESCRIPTION)
        self.assertIn("old: 3 words", out)
        self.assertIn("meta description", out)
        self.assertIn(u.BUNDLE_DESCRIPTION.split("\n")[0], out)


if __name__ == "__main__":
    unittest.main()
