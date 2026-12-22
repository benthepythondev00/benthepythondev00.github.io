"""Product stats for the EU & UK Public Procurement Tender Alerts Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "eu-uk-public-procurement-tender-alerts-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/uxzeiu"
BUYER_QUESTION = "best eu uk public procurement tender alerts ops n8n workflow template"
CHECKED_ON = "2026-12-22"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "EU & UK Public Procurement Tender Alerts Ops Pack",
    "eu uk public procurement tender alerts ops pack",
    "eu uk public procurement tender alerts",
    "public procurement tender alerts",
    "procurement tender alerts",
    "tender alerts n8n",
    "eu ted tender alerts n8n",
    "uk find a tender alerts n8n",
    "cpv code tender filter n8n",
    "public procurement n8n workflow template",
    "procurement ops n8n workflow",
    "eu tender alerts csv dataset",
    "uk tender alerts csv dataset",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "EU & UK Public Procurement Tender Alerts Ops Pack": 0,
    "eu uk public procurement tender alerts ops pack": 0,
    "eu uk public procurement tender alerts": 0,
    "public procurement tender alerts": 1,
    "procurement tender alerts": 2,
    "tender alerts n8n": 2,
    "eu ted tender alerts n8n": 0,
    "uk find a tender alerts n8n": 0,
    "cpv code tender filter n8n": 0,
    "public procurement n8n workflow template": 0,
    "procurement ops n8n workflow": 0,
    "eu tender alerts csv dataset": 0,
    "uk tender alerts csv dataset": 0,
}


class TestEuUkPublicProcurementTenderAlertsOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "eu-uk-public-procurement-tender-alerts-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_159c626c8d244ba1")
        self.assertEqual(
            self.stats["name"],
            "EU & UK Public Procurement Tender Alerts Ops Pack",
        )
        self.assertEqual(
            self.stats["listingTitle"],
            "EU & UK Public Procurement Tender Alerts Ops Pack",
        )
        self.assertEqual(self.stats["priceUsd"], 119)
        self.assertEqual(self.stats["priceCents"], 11900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "FND4TSX02Fq7ASH3iccd5Q==")
        self.assertEqual(self.stats["gumroadCode"], "uxzeiu")
        self.assertEqual(self.stats["gumroadPermalink"], "uxzeiu")
        self.assertEqual(self.stats["createdAt"], "2026-12-22T20:03:26Z")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["zipFilename"], "eu-uk-public-procurement-tender-alerts-ops-pack.zip")
        self.assertEqual(self.stats["zipSize"], "7.14 KB")
        self.assertEqual(self.stats["zipBytes"], 7313)
        self.assertEqual(self.stats["datasetRows"], 600)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["vertical"], "procurement_ops")
        self.assertEqual(
            self.stats["datasetColumns"],
            [
                "tender_id",
                "authority",
                "cpv_code",
                "estimated_value",
                "currency",
                "days_open",
            ],
        )
        self.assertEqual(
            self.stats["notionViews"],
            ["Qualified Tenders Feed", "CPV Match Queue", "Bid Deadlines Calendar"],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("600 synthetic rows", self.stats["datasetNote"])
        self.assertIn("no live TED EU or UK Find a Tender", self.stats["datasetNote"])
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "procurement ops",
            ],
        )

    def test_keywords_source_and_discover_evidence(self):
        keywords = self.stats["keywords"]
        self.assertEqual(keywords, EXPECTED_KEYWORDS)
        self.assertEqual(len(set(keywords)), len(keywords))
        self.assertEqual(self.audit["signals"], keywords)
        self.assertEqual(self.stats["keywordsCheckedOn"], CHECKED_ON)
        self.assertIn(CHECKED_ON, self.stats["keywordsSource"])
        self.assertIn(GUMROAD_URL, self.stats["keywordsSource"])
        self.assertIn("Gumroad product API", self.stats["keywordsSource"])
        evidence = self.stats["keywordsEvidence"]
        self.assertEqual(evidence["checkedOn"], CHECKED_ON)
        self.assertTrue(evidence["engineCallbackRecorded"])
        self.assertEqual(evidence["engineProductId"], "prd_159c626c8d244ba1")
        self.assertEqual(evidence["discoverQueryTotals"], EXPECTED_DISCOVER_TOTALS)
        self.assertEqual(set(evidence["discoverQueryTotals"]), set(keywords))
        self.assertIn("visibility observation", evidence["note"])
        self.assertIn("No rank is claimed", evidence["note"])

    def test_seo_audit_and_buyer_evidence(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["status"], "live_200")
        self.assertEqual(audit["gumroad_status"], 200)
        self.assertTrue(audit["indexable"])
        self.assertFalse(audit["in_store_sitemap"])
        self.assertEqual(audit["meta_robots"], [])
        self.assertIsNone(audit["x_robots_tag"])
        self.assertEqual(audit["canonical"], GUMROAD_URL)
        self.assertEqual(audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(audit["meta_title_chars"], 49)
        self.assertEqual(audit["meta_description_chars"], 157)
        self.assertEqual(audit["server_rendered_text_chars"], 2226)
        self.assertEqual(audit["visible_words"], 268)
        self.assertEqual(audit["profile_internal_links"], 2)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("pending next sitemap build", audit["sitemap_note"])
        self.assertIn("0 to 2 products", audit["discover_note"])
        self.assertTrue(audit["earned_link_gaps"])
        self.assertIn("Reported to AEO only", audit["earned_link_gaps"])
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
        self.assertEqual(audit["buyer_guide_status"], "pending_live_deploy")
        self.assertEqual(self.stats["buyerGuideStatus"], "pending_live_deploy")
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedGuideUrl"])
        self.assertEqual(audit["owned_guide_status"], "pending_live_deploy")
        self.assertEqual(self.stats["ownedGuideStatus"], "pending_live_deploy")
        sources = audit["editorial_sources"]
        self.assertEqual(len(sources), 10)
        for source in sources:
            self.assertIn(source["status"], (200, 404, "pending_live_deploy"))
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn("https://github.com/benthepythondev00/tenderledger-ocds-parser", urls)
        self.assertIn("https://tenders.listingrail.com/", urls)
        self.assertIn(
            "https://listingrail.com/packs/best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template/",
            urls,
        )
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn("CPV prefix 72 or 48", audit["buyer_question_answer"])
        self.assertIn("no live TED EU or UK Find a Tender API connection", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("TED-8821", example["input"])
        self.assertIn("TED-8822", example["input"])
        self.assertIn("TED-8823", example["input"])
        self.assertIn("sample_600.csv", example["input"])
        self.assertIn("TED-8821 pursue_qualified", example["expected_output"])
        self.assertIn("TED-8822 skip_below_threshold", example["expected_output"])
        self.assertIn("TED-8823 skip_cpv_mismatch", example["expected_output"])
        self.assertIn("289 pursue_qualified", example["expected_output"])
        self.assertIn("150 skip_short_deadline", example["expected_output"])
        self.assertIn("150 skip_cpv_mismatch", example["expected_output"])
        self.assertIn("11 skip_below_threshold", example["expected_output"])
        self.assertIn("GBP or EUR", example["units"])
        self.assertIn("default minimum 100,000", example["units"])
        self.assertIn("default minimum 7", example["units"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("99999.99", example["edge_case"])
        self.assertIn("6.99 days", example["edge_case"])
        self.assertIn("Empty numeric strings coerce to 0", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("eu-uk-public-procurement-tender-alerts-ops-pack.zip", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$119", audit["path_to_payment"])
        self.assertIn("7.14 KB", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 119.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["jsonld_availability"], "https://schema.org/InStock")
        self.assertEqual(
            readback["live_title"],
            "EU & UK Public Procurement Tender Alerts Ops Pack",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://logisticssystemshub.gumroad.com/l/kvvbh", urls)
        self.assertIn(
            "https://hubflowca.gumroad.com/l/renewal-radar-contracts-subscriptions-n8n",
            urls,
        )
        self.assertIn("https://notion4agencies.gumroad.com/l/zituqg", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
