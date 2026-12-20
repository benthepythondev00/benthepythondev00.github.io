"""Product stats for the Federal & SLED Grant Pipeline Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "federal-sled-grant-pipeline-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cjbfx"
CHECKED_ON = "2026-12-20"
EXPECTED_DISCOVER_TOTALS = {
    "best federal sled grant pipeline ops n8n workflow template": 0,
    "Federal and SLED grant revision review for n8n (manual kit)": 0,
    "Federal & SLED Grant Pipeline Ops Pack": 0,
    "federal grant revision review": 0,
    "federal grant pipeline n8n workflow": 0,
    "sled grant tracking n8n template": 0,
    "n8n grant review workflow": 0,
    "federal grant change review": 4,
    "manual n8n change review": 17,
    "grant award ceiling tracker": 0,
    "grant tracker spreadsheet": 11,
}


class TestFederalSledGrantPipelinePackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "federal-sled-grant-pipeline-pack")
        self.assertEqual(self.stats["name"], "Federal & SLED Grant Pipeline Ops Pack")
        self.assertEqual(
            self.stats["listingTitle"],
            "Federal and SLED grant revision review for n8n (manual kit)",
        )
        self.assertEqual(self.stats["priceUsd"], 89)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "OtFANfDvJ9tRHDkY1Bl6IQ==")
        self.assertEqual(self.stats["gumroadCode"], "cjbfx")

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
                "grants funding",
                "data template",
                "b2b ops pack",
            ],
        )
        self.assertEqual(self.stats["buyerGuideStatus"], 200)
        self.assertEqual(self.stats["packGuideStatus"], 200)
        self.assertEqual(self.stats["ownedLandingStatus"], 200)
        self.assertEqual(self.stats["ownedLandingRobots"], "noindex,follow")
        self.assertEqual(
            self.stats["freeStarterRepoUrl"],
            "https://github.com/benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter",
        )

    def test_keywords_source_and_discover_evidence(self):
        keywords = self.stats["keywords"]
        self.assertEqual(len(keywords), 11)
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
        self.assertEqual(audit["meta_title_chars"], 59)
        self.assertEqual(audit["meta_description_chars"], 151)
        self.assertEqual(audit["server_rendered_text_chars"], 1201)
        self.assertEqual(audit["visible_words"], 186)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertTrue(audit["earned_link_gaps"])
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertEqual(audit["buyer_guide_url"], self.stats["buyerGuideUrl"])
        self.assertEqual(audit["buyer_guide_status"], 200)
        self.assertEqual(audit["pack_guide_url"], self.stats["packGuideUrl"])
        self.assertEqual(audit["pack_guide_status"], 200)
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedLandingUrl"])
        self.assertEqual(audit["owned_guide_status"], 200)
        self.assertEqual(audit["owned_guide_robots"], "noindex,follow")
        sources = audit["editorial_sources"]
        self.assertEqual(len(sources), 5)
        for source in sources:
            self.assertEqual(source["status"], 200)
            self.assertTrue(source["url"].startswith("https://"))
        self.assertEqual(
            audit["buyer_question"],
            "best federal sled grant pipeline ops n8n workflow template",
        )
        self.assertTrue(audit["buyer_question_data_only"])
        example = audit["tested_example"]
        self.assertIn("50000", example["input"])
        self.assertIn("60000", example["input"])
        self.assertIn("45000", example["input"])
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
        self.assertIn("$89", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 89.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://www.instrumentl.com/pricing", urls)
        self.assertIn("https://candid.org/find-funding/foundation-directory-online/pricing", urls)
        self.assertIn("https://www.highergov.com/pricing/", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
