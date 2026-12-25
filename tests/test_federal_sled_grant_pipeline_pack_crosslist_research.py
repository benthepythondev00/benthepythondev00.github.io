"""Regression checks for the Federal & SLED grant pack cross-list research record."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC_DIR = ROOT / "docs" / "federal-sled-grant-pipeline-pack"
ELIGIBILITY = DOC_DIR / "marketplace-eligibility.md"
LISTING_RESEARCH = DOC_DIR / "listing-research.md"
LAUNCH_PLAN = DOC_DIR / "launch-plan.md"


class TestFederalSledGrantCrosslistResearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.eligibility = ELIGIBILITY.read_text(encoding="utf-8")
        cls.listing = LISTING_RESEARCH.read_text(encoding="utf-8")
        cls.launch = LAUNCH_PLAN.read_text(encoding="utf-8")

    def test_required_research_files_exist_and_no_packaging_dir(self):
        self.assertTrue(ELIGIBILITY.is_file())
        self.assertTrue(LISTING_RESEARCH.is_file())
        self.assertTrue(LAUNCH_PLAN.is_file())
        self.assertFalse((ROOT / "products" / "federal-sled-grant-pipeline-pack").exists())

    def test_verified_zip_hashes_and_execution_facts(self):
        self.assertIn("6,506", self.eligibility)
        self.assertIn("e11f4604858b776e3134ffe5bda555feec5fd62828d3fef0c37c2e5057729566", self.eligibility)
        self.assertIn("6,676", self.eligibility)
        self.assertIn("354c727d05281b5c63229f653252482d17d6f836c8f942f78f043aa4cc28de53", self.eligibility)
        self.assertIn("250", self.eligibility)
        self.assertIn("19/19", self.eligibility)
        self.assertIn("LICENSE", self.eligibility)
        self.assertIn("stickyNote", self.eligibility)

    def test_existing_placements_and_whop_duplicate_guard(self):
        self.assertIn("prod_WIBrEI30TdJq9", self.eligibility)
        self.assertIn("plan_FVl1MIIN3XzaT", self.eligibility)
        self.assertIn("experiences: []", self.eligibility)
        self.assertIn("Do NOT create a duplicate", self.eligibility)
        self.assertIn("HTTP 404", self.eligibility)

    def test_destination_verdicts_and_missing_manifest_fields(self):
        for token in (
            "Whop Marketplace",
            "n8n Creator Hub (Free Template)",
            "n8n Creator Hub (Paid Template)",
            "Notion Marketplace",
            "Etsy",
            "itch.io",
            "CodeCanyon",
            "Amazon KDP",
            "storeIds",
            "testCommand",
            "deployCommand",
        ):
            self.assertIn(token, self.eligibility)

    def test_listing_research_and_launch_plan_sections(self):
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)", "## Rank after live"):
            self.assertIn(heading, self.listing)
        for url in (
            "https://n8n.io/workflows/21571",
            "https://n8n.io/workflows/24611",
            "https://n8n.io/workflows/22385",
            "https://community.n8n.io/t/downloaded-an-n8n-template-and-it-doesnt-work-heres-the-systematic-fix/308640",
        ):
            self.assertIn(url, self.listing)
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, self.launch)

    def test_no_em_or_en_dashes(self):
        for text in (self.eligibility, self.listing, self.launch):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)


if __name__ == "__main__":
    unittest.main()
