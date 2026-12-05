"""Each URL in exactly one sitemap: sitemap.xml must not repeat sitemap-rent-drops.xml.

The rent-drops pipeline rewrites sitemap-rent-drops.xml with every hub and metro page, so the same
entries must not creep back into sitemap.xml (they were 51 of its 162 URLs).
"""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def locs(path: Path) -> list[str]:
    return [el.text.strip() for el in ET.parse(path).getroot().findall("./sm:url/sm:loc", NS) if el.text]


class SitemapDedupeTest(unittest.TestCase):
    def test_no_url_appears_in_two_sitemaps(self):
        root, rent = locs(ROOT / "sitemap.xml"), locs(ROOT / "sitemap-rent-drops.xml")
        self.assertEqual(len(root), len(set(root)), "duplicate <loc> in sitemap.xml")
        self.assertTrue(rent, "sitemap-rent-drops.xml lists no URL")
        self.assertFalse(set(root) & set(rent), "a URL is listed in both sitemaps")

    def test_rent_drops_urls_live_only_in_their_own_sitemap(self):
        self.assertFalse([u for u in locs(ROOT / "sitemap.xml") if "/rent-drops/" in u])


if __name__ == "__main__":
    unittest.main()
