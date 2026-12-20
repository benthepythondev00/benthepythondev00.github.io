"""Product stats for the Legal Intake & Compliance Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "legal-intake-compliance-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/umnkgs"
CHECKED_ON = "2026-12-19"
EXPECTED_DISCOVER_TOTALS = {
    "Legal Intake & Compliance Ops Pack": 1,
    "legal intake backlog review": 0,
    "legal intake backlog review for n8n": 0,
    "legal intake spreadsheet": 9,
    "legal intake tracker": 26,
    "law firm client intake template": 10,
    "law firm client intake tracker": 2,
    "legal intake automation": 17,
    "legal ops n8n workflow": 5,
    "legal intake workflow n8n": 3,
    "legal intake compliance template": 15,
}


class TestLegalIntakeComplianceOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "legal-intake-compliance-ops-pack")
        self.assertEqual(self.stats["name"], "Legal Intake & Compliance Ops Pack")
        self.assertEqual(self.stats["listingTitle"], "Legal intake backlog review for n8n (manual kit)")
        self.assertEqual(self.stats["priceUsd"], 129)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "yV2aLkBXx9aCCIx4DDSvnQ==")
        self.assertEqual(self.stats["gumroadCode"], "umnkgs")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["datasetRows"], 400)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["aiDisclosure"], "Created with AI assistance.")
        self.assertIn("synthetic", self.stats["datasetNote"])
        self.assertIn("no live feed", self.stats["datasetNote"])
        self.assertEqual(self.stats["gumroadTags"], [
            "n8n workflow", "csv dataset", "automation kit",
            "legal ops", "data template", "b2b ops pack",
        ])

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

    def test_seo_audit_and_held_release(self):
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
        self.assertEqual(audit["meta_description_chars"], 154)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertTrue(audit["earned_link_gaps"])
        for ua in ("Googlebot", "OAI-SearchBot", "PerplexityBot"):
            self.assertEqual(audit["crawler_ua_status"][ua], 200)
        self.assertEqual(self.stats["buyerGuideStatus"], 200)
        self.assertEqual(self.stats["buyerGuideRobots"], "noindex,follow")
        self.assertEqual(self.stats["listingrailPageStatus"], 404)
        self.assertIn("docs/packs/worksheet-release.md", self.stats["listingrailHoldNote"])
        self.assertIn("PR #196", self.stats["listingrailHoldNote"])
        self.assertEqual(audit["buyer_guide_url"], self.stats["buyerGuideUrl"])
        self.assertEqual(audit["buyer_guide_status"], self.stats["buyerGuideStatus"])
        self.assertEqual(audit["listingrail_buyer_guide_status"], 404)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://micalebeau.gumroad.com/l/small-law-firm-intake", urls)
        self.assertIn("https://automatewithbishal.gumroad.com/l/LegalAutomationToolkit", urls)


if __name__ == "__main__":
    unittest.main()
