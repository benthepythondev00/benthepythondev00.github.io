import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "saas-churn-renewal-ops-pack-crosslist.json"
ELIGIBILITY_DOC = ROOT / "docs" / "saas-churn-renewal-ops-pack" / "marketplace-eligibility.md"
LISTING_RESEARCH_DOC = ROOT / "docs" / "saas-churn-renewal-ops-pack" / "listing-research.md"
LAUNCH_PLAN_DOC = ROOT / "docs" / "saas-churn-renewal-ops-pack" / "launch-plan.md"


class SaasChurnRenewalCrossListResearchTest(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        self.doc = ELIGIBILITY_DOC.read_text(encoding="utf-8")
        self.listing = LISTING_RESEARCH_DOC.read_text(encoding="utf-8")
        self.plan = LAUNCH_PLAN_DOC.read_text(encoding="utf-8")

    def test_research_only_invariants_hold(self):
        self.assertEqual(self.cfg["scope"], "research_only")
        lc = self.cfg["lifecycle"]
        self.assertFalse(lc["staged"])
        self.assertFalse(lc["submitted"])
        self.assertFalse(lc["verified_public"])
        self.assertEqual(lc["new_spend_usd"], 0.0)
        self.assertIsNone(lc["public_buyer_url"])
        self.assertTrue(self.cfg["product"]["do_not_package_superseded_zip"])
        self.assertEqual(
            self.cfg["product"]["missing_manifest_fields"],
            ["storeIds", "testCommand", "deployCommand"],
        )

    def test_whop_existing_placement_recorded_to_prevent_duplicate(self):
        whop = next(d for d in self.cfg["destinations"] if d["id"] == "whop")
        self.assertEqual(whop["status"], "already_listed_needs_enrichment")
        self.assertIn("prod_lxNOvaZLkSXCZ", whop["eligibility"])
        placements = {p["surface"]: p for p in self.cfg["existing_placements"]}
        self.assertTrue(placements["Whop product"]["live"])
        self.assertEqual(placements["Whop product"]["external_id"], "prod_lxNOvaZLkSXCZ")

    def test_every_destination_has_required_fields_and_sources(self):
        dests = self.cfg["destinations"]
        ids = {d["id"] for d in dests}
        for required in (
            "n8n_workflows",
            "listingrail_packs",
            "skills_sh",
            "whop",
            "etsy",
            "notion_marketplace",
            "payhip",
            "lemonsqueezy",
        ):
            self.assertIn(required, ids)
        for d in dests:
            for key in (
                "id",
                "name",
                "status",
                "discovery_type",
                "fees",
                "eligibility",
                "blockers",
                "next_safe_action",
                "sources",
            ):
                self.assertIn(key, d, f"{d.get('id')} missing {key}")
            self.assertTrue(d["sources"], f"{d['id']} must cite at least one source")
            for url in d["sources"]:
                self.assertTrue(url.startswith("https://"), f"{d['id']} invalid source URL: {url}")

    def test_docs_cover_required_sections_and_verified_hashes(self):
        self.assertIn(self.cfg["product"]["primary_zip_sha256"], self.doc)
        self.assertIn(self.cfg["product"]["superseded_zip_sha256"], self.doc)
        for heading in (
            "## 1. Product verification",
            "## 2. Destination-by-destination eligibility matrix",
            "## 3. Beat the leader",
            "## 4. Separate lifecycle & outcome status",
            "## 5. Official sources checked",
        ):
            self.assertIn(heading, self.doc)
        for heading in (
            "## Search terms",
            "## Rivals",
            "## Applied",
            "## Feature baseline",
            "## AI search (GEO/AEO)",
            "## Rank after live",
        ):
            self.assertIn(heading, self.listing)
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, self.plan)


if __name__ == "__main__":
    unittest.main()
