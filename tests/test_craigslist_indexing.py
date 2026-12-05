import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import request_indexing as ri  # noqa: E402


class TestCraigslistIndexing(unittest.TestCase):
    def test_craigslist_guide_indexing_readiness(self):
        audit = ri.audit_local()
        self.assertFalse(audit["has_noindex"], "Target page must not have noindex")
        self.assertTrue(audit["canonical_ok"], f"Unexpected canonical: {audit['canonical_matches']}")
        self.assertTrue(audit["robots_has_sitemap"], "robots.txt must declare sitemap.xml")
        self.assertFalse(audit["robots_blocks_target"], "robots.txt must not block target page")
        self.assertIsNotNone(audit["sitemap_entry"], "Target page must be listed in sitemap.xml")
        self.assertEqual(audit["sitemap_entry"]["lastmod"], "2026-12-05")
        self.assertTrue(audit["indexnow_key_ok"], "IndexNow key file must match host key")
        self.assertTrue(audit["bing_auth_ok"], "BingSiteAuth.xml must exist at site root")
        self.assertTrue(audit["llms_has_target"], "llms.txt must list target guide")
        self.assertGreaterEqual(
            audit["internal_linker_count"],
            9,
            f"Expected >=9 internal linkers, got {audit['internal_linkers']}",
        )


if __name__ == "__main__":
    unittest.main()
