"""Product stats for the SaaS Seat Utilization & Renewal Risk Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "saas-seat-utilization-renewal-risk-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/xuvrkj"
BUYER_QUESTION = "best saas seat utilization renewal risk ops n8n workflow template"
CHECKED_ON = "2026-12-23"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "SaaS Seat Utilization & Renewal Risk Ops Pack",
    "saas seat utilization renewal risk ops pack",
    "saas seat utilization renewal risk n8n workflow",
    "seat utilization renewal risk n8n workflow template",
    "saas seat utilization n8n workflow",
    "saas renewal risk n8n workflow",
    "unused saas seats audit n8n",
    "saas seat utilization audit",
    "saas renewal risk ops pack",
    "n8n saas renewal workflow template",
    "saas churn renewal risk n8n",
    "saas seat utilization csv dataset",
    "saas renewal risk classifier n8n",
    "n8n workflow saas seat utilization renewal",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "SaaS Seat Utilization & Renewal Risk Ops Pack": 0,
    "saas seat utilization renewal risk ops pack": 0,
    "saas seat utilization renewal risk n8n workflow": 0,
    "seat utilization renewal risk n8n workflow template": 0,
    "saas seat utilization n8n workflow": 0,
    "saas renewal risk n8n workflow": 4,
    "unused saas seats audit n8n": 0,
    "saas seat utilization audit": 1,
    "saas renewal risk ops pack": 2,
    "n8n saas renewal workflow template": 5,
    "saas churn renewal risk n8n": 3,
    "saas seat utilization csv dataset": 1,
    "saas renewal risk classifier n8n": 0,
    "n8n workflow saas seat utilization renewal": 0,
}


class TestSaasSeatUtilizationRenewalRiskOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "saas-seat-utilization-renewal-risk-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_36ff3eb4509145f1")
        self.assertEqual(self.stats["engineProductId"], "prd_36ff3eb4509145f1")
        self.assertEqual(self.stats["name"], "SaaS Seat Utilization & Renewal Risk Ops Pack")
        self.assertEqual(self.stats["listingTitle"], "SaaS Seat Utilization & Renewal Risk Ops Pack")
        self.assertEqual(self.stats["priceUsd"], 119)
        self.assertEqual(self.stats["priceCents"], 11900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "nSxGcpKCiNEW3Tf0m2mWHQ==")
        self.assertEqual(self.stats["gumroadCode"], "xuvrkj")
        self.assertEqual(self.stats["gumroadPermalink"], "xuvrkj")
        self.assertEqual(self.stats["gumroadCategory"], "other")

    def test_listing_facts_and_scope(self):
        self.assertEqual(
            self.stats["zipFilename"],
            "saas-seat-utilization-renewal-ops-pack.zip",
        )
        self.assertEqual(self.stats["zipSize"], "4.55 KB")
        self.assertEqual(self.stats["zipBytes"], 4663)
        self.assertEqual(
            self.stats["zipSha256"],
            "9ff89768aa0faf0eecd054df6372810a429f9574bd406a17c20f634c740d0070",
        )
        self.assertEqual(self.stats["zipEntryTimestamp"], "2026-12-23T02:03:12Z")
        self.assertEqual(self.stats["datasetRows"], 500)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["bundleFormat"], "domain_workflow_v2")
        self.assertEqual(self.stats["workflowKind"], "saas_renewal_utilization")
        self.assertEqual(self.stats["workflowVersion"], "2.0")
        self.assertEqual(
            self.stats["workflowFilename"],
            "saas-seat-utilization-renewal-ops-pack_workflow.json",
        )
        self.assertEqual(self.stats["vertical"], "b2b_saas_ops")
        self.assertEqual(
            self.stats["datasetColumns"],
            [
                "account_id",
                "plan_arr_usd",
                "licensed_seats",
                "active_seats_30d",
                "days_to_renewal",
            ],
        )
        self.assertEqual(
            self.stats["notionViews"],
            ["Churn Risk Save Queue", "Expansion Upsell Pipeline", "60-Day Renewals"],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("500 synthetic rows", self.stats["datasetNote"])
        self.assertIn("no live Stripe, Salesforce, or telemetry warehouse credentials", self.stats["datasetNote"])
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
        self.assertEqual(evidence["engineProductId"], "prd_36ff3eb4509145f1")
        self.assertEqual(evidence["engineStore"], "factory_bundles")
        self.assertEqual(evidence["engineCallbackAdded"], 15)
        self.assertEqual(evidence["engineCallbackCount"], 15)
        self.assertEqual(evidence["discoverQueryTotals"], EXPECTED_DISCOVER_TOTALS)
        self.assertEqual(set(evidence["discoverQueryTotals"]), set(keywords))
        self.assertIn("visibility observation", evidence["note"])
        self.assertIn("no rank is claimed", evidence["note"])

    def test_seo_audit_and_buyer_evidence(self):
        audit = self.audit
        self.assertEqual(audit["checkedOn"], CHECKED_ON)
        self.assertEqual(audit["status"], "live_200")
        self.assertEqual(audit["gumroad_status"], 200)
        self.assertTrue(audit["indexable"])
        self.assertTrue(audit["in_store_sitemap"])
        self.assertEqual(audit["meta_robots"], [])
        self.assertIsNone(audit["x_robots_tag"])
        self.assertEqual(audit["canonical"], GUMROAD_URL)
        self.assertEqual(audit["gumroad_url"], GUMROAD_URL)
        self.assertEqual(audit["robots_disallow"], ["/purchases/"])
        self.assertEqual(audit["meta_title_chars"], 45)
        self.assertEqual(audit["meta_description_chars"], 158)
        self.assertEqual(audit["server_rendered_text_chars"], 2232)
        self.assertEqual(audit["visible_words"], 270)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("sitemap14", audit["sitemap_note"])
        self.assertIn("654,140 URLs", audit["sitemap_note"])
        self.assertIn("shard14 lastmod", audit["sitemap_note"])
        self.assertIn("0 to 5 products", audit["discover_note"])
        self.assertTrue(audit["earned_link_gaps"])
        self.assertIn("Reported to AEO only", audit["earned_link_gaps"])
        self.assertIn("stale Gumroad raw-fetch-title-only caveat", audit["earned_link_gaps"])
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
        self.assertEqual(audit["buyer_guide_status"], 200)
        self.assertEqual(self.stats["buyerGuideStatus"], 200)
        self.assertEqual(audit["owned_guide_url"], self.stats["ownedGuideUrl"])
        self.assertEqual(audit["owned_guide_status"], 200)
        self.assertEqual(self.stats["ownedGuideStatus"], 200)
        sources = audit["editorial_sources"]
        self.assertGreaterEqual(len(sources), 12)
        for source in sources:
            self.assertEqual(source["status"], 200)
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn("https://benthepythondev00.github.io/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev00.github.io/packs/sitemap-packs.xml", urls)
        self.assertIn("https://listingrail.com/packs/llms.txt", urls)
        self.assertIn("https://listingrail.com/llms.txt", urls)
        self.assertIn("https://benthepythondev.gumroad.com/", urls)
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn("$119 one-time ZIP", audit["buyer_question_answer"])
        self.assertIn("utilization_pct = round(100 * active_seats_30d / licensed_seats, 1)", audit["buyer_question_answer"])
        self.assertIn("churn_risk_save_play", audit["buyer_question_answer"])
        self.assertIn("expansion_upsell_ready", audit["buyer_question_answer"])
        self.assertIn("healthy_monitor", audit["buyer_question_answer"])
        self.assertIn("no live data or vendor integration", audit["buyer_question_answer"])
        example = audit["tested_example"]
        for needle in ("ACC-901", "ACC-902", "ACC-903", "sample_500.csv"):
            self.assertIn(needle, example["input"])
        self.assertIn("ACC-901 utilization_pct 30", example["expected_output"])
        self.assertIn("ACC-902 utilization_pct 95", example["expected_output"])
        self.assertIn("ACC-903 utilization_pct 72", example["expected_output"])
        self.assertIn("250 expansion_upsell_ready", example["expected_output"])
        self.assertIn("125 churn_risk_save_play", example["expected_output"])
        self.assertIn("125 healthy_monitor", example["expected_output"])
        self.assertIn("0-100 scale", example["units"])
        self.assertIn("hours_saved_per_month = C2*C4/60", example["units"])
        self.assertIn("60 days at 44.8%", example["edge_case"])
        self.assertIn("249 with active_seats_30d 112", example["edge_case"])
        self.assertIn("Negative days_to_renewal", example["edge_case"])
        self.assertIn(
            "Require account_id, positive plan_arr_usd and licensed_seats, non-negative active_seats_30d, and days_to_renewal",
            example["edge_case"],
        )
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("saas-seat-utilization-renewal-ops-pack.zip", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$119", audit["path_to_payment"])
        self.assertIn("4.55 KB", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 119.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["jsonld_availability"], "https://schema.org/InStock")
        self.assertEqual(readback["live_title"], "SaaS Seat Utilization & Renewal Risk Ops Pack")
        self.assertEqual(readback["checkedOn"], CHECKED_ON)
        self.assertIn("&amp;", audit["schema_note"])
        self.assertIn("157 chars", audit["schema_note"])
        self.assertIn("full description", audit["title_note"])
        self.assertIn("6 tags", audit["title_note"])

    def test_competitor_and_duplicate_research(self):
        self.assertEqual(self.stats["duplicateListingCheck"]["profileProductLinks"], 9)
        self.assertIn("/l/xuvrkj", self.stats["duplicateListingCheck"]["finding"])
        competitors = self.stats["competitorResearch"]
        self.assertEqual(len(competitors), 5)
        for comp in competitors:
            self.assertTrue(comp["name"])
            self.assertTrue(comp["url"].startswith("https://"))
            self.assertEqual(comp["readOn"], CHECKED_ON)
            self.assertIn(comp["query"], EXPECTED_DISCOVER_TOTALS)
            self.assertGreater(comp["queryTotal"], 0)
        fit = self.stats["listing_fit_and_rights"]
        self.assertEqual(fit["checkedOn"], CHECKED_ON)
        self.assertIn("Original offline n8n workflow pack", fit["fit"])
        self.assertIn("All account rows are synthetic", fit["rights"])
        self.assertIn("not sales-limited", fit["platformLimits"])
        self.assertIn("4,663 bytes", fit["platformLimits"])
        self.assertIn("No approval or pause observed", fit["approvalsPauses"])


if __name__ == "__main__":
    unittest.main()
