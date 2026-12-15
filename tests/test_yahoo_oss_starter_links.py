"""The Yahoo Finance guides link the free snapshot audit CLI and the paid ops pack."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    ROOT / "how-to-get-yahoo-finance-stock-data.html",
    ROOT / "yfinance-alternative-watchlist-fundamentals-to-spreadsheet.html",
)
STARTER = "https://github.com/benthepythondev00/yahoo-finance-ops-pack-starter"
PACK = "https://benthepythondev.gumroad.com/l/fdgec"
HEADING = "<h2>Audit the snapshot before you act on it</h2>"


class YahooStarterLinkTest(unittest.TestCase):
    def test_each_guide_links_the_starter_and_the_pack_once(self):
        for page in PAGES:
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                self.assertEqual(html.count(STARTER), 1)
                self.assertEqual(html.count(HEADING), 1)
                self.assertIn(PACK + "?utm_source=site", html)
                for link in re.findall(r'<a[^>]+href="' + re.escape(STARTER) + r'"[^>]*>', html):
                    self.assertIn('target="_blank"', link)
                    self.assertIn('rel="noopener"', link)
                for link in re.findall(r'<a[^>]+href="' + re.escape(PACK) + r'[^"]*"[^>]*>', html):
                    self.assertIn('target="_blank"', link)
                    self.assertIn('rel="noopener"', link)

    def test_guide_copy_has_no_em_or_en_dashes(self):
        for page in PAGES:
            text = page.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
