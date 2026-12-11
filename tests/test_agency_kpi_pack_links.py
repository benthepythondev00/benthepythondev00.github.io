"""Verify inbound links to the Agency Automated Client KPI & Alerting Pack Gumroad listing."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LISTING_URL = "https://benthepythondev.gumroad.com/l/vqblwh"


class TestAgencyKpiPackLinks(unittest.TestCase):
    def test_railwatch_and_custom_link_to_listing(self):
        for rel in ("railwatch/index.html", "custom.html"):
            html = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(page=rel):
                self.assertIn(
                    f'href="{LISTING_URL}" target="_blank" rel="noopener" data-qa-skip',
                    html,
                )


if __name__ == "__main__":
    unittest.main()
