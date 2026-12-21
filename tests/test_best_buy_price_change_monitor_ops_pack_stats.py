"""Product stats for the Best Buy & Price Change Monitor Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "best-buy-price-change-monitor-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/opwcmp"
CHECKED_ON = "2026-12-21"
EXPECTED_DISCOVER_TOTALS = {
    "best best buy price change monitor ops n8n workflow template": 0,
    "Best Buy price export review for n8n (manual kit)": 0,
    "Best Buy & Price Change Monitor Ops Pack": 1,
    "best buy price change monitor": 21,
    "best buy price export review": 9,
    "shelf price change review": 13,
    "n8n price change review workflow": 10,
    "n8n shelf price monitor": 0,
    "manual n8n change review": 17,
    "best buy shelf price tracker": 2,
    "best buy price change alert": 13,
    "shelf price change tracker": 5,
}


class TestBestBuyPriceChangeMonitorOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "best-buy-price-change-monitor-ops-pack")
        self.assertEqual(self.stats["name"], "Best Buy & Price Change Monitor Ops Pack")
        self.assertEqual(
            self.stats["listingTitle"],
            "Best Buy price export review for n8n (manual kit)",
        )
        self.assertEqual(self.stats["priceUsd"], 79)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "Sx2P13Ezx_XhkuLrgIxfhg==")
        self.assertEqual(self.stats["gumroadCode"], "opwcmp")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["datasetRows"], 500)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["aiDisclosure"], "Created with AI assistance.")
        self.assertIn("synthetic", self.stats["datasetNote"])
        self.assertIn("no live feed", self.stats["datasetNote"])
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "ecom merchants",
            ],
        )
        self.assertEqual(self.stats["buyerGuideStatus"], 200)
        self.assertEqual(self.stats["markdownTwinStatus"], 200)
        self.assertEqual(self.stats["ownedLandingStatus"], 200)

    def test_keywords_source_and_discover_evidence(self):
        keywords = self.stats["keywords"]
        self.assertEqual(len(keywords), 12)
        self.assertEqual(len(set(keywords)), len(keywords))
        self.assertEqual(self.audit["signals"], keywords)
        self.assertEqual(self.stats["keywordsCheckedOn"], CHECKED_ON)
        self.assertIn(CHECKED_ON, self.stats["keywordsSource"])
        self.assertIn(GUMROAD_URL, self.stats["keywordsSource"])
        evidence = self.stats["keywordsEvidence"]
        self.assertEqual(evidence["checkedOn"], CHECKED_ON)
        self.assertEqual(evidence["discoverQueryTotals"], EXPECTED_DISCOVER_TOTALS)
        self.assertEqual(set(evidence["discoverQueryTotals"]), set(keywords))
        self.assertIn("visibility observation", evidence["note"])

    def test_seo_audit_and_buyer_evidence(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["status"], "live_200")
        self.assertEqual(audit["gumroad_status"], 200)
        self.assertTrue(audit["indexable"])
        self.assertTrue(audit["in_store_sitemap"])
        self.assertEqual(audit["meta_robots"], [])
        self.assertEqual(audit["canonical"], GUMROAD_URL)
        self.assertEqual(audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(audit["meta_title_chars"], 49)
        self.assertEqual(audit["meta_description_chars"], 160)
        self.assertEqual(audit["server_rendered_text_chars"], 1094)
        self.assertEqual(audit["visible_words"], 177)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertTrue(audit["earned_link_gaps"])
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertEqual(audit["buyer_guide_url"], self.stats["buyerGuideUrl"])
        self.assertEqual(audit["buyer_guide_status"], 200)
        self.assertEqual(audit["buyer_guide_title_chars"], 94)
        self.assertEqual(audit["buyer_guide_meta_description_chars"], 203)
        self.assertEqual(audit["markdown_twin_url"], self.stats["markdownTwinUrl"])
        self.assertEqual(audit["markdown_twin_status"], 200)
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedLandingUrl"])
        self.assertEqual(audit["owned_guide_status"], 200)
        sources = audit["editorial_sources"]
        self.assertEqual(len(sources), 6)
        for source in sources:
            self.assertEqual(source["status"], 200)
            self.assertTrue(source["url"].startswith("https://"))
        self.assertEqual(
            audit["buyer_question"],
            "best best buy price change monitor ops n8n workflow template",
        )
        self.assertTrue(audit["buyer_question_data_only"])
        example = audit["tested_example"]
        self.assertIn("300", example["input"])
        self.assertIn("360", example["input"])
        self.assertIn("270", example["input"])
        self.assertIn("change_percent 20", example["expected_output"])
        self.assertIn("change_percent -25", example["expected_output"])
        self.assertIn("no alert", example["expected_output"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("109.99", example["edge_case"])
        self.assertIn("250 flags", example["edge_case"])
        self.assertIn("START-HERE", audit["first_successful_use"])
        self.assertIn("expected.csv", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$79", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 79.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(
            readback["live_title"],
            "Best Buy price export review for n8n (manual kit)",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn(
            "https://n8n.io/workflows/5219-automated-competitor-price-monitoring-with-bright-data-and-n8n/",
            urls,
        )
        self.assertIn("https://pricematchgoat.gumroad.com/l/price-match-profits", urls)
        self.assertIn("https://usamaakrm.gumroad.com/l/100-premium-n8n-templates", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
