"""Product stats for the Competitor Price, Stock-Out & MAP & API Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "competitor-price-stock-out-map-api-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/yxynnh"
BUYER_QUESTION = "best competitor price, stock-out map api ops n8n workflow template"
CHECKED_ON = "2026-12-23"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "Competitor Price, Stock-Out & MAP & API Ops Pack",
    "competitor price stock-out MAP API ops pack",
    "competitor price monitoring n8n workflow",
    "MAP violation monitoring n8n",
    "MAP floor breach detector",
    "competitor stock out alert n8n",
    "rival stockout opportunity tracker",
    "competitor price monitoring template",
    "MAP compliance monitoring spreadsheet",
    "n8n competitor price monitor",
    "b2b saas competitor pricing ops",
    "price violation tracker csv",
    "stockout and price monitoring workflow",
    "n8n workflow template competitor pricing",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "Competitor Price, Stock-Out & MAP & API Ops Pack": 0,
    "competitor price stock-out MAP API ops pack": 0,
    "competitor price monitoring n8n workflow": 3,
    "MAP violation monitoring n8n": 0,
    "MAP floor breach detector": 0,
    "competitor stock out alert n8n": 0,
    "rival stockout opportunity tracker": 0,
    "competitor price monitoring template": 12,
    "MAP compliance monitoring spreadsheet": 12,
    "n8n competitor price monitor": 2,
    "b2b saas competitor pricing ops": 0,
    "price violation tracker csv": 1,
    "stockout and price monitoring workflow": 1,
    "n8n workflow template competitor pricing": 9,
}


class TestCompetitorPriceStockOutMapApiOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "competitor-price-stock-out-map-api-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_ce59cf3f06934b15")
        self.assertEqual(self.stats["engineProductId"], "prd_ce59cf3f06934b15")
        self.assertEqual(
            self.stats["name"],
            "Competitor Price, Stock-Out & MAP & API Ops Pack",
        )
        self.assertEqual(
            self.stats["listingTitle"],
            "Competitor Price, Stock-Out & MAP & API Ops Pack",
        )
        self.assertEqual(self.stats["priceUsd"], 119)
        self.assertEqual(self.stats["priceCents"], 11900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "NpYO9chOBrly6VwmkkCitQ==")
        self.assertEqual(self.stats["gumroadCode"], "yxynnh")
        self.assertEqual(self.stats["gumroadPermalink"], "yxynnh")
        self.assertEqual(self.stats["gumroadCategory"], "other")
        self.assertEqual(self.stats["createdAt"], "2026-12-23T04:08:26Z")
        self.assertEqual(self.stats["updatedAt"], "2026-12-23T04:08:35Z")

    def test_listing_facts_and_scope(self):
        self.assertEqual(
            self.stats["zipFilename"],
            "competitor-price-stock-out-map-api-ops-pack.zip",
        )
        self.assertEqual(self.stats["zipSize"], "5.06 KB")
        self.assertEqual(self.stats["zipBytes"], 5186)
        self.assertEqual(
            self.stats["zipSha256"],
            "3039b364da0f3489530e84b0e206066fa113253716b4673cdcebf7ba7d53dfc5",
        )
        self.assertEqual(self.stats["zipEntryTimestamp"], "2026-12-23T04:08:08Z")
        self.assertEqual(self.stats["datasetRows"], 600)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["bundleFormat"], "domain_workflow_v2")
        self.assertEqual(self.stats["workflowKind"], "map_violation_monitor")
        self.assertEqual(self.stats["workflowVersion"], "2.0")
        self.assertEqual(
            self.stats["workflowFilename"],
            "competitor-price-stock-out-map-api-ops-pack_workflow.json",
        )
        self.assertEqual(self.stats["vertical"], "b2b_saas_ops")
        self.assertEqual(
            self.stats["datasetColumns"],
            [
                "sku",
                "competitor",
                "map_floor_usd",
                "rival_price_usd",
                "rival_in_stock",
                "currency",
            ],
        )
        self.assertEqual(
            self.stats["notionViews"],
            ["MAP Violations Queue", "Rival Stockout Openings", "Compliant SKU Matrix"],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("600 synthetic rows", self.stats["datasetNote"])
        self.assertIn("no live web scraping", self.stats["datasetNote"])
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
        self.assertEqual(evidence["engineProductId"], "prd_ce59cf3f06934b15")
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
        self.assertEqual(audit["meta_title_chars"], 48)
        self.assertEqual(audit["meta_description_chars"], 151)
        self.assertEqual(audit["server_rendered_text_chars"], 2197)
        self.assertEqual(audit["visible_words"], 263)
        self.assertEqual(audit["profile_internal_links"], 1)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("pending next Gumroad sitemap build", audit["sitemap_note"])
        self.assertIn("shard14 includes sibling kiqny", audit["sitemap_note"])
        self.assertIn("0 to 12 products", audit["discover_note"])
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
        self.assertIn("https://benthepythondev00.github.io/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev00.github.io/packs/sitemap-packs.xml", urls)
        self.assertIn("https://benthepythondev.gumroad.com/", urls)
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn("map_gap_usd = rival_price_usd - map_floor_usd", audit["buyer_question_answer"])
        self.assertIn("no live web scraping", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("SKU-8841", example["input"])
        self.assertIn("SKU-8842", example["input"])
        self.assertIn("SKU-8843", example["input"])
        self.assertIn("sample_600.csv", example["input"])
        self.assertIn("SKU-8841 map_gap_usd -9.5", example["expected_output"])
        self.assertIn("SKU-8842 map_gap_usd 0", example["expected_output"])
        self.assertIn("SKU-8843 map_gap_usd 2", example["expected_output"])
        self.assertIn("300 map_violation", example["expected_output"])
        self.assertIn("150 rival_out_of_stock_opportunity", example["expected_output"])
        self.assertIn("150 compliant_in_stock", example["expected_output"])
        self.assertIn("USD per unit", example["units"])
        self.assertIn("2 decimals", example["units"])
        self.assertIn("rival_out_of_stock_opportunity regardless of price gap", example["edge_case"])
        self.assertIn("price exactly at floor", example["edge_case"])
        self.assertIn("49.999 vs 50.00", example["edge_case"])
        self.assertIn("no conversion or cross-currency validation", example["edge_case"])
        self.assertIn("Require sku, competitor, currency", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("competitor-price-stock-out-map-api-ops-pack.zip", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$119", audit["path_to_payment"])
        self.assertIn("5.06 KB", audit["path_to_payment"])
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
            "Competitor Price, Stock-Out & MAP & API Ops Pack",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_and_duplicate_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://benthepythondev.gumroad.com/l/oncwp", urls)
        self.assertIn("https://automatewithbishal.gumroad.com/l/CompetitorPriceScraper", urls)
        self.assertIn("https://connorverse736.gumroad.com/l/Klue-Alternative", urls)
        dup = self.stats["duplicateListingCheck"]
        self.assertEqual(dup["checkedOn"], CHECKED_ON)
        sibling = dup["sibling"]
        self.assertEqual(sibling["url"], "https://benthepythondev.gumroad.com/l/kiqny")
        self.assertEqual(sibling["priceUsd"], 99)
        self.assertEqual(sibling["vertical"], "ecom_merchants")
        self.assertEqual(sibling["zipBytes"], 5181)
        self.assertIn("byte-identical", dup["finding"])
        self.assertIn("No listing was removed, unpublished, renamed or edited", dup["finding"])
        fit = self.stats["listing_fit_and_rights"]
        self.assertEqual(fit["checkedOn"], CHECKED_ON)
        self.assertIn("No approval or pause observed", fit["approvalsPauses"])

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
