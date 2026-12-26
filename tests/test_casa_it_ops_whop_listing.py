import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCT_DIR = ROOT / "products" / "casa-it-ops-pack"
WHOP_DIR = PRODUCT_DIR / "whop"
DOCS_DIR = PRODUCT_DIR / "docs"

FORBIDDEN_STEERING_DOMAINS = (
    "gumroad.com",
    "lemonsqueezy.com",
    "polar.sh",
    "payhip.com",
    "buy.stripe.com",
    "checkout.stripe.com",
    "paypal.me",
    "paddle.com",
)

LIVE_URL = "https://whop.com/content-rewards-45f2/casa-it-property-price-review-for-n8n-manual-kit/"
LIVE_CHECKOUT = "https://whop.com/checkout/plan_TR5xy5kqiZKEe"
ZIP_SHA256 = "830539c02d2f7696236a0d911cf4bbc1f0128826dc1207cb46f6d2386239ae34"


class TestCasaItOpsWhopListing(unittest.TestCase):
    def test_listing_json_is_live_and_compliant(self):
        path = WHOP_DIR / "listing.json"
        self.assertTrue(path.is_file(), "Missing Whop listing.json")
        data = json.loads(path.read_text(encoding="utf-8"))

        self.assertEqual(data["destination"], "whop")
        self.assertEqual(data["productId"], "prod_rUv24Pt14LLWn")
        self.assertEqual(data["route"], "casa-it-property-price-review-for-n8n-manual-kit")
        self.assertEqual(data["publicUrl"], LIVE_URL)
        self.assertEqual(data["visibility"], "visible")
        self.assertEqual(data["currency"], "USD")
        self.assertEqual(len(data["plans"]), 1)
        plan = data["plans"][0]
        self.assertEqual(plan["planId"], "plan_TR5xy5kqiZKEe")
        self.assertEqual(plan["billingType"], "one_time")
        self.assertEqual(plan["priceUsd"], 99)
        self.assertEqual(plan["priceCents"], 9900)
        self.assertEqual(plan["checkoutUrl"], LIVE_CHECKOUT)
        self.assertLessEqual(len(data["headline"]), 80)

        delivery = data["delivery"]
        self.assertEqual(delivery["experienceId"], "exp_laEKxUgpuqVrW8")
        self.assertEqual(delivery["articleId"], "art_N0cceQTV5VKgpC")
        attachment = delivery["attachments"][0]
        self.assertEqual(attachment["filename"], "casa-it-ops-pack.zip")
        self.assertEqual(attachment["sizeBytes"], 7340)
        self.assertEqual(attachment["sha256"], ZIP_SHA256)
        self.assertEqual(attachment["visibility"], "private")
        for name in (
            "casa-it-ops-pack_workflow.json",
            "casa-it-ops-pack_sample_600.csv",
            "NOTION_TEMPLATE.md",
            "casa-it-ops-pack_calculator.csv",
            "PLAYBOOK.md",
        ):
            self.assertIn(name, delivery["includedFiles"])

        self.assertTrue(data["compliance"]["offPlatformCheckoutLinksRemoved"])
        self.assertTrue(data["compliance"]["noLiveDataClaim"])
        raw_lower = path.read_text(encoding="utf-8").lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, raw_lower, f"Off-platform steering domain {domain} found in listing.json")

    def test_description_matches_live_copy_and_states_real_limits(self):
        desc_path = WHOP_DIR / "description.md"
        self.assertTrue(desc_path.is_file(), "Missing Whop description.md")
        text = desc_path.read_text(encoding="utf-8").strip()
        listing = json.loads((WHOP_DIR / "listing.json").read_text(encoding="utf-8"))
        self.assertEqual(listing["descriptionFile"], "products/casa-it-ops-pack/whop/description.md")
        self.assertLessEqual(len(text), 1500)
        self.assertGreaterEqual(len(text), 300)
        for phrase in (
            "one-time $99",
            "3-node n8n workflow",
            "600-row sample CSV",
            "Notion workspace blueprint",
            "ROI calculator CSV",
            "Setup playbook",
            "synthetic schema-check data, not a live dump",
            "No scraping compute, proxies or hosted feeds",
            "60-day money-back guarantee",
            "$99",
        ):
            self.assertIn(phrase, text)
        lower = text.lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, lower, f"Off-platform steering domain {domain} found in description.md")
        self.assertNotIn("verified in code", lower)
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)

    def test_status_records_verified_public_listing(self):
        status = json.loads((WHOP_DIR / "status.json").read_text(encoding="utf-8"))
        lifecycle = status["lifecycle"]
        self.assertTrue(lifecycle["staged"]["status"])
        self.assertTrue(lifecycle["submitted"]["status"])
        self.assertEqual(lifecycle["submitted"]["destinationProductId"], "prod_rUv24Pt14LLWn")
        public = lifecycle["verified_public"]
        self.assertTrue(public["status"])
        self.assertEqual(public["publicBuyerUrl"], LIVE_URL)
        self.assertEqual(public["httpStatus"], 200)
        self.assertEqual(public["priceUsd"], 99)
        self.assertEqual(public["attachmentFileId"], "file_MB5DWRD5XYVHi")
        self.assertEqual(public["attachmentSizeBytes"], 7340)
        for key in ("referral", "first_use", "paid"):
            self.assertEqual(status["outcomes"][key]["count"], 0)

    def test_listing_research_and_launch_plan_meet_gate(self):
        research_path = DOCS_DIR / "listing-research.md"
        plan_path = DOCS_DIR / "launch-plan.md"
        self.assertTrue(research_path.is_file(), "Missing docs/listing-research.md")
        self.assertTrue(plan_path.is_file(), "Missing docs/launch-plan.md")
        research = research_path.read_text(encoding="utf-8")
        plan = plan_path.read_text(encoding="utf-8")

        self.assertGreaterEqual(len(research), 400)
        self.assertRegex(research, r"\b20\d\d-\d\d-\d\d\b")
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, research)
        section = lambda name: re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", research, re.M | re.S).group(1)
        terms = re.findall(r"^\s*[-*]\s+\S.*$", section("Search terms"), re.M)
        self.assertGreaterEqual(len(terms), 2)
        self.assertRegex(section("Search terms"), r"\brank\b|not found", re.I)
        rivals = [line for line in re.findall(r"^\s*[-*]\s+.*$", section("Rivals"), re.M) if "https://whop.com/" in line]
        self.assertGreaterEqual(len(rivals), 3, "Expected at least 3 Whop rivals")
        baseline = re.findall(r"^\s*[-*]\s+(.+)$", section("Feature baseline"), re.M)
        self.assertGreaterEqual(len(baseline), 3)
        baseline_items = [line for line in baseline if re.search(r"\bbaseline\b", line, re.I)]
        self.assertGreaterEqual(len(baseline_items), 2)
        for line in baseline_items:
            self.assertRegex(line, r"ours:\s*yes\b.*\btest|ours:\s*missing", line)
        geo = [line for line in re.findall(r"^\s*[-*]\s+\S.*$", section("AI search (GEO/AEO)"), re.M) if ":" in line]
        self.assertGreaterEqual(len(geo), 2)

        self.assertRegex(plan, r"\b20\d\d-\d\d-\d\d\b")
        self.assertGreaterEqual(len(re.findall(r"^## Day", plan, re.M)), 3)
        self.assertIn("## Measure", plan)
        self.assertIn(LIVE_URL, research)
        self.assertIn(LIVE_URL, plan)

    def test_qa_screenshots_are_committed(self):
        for name in ("ours-1440.png", "ours-390.png", "rival-12flows.png", "rival-rea.png", "rival-10pack.png"):
            path = WHOP_DIR / "qa" / name
            self.assertTrue(path.is_file(), f"Missing QA screenshot {name}")
            self.assertGreater(path.stat().st_size, 10_000)


if __name__ == "__main__":
    unittest.main()
