"""Cross-list research record for Cellwork Complete 3-Suite Collection (research only)."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "cellwork-all-three-suite.json"
ELIGIBILITY = ROOT / "docs" / "cellwork" / "marketplace-eligibility.md"
RESEARCH = ROOT / "cellwork" / "docs" / "listing-research.md"
PLAN = ROOT / "cellwork" / "docs" / "launch-plan.md"
CHECKOUT = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
CHECKED_ON = "2026-12-20"


class TestCellworkAllThreeSuiteStats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["fileAudit"]
        cls.destinations = {d["store"]: d for d in cls.stats["destinations"]}

    def test_identity_price_and_bundle_math(self):
        self.assertEqual(self.stats["slug"], "cellwork-all-three-suite")
        self.assertEqual(self.stats["priceUsd"], 79)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], CHECKOUT)
        self.assertEqual(self.stats["gumroadProductId"], "O9DywgJVvQH1q8aaanp02A==")
        self.assertEqual(self.stats["separatePriceUsd"] - self.stats["priceUsd"], self.stats["savingUsd"])
        self.assertEqual(self.stats["savingUsd"], 18)
        self.assertEqual(self.stats["formats"], ["Excel (.xlsx)", "Google Sheets", "PDF"])
        self.assertEqual(self.stats["languages"], ["English", "German"])
        self.assertEqual(self.stats["guaranteeDays"], 60)

    def test_tabs_and_file_audit(self):
        self.assertEqual(self.stats["tabsBySuite"], {
            "wedding-suite": 14,
            "trade-bookkeeping-suite": 11,
            "debt-snowball-suite": 12,
        })
        self.assertEqual(sum(self.stats["tabsBySuite"].values()), self.stats["tabs"])
        self.assertEqual(self.stats["tabs"], 37)
        self.assertEqual(self.audit["checkedOn"], CHECKED_ON)
        self.assertEqual(self.audit["status"], "pass")
        self.assertEqual(self.audit["fileName"], "cellwork-all-three-suite.zip")
        self.assertEqual(self.audit["sizeBytes"], 729235)
        self.assertEqual(len(self.audit["sha256"]), 64)
        self.assertEqual(self.audit["manifestArtifactsVerified"], 104)
        self.assertEqual(self.audit["manifestArtifactMismatches"], 0)
        self.assertEqual(self.audit["xlsxFiles"], 12)
        self.assertEqual(self.audit["uniqueWorkbooks"], 6)
        self.assertTrue(self.audit["excelEqualsGoogleSheetsFiles"])
        self.assertEqual(self.audit["formulaCountsBySuite"], {
            "debt-snowball-suite": 406,
            "trade-bookkeeping-suite": 256,
            "wedding-suite": 225,
        })
        self.assertEqual(sum(self.audit["formulaCountsBySuite"].values()), self.audit["formulasPerEdition"])
        self.assertEqual(self.audit["formulasPerEdition"], 887)
        self.assertEqual(self.audit["pdfFiles"], 6)
        self.assertEqual(self.audit["pdfPagesEach"], 100)
        self.assertEqual(self.stats["printablePdfPagesPerEdition"], 300)
        self.assertEqual(self.audit["macrosFound"], 0)
        self.assertEqual(self.audit["externalLinksFound"], 0)
        self.assertTrue(self.audit["englishAndGermanPresent"])

    def test_rights_and_existing_placements(self):
        rights = self.stats["rights"]
        self.assertFalse(rights["thirdPartyAssets"])
        self.assertFalse(rights["buyerLicenseFileInZip"])
        self.assertFalse(rights["buyerLicenseStatedOnGumroad"])
        self.assertTrue(rights["gumroadNonExclusive"])
        self.assertIn("buyer license", rights["gap"].lower())
        placements = self.stats["existingPlacements"]
        self.assertGreaterEqual(len(placements), 8)
        for item in placements:
            self.assertTrue(item["url"].startswith("https://"))
            self.assertEqual(item["status"], 200)

    def test_destination_matrix_and_recommendation(self):
        self.assertEqual(self.stats["destinationRanking"], ["Whop", "Etsy", "Payhip", "Ko-fi"])
        self.assertEqual(self.destinations["Whop"]["status"], "eligible_now")
        self.assertEqual(self.destinations["Etsy"]["status"], "eligible_blocked_account_and_spend")
        self.assertEqual(self.destinations["Payhip"]["status"], "eligible_blocked_account_signup")
        self.assertEqual(self.destinations["Creative Fabrica"]["status"], "reject_subscription_only")
        self.assertEqual(self.destinations["Creative Market"]["status"], "reject_low_fit")
        self.assertEqual(self.destinations["Lemon Squeezy"]["status"], "reject_sunsetting")
        self.assertEqual(self.destinations["Gumroad (existing placement)"]["status"], "existing_live")
        self.assertIn("ben must open", self.destinations["Etsy"]["blocker"].lower())
        self.assertIn("$0.20", self.destinations["Etsy"]["fees"])
        self.assertIn("2.7% + $0.30", self.destinations["Whop"]["fees"])
        self.assertIn("$50", self.destinations["Payhip"]["buyerDiscovery"])
        self.assertIn("subscription-only", self.destinations["Creative Fabrica"]["verdict"].lower())
        self.assertIn("Research only", self.stats["researchNotes"])
        self.assertEqual(self.stats["manifestFieldsMissing"], ["storeIds", "testCommand", "deployCommand"])

    def test_competitors_and_voice_are_real_and_complete(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 3)
        urls = [r["url"] for r in rivals]
        self.assertEqual(len(urls), len(set(urls)))
        for rival in rivals:
            for field in ("name", "url", "price", "users", "rating", "complaints", "readOn"):
                self.assertTrue(str(rival.get(field) or "").strip(), (rival.get("name"), field))
            self.assertTrue(rival["url"].startswith("https://"))
            self.assertEqual(rival["readOn"], CHECKED_ON)
        quotes = self.stats["voiceQuotes"]
        self.assertGreaterEqual(len(quotes), 1)
        for quote in quotes:
            self.assertTrue(quote["text"] and quote["url"].startswith("https://"))

    def test_eligibility_doc_records_all_destinations_and_no_actions(self):
        text = ELIGIBILITY.read_text(encoding="utf-8")
        for phrase in (
            "Research only",
            "729,235",
            "ec425f36085ecf1c270f2cce8e152db84fbca27b5c369db4b1cc2f35634dd3cd",
            "Whop",
            "Etsy",
            "Payhip",
            "Ko-fi",
            "Creative Fabrica",
            "Creative Market",
            "Lemon Squeezy",
            "Amazon KDP",
            "$0.20",
            "2.7% + $0.30",
            "subscription-only",
        ):
            self.assertIn(phrase, text)
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)

    def test_listing_research_and_launch_plan_match_ship_gate_format(self):
        record = RESEARCH.read_text(encoding="utf-8")
        plan = PLAN.read_text(encoding="utf-8")
        self.assertGreater(len(record), 400)
        self.assertRegex(record, r"\b20\d\d-\d\d-\d\d\b")
        self.assertIn("## Search terms", record)
        self.assertIn("not found", record)
        rivals = [line for line in record.splitlines() if line.strip().startswith("- [")]
        self.assertGreaterEqual(len(rivals), 2)
        gumroad_rivals = [line for line in rivals if "gumroad.com" in line or "amazon.com" in line]
        self.assertGreaterEqual(len(gumroad_rivals), 3)
        self.assertIn("## Feature baseline", record)
        self.assertIn("## AI search (GEO/AEO)", record)
        self.assertRegex(plan, r"\b20\d\d-\d\d-\d\d\b")
        self.assertGreaterEqual(sum(1 for line in plan.splitlines() if line.startswith("## Day")), 3)
        self.assertIn("## Measure", plan)
        for text in (record, plan):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)

    def test_live_markdown_twin_keeps_one_time_claim(self):
        twin = (ROOT / "books" / "cellwork-complete-3-suite.md").read_text(encoding="utf-8")
        self.assertIn("$79", twin)
        self.assertIn("one-time", twin.lower())
        self.assertIn("English and German", twin)
        self.assertIn("37 linked", twin)


if __name__ == "__main__":
    unittest.main()
