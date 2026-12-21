"""Research record checks for Cellwork Wedding Budget & Planning Suite (research only)."""
from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATS = ROOT / "config" / "cellwork-wedding-suite.json"
ELIGIBILITY = ROOT / "docs" / "cellwork-wedding" / "marketplace-eligibility.md"
RESEARCH = ROOT / "docs" / "cellwork-wedding" / "listing-research.md"
PLAN = ROOT / "docs" / "cellwork-wedding" / "launch-plan.md"
CHECKOUT = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
CHECKED_ON = "2026-12-21"


class TestCellworkWeddingResearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats = json.loads(STATS.read_text(encoding="utf-8"))
        cls.audit = cls.stats["fileAudit"]
        cls.destinations = {d["store"]: d for d in cls.stats["destinations"]}

    def test_identity_price_and_bundle_math(self):
        self.assertEqual(self.stats["schemaVersion"], "1.0")
        self.assertEqual(self.stats["source"], "books")
        self.assertEqual(self.stats["slug"], "cellwork-wedding-suite")
        self.assertEqual(self.stats["priceUsd"], 39)
        self.assertEqual(self.stats["currency"], "USD")
        self.assertEqual(self.stats["checkoutUrl"], CHECKOUT)
        self.assertEqual(self.stats["gumroadProductId"], "65w8VoIqle6-zyDntX0gGA==")
        self.assertEqual(self.stats["gumroadPermalink"], "cellwork-wedding-suite")
        self.assertEqual(self.stats["formats"], ["Excel (.xlsx)", "Google Sheets", "PDF"])
        self.assertEqual(self.stats["languages"], ["English", "German"])
        self.assertEqual(self.stats["guaranteeDays"], 60)
        self.assertEqual(self.stats["tabs"], 14)
        self.assertEqual(len(self.stats["tabsEnglish"]), 14)
        self.assertEqual(self.stats["formulasPerEdition"], 225)
        self.assertEqual(self.stats["printablePdfPages"], 100)
        self.assertEqual(self.stats["pdfFiles"], 2)
        bundle = self.stats["bundle"]
        self.assertEqual(bundle["priceUsd"], 79)
        self.assertEqual(bundle["separatePriceUsd"], 97)
        self.assertEqual(bundle["separatePriceUsd"] - bundle["priceUsd"], bundle["savingUsd"])
        self.assertEqual(bundle["savingUsd"], 18)

    def test_live_file_audit_and_tabs(self):
        self.assertEqual(self.audit["checkedOn"], CHECKED_ON)
        self.assertEqual(self.audit["status"], "pass")
        self.assertEqual(self.audit["fileName"], "cellwork-wedding-suite.zip")
        self.assertEqual(self.audit["sizeBytes"], 250853)
        self.assertEqual(
            self.audit["sha256"],
            "e0c39b6ecaa41fe941ae3cdbda9d6c81e76d5dbc8bc7ad1cdb3681bd21c20f92",
        )
        self.assertEqual(len(self.audit["sha256"]), 64)
        self.assertEqual(self.audit["zipEntries"], 40)
        self.assertEqual(self.audit["manifests"], 2)
        self.assertEqual(self.audit["manifestArtifactsVerified"], 38)
        self.assertEqual(self.audit["manifestArtifactMismatches"], 0)
        self.assertEqual(self.audit["xlsxFiles"], 4)
        self.assertEqual(self.audit["uniqueWorkbooks"], 2)
        self.assertTrue(self.audit["excelEqualsGoogleSheetsFiles"])
        self.assertEqual(self.audit["tabsPerEdition"], 14)
        self.assertEqual(self.audit["formulaCountsByLocale"], {"en": 225, "de": 225})
        self.assertEqual(self.stats["tabs"], self.audit["tabsPerEdition"])
        self.assertEqual(self.stats["formulasPerEdition"], self.audit["formulasPerEdition"])
        self.assertEqual(self.audit["errorCells"], 0)
        self.assertEqual(self.audit["csvFiles"], 28)
        self.assertEqual(self.audit["pdfFiles"], 2)
        self.assertEqual(self.audit["pdfPagesEach"], 100)
        self.assertEqual(self.audit["pdfPageSize"], "A4 (595.276 x 841.89 pts)")
        self.assertEqual(self.audit["pdfEmbeddedImages"], 0)
        self.assertEqual(self.audit["pdfMetadataCreator"], "Cellwork Deterministic Bundle Generator")
        self.assertEqual(self.audit["macrosFound"], 0)
        self.assertEqual(self.audit["externalLinksFound"], 0)
        self.assertTrue(self.audit["englishAndGermanPresent"])

    def test_rights_and_existing_placements(self):
        rights = self.stats["rights"]
        self.assertFalse(rights["thirdPartyAssets"])
        self.assertFalse(rights["buyerLicenseFileInZip"])
        self.assertTrue(rights["buyerLicenseStatedInPdfCover"])
        self.assertIn("Personal & Single-Business Use", rights["buyerLicensePdfCoverText"])
        self.assertFalse(rights["buyerLicenseStatedOnGumroad"])
        self.assertFalse(rights["notAdviceDisclaimerInZip"])
        self.assertFalse(rights["notAdviceDisclaimerOnGumroad"])
        self.assertTrue(rights["gumroadNonExclusive"])
        self.assertIn("license", rights["gap"].lower())
        placements = self.stats["existingPlacements"]
        self.assertGreaterEqual(len(placements), 10)
        for item in placements:
            self.assertTrue(item["url"].startswith("https://"))
            self.assertEqual(item["status"], 200)
        missing = {m["name"]: m for m in self.stats["missingPlacements"]}
        self.assertEqual(missing["Listingrail SSR buyer page for wedding suite"]["status"], 404)
        self.assertEqual(missing["Owned GitHub Pages landing page"]["status"], 404)
        self.assertEqual(missing["Whop product"]["status"], "absent")
        self.assertEqual(missing["Etsy listing or draft"]["status"], "absent")
        self.assertIsNone(self.stats["buyerGuideUrl"])

    def test_destination_matrix_and_recommendation(self):
        self.assertEqual(self.stats["destinationRanking"], ["Whop", "Etsy", "Payhip", "Ko-fi"])
        self.assertEqual(self.destinations["Whop"]["status"], "eligible_now")
        self.assertEqual(self.destinations["Etsy"]["status"], "eligible_blocked_onboarding_oauth_and_fee")
        self.assertEqual(self.destinations["Payhip"]["status"], "eligible_blocked_account_signup")
        self.assertEqual(self.destinations["Ko-fi"]["status"], "eligible_low_priority_blocked_account")
        self.assertEqual(self.destinations["Creative Fabrica"]["status"], "reject_subscription_only")
        self.assertEqual(self.destinations["Creative Market"]["status"], "reject_low_fit")
        self.assertEqual(self.destinations["Lemon Squeezy"]["status"], "reject_sunsetting")
        self.assertEqual(self.destinations["Amazon KDP"]["status"], "reject_wrong_format")
        self.assertEqual(self.destinations["Gumroad (existing placement)"]["status"], "existing_live")
        self.assertIn("HeatLovede", self.destinations["Etsy"]["blocker"])
        self.assertIn("onboarding", self.destinations["Etsy"]["blocker"].lower())
        self.assertIn("$0.20", self.destinations["Etsy"]["fees"])
        self.assertIn("6.5%", self.destinations["Etsy"]["fees"])
        self.assertIn("4% + EUR 0.30", self.destinations["Etsy"]["fees"])
        self.assertIn("2.7% + $0.30", self.destinations["Whop"]["fees"])
        self.assertIn("50", self.destinations["Payhip"]["buyerDiscovery"])
        self.assertIn("subscription-only", self.destinations["Creative Fabrica"]["verdict"].lower())
        self.assertIn("Research only", self.stats["researchNotes"])
        self.assertIn("404", self.stats["researchNotes"])
        self.assertEqual(self.stats["manifestFieldsMissing"], ["storeIds", "testCommand", "deployCommand"])

    def test_competitors_and_voice_are_real_and_complete(self):
        rivals = self.stats["competitorResearch"]
        self.assertGreaterEqual(len(rivals), 6)
        urls = [r["url"] for r in rivals]
        self.assertEqual(len(urls), len(set(urls)))
        gumroad_rivals = [r for r in rivals if "gumroad.com" in r["url"]]
        self.assertGreaterEqual(len(gumroad_rivals), 3)
        for rival in rivals:
            for field in ("name", "url", "price", "users", "rating", "complaints", "readOn"):
                self.assertTrue(str(rival.get(field) or "").strip(), (rival.get("name"), field))
            self.assertTrue(rival["url"].startswith("https://"))
            self.assertEqual(rival["readOn"], CHECKED_ON)
        quotes = self.stats["voiceQuotes"]
        self.assertGreaterEqual(len(quotes), 2)
        for quote in quotes:
            self.assertTrue(quote["text"] and quote["url"].startswith("https://"))

    def test_cover_and_books_twin_match_live_assets(self):
        cover = ROOT / "covers" / "cellwork-wedding-suite.png"
        manifest = json.loads((ROOT / "data" / "gumroad-covers" / "cellwork-wedding-suite.json").read_text(encoding="utf-8"))
        data = cover.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), manifest["sha256"])
        self.assertEqual(len(data), manifest["bytes"])
        self.assertEqual(manifest["width"], 1280)
        self.assertEqual(manifest["height"], 720)
        twin = (ROOT / "books" / "cellwork-wedding-suite.md").read_text(encoding="utf-8")
        self.assertIn("$39", twin)
        self.assertIn("one-time", twin.lower())
        self.assertIn("14 linked", twin)
        self.assertIn("100-page", twin)
        self.assertIn("English and German", twin)
        self.assertIn("60 days", twin)
        self.assertIn("Wedding", twin)

    def test_eligibility_doc_records_all_destinations_and_no_actions(self):
        text = ELIGIBILITY.read_text(encoding="utf-8")
        for phrase in (
            "Research only",
            "250,853",
            "e0c39b6ecaa41fe941ae3cdbda9d6c81e76d5dbc8bc7ad1cdb3681bd21c20f92",
            "Whop",
            "Etsy",
            "Payhip",
            "Ko-fi",
            "Creative Fabrica",
            "Creative Market",
            "Lemon Squeezy",
            "Amazon KDP",
            "HeatLovede",
            "$0.20",
            "2.7% + $0.30",
            "subscription-only",
            "Listingrail wedding buyer page",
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
        self.assertIn("## Rivals", record)
        self.assertIn("## Applied", record)
        self.assertIn("## Feature baseline", record)
        self.assertIn("## AI search (GEO/AEO)", record)
        self.assertIn("## Rank after live", record)
        self.assertIn("not found", record)
        rivals = [line for line in record.splitlines() if line.strip().startswith("- [")]
        self.assertGreaterEqual(len(rivals), 3)
        gumroad_rivals = [line for line in rivals if "gumroad.com" in line]
        self.assertGreaterEqual(len(gumroad_rivals), 3)
        self.assertRegex(plan, r"\b20\d\d-\d\d-\d\d\b")
        self.assertGreaterEqual(sum(1 for line in plan.splitlines() if line.startswith("## Day")), 3)
        self.assertIn("## Measure", plan)
        for text in (record, plan):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
