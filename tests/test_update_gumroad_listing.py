"""Unit tests for the Cellwork listing rewrite: the text must carry the sourced facts and nothing false.

No network: only the pure functions are exercised. The live read-back is `--check`.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import update_gumroad_listing as u  # noqa: E402


class VerifyNewDescription(unittest.TestCase):
    def test_new_text_passes_its_own_check(self):
        self.assertEqual(u.verify(u.NEW_DESCRIPTION), [])

    def test_first_sentence_is_the_meta_description(self):
        first = u.NEW_DESCRIPTION.split("\n")[0]
        self.assertLessEqual(len(first), 160)
        self.assertEqual(first, "Cellwork Complete 3-Suite Collection is a planning bundle of three spreadsheet suites in Microsoft Excel, Google Sheets and printable PDF.")

    def test_no_em_dash_in_prose(self):
        self.assertNotIn("\u2014", u.NEW_DESCRIPTION)

    def test_tab_counts_add_up(self):
        self.assertIn("14 in the wedding suite, 11 in the trade bookkeeping suite and 12 in the debt snowball suite", u.NEW_DESCRIPTION)
        self.assertEqual(14 + 11 + 12, 37)

    def test_accepts_gumroads_ampersand_escaping(self):
        self.assertEqual(u.verify(u.NEW_DESCRIPTION.replace("&", "&amp;")), [])

    def test_both_bundle_languages_named(self):
        self.assertIn("English and German editions of all three suites", u.NEW_DESCRIPTION)

    def test_carries_both_sourcing_urls(self):
        for url in (u.MONSTERONE_URL, u.MINTDOWNLOADS_URL):
            self.assertIn(url, u.NEW_DESCRIPTION)
        self.assertIn("marketplace", u.NEW_DESCRIPTION)


class VerifyProblemBranches(unittest.TestCase):
    def test_flags_the_old_false_language_claim(self):
        problems = u.verify(u.NEW_DESCRIPTION + "\nAll 4 language editions (English, German, French, Spanish) included")
        self.assertTrue(any("French" in p for p in problems))
        self.assertTrue(any("Spanish" in p for p in problems))

    def test_flags_en_de_fr_es_codes(self):
        self.assertTrue(any("EN/DE/FR/ES" in p for p in u.verify(u.NEW_DESCRIPTION + "\nEN/DE/FR/ES")))

    def test_flags_missing_source(self):
        text = u.NEW_DESCRIPTION.replace(u.MINTDOWNLOADS_URL, "")
        self.assertTrue(any(p.startswith("missing:") for p in u.verify(text)))

    def test_flags_a_long_opening(self):
        text = u.NEW_DESCRIPTION.replace("printable PDF.", "printable PDF that also happens to include a very long tail of extra words here.", 1)
        self.assertTrue(any("clips" in p for p in u.verify(text)))

    def test_flags_an_undefined_opening(self):
        text = "A bundle.\n" + u.NEW_DESCRIPTION
        self.assertTrue(any("define the product" in p for p in u.verify(text)))


class Summary(unittest.TestCase):
    def test_counts_words_and_names_the_meta_description(self):
        out = u.summary("short live text", u.NEW_DESCRIPTION)
        self.assertIn("old: 3 words", out)
        self.assertIn("meta description", out)
        self.assertIn(u.NEW_DESCRIPTION.split("\n")[0], out)


if __name__ == "__main__":
    unittest.main()
