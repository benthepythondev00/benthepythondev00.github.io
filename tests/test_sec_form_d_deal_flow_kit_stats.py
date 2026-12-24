"""Product stats for the SEC Form D Outbound Deal-Flow Kit."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "sec-form-d-deal-flow-kit.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/nzumh"
CHECKED_ON = "2026-12-24"
EXPECTED_DISCOVER_TOTALS = {
    "best sec form d outbound deal-flow spreadsheet template": 0,
    "SEC Form D amendment review for n8n (manual kit)": 0,
    "SEC Form D Outbound Deal-Flow Kit": 0,
    "sec form d amendment review n8n": 0,
    "sec form d deal flow spreadsheet": 0,
    "sec form d outbound deal flow": 0,
    "sec form d spreadsheet template": 0,
    "sec form d change review n8n": 0,
    "sec form d amount sold tracker": 0,
    "sec form d tracker": 0,
    "edgar form d google sheets": 0,
    "n8n sec form d workflow": 0,
    "sec form d leads": 1,
    "manual n8n change review": 17,
    "sec form d": 6,
}


class TestSecFormDDealFlowKitStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "sec-form-d-deal-flow-kit")
        self.assertEqual(self.stats["name"], "SEC Form D Outbound Deal-Flow Kit")
        self.assertEqual(
            self.stats["listingTitle"],
            "SEC Form D amendment review for n8n (manual kit)",
        )
        self.assertEqual(self.stats["priceUsd"], 149)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "6guonRmVMYUUpr5tGb4CMQ==")
        self.assertEqual(self.stats["gumroadCode"], "nzumh")
        self.assertEqual(self.stats["engineProductId"], "prd_abae47a7baa34d31")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["datasetRows"], 800)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["aiDisclosure"], "Created with AI assistance.")
        self.assertIn("synthetic", self.stats["datasetNote"])
        self.assertIn("no live feed", self.stats["datasetNote"])
        self.assertIn("8052", self.stats["datasetNote"].replace(",", ""))
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "private capital ops",
            ],
        )
        self.assertEqual(self.stats["buyerGuideStatus"], 404)
        self.assertEqual(self.stats["ownedBuyerGuideStatus"], 200)
        self.assertEqual(self.stats["ownedBuyerGuideRobots"], "index,follow")

    def test_keywords_source_and_discover_evidence(self):
        keywords = self.stats["keywords"]
        self.assertEqual(len(keywords), 15)
        self.assertEqual(len(set(keywords)), len(keywords))
        self.assertEqual(self.audit["signals"], keywords)
        self.assertEqual(self.stats["keywordsCheckedOn"], CHECKED_ON)
        self.assertIn(CHECKED_ON, self.stats["keywordsSource"])
        self.assertIn(GUMROAD_URL, self.stats["keywordsSource"])
        evidence = self.stats["keywordsEvidence"]
        self.assertEqual(evidence["checkedOn"], CHECKED_ON)
        self.assertTrue(evidence["engineCallbackRecorded"])
        self.assertEqual(evidence["engineProductId"], "prd_abae47a7baa34d31")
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
        self.assertEqual(audit["meta_title_chars"], 48)
        self.assertEqual(audit["meta_description_chars"], 159)
        self.assertEqual(audit["server_rendered_text_chars"], 1123)
        self.assertEqual(audit["visible_words"], 179)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertTrue(audit["earned_link_gaps"])
        for ua in (
            "Googlebot",
            "Googlebot-Mobile",
            "OAI-SearchBot",
            "PerplexityBot",
            "Claude-SearchBot",
            "Applebot",
        ):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertEqual(audit["buyer_guide_url"], self.stats["buyerGuideUrl"])
        self.assertEqual(audit["buyer_guide_status"], 404)
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedBuyerGuideUrl"])
        self.assertEqual(audit["owned_guide_status"], 200)
        sources = audit["editorial_sources"]
        self.assertGreaterEqual(len(sources), 6)
        for source in sources:
            self.assertIn(source["status"], (200, 404))
            self.assertTrue(source["url"].startswith("https://"))
        self.assertEqual(
            audit["buyer_question"],
            "best sec form d outbound deal-flow spreadsheet template",
        )
        self.assertTrue(audit["buyer_question_data_only"])
        example = audit["tested_example"]
        self.assertIn("750000", example["input"])
        self.assertIn("900000", example["input"])
        self.assertIn("675000", example["input"])
        self.assertIn("20", example["expected_output"])
        self.assertIn("-25", example["expected_output"])
        self.assertIn("400 flags", example["expected_output"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("109.99", example["edge_case"])
        self.assertIn("Conflicting observations at one time", example["edge_case"])
        self.assertIn("START-HERE", audit["first_successful_use"])
        self.assertIn("expected.csv", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$149", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 149.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(
            readback["live_title"],
            "SEC Form D amendment review for n8n (manual kit)",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://hoxy.gumroad.com/l/workflow-blueprints-25", urls)
        self.assertIn("https://notomantra.gumroad.com/l/fundraising", urls)
        self.assertIn("https://notion4biz.gumroad.com/l/avqfh", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
