"""The SKU Audit Pack page and llms.txt link the free open-source CLI starter."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "ecom-catalog-pricing-pack" / "index.html"
LLMS = ROOT / "ecom-catalog-pricing-pack" / "llms.txt"
STARTER = "https://github.com/benthepythondev00/ecom-catalog-pricing-pack-starter"
CHECKOUT = "https://benthepythondev.gumroad.com/l/oncwp"


class StarterLinkTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.llms = LLMS.read_text(encoding="utf-8")

    def test_page_links_the_starter_twice_without_touching_buy_controls(self):
        self.assertEqual(self.html.count(STARTER), 2)
        links = re.findall(r'<a[^>]+href="' + re.escape(STARTER) + r'"[^>]*>', self.html)
        self.assertEqual(len(links), 2)
        for link in links:
            self.assertNotIn("data-cta", link, "buy control count stays at the three checkout CTAs")

    def test_checkout_controls_are_unchanged(self):
        self.assertEqual(self.html.count("data-cta="), 3)
        self.assertEqual(self.html.count(CHECKOUT), 4)

    def test_llms_txt_lists_the_starterscope_and_link(self):
        self.assertIn("## Free developer tool", self.llms)
        self.assertIn(STARTER, self.llms)
        self.assertIn("MIT", self.llms)
        self.assertIn(CHECKOUT, self.llms)

    def test_page_copy_has_no_em_or_en_dashes(self):
        for text in (self.html, self.llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
