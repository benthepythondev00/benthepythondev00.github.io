"""Product stats for the US Municipal Building Permits & pSEO Directory Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "us-municipal-building-permits-pseo-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/gqese"
CHECKED_ON = "2026-12-21"
EXPECTED_KEYWORDS = [
    "best us municipal building permits pseo directory ops n8n workflow template",
    "US Municipal Building Permits & pSEO Directory Ops Pack",
    "us municipal building permit pseo directory ops pack",
    "pseo directory ops n8n workflow template",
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
    "best us municipal building permits pseo directory ops n8n workflow template": 0,
    "US Municipal Building Permits & pSEO Directory Ops Pack": 0,
    "us municipal building permit pseo directory ops pack": 0,
    "pseo directory ops n8n workflow template": 0,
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


class TestUsMunicipalBuildingPermitsPseoOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "us-municipal-building-permits-pseo-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_dbce32508d25458e")
        self.assertEqual(self.stats["name"], "US Municipal Building Permits & pSEO Directory Ops Pack")
        self.assertEqual(self.stats["listingTitle"], "US Municipal Building Permits & pSEO Directory Ops Pack")
        self.assertEqual(self.stats["priceUsd"], 119)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(
            self.stats["buyerGuideUrl"],
            "https://listingrail.com/packs/best-us-municipal-building-permits-pseo-directory-ops-pack/",
        )
        self.assertEqual(self.stats["gumroadProductId"], "FjQ8dHdx8k108ziOHd6ZUQ==")
        self.assertEqual(self.stats["gumroadCode"], "gqese")
        self.assertEqual(self.stats["gumroadPermalink"], "gqese")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["zipSize"], "6.91 KB")
        self.assertEqual(self.stats["zipBytes"], 7080)
        self.assertEqual(self.stats["datasetRows"], 600)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertIn("no live municipal portal connection", self.stats["datasetNote"])
        self.assertIn("pSEO directory workflow", self.stats["datasetNote"])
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

    def test_seo_audit_and_destination_readback(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["status"], "live_200")
        self.assertEqual(audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(audit["buyer_guide_url"], self.stats["buyerGuideUrl"])
        self.assertEqual(audit["buyer_guide_status"], 200)
        self.assertEqual(audit["buyer_guide_title_chars"], 58)
        self.assertEqual(audit["buyer_guide_meta_description_chars"], 143)
        self.assertEqual(audit["gumroad_status"], 200)
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertTrue(audit["indexable"])
        self.assertEqual(audit["meta_robots"], [])
        self.assertEqual(audit["canonical"], GUMROAD_URL)
        self.assertEqual(audit["robots_disallow"], ["/purchases/"])
        self.assertEqual(audit["meta_title"], "US Municipal Building Permits & pSEO Directory Ops Pack")
        self.assertEqual(audit["meta_title_chars"], 55)
        self.assertEqual(audit["meta_description_chars"], 158)
        self.assertEqual(audit["server_rendered_text_chars"], 2219)
        self.assertEqual(audit["visible_words"], 259)
        self.assertTrue(audit["profile_listed"])
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertFalse(audit["in_store_sitemap"])
        self.assertIn("566,583 URLs", audit["sitemap_note"])
        self.assertIn("2026-12-21 12:20:38 UTC", audit["sitemap_note"])
        self.assertIn("otfdxn is present", audit["sitemap_note"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 119.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["live_title"], "US Municipal Building Permits & pSEO Directory Ops Pack")
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_tested_example_and_edge_cases(self):
        audit = self.audit
        self.assertIn("PRM-101", audit["buyer_question_answer"])
        self.assertIn("PRM-102", audit["buyer_question_answer"])
        self.assertIn("No pSEO directory workflow", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("PRM-101", example["input"])
        self.assertIn("PRM-102", example["input"])
        self.assertIn("new_permit_count 1", example["expected_output"])
        self.assertIn("correction_count 1", example["expected_output"])
        self.assertIn("integer permit counts", example["units"])
        self.assertIn("returns []", example["edge_case"])
        self.assertIn("Conflicting permit revision", example["edge_case"])
        self.assertIn("Need at least two permit snapshots", example["edge_case"])
        self.assertIn("Require permit_id", example["edge_case"])
        self.assertIn("449 events", example["edge_case"])
        self.assertIn("299 new_permit", example["edge_case"])
        self.assertIn("150 permit_correction", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$119", audit["path_to_payment"])

    def test_defects_editorial_sources_and_gap(self):
        defects = self.audit["defects"]
        self.assertEqual(len(defects), 2)
        self.assertIn("pSEO Directory", defects[0])
        self.assertIn("/l/ylhotf", defects[1])
        self.assertNotIn("No owned buyer-answer page", self.raw)
        self.assertTrue(self.audit["buyer_question_data_only"])
        self.assertEqual(
            self.audit["buyer_question"],
            "best us municipal building permits pseo directory ops n8n workflow template",
        )
        self.assertIn("No Gumroad copy change", self.audit["fix"])
        self.assertIn("duplicate-listing overlap", self.audit["fix"])
        self.assertIn("merge 125929d", self.audit["fix"])
        self.assertIn("Owned buyer-answer page gap closed", self.audit["earned_link_gaps"])
        self.assertIn("gqese", self.audit["earned_link_gaps"])
        self.assertIn("third-party editorial", self.audit["earned_link_gaps"])
        self.assertIn("AEO only", self.audit["earned_link_gaps"])
        sources = self.audit["editorial_sources"]
        self.assertEqual(len(sources), 5)
        for source in sources:
            self.assertEqual(source["status"], 200)
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn(
            "https://listingrail.com/packs/best-us-municipal-building-permits-pseo-directory-ops-pack/",
            urls,
        )
        self.assertIn(
            "https://listingrail.com/packs/us-municipal-building-permit-enriched-ops-pack/",
            urls,
        )
        self.assertIn("PR #281", sources[0]["note"])
        self.assertIn("40 gqese mentions", sources[0]["note"])
        old_guide = next(s for s in sources if "us-municipal-building-permit-enriched-ops-pack" in s["url"])
        self.assertIn("otfdxn", old_guide["note"])
        self.assertIn("gqese", old_guide["note"])

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
