"""The Craigslist guide is retired from the index: 0 of 162 sitemap URLs are indexed on this host (2026-W49).

It keeps working for anyone holding a link (noindex,follow, nothing deleted) and it left sitemap.xml, so the host no
longer asks Google to crawl a page it will not rank. No owned page is this same page, so it is not canonicalised away.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import request_indexing as ri  # noqa: E402


class TestCraigslistGuideRetired(unittest.TestCase):
    def setUp(self):
        self.audit = ri.audit_local()
        self.assertEqual(self.audit["target_url"], "https://benthepythondev00.github.io/" + ri.TARGET_REL)

    def test_it_is_noindex_follow(self):
        self.assertTrue(self.audit["has_noindex"], "the guide is retired from the index")
        self.assertTrue(any("nofollow" not in m.lower() for m in self.audit["robots_meta"]),
                        f"retired with noindex,follow, not noindex,nofollow: {self.audit['robots_meta']}")

    def test_it_keeps_its_own_canonical(self):
        self.assertEqual(self.audit["canonical_matches"], [self.audit["target_url"]])

    def test_it_left_the_sitemap(self):
        self.assertIsNone(self.audit["sitemap_entry"])

    def test_the_host_still_serves_crawl_files(self):
        self.assertTrue(self.audit["robots_has_sitemap"])
        self.assertFalse(self.audit["robots_blocks_target"])
        self.assertTrue(self.audit["indexnow_key_ok"])
        self.assertTrue(self.audit["bing_auth_ok"])

    def test_inbound_links_are_untouched(self):
        self.assertGreaterEqual(self.audit["internal_linker_count"], 9, "the retirement deletes nothing, links stay")


if __name__ == "__main__":
    unittest.main()
