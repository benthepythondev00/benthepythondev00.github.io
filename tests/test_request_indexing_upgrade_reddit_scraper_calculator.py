import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import request_indexing_upgrade_reddit_scraper_calculator as mod


class RequestIndexingUpgradeRedditScraperCalculatorTests(unittest.TestCase):
    def test_local_linking_pages_contain_target_url(self) -> None:
        links = mod._check_local_links()
        self.assertEqual(len(links), 2)
        self.assertTrue(all(links.values()), f"Missing target link in: {links}")


if __name__ == "__main__":
    unittest.main()
