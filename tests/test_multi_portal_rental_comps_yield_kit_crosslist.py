import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "multi-portal-rental-comps-yield-kit-crosslist.json"
ELIGIBILITY_DOC = ROOT / "docs" / "multi-portal-rental-comps-yield-kit" / "marketplace-eligibility.md"
LAUNCH_PLAN_DOC = ROOT / "docs" / "multi-portal-rental-comps-yield-kit" / "launch-plan.md"


class MultiPortalRentalCompsCrossListResearchTest(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        self.doc = ELIGIBILITY_DOC.read_text(encoding="utf-8")
        self.plan = LAUNCH_PLAN_DOC.read_text(encoding="utf-8")

    def test_research_only_invariants_hold(self):
        self.assertEqual(self.cfg["scope"], "research_only")
        lc = self.cfg["lifecycle"]
        self.assertFalse(lc["staged"])
        self.assertFalse(lc["submitted"])
        self.assertFalse(lc["verified_public"])
        self.assertEqual(lc["new_spend_usd"], 0.0)
        self.assertIsNone(lc["public_buyer_url"])
        self.assertTrue(self.cfg["product"]["do_not_package_legacy_zip"])

    def test_verified_product_and_whop_duplicate_recorded(self):
        prod = self.cfg["product"]
        self.assertEqual(prod["gumroad_product_id"], "GJNY1p4cg_bNvk79ic0a2A==")
        self.assertEqual(prod["working_zip_bytes"], 7163)
        self.assertEqual(prod["legacy_placeholder_zip_bytes"], 8263)
        self.assertEqual(prod["verified_builtin_flags"], 2)
        self.assertEqual(prod["verified_full_csv_flags"], 325)
        whop = next(d for d in self.cfg["destinations"] if d["id"] == "whop")
        self.assertEqual(whop["status"], "already_listed_needs_enrichment")

    def test_every_destination_has_required_fields_and_sources(self):
        dests = self.cfg["destinations"]
        ids = {d["id"] for d in dests}
        for required in ("n8n_workflows", "whop", "listingrail_packs", "etsy", "notion_marketplace", "payhip", "lemonsqueezy"):
            self.assertIn(required, ids)
        for d in dests:
            for key in ("id", "name", "status", "discovery_type", "fees", "eligibility", "blockers", "next_safe_action", "sources"):
                self.assertIn(key, d, f"{d.get('id')} missing {key}")
            self.assertTrue(d["sources"], f"{d['id']} must cite at least one source")
            for url in d["sources"]:
                self.assertTrue(url.startswith("https://"), f"{d['id']} invalid source URL: {url}")

    def test_docs_cover_required_sections_and_zip_hashes(self):
        self.assertIn(self.cfg["product"]["working_zip_sha256"], self.doc)
        self.assertIn(self.cfg["product"]["legacy_placeholder_zip_sha256"], self.doc)
        self.assertIn("prod_hMcUmMNG1eE41", self.doc)
        for heading in (
            "## 1. Product verification",
            "## 2. Destination-by-destination eligibility matrix",
            "## 3. Beat the leader",
            "## 4. Separate lifecycle & outcome status",
            "## 5. Official sources checked",
        ):
            self.assertIn(heading, self.doc)
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, self.plan)


if __name__ == "__main__":
    unittest.main()
