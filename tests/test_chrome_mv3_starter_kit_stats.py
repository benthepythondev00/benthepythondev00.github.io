"""Product stats for the Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "chrome-extension-mv3-starter-kit.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/hwrbbv"
CHECKED_ON = "2026-12-20"


class TestChromeMv3StarterKitStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "chrome-extension-mv3-starter-kit")
        self.assertEqual(self.stats["priceUsd"], 39)
        self.assertEqual(self.stats["teamPriceUsd"], 119)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "QhckQjqR5V_BgZQpcIhHAA==")
        self.assertEqual(self.stats["gumroadPermalink"], "hwrbbv")

    def test_listing_facts_and_editions(self):
        self.assertEqual(self.stats["formats"], ["Source Code (.zip)", "TypeScript", "Markdown Docs"])
        self.assertEqual(self.stats["runtimeRequirement"], "Node 22+")
        editions = self.stats["editions"]
        self.assertEqual(len(editions), 2)
        self.assertEqual(editions[0]["priceUsd"], 39)
        self.assertEqual(editions[1]["priceUsd"], 119)

    def test_keywords_source_and_seo_audit_recorded(self):
        keywords = self.stats["keywords"]
        self.assertEqual(len(keywords), 10)
        self.assertEqual(len(set(keywords)), len(keywords))
        self.assertEqual(self.audit["signals"], keywords)
        self.assertEqual(self.stats["keywordsCheckedOn"], CHECKED_ON)
        self.assertIn(CHECKED_ON, self.stats["keywordsSource"])
        self.assertIn(GUMROAD_URL, self.stats["keywordsSource"])
        self.assertEqual(self.audit["checkedOn"], CHECKED_ON)
        self.assertEqual(self.audit["status"], "live_200")
        self.assertEqual(self.audit["gumroad_status"], 200)
        self.assertTrue(self.audit["indexable"])
        self.assertTrue(self.audit["in_store_sitemap"])
        self.assertEqual(self.audit["canonical"], GUMROAD_URL)
        self.assertEqual(self.audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(self.audit["defects"], [])
        self.assertTrue(self.audit["earned_link_gaps"])
        self.assertIn("No public copy change", self.audit["fix"])
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(self.audit["crawler_ua_status"][ua], 200)

    def test_buyer_guides_and_competitor_sources(self):
        self.assertEqual(self.stats["buyerGuideUrl"], self.audit["buyer_guide_url"])
        self.assertEqual(self.audit["buyer_guide_status"], 200)
        self.assertTrue(self.stats["buyerGuideUrl"].startswith("https://listingrail.com/"))
        self.assertTrue(self.stats["ownedGuideUrl"].startswith("https://benthepythondev00.github.io/"))
        self.assertTrue(self.stats["markdownTwinUrl"].startswith("https://benthepythondev00.github.io/"))
        self.assertEqual(
            self.stats["freeSampleRepoUrl"],
            "https://github.com/benthepythondev00/mv3-stripe-license-lite",
        )
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "typescript",
                "chrome extension",
                "developer tools",
                "starter kit",
                "manifest v3",
                "github actions",
                "stripe boilerplate",
            ],
        )
        self.assertGreaterEqual(len(self.stats["competitorResearch"]), 5)
        for rival in self.stats["competitorResearch"]:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        totals = self.stats["keywordsEvidence"]["discoverQueryTotals"]
        self.assertEqual(set(totals), set(self.stats["keywords"]))
        for val in totals.values():
            self.assertIsInstance(val, int)
            self.assertGreaterEqual(val, 0)


if __name__ == "__main__":
    unittest.main()
