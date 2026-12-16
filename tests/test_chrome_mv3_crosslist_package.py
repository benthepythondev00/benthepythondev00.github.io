import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WHOP_DIR = ROOT / "products" / "chrome-extension-mv3-starter-kit" / "whop"
DOCS_DIR = ROOT / "docs" / "chrome-extension-mv3-starter-kit"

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


class TestChromeMv3CrosslistPackage(unittest.TestCase):
    def test_whop_listing_json_valid_and_compliant(self):
        listing_path = WHOP_DIR / "listing.json"
        self.assertTrue(listing_path.is_file(), "Missing staged Whop listing.json")
        data = json.loads(listing_path.read_text(encoding="utf-8"))

        self.assertEqual(data["destination"], "whop")
        self.assertEqual(data["productId"], "gumroad:QhckQjqR5V_BgZQpcIhHAA==")
        self.assertTrue(data["discoverEligible"])
        self.assertEqual(data["currency"], "USD")
        self.assertEqual(len(data["plans"]), 2)
        prices = [p["priceUsd"] for p in data["plans"]]
        self.assertEqual(prices, [39, 119])
        self.assertTrue(data["compliance"]["originalCode"])
        self.assertTrue(data["compliance"]["nonExclusive"])
        self.assertTrue(data["compliance"]["offPlatformCheckoutLinksRemoved"])

        # Reused existing package reference
        self.assertIn("chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip", data["reusedPackage"]["archivePath"])
        # Source-specific link
        docs_link = data["sample"]["docsLink"]
        self.assertIn("utm_source=whop_sample", docs_link)

        # Anti-steering: no off-platform checkout links in listing payload
        raw_lower = listing_path.read_text(encoding="utf-8").lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, raw_lower, f"Off-platform steering domain {domain} found in listing.json")

    def test_whop_description_has_no_off_platform_checkout_steering(self):
        desc_path = WHOP_DIR / "description.md"
        self.assertTrue(desc_path.is_file(), "Missing staged Whop description.md")
        text = desc_path.read_text(encoding="utf-8")
        lower = text.lower()
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, lower, f"Off-platform steering domain {domain} found in description.md")
        self.assertIn("$39", text)
        self.assertIn("$119", text)
        self.assertIn("mv3-stripe-license-lite", text)
        self.assertIn("utm_source=whop_sample", text)

    def test_useful_mit_sample_and_source_specific_readme(self):
        sample_ts = WHOP_DIR / "sample" / "license-client-sample.ts"
        sample_readme = WHOP_DIR / "sample" / "README.md"
        self.assertTrue(sample_ts.is_file(), "Missing MIT sample TypeScript file")
        self.assertTrue(sample_readme.is_file(), "Missing MIT sample README.md")

        ts_code = sample_ts.read_text(encoding="utf-8")
        self.assertIn("export function createInstallKey", ts_code)
        self.assertIn("export function buildStripePaymentLink", ts_code)
        self.assertIn("export async function checkInstallLicense", ts_code)

        readme_text = sample_readme.read_text(encoding="utf-8")
        self.assertIn("utm_source=whop_sample", readme_text)
        self.assertIn("https://github.com/benthepythondev00/mv3-stripe-license-lite", readme_text)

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

    def test_docs_complete_and_follow_required_sections(self):
        eligibility = (DOCS_DIR / "marketplace-eligibility.md").read_text(encoding="utf-8")
        for needle in (
            "Actual file type",
            "Whop Marketplace",
            "itch.io",
            "CodeCanyon",
            "Etsy",
            "Amazon KDP",
            "Checkout-Only Links",
            "npm Registry",
        ):
            self.assertIn(needle, eligibility)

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

        launch = (DOCS_DIR / "launch-plan.md").read_text(encoding="utf-8")
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, launch)


if __name__ == "__main__":
    unittest.main()
