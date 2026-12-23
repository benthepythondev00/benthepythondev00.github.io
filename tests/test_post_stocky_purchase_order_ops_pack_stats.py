"""Product stats for the Post-Stocky Purchase Order Replenishment Ops Pack."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "post-stocky-purchase-order-ops-pack.json"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/zeqvp"
BUYER_QUESTION = "best post-stocky purchase order replenishment ops n8n workflow template"
CHECKED_ON = "2026-12-22"
EXPECTED_KEYWORDS = [
    BUYER_QUESTION,
    "Post-Stocky Purchase Order Replenishment Ops Pack",
    "post-stocky purchase order replenishment",
    "post stocky purchase order",
    "stocky alternative shopify",
    "shopify stocky replacement",
    "purchase order replenishment n8n",
    "inventory replenishment n8n",
    "inventory reorder point n8n workflow",
    "sku reorder point n8n",
    "reorder point calculator",
    "purchase order quantity calculator",
    "inventory replenishment csv",
    "n8n inventory workflow template",
    "shopify inventory replenishment workflow",
]
EXPECTED_DISCOVER_TOTALS = {
    BUYER_QUESTION: 0,
    "Post-Stocky Purchase Order Replenishment Ops Pack": 0,
    "post-stocky purchase order replenishment": 0,
    "post stocky purchase order": 0,
    "stocky alternative shopify": 0,
    "shopify stocky replacement": 0,
    "purchase order replenishment n8n": 0,
    "inventory replenishment n8n": 0,
    "inventory reorder point n8n workflow": 1,
    "sku reorder point n8n": 1,
    "reorder point calculator": 5,
    "purchase order quantity calculator": 5,
    "inventory replenishment csv": 1,
    "n8n inventory workflow template": 12,
    "shopify inventory replenishment workflow": 0,
}


class TestPostStockyPurchaseOrderOpsPackStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = STATS.read_text(encoding="utf-8")
        cls.stats = json.loads(cls.raw)
        cls.audit = cls.stats["seo_audit"]

    def test_identity_and_checkout(self):
        self.assertEqual(self.stats["slug"], "post-stocky-purchase-order-ops-pack")
        self.assertEqual(self.stats["productId"], "prd_024061eba02848e5")
        self.assertEqual(self.stats["engineProductId"], "prd_024061eba02848e5")
        self.assertEqual(
            self.stats["name"],
            "Post-Stocky Purchase Order Replenishment Ops Pack",
        )
        self.assertEqual(
            self.stats["listingTitle"],
            "Post-Stocky Purchase Order Replenishment Ops Pack",
        )
        self.assertEqual(self.stats["priceUsd"], 89)
        self.assertEqual(self.stats["priceCents"], 8900)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], GUMROAD_URL)
        self.assertEqual(self.stats["gumroadProductId"], "3-dMrzZ2wfbOkjZfD9ip2w==")
        self.assertEqual(self.stats["gumroadCode"], "zeqvp")
        self.assertEqual(self.stats["gumroadPermalink"], "zeqvp")
        self.assertEqual(self.stats["gumroadCategory"], "other")

    def test_listing_facts_and_scope(self):
        self.assertEqual(self.stats["zipFilename"], "post-stocky-purchase-order-ops-pack.zip")
        self.assertEqual(self.stats["zipSize"], "4.84 KB")
        self.assertEqual(self.stats["zipBytes"], 4953)
        self.assertEqual(
            self.stats["zipSha256"],
            "1687c92ba99e7b016739e2f7d82a47565035b42191a82d9fc8d23495f4a6fbe0",
        )
        self.assertEqual(self.stats["zipEntryTimestamp"], "2026-12-22T22:06:20Z")
        self.assertEqual(self.stats["datasetRows"], 500)
        self.assertEqual(self.stats["workflowNodes"], 3)
        self.assertEqual(self.stats["bundleFormat"], "domain_workflow_v2")
        self.assertEqual(self.stats["workflowKind"], "inventory_po_replenishment")
        self.assertEqual(self.stats["workflowVersion"], "2.0")
        self.assertEqual(
            self.stats["workflowFilename"],
            "post-stocky-purchase-order-ops-pack_workflow.json",
        )
        self.assertEqual(self.stats["vertical"], "ecom_merchants")
        self.assertEqual(
            self.stats["datasetColumns"],
            [
                "sku",
                "supplier",
                "on_hand_units",
                "daily_velocity",
                "lead_time_days",
                "safety_days",
            ],
        )
        self.assertEqual(
            self.stats["notionViews"],
            ["Reorder Queue", "Supplier Lead Times", "Stockout Urgent Alerts"],
        )
        self.assertEqual(
            self.stats["aiDisclosure"],
            "Designed by us with the help of AI tools and verified in code.",
        )
        self.assertIn("500 synthetic rows", self.stats["datasetNote"])
        self.assertIn("no live Shopify or Stocky API connection", self.stats["datasetNote"])
        self.assertEqual(
            self.stats["gumroadTags"],
            [
                "n8n workflow",
                "csv dataset",
                "automation kit",
                "data template",
                "b2b ops pack",
                "ecom merchants",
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
        self.assertEqual(evidence["engineProductId"], "prd_024061eba02848e5")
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
        self.assertEqual(audit["meta_description_chars"], 155)
        self.assertEqual(audit["server_rendered_text_chars"], 2175)
        self.assertEqual(audit["visible_words"], 258)
        self.assertEqual(audit["profile_internal_links"], 2)
        self.assertEqual(audit["defects"], [])
        self.assertIn("No public copy change", audit["fix"])
        self.assertIn("pending next sitemap build", audit["sitemap_note"])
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
        self.assertIn("https://listingrail.com/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev00.github.io/packs/llms.txt", urls)
        self.assertIn("https://benthepythondev.gumroad.com/", urls)
        self.assertEqual(audit["buyer_question"], BUYER_QUESTION)
        self.assertTrue(audit["buyer_question_data_only"])
        self.assertIn("ceil(daily_velocity * (lead_time_days + safety_days))", audit["buyer_question_answer"])
        self.assertIn("no live Shopify or Stocky API integration", audit["buyer_question_answer"])
        example = audit["tested_example"]
        self.assertIn("SKU-7741", example["input"])
        self.assertIn("SKU-7742", example["input"])
        self.assertIn("SKU-7743", example["input"])
        self.assertIn("sample_500.csv", example["input"])
        self.assertIn("SKU-7741 reorder_point 315", example["expected_output"])
        self.assertIn("SKU-7742 reorder_point 210", example["expected_output"])
        self.assertIn("SKU-7743 reorder_point 120", example["expected_output"])
        self.assertIn("250 healthy_cover", example["expected_output"])
        self.assertIn("125 reorder_now", example["expected_output"])
        self.assertIn("125 stockout_urgent", example["expected_output"])
        self.assertIn("units per day", example["units"])
        self.assertIn("whole unit counts", example["units"])
        self.assertIn("30 days", example["units"])
        self.assertIn("inclusive", example["edge_case"])
        self.assertIn("on_hand_units 100", example["edge_case"])
        self.assertIn("101 stays healthy_cover", example["edge_case"])
        self.assertIn("negative lead_time_days or safety_days are accepted", example["edge_case"])
        self.assertIn("run_n8n_code_node.mjs", example["verified_with"])
        self.assertIn("post-stocky-purchase-order-ops-pack.zip", audit["first_successful_use"])
        self.assertIn("expected_output.json", audit["first_successful_use"])
        self.assertIn("without credentials", audit["first_successful_use"])
        self.assertIn(GUMROAD_URL, audit["path_to_payment"])
        self.assertIn("$89", audit["path_to_payment"])
        self.assertIn("4.84 KB", audit["path_to_payment"])
        readback = audit["destination_url_readback"]
        self.assertEqual(readback["url"], GUMROAD_URL)
        self.assertEqual(readback["http_status"], 200)
        self.assertEqual(readback["canonical"], GUMROAD_URL)
        self.assertEqual(readback["og_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_offer_url"], GUMROAD_URL)
        self.assertEqual(readback["jsonld_price"], 89.0)
        self.assertEqual(readback["jsonld_price_currency"], "USD")
        self.assertEqual(readback["jsonld_availability"], "https://schema.org/InStock")
        self.assertEqual(
            readback["live_title"],
            "Post-Stocky Purchase Order Replenishment Ops Pack",
        )
        self.assertEqual(readback["checkedOn"], CHECKED_ON)

    def test_competitor_research(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 5)
        for rival in rivals:
            self.assertTrue(rival["name"] and rival["url"] and rival["price"] and rival["note"])
            self.assertEqual(rival["readOn"], CHECKED_ON)
        urls = {rival["url"] for rival in rivals}
        self.assertIn("https://logisticssystemshub.gumroad.com/l/wczrqp", urls)
        self.assertIn(
            "https://tuguidragos.gumroad.com/l/Automate-Shopify-Inventory-Reordering-with-Predictive-Analytics",
            urls,
        )
        self.assertIn("https://template22.gumroad.com/l/vfxtcx", urls)

    def test_no_em_or_en_dashes_in_record(self):
        self.assertNotIn("\u2014", self.raw)
        self.assertNotIn("\u2013", self.raw)


if __name__ == "__main__":
    unittest.main()
