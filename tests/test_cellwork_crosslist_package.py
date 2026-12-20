import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCT_DIR = ROOT / "products" / "cellwork-trade-bookkeeping-suite"
WHOP_DIR = PRODUCT_DIR / "whop"
DOCS_DIR = PRODUCT_DIR / "docs"
ELIGIBILITY = ROOT / "docs" / "cellwork" / "marketplace-eligibility.md"

FORBIDDEN_STEERING_DOMAINS = (
    "gumroad.com",
    "lemonsqueezy.com",
    "polar.sh",
    "payhip.com",
    "buy.stripe.com",
    "checkout.stripe.com",
    "paypal.me",
    "paddle.com",
    "etsy.com",
    "listingrail.com",
)


class TestCellworkCrosslistPackage(unittest.TestCase):
    def test_listing_json_valid_and_compliant(self):
        listing_path = WHOP_DIR / "listing.json"
        self.assertTrue(listing_path.is_file(), "Missing staged Whop listing.json")
        data = json.loads(listing_path.read_text(encoding="utf-8"))

        self.assertEqual(data["destination"], "whop")
        self.assertEqual(data["productId"], "gumroad:D68dp6QdXhRmq6cTPsKCIQ==")
        self.assertEqual(data["currency"], "USD")
        self.assertLessEqual(len(data["title"]), 80)
        self.assertLessEqual(len(data["headline"]), 80)
        self.assertEqual(len(data["plans"]), 1)
        plan = data["plans"][0]
        self.assertEqual(plan["billingType"], "one_time")
        self.assertEqual(plan["priceUsd"], 29)
        self.assertEqual(plan["priceCents"], 2900)
        self.assertTrue(data["compliance"]["originalWork"])
        self.assertTrue(data["compliance"]["nonExclusive"])
        self.assertTrue(data["compliance"]["offPlatformCheckoutLinksRemoved"])
        self.assertTrue(data["compliance"]["noLifetimeClaim"])
        self.assertTrue(data["compliance"]["notTaxAdvice"])

        reused = data["reusedPackage"]
        self.assertEqual(reused["archiveName"], "cellwork-trade-bookkeeping-suite.zip")
        self.assertEqual(reused["archiveSizeBytes"], 245487)
        self.assertRegex(reused["archiveSha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(reused["contents"]["excelTabs"], 11)
        self.assertEqual(reused["contents"]["printablePdfPages"], 100)
        self.assertEqual(reused["contents"]["languages"], ["English", "German"])
        self.assertFalse(reused["paidArchiveInPublicRepo"])
        self.assertTrue((ROOT / reused["coverImage"]).is_file())

        sample = data["sample"]
        self.assertIn("utm_source=whop_sample", sample["sourceLink"])
        self.assertTrue((ROOT / sample["file"]).is_file())
        self.assertTrue((ROOT / sample["readme"]).is_file())

        raw_lower = listing_path.read_text(encoding="utf-8").lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, raw_lower, f"Off-platform steering domain {domain} found in listing.json")
        public_copy = " ".join([data["title"], data["headline"], " ".join(data["tags"])]).lower()
        self.assertNotIn("lifetime", public_copy)

    def test_description_covers_offer_and_guarantee(self):
        desc_path = WHOP_DIR / "description.md"
        self.assertTrue(desc_path.is_file(), "Missing staged Whop description.md")
        text = desc_path.read_text(encoding="utf-8")
        lower = text.lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, lower, f"Off-platform steering domain {domain} found in description.md")
        for needle in (
            "$29 one-time",
            "11 linked tabs",
            "100-page",
            "Excel",
            "Google Sheets",
            "English and German",
            "60-day money-back guarantee",
            "not tax or accounting advice",
            "Free sample",
        ):
            self.assertIn(needle, text, f"Missing listing claim: {needle}")
        self.assertNotIn("lifetime", lower)

    def test_sample_workbook_opens_and_has_three_tabs(self):
        sample_path = WHOP_DIR / "sample" / "cellwork-trade-pl-starter.xlsx"
        self.assertTrue(sample_path.is_file(), "Missing free starter sample workbook")
        with zipfile.ZipFile(sample_path) as z:
            self.assertIsNone(z.testzip())
            self.assertIn("xl/workbook.xml", z.namelist())
            wb = z.read("xl/workbook.xml").decode("utf-8")
            sheets = re.findall(r'<sheet [^>]*name="([^"]+)"', wb)
            self.assertEqual(len(sheets), 3)
            self.assertIn("README", sheets)
            self.assertIn("Quarter P&amp;L", sheets)
            self.assertIn("Job Costing", sheets)
            all_bytes = b"".join(z.read(n) for n in z.namelist())
            self.assertIn(b"utm_source=whop_sample", all_bytes)
            self.assertNotIn(b"gumroad", all_bytes.lower())

        readme = (WHOP_DIR / "sample" / "README.md").read_text(encoding="utf-8")
        self.assertIn("utm_source=whop_sample", readme)
        self.assertIn("cellwork-trade-pl-starter.xlsx", readme)

    def test_status_separates_staged_submitted_verified_and_outcomes(self):
        status_path = WHOP_DIR / "status.json"
        self.assertTrue(status_path.is_file(), "Missing status.json")
        status = json.loads(status_path.read_text(encoding="utf-8"))

        lifecycle = status["lifecycle"]
        self.assertTrue(lifecycle["staged"]["status"])
        self.assertFalse(lifecycle["submitted"]["status"])
        self.assertFalse(lifecycle["verified_public"]["status"])
        self.assertIsNone(lifecycle["verified_public"]["publicBuyerUrl"])

        outcomes = status["outcomes"]
        for key in ("referral", "first_use", "paid"):
            self.assertIn(key, outcomes)
            self.assertEqual(outcomes[key]["count"], 0)
        self.assertIn("utm_source=whop_sample", outcomes["referral"]["sourceParam"])

    def test_eligibility_audit_covers_required_destinations_and_rules(self):
        self.assertTrue(ELIGIBILITY.is_file(), "Missing marketplace eligibility audit")
        text = ELIGIBILITY.read_text(encoding="utf-8")
        for needle in (
            "Actual file type",
            "Distribution rights",
            "Whop Marketplace",
            "Etsy",
            "Gumroad",
            "Creative Market",
            "Teachers Pay Teachers",
            "Amazon KDP",
            "CodeCanyon",
            "itch.io",
            "Payhip",
            "Lemon Squeezy",
            "Checkout-Only Links",
            "Indexed discovery",
            "Staged",
            "Submitted",
            "Verified public",
            "referral",
            "first_use",
            "paid",
        ):
            self.assertIn(needle, text)

    def test_docs_complete_and_follow_required_sections(self):
        research = (DOCS_DIR / "listing-research.md").read_text(encoding="utf-8")
        for heading in (
            "## Search terms",
            "## Rivals",
            "## Applied",
            "## Feature baseline",
            "## AI search (GEO/AEO)",
            "## Rank after live",
        ):
            self.assertIn(heading, research)
        rivals = re.findall(r"^- \[.+?\]\(https://.+?\)", research, flags=re.MULTILINE)
        self.assertGreaterEqual(len(rivals), 3, "Expected at least 3 verified rivals with https links")
        for line in research.splitlines():
            if line.startswith("- ") and ": baseline" in line:
                self.assertRegex(line, r"ours: yes, tested by", line)

        launch = (DOCS_DIR / "launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)


if __name__ == "__main__":
    unittest.main()
