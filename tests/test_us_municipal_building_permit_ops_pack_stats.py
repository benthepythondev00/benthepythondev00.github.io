"""Product stats for the US Municipal Building Permit Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "us-municipal-building-permit-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/ylhotf"
CHECKED_ON = "2026-12-21"
EXPECTED_KEYWORDS = [
    "US Municipal Building Permit Ops Pack",
    "municipal building permit ops pack",
    "municipal building permit n8n workflow",
    "building permit n8n workflow",
    "municipal permit issuance vs corrections",
    "municipal building permit data",
    "building permit csv dataset",
    "building permit notion template",
    "construction permit data automation",
    "municipal permit tracker",
    "building permit tracker spreadsheet",
    "n8n construction ops workflow",
]
EXPECTED_DISCOVER_TOTALS = {
    "US Municipal Building Permit Ops Pack": 0,
    "municipal building permit ops pack": 0,
    "municipal building permit n8n workflow": 0,
    "building permit n8n workflow": 0,
    "municipal permit issuance vs corrections": 0,
    "municipal building permit data": 0,
    "building permit csv dataset": 1,
    "building permit notion template": 7,
    "construction permit data automation": 3,
    "municipal permit tracker": 1,
    "building permit tracker spreadsheet": 3,
    "n8n construction ops workflow": 3,
}


class TestUsMunicipalBuildingPermitOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "us-municipal-building-permit-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_3a372bf7543f4f16")
        self.assertEqual(self.stats["name"], "US Municipal Building Permit Ops Pack")
        self.assertEqual(self.stats["listingTitle"], "US Municipal Building Permit Ops Pack")
        self.assertEqual(self.stats["priceUsd"], 119)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "XgANmc28ZuGCuiXTCoW2Bg==")
        self.assertEqual(self.stats["gumroadCode"], "ylhotf")
        self.assertEqual(self.stats["gumroadPermalink"], "ylhotf")
        self.assertEqual(self.stats["createdAt"], "2026-12-21T12:20:21Z")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["zipSize"], "6.82 KB")
        self.assertEqual(self.stats["zipBytes"], 6987)
        self.assertEqual(self.stats["datasetRows"], 600)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertIn("no live municipal portal connection", self.stats["datasetNote"])
        self.assertIn("synthetic", self.stats["datasetNote"])
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "construction ops",
                "data template",
                "b2b ops pack",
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
        evidence = self.stats["keywordsEvidence"]
        self.assertEqual(evidence["checkedOn"], CHECKED_ON)
        self.assertEqual(evidence["discoverQueryTotals"], EXPECTED_DISCOVER_TOTALS)
        self.assertEqual(set(evidence["discoverQueryTotals"]), set(keywords))
        self.assertIn("No rank is claimed", evidence["note"])

    def test_seo_audit_and_buyer_evidence(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["status"], "live_200")
        self.assertEqual(audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(audit["gumroad_status"], 200)
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertTrue(audit["indexable"])
        self.assertEqual(audit["meta_robots"], [])
        self.assertEqual(audit["canonical"], GUMROAD_URL)
        self.assertEqual(audit["robots_disallow"], ["/purchases/"])
        self.assertEqual(audit["meta_title"], "US Municipal Building Permit Ops Pack")
        self.assertEqual(audit["meta_title_chars"], 37)
        self.assertEqual(audit["meta_description_chars"], 146)
        self.assertEqual(audit["server_rendered_text_chars"], 2188)
        self.assertEqual(audit["visible_words"], 256)
        self.assertEqual(audit["profile_internal_links"], 2)
        self.assertFalse(audit["in_store_sitemap"])
        self.assertIn("2026-12-21T12:20:21Z", audit["sitemap_note"])
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertTrue(audit["earned_link_gaps"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 119.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["live_title"], "US Municipal Building Permit Ops Pack")
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_tested_example_and_first_use(self):
        audit = self.audit
        self.assertIn("PRM-101", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("PRM-101", example["input"])
        self.assertIn("PRM-102", example["input"])
        self.assertIn("new_permit_count 1", example["expected_output"])
        self.assertIn("correction_count 1", example["expected_output"])
        self.assertIn("integer permit counts", example["units"])
        self.assertIn("returns []", example["edge_case"])
        self.assertIn("449 events", example["edge_case"])
        self.assertIn("299 new_permit", example["edge_case"])
        self.assertIn("150 permit_correction", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$119", audit["path_to_payment"])

    def test_editorial_sources_and_gap(self):
        sources = self.audit["editorial_sources"]
        self.assertEqual(len(sources), 3)
        for source in sources:
            self.assertEqual(source["status"], 200)
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn(
            "https://listingrail.com/packs/best-us-municipal-building-permit-ops-n8n-workflow-template/",
            urls,
        )
        self.assertIn("otfdxn", sources[0]["note"])
        self.assertIn("ylhotf", self.audit["earned_link_gaps"])
        self.assertIn("AEO only", self.audit["earned_link_gaps"])

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
