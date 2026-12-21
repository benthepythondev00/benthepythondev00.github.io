"""Research record checks for Cellwork Debt Snowball & Annual Family Finance Suite (research only)."""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "cellwork-debt-snowball-suite.json"
ELIGIBILITY = ROOT / "docs" / "cellwork-debt-snowball" / "marketplace-eligibility.md"
RESEARCH = ROOT / "docs" / "cellwork-debt-snowball" / "listing-research.md"
PLAN = ROOT / "docs" / "cellwork-debt-snowball" / "launch-plan.md"
STARTER = ROOT / "cellwork-debt-snowball" / "cellwork-debt-snowball-starter-5-creditor.xlsx"
CHECKOUT = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
CHECKED_ON = "2026-12-21"


class TestCellworkDebtSnowballResearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["fileAudit"]
        cls.destinations = {d["store"]: d for d in cls.stats["destinations"]}

    def test_identity_price_and_bundle_math(self):
        self.assertEqual(self.stats["slug"], "cellwork-debt-snowball-suite")
        self.assertEqual(self.stats["priceUsd"], 29)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], CHECKOUT)
        self.assertEqual(self.stats["gumroadProductId"], "eBZ100VgyVHTjkLcBioP_w==")
        self.assertEqual(self.stats["formats"], ["Excel (.xlsx)", "Google Sheets", "PDF"])
        self.assertEqual(self.stats["languages"], ["English", "German"])
        self.assertEqual(self.stats["guaranteeDays"], 60)
        self.assertEqual(self.stats["tabs"], 12)
        self.assertEqual(self.stats["debtAccounts"], 25)
        self.assertEqual(self.stats["scheduleMonths"], 36)
        self.assertEqual(self.stats["printablePdfPages"], 100)
        bundle = self.stats["bundle"]
        self.assertEqual(bundle["priceUsd"], 79)
        self.assertEqual(bundle["separatePriceUsd"], 97)
        self.assertEqual(bundle["separatePriceUsd"] - bundle["priceUsd"], bundle["savingUsd"])
        self.assertEqual(bundle["savingUsd"], 18)

    def test_live_file_audit_and_tabs(self):
        self.assertEqual(self.audit["checkedOn"], CHECKED_ON)
        self.assertEqual(self.audit["status"], "pass")
        self.assertEqual(self.audit["fileName"], "cellwork-debt-snowball-suite.zip")
        self.assertEqual(self.audit["sizeBytes"], 232939)
        self.assertEqual(
            self.audit["sha256"],
            "dfe0804ebae2e6ba0b6062aedd88401648aaa3f27a60221b946df125c8bddbc8",
        )
        self.assertEqual(len(self.audit["sha256"]), 64)
        self.assertEqual(self.audit["zipEntries"], 36)
        self.assertEqual(self.audit["manifests"], 2)
        self.assertEqual(self.audit["manifestArtifactsVerified"], 34)
        self.assertEqual(self.audit["manifestArtifactMismatches"], 0)
        self.assertEqual(self.audit["xlsxFiles"], 4)
        self.assertEqual(self.audit["uniqueWorkbooks"], 2)
        self.assertTrue(self.audit["excelEqualsGoogleSheetsFiles"])
        self.assertEqual(self.audit["tabsPerEdition"], 12)
        self.assertEqual(self.audit["formulaCountsByLocale"], {"en": 406, "de": 406})
        self.assertEqual(self.stats["tabs"], self.audit["tabsPerEdition"])
        self.assertEqual(self.audit["csvFiles"], 24)
        self.assertEqual(self.audit["pdfFiles"], 2)
        self.assertEqual(self.audit["pdfPagesEach"], 100)
        self.assertEqual(self.audit["macrosFound"], 0)
        self.assertEqual(self.audit["externalLinksFound"], 0)
        self.assertTrue(self.audit["englishAndGermanPresent"])

    def test_rights_and_existing_placements(self):
        rights = self.stats["rights"]
        self.assertFalse(rights["thirdPartyAssets"])
        self.assertFalse(rights["buyerLicenseFileInZip"])
        self.assertTrue(rights["buyerLicenseStatedInPdfCover"])
        self.assertFalse(rights["buyerLicenseStatedOnGumroad"])
        self.assertTrue(rights["gumroadNonExclusive"])
        self.assertIn("license", rights["gap"].lower())
        placements = self.stats["existingPlacements"]
        self.assertGreaterEqual(len(placements), 10)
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
        self.assertEqual(self.destinations["Amazon KDP"]["status"], "reject_wrong_format")
        self.assertEqual(self.destinations["Gumroad (existing placement)"]["status"], "existing_live")
        self.assertIn("ben must open", self.destinations["Etsy"]["blocker"].lower())
        self.assertIn("$0.20", self.destinations["Etsy"]["fees"])
        self.assertIn("2.7% + $0.30", self.destinations["Whop"]["fees"])
        self.assertIn("50", self.destinations["Payhip"]["buyerDiscovery"])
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

    def test_repo_starter_matches_live_sha_and_listing(self):
        data = STARTER.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.audit["starterWorkbook"]["sha256"])
        self.assertEqual(len(data), self.audit["starterWorkbook"]["sizeBytes"])
        self.assertTrue(self.audit["starterWorkbook"]["liveMatchesRepo"])
        twin = (ROOT / "books" / "cellwork-debt-snowball-suite.md").read_text(encoding="utf-8")
        self.assertIn("$29", twin)
        self.assertIn("one-time", twin.lower())
        self.assertIn("English and German", twin)
        self.assertIn("12 linked", twin)
        self.assertIn("up to 25 debts", twin)

    def test_eligibility_doc_records_all_destinations_and_no_actions(self):
        text = ELIGIBILITY.read_text(encoding="utf-8")
        for phrase in (
            "Research only",
            "232,939",
            "dfe0804ebae2e6ba0b6062aedd88401648aaa3f27a60221b946df125c8bddbc8",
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
        self.assertGreaterEqual(len(rivals), 3)
        gumroad_rivals = [line for line in rivals if "gumroad.com" in line]
        self.assertGreaterEqual(len(gumroad_rivals), 3)
        self.assertIn("## Feature baseline", record)
        self.assertIn("## AI search (GEO/AEO)", record)
        self.assertRegex(plan, r"\b20\d\d-\d\d-\d\d\b")
        self.assertGreaterEqual(sum(1 for line in plan.splitlines() if line.startswith("## Day")), 3)
        self.assertIn("## Measure", plan)
        for text in (record, plan):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
