"""Product stats for the SaaS Onboarding & Billing Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "saas-onboarding-billing-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/iaftw"
CHECKED_ON = "2026-12-22"
EXPECTED_DISCOVER_TOTALS = {
    "best saas onboarding billing ops n8n workflow template": 0,
    "SaaS onboarding and billing review for n8n (manual kit)": 0,
    "SaaS Onboarding & Billing Ops Pack": 0,
    "saas onboarding billing ops n8n workflow": 0,
    "saas onboarding billing review n8n": 0,
    "n8n saas onboarding workflow template": 14,
    "n8n saas billing review workflow": 4,
    "first invoices paid change review n8n": 2,
    "saas onboarding invoice reconciliation": 3,
    "manual n8n change review": 17,
    "n8n billing ops template": 1,
    "saas onboarding n8n template": 15,
}


class TestSaasOnboardingBillingOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "saas-onboarding-billing-ops-pack")
        self.assertEqual(self.stats["name"], "SaaS Onboarding & Billing Ops Pack")
        self.assertEqual(
            self.stats["listingTitle"],
            "SaaS onboarding and billing review for n8n (manual kit)",
        )
        self.assertEqual(self.stats["priceUsd"], 89)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "7ulwvZyREkiKaJZPURVBHg==")
        self.assertEqual(self.stats["gumroadCode"], "iaftw")
        self.assertEqual(self.stats["engineProductId"], "prd_3ac192472717461e")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["datasetRows"], 450)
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
                "b2b saas ops",
            ],
        )
        self.assertEqual(self.stats["buyerGuideStatus"], 404)
        self.assertEqual(self.stats["ownedLandingStatus"], 200)
        self.assertEqual(self.stats["ossStarterStatus"], 200)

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
        self.assertTrue(evidence["engineCallbackRecorded"])
        self.assertEqual(evidence["engineProductId"], "prd_3ac192472717461e")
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
        self.assertEqual(audit["meta_title_chars"], 55)
        self.assertEqual(audit["meta_description_chars"], 153)
        self.assertEqual(audit["server_rendered_text_chars"], 1066)
        self.assertEqual(audit["visible_words"], 168)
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
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedLandingUrl"])
        self.assertEqual(audit["owned_guide_status"], 200)
        sources = audit["editorial_sources"]
        self.assertEqual(len(sources), 8)
        for source in sources:
            self.assertIn(source["status"], (200, 404))
            self.assertTrue(source["url"].startswith("https://"))
        self.assertEqual(
            audit["buyer_question"],
            "best saas onboarding billing ops n8n workflow template",
        )
        self.assertTrue(audit["buyer_question_data_only"])
        example = audit["tested_example"]
        self.assertIn("100", example["input"])
        self.assertIn("120", example["input"])
        self.assertIn("90", example["input"])
        self.assertIn("+20.00%", example["expected_output"])
        self.assertIn("-25.00%", example["expected_output"])
        self.assertIn("does not flag", example["expected_output"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("109.99", example["edge_case"])
        self.assertIn("exit code 2", example["edge_case"])
        self.assertIn("START-HERE", audit["first_successful_use"])
        self.assertIn("expected CSV", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$89", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 89.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(
            readback["live_title"],
            "SaaS onboarding and billing review for n8n (manual kit)",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://codewithahsan.gumroad.com/l/n8n-saas-onboarding-full", urls)
        self.assertIn(
            "https://hubflowca.gumroad.com/l/renewal-radar-contracts-subscriptions-n8n",
            urls,
        )
        self.assertIn("https://hoxy.gumroad.com/l/workflow-blueprints-25", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
