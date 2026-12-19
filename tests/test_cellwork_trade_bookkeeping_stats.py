"""Product stats for the Cellwork Small Business & Trade Bookkeeping Suite."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "cellwork-trade-bookkeeping-suite.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
CHECKED_ON = "2026-12-19"


class TestCellworkTradeBookkeepingStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "cellwork-trade-bookkeeping-suite")
        self.assertEqual(self.stats["priceUsd"], 29)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "D68dp6QdXhRmq6cTPsKCIQ==")
        self.assertEqual(self.stats["gumroadPermalink"], "cellwork-trade-bookkeeping-suite")

    def test_listing_facts_and_bundle_math(self):
        self.assertEqual(self.stats["formats"], ["Excel (.xlsx)", "Google Sheets", "PDF"])
        self.assertEqual(self.stats["tabs"], 11)
        self.assertEqual(self.stats["printablePdfPages"], 100)
        self.assertEqual(self.stats["languages"], ["English", "German"])
        self.assertEqual(self.stats["guaranteeDays"], 60)
        bundle = self.stats["bundle"]
        self.assertEqual(bundle["priceUsd"], 79)
        self.assertEqual(bundle["separatePriceUsd"], 97)
        self.assertEqual(bundle["separatePriceUsd"] - bundle["priceUsd"], bundle["savingUsd"])
        self.assertEqual(bundle["savingUsd"], 18)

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
        self.assertTrue(self.stats["freeCalculatorUrl"].startswith("https://benthepythondev00.github.io/"))
        self.assertTrue(self.stats["markdownTwinUrl"].startswith("https://benthepythondev00.github.io/"))
        self.assertEqual(self.stats["gumroadTags"], [
            "small business", "google sheets", "bookkeeping excel", "job costing",
            "profit loss sheet", "contractor profit", "trade estimator",
        ])
        self.assertGreaterEqual(len(self.stats["competitorResearch"]), 5)
        for rival in self.stats["competitorResearch"]:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        totals = self.stats["keywordsEvidence"]["discoverQueryTotals"]
        self.assertEqual(set(totals), set(self.stats["keywords"]))
        self.assertEqual(totals[self.stats["keywords"][0]], 0)


if __name__ == "__main__":
    unittest.main()
