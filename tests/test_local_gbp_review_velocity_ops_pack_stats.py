"""Product stats for the Local GBP Review Velocity & Rating Drift Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "local-gbp-review-velocity-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/wnqrugm"
BUYER_QUESTION = "best local gbp review velocity rating drift ops n8n workflow template"
CHECKED_ON = "2026-12-23"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "Local GBP Review Velocity & Rating Drift Ops Pack",
    "local gbp review velocity rating drift ops pack",
    "gbp review velocity tracking",
    "google business profile review velocity",
    "google business profile rating drop alert",
    "gbp review velocity n8n workflow",
    "google reviews rating drop alert n8n",
    "local seo review monitoring n8n",
    "multi-location google business profile reviews",
    "google business profile audit workflow",
    "gbp review monitoring csv",
    "rating drift monitor",
    "review velocity calculator",
    "n8n local seo workflow template",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "Local GBP Review Velocity & Rating Drift Ops Pack": 0,
    "local gbp review velocity rating drift ops pack": 0,
    "gbp review velocity tracking": 1,
    "google business profile review velocity": 7,
    "google business profile rating drop alert": 1,
    "gbp review velocity n8n workflow": 0,
    "google reviews rating drop alert n8n": 0,
    "local seo review monitoring n8n": 2,
    "multi-location google business profile reviews": 8,
    "google business profile audit workflow": 13,
    "gbp review monitoring csv": 0,
    "rating drift monitor": 0,
    "review velocity calculator": 6,
    "n8n local seo workflow template": 3,
}


class TestLocalGbpReviewVelocityOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "local-gbp-review-velocity-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_2baeff297a5c4a6d")
        self.assertEqual(self.stats["engineProductId"], "prd_2baeff297a5c4a6d")
        self.assertEqual(
            self.stats["name"],
            "Local GBP Review Velocity & Rating Drift Ops Pack",
        )
        self.assertEqual(
            self.stats["listingTitle"],
            "Local GBP Review Velocity & Rating Drift Ops Pack",
        )
        self.assertEqual(self.stats["priceUsd"], 79)
        self.assertEqual(self.stats["priceCents"], 7900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "Kot-TdJeeUZQG5K6y2bNZw==")
        self.assertEqual(self.stats["gumroadCode"], "wnqrugm")
        self.assertEqual(self.stats["gumroadPermalink"], "wnqrugm")
        self.assertEqual(self.stats["gumroadCategory"], "other")

    def test_listing_facts_and_scope(self):
        self.assertEqual(
            self.stats["zipFilename"],
            "local-gbp-review-velocity-ops-pack.zip",
        )
        self.assertEqual(self.stats["zipSize"], "4.69 KB")
        self.assertEqual(self.stats["zipBytes"], 4805)
        self.assertEqual(
            self.stats["zipSha256"],
            "dbc36cdf688475d485b6a8c6f9e864b99939ab660043c5a77256abfacc77c3e0",
        )
        self.assertEqual(self.stats["zipEntryTimestamp"], "2026-12-23T04:07:38Z")
        self.assertEqual(self.stats["datasetRows"], 500)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["bundleFormat"], "domain_workflow_v2")
        self.assertEqual(self.stats["workflowKind"], "local_gbp_review_velocity")
        self.assertEqual(self.stats["workflowVersion"], "2.0")
        self.assertEqual(
            self.stats["workflowFilename"],
            "local-gbp-review-velocity-ops-pack_workflow.json",
        )
        self.assertEqual(self.stats["vertical"], "agency_seo_ops")
        self.assertEqual(
            self.stats["datasetColumns"],
            [
                "location_id",
                "business_name",
                "avg_rating",
                "prior_rating",
                "new_reviews_30d",
            ],
        )
        self.assertEqual(
            self.stats["notionViews"],
            [
                "Rating Drop Alerts",
                "Low Velocity Locations",
                "Client GBP Scorecards",
            ],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("500 synthetic rows", self.stats["datasetNote"])
        self.assertIn(
            "no live Google Business Profile API connection",
            self.stats["datasetNote"],
        )
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "agency seo ops",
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
        self.assertEqual(evidence["engineProductId"], "prd_2baeff297a5c4a6d")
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
        self.assertEqual(audit["meta_title_chars"], 49)
        self.assertEqual(audit["meta_description_chars"], 159)
        self.assertEqual(audit["server_rendered_text_chars"], 2158)
        self.assertEqual(audit["visible_words"], 264)
        self.assertEqual(audit["profile_internal_links"], 2)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("pending next sitemap rebuild", audit["sitemap_note"])
        self.assertIn("not proof of exclusion", audit["sitemap_note"])
        self.assertIn("0 to 13 products", audit["discover_note"])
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
        self.assertGreaterEqual(len(sources), 10)
        for source in sources:
            self.assertIn(source["status"], (200, 404, "pending_live_deploy"))
            self.assertTrue(source["url"].startswith("https://"))
        urls = {source["url"] for source in sources}
        self.assertIn("https://listingrail.com/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev00.github.io/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev.gumroad.com/", urls)
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn(
            "rating_delta = avg_rating - prior_rating",
            audit["buyer_question_answer"],
        )
        self.assertIn("rating_delta <= -0.2", audit["buyer_question_answer"])
        self.assertIn("avg_rating < 4.2", audit["buyer_question_answer"])
        self.assertIn("new_reviews_30d < 5", audit["buyer_question_answer"])
        self.assertIn(
            "no live Google Business Profile API connection",
            audit["buyer_question_answer"],
        )
        example = audit["tested_example"]
        self.assertIn("LOC-301", example["input"])
        self.assertIn("LOC-302", example["input"])
        self.assertIn("LOC-303", example["input"])
        self.assertIn("sample_500.csv", example["input"])
        self.assertIn("LOC-301 rating_delta -0.4", example["expected_output"])
        self.assertIn("LOC-302 rating_delta 0", example["expected_output"])
        self.assertIn("LOC-303 rating_delta 0.1", example["expected_output"])
        self.assertIn("250 rating_drop_alert", example["expected_output"])
        self.assertIn("125 low_review_velocity", example["expected_output"])
        self.assertIn("125 healthy_growth", example["expected_output"])
        self.assertIn("stars", example["units"])
        self.assertIn("30-day window", example["units"])
        self.assertIn("USD one-time", example["units"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("rating_delta -0.20 exactly", example["edge_case"])
        self.assertIn("avg_rating 4.2 exactly", example["edge_case"])
        self.assertIn("Empty numeric strings coerce to 0", example["edge_case"])
        self.assertIn("out-of-range avg_rating 6 is accepted", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn(
            "local-gbp-review-velocity-ops-pack.zip",
            audit["first_successful_use"],
        )
        self.assertIn(
            "local-gbp-review-velocity-ops-pack_expected_output.json",
            audit["first_successful_use"],
        )
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$79", audit["path_to_payment"])
        self.assertIn("4.69 KB", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 79.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(
            readback["jsonld_availability"],
            "https://schema.org/InStock",
        )
        self.assertEqual(
            readback["live_title"],
            "Local GBP Review Velocity & Rating Drift Ops Pack",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(
                rival["name"] and rival["url"] and rival["price"] and rival["note"]
            )
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn(
            "https://hashirmalick.gumroad.com/l/aireplygooglemybusiness", urls
        )
        self.assertIn(
            "https://digitalvelocityco.gumroad.com/l/googlereviews0611", urls
        )
        self.assertIn("https://erniseth.gumroad.com/l/localseobrain", urls)
        self.assertIn("https://localseoguy.gumroad.com/l/gbpblueprint", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
