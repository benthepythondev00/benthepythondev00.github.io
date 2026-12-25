import hashlib
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "fmcsa-freight-broker-intake-pack-crosslist.json"
ELIGIBILITY_DOC = ROOT / "docs" / "fmcsa-freight-broker-intake-pack" / "marketplace-eligibility.md"
LISTING_RESEARCH_DOC = ROOT / "docs" / "fmcsa-freight-broker-intake-pack" / "listing-research.md"
LAUNCH_PLAN_DOC = ROOT / "docs" / "fmcsa-freight-broker-intake-pack" / "launch-plan.md"
CANONICAL_ZIP = ROOT / "products" / "fmcsa-freight-broker-intake-pack" / "files" / "fmcsa-freight-broker-intake-pack.zip"


class FmcsaCrossListResearchTest(unittest.TestCase):
    def setUp(self):
        self.cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        self.doc = ELIGIBILITY_DOC.read_text(encoding="utf-8")
        self.research = LISTING_RESEARCH_DOC.read_text(encoding="utf-8")
        self.plan = LAUNCH_PLAN_DOC.read_text(encoding="utf-8")

    def test_canonical_zip_matches_config_hash_size_and_entries(self):
        blob = CANONICAL_ZIP.read_bytes()
        self.assertEqual(len(blob), self.cfg["product"]["canonical_zip_bytes"])
        self.assertEqual(hashlib.sha256(blob).hexdigest(), self.cfg["product"]["canonical_zip_sha256"])
        with zipfile.ZipFile(CANONICAL_ZIP) as zf:
            self.assertEqual(sorted(zf.namelist()), sorted(self.cfg["product"]["zip_entries"]))

    def test_research_only_invariants_hold(self):
        self.assertEqual(self.cfg["scope"], "research_only")
        lc = self.cfg["lifecycle"]
        self.assertFalse(lc["staged"])
        self.assertFalse(lc["submitted"])
        self.assertFalse(lc["verified_public"])
        self.assertEqual(lc["new_spend_usd"], 0.0)
        self.assertIsNone(lc["public_buyer_url"])

    def test_every_destination_has_required_fields_and_sources(self):
        dests = self.cfg["destinations"]
        ids = {d["id"] for d in dests}
        for required in (
            "n8n_workflows",
            "whop",
            "listingrail_packs",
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

    def test_docs_cover_required_sections_and_whop_stub_finding(self):
        self.assertIn(self.cfg["product"]["canonical_zip_sha256"], self.doc)
        self.assertIn("prod_vvohedvUuLjK6", self.doc)
        for heading in (
            "## 1. Product verification",
            "## 2. Destination-by-destination eligibility matrix",
            "## 3. Beat the leader",
            "## 4. Separate lifecycle & outcome status",
            "## 5. Official sources checked",
        ):
            self.assertIn(heading, self.doc)
        for heading in ("## Search terms", "## Rivals", "## Applied", "## Feature baseline", "## AI search (GEO/AEO)"):
            self.assertIn(heading, self.research)
        for heading in ("## Day 1", "## Day 2-3", "## Day 4-7", "## Measure"):
            self.assertIn(heading, self.plan)


if __name__ == "__main__":
    unittest.main()
