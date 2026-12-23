"""Product stats for the B2B Decision-Maker ICP Scoring Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "b2b-decision-maker-icp-scoring-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/czgmx"
BUYER_QUESTION = "best b2b decision-maker icp scoring ops n8n workflow template"
CHECKED_ON = "2026-12-23"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "B2B Decision-Maker ICP Scoring Ops Pack",
    "b2b decision maker icp scoring",
    "decision maker icp scoring n8n workflow",
    "b2b icp scoring workflow",
    "icp scoring n8n template",
    "prospect icp scoring csv",
    "b2b lead scoring n8n",
    "lead scoring n8n workflow",
    "sales lead scoring automation",
    "icp scoring model template",
    "email verification lead scoring",
    "revops outbound lead scoring",
    "n8n lead scoring workflow template",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "B2B Decision-Maker ICP Scoring Ops Pack": 0,
    "b2b decision maker icp scoring": 0,
    "decision maker icp scoring n8n workflow": 0,
    "b2b icp scoring workflow": 3,
    "icp scoring n8n template": 2,
    "prospect icp scoring csv": 2,
    "b2b lead scoring n8n": 15,
    "lead scoring n8n workflow": 52,
    "sales lead scoring automation": 52,
    "icp scoring model template": 3,
    "email verification lead scoring": 6,
    "revops outbound lead scoring": 1,
    "n8n lead scoring workflow template": 27,
}


class TestB2bDecisionMakerIcpScoringOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "b2b-decision-maker-icp-scoring-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_dc93913df1614849")
        self.assertEqual(self.stats["engineProductId"], "prd_dc93913df1614849")
        self.assertEqual(
            self.stats["name"],
            "B2B Decision-Maker ICP Scoring Ops Pack",
        )
        self.assertEqual(
            self.stats["listingTitle"],
            "B2B Decision-Maker ICP Scoring Ops Pack",
        )
        self.assertEqual(self.stats["priceUsd"], 99)
        self.assertEqual(self.stats["priceCents"], 9900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "kyuQb2FjcmOr3r8hEZAvpQ==")
        self.assertEqual(self.stats["gumroadCode"], "czgmx")
        self.assertEqual(self.stats["gumroadPermalink"], "czgmx")
        self.assertEqual(self.stats["gumroadCategory"], "other")

    def test_listing_facts_and_scope(self):
        self.assertEqual(
            self.stats["zipFilename"],
            "b2b-decision-maker-icp-scoring-ops-pack.zip",
        )
        self.assertEqual(self.stats["zipSize"], "5.49 KB")
        self.assertEqual(self.stats["zipBytes"], 5625)
        self.assertEqual(
            self.stats["zipSha256"],
            "11c130c8480671e6bd147884c1c62c7d5d3beb98799e85be9a4c5a4d2ae09d8d",
        )
        self.assertEqual(self.stats["zipEntryTimestamp"], "2026-12-23T04:07:06Z")
        self.assertEqual(self.stats["datasetRows"], 600)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["bundleFormat"], "domain_workflow_v2")
        self.assertEqual(self.stats["workflowKind"], "b2b_icp_contact_scoring")
        self.assertEqual(self.stats["workflowVersion"], "2.0")
        self.assertEqual(
            self.stats["workflowFilename"],
            "b2b-decision-maker-icp-scoring-ops-pack_workflow.json",
        )
        self.assertEqual(self.stats["vertical"], "revops_outbound")
        self.assertEqual(
            self.stats["datasetColumns"],
            ["contact_id", "title", "company_size", "email_verified", "region"],
        )
        self.assertEqual(
            self.stats["notionViews"],
            ["Tier 1 Outreach Queue", "Needs Email Verification", "ICP Score Rules"],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("600 synthetic rows", self.stats["datasetNote"])
        self.assertIn("no live LinkedIn scraping", self.stats["datasetNote"])
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "revops outbound",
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
        self.assertIn("Gumroad Discover", self.stats["keywordsSource"])
        evidence = self.stats["keywordsEvidence"]
        self.assertEqual(evidence["checkedOn"], CHECKED_ON)
        self.assertTrue(evidence["engineCallbackRecorded"])
        self.assertEqual(evidence["engineProductId"], "prd_dc93913df1614849")
        self.assertEqual(evidence["engineStore"], "factory_bundles")
        self.assertEqual(evidence["engineCallbackAdded"], 14)
        self.assertEqual(evidence["engineCallbackCount"], 14)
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
        self.assertEqual(audit["robots_disallow"], ["/purchases/"])
        self.assertEqual(audit["meta_title_chars"], 39)
        self.assertEqual(audit["meta_description_chars"], 158)
        self.assertEqual(audit["server_rendered_text_chars"], 2190)
        self.assertEqual(audit["visible_words"], 260)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("pending next sitemap rebuild or visibility observation", audit["sitemap_note"])
        self.assertIn("654,140 URLs", audit["sitemap_note"])
        self.assertIn("shard14 includes sibling listings kiqny and xuvrkj", audit["sitemap_note"])
        self.assertIn("0 to 52 products", audit["discover_note"])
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
        self.assertEqual(audit["buyer_guide_status"], 404)
        self.assertEqual(self.stats["buyerGuideStatus"], 404)
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedGuideUrl"])
        self.assertEqual(audit["owned_guide_status"], 404)
        self.assertEqual(self.stats["ownedGuideStatus"], 404)
        sources = audit["editorial_sources"]
        self.assertGreaterEqual(len(sources), 12)
        for source in sources:
            self.assertIn(source["status"], (200, 404))
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn("https://benthepythondev00.github.io/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev00.github.io/packs/sitemap-packs.xml", urls)
        self.assertIn("https://benthepythondev.gumroad.com/", urls)
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn("icp_score = 40 points", audit["buyer_question_answer"])
        self.assertIn("email_verified", audit["buyer_question_answer"])
        self.assertIn("no live LinkedIn scraping", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("DM-601", example["input"])
        self.assertIn("DM-602", example["input"])
        self.assertIn("DM-603", example["input"])
        self.assertIn("sample_600.csv", example["input"])
        self.assertIn("DM-601 icp_score 100", example["expected_output"])
        self.assertIn("DM-602 icp_score 25", example["expected_output"])
        self.assertIn("DM-603 icp_score 75", example["expected_output"])
        self.assertIn("300 tier_1_sequence", example["expected_output"])
        self.assertIn("150 hold_low_fit", example["expected_output"])
        self.assertIn("150 enrich_email_first", example["expected_output"])
        self.assertIn("0-100 scale", example["units"])
        self.assertIn("company_size 50-1000 inclusive", example["units"])
        self.assertIn("hours_saved_per_month = C2*C4/60", example["units"])
        self.assertIn("company_size 50 and 1000 earn +35", example["edge_case"])
        self.assertIn("unverified rows with score >= 50", example["edge_case"])
        self.assertIn("Founder", example["edge_case"])
        self.assertIn("Require contact_id, title, and positive company_size", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("b2b-decision-maker-icp-scoring-ops-pack.zip", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$99", audit["path_to_payment"])
        self.assertIn("5.49 KB", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 99.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["jsonld_availability"], "https://schema.org/InStock")
        self.assertEqual(
            readback["live_title"],
            "B2B Decision-Maker ICP Scoring Ops Pack",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)
        self.assertIn("&amp;", audit["schema_note"])
        self.assertIn("150 chars", audit["schema_note"])

    def test_competitor_and_duplicate_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
            self.assertTrue(rival["url"].startswith("https://"))
            self.assertNotIn("?", rival["url"])
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://nuovanceai.gumroad.com/l/fhuelr", urls)
        self.assertIn("https://hubflowca.gumroad.com/l/jev-lead-scoring-api", urls)
        dup = self.stats["duplicateListingCheck"]
        self.assertEqual(dup["checkedOn"], CHECKED_ON)
        self.assertEqual(dup["profileProductLinks"], 9)
        self.assertIn("only one is B2B Decision-Maker ICP Scoring Ops Pack", dup["finding"])
        fit = self.stats["listing_fit_and_rights"]
        self.assertEqual(fit["checkedOn"], CHECKED_ON)
        self.assertIn("synthetic", fit["rights"])
        self.assertIn("not sales-limited", fit["platformLimits"])
        self.assertIn("No approval or pause", fit["approvalsPauses"])


if __name__ == "__main__":
    unittest.main()
