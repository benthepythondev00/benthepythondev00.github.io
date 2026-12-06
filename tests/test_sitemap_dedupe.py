"""Each URL sits in exactly one sitemap, and every sitemap robots.txt declares exists.

The rent-drops pipeline used to rewrite sitemap-rent-drops.xml with every hub and metro page; that batch is
retired (tests/test_pseo_batches.py), so what is left is sitemap.xml and any per-batch sitemap a future batch
adds. A URL in two sitemaps splits the crawl signal, and a declared sitemap that 404s is a Search Console error.
"""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://benthepythondev00.github.io"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def locs(path: Path) -> list[str]:
    return [el.text.strip() for el in ET.parse(path).getroot().findall("./sm:url/sm:loc", NS) if el.text]


class SitemapDedupeTest(unittest.TestCase):
    def test_no_url_appears_in_two_sitemaps(self):
        seen: dict[str, str] = {}
        for f in sorted(ROOT.glob("sitemap*.xml")):
            for url in locs(f):
                self.assertNotIn(url, seen, f"{url} is in both {seen.get(url)} and {f.name}")
                seen[url] = f.name
        self.assertTrue(seen, "no sitemap lists a URL")

    def test_robots_declares_every_sitemap_and_no_other(self):
        declared = {u.replace(HOST + "/", "") for u in
                    re.findall(r"^Sitemap: (\S+)$", (ROOT / "robots.txt").read_text(encoding="utf-8"), re.M)}
        self.assertEqual(declared, {f.name for f in ROOT.glob("sitemap*.xml")})


if __name__ == "__main__":
    unittest.main()
