"""Unit tests for the US Build-to-Rent (BTR) Community Concession & Lease-Up Tracker (/btr-tracker/)."""
import csv
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import btr_tracker_lib as B  # noqa: E402
import build_btr_tracker as BB  # noqa: E402
import fetch_btr_tracker as FB  # noqa: E402

CONFIG_PATH = ROOT / "config" / "btr_communities.json"
DATA_PATH = ROOT / "data" / "btr-tracker" / "latest.json"
SAMPLES_DIR = ROOT / "data" / "btr-tracker" / "samples"
OUT_DIR = ROOT / "btr-tracker"
SITEMAP_PATH = ROOT / "sitemap-btr-tracker.xml"


def _sample_reg(cid: str, metro: str = "phoenix-az", op: str = "Yardly", fmt: str = "Detached Cottage"):
    return {
        "community_id": cid,
        "metro_slug": metro,
        "name": f"{op} Test {cid}",
        "operator_brand": op,
        "property_format": fmt,
        "submarket": "West Valley",
        "city": "Goodyear",
        "state": "AZ",
        "zip": "85338",
        "apartments_url": f"https://www.apartments.com/yardly-test-{cid}-goodyear-az/{cid}/",
        "operator_url": "",
        "verified_on": "2026-12-17",
    }


def _sample_raw(cid: str, rent3: int = 2400, specials=None):
    return {
        "listingId": cid,
        "name": f"Yardly Test {cid}",
        "city": "Goodyear",
        "state": "AZ",
        "zip": "85338",
        "rentMin": rent3 - 300,
        "bedsMin": 2,
        "bedsMax": 3,
        "sqftMin": 1150,
        "phone": "(602) 555-0199",
        "email": "leasing@example.com",
        "description": "Call Jane Doe at 602-555-0199 or jane@example.com for details",
        "moveInSpecials": specials if specials is not None else ["Up to 8 Weeks Free Base Rent! Call 602-555-0199"],
        "url": f"https://www.apartments.com/yardly-test-{cid}-goodyear-az/{cid}/",
        "floorPlans": [
            {"name": "2BR Cottage", "beds": 2, "rentMin": rent3 - 300, "sqftMin": 1150},
            {"name": "3BR Cottage", "beds": 3, "rentMin": rent3, "sqftMin": 1450},
            {"name": "4BR Cottage", "beds": 4, "rentMin": rent3 + 400, "sqftMin": 1820},
        ],
    }


class TestBtrSanitizationAndParsing(unittest.TestCase):
    def test_pii_and_raw_blobs_stripped(self):
        reg = _sample_reg("abc1234")
        raw = _sample_raw("abc1234")
        cleaned = B.clean_btr_listing(raw, reg)
        self.assertIsNotNone(cleaned)
        blob = json.dumps(cleaned)
        self.assertNotIn("602-555-0199", blob)
        self.assertNotIn("555-0199", blob)
        self.assertNotIn("leasing@example.com", blob)
        self.assertNotIn("Jane Doe", blob)
        self.assertNotIn("phone", cleaned)
        self.assertNotIn("description", cleaned)
        self.assertTrue(cleaned["concession"]["verified"])
        self.assertEqual(cleaned["concession"]["free_weeks"], 8.0)

    def test_strict_registry_matching_excludes_unregistered_listings(self):
        regs = [_sample_reg("reg0001"), _sample_reg("reg0002")]
        raws = [_sample_raw("reg0001"), _sample_raw("stray999"), _sample_raw("reg0002")]
        matched = FB.match_registered_communities(raws, regs)
        self.assertEqual([c["community_id"] for c in matched], ["reg0001", "reg0002"])

    def test_week1_locks_diffs_and_week2_computes_streaks_and_events(self):
        regs = [_sample_reg(f"c{i:04d}") for i in range(1, 5)]
        # Week 1: c0001=4wk, c0002=6wk, c0003=none, c0004=4wk
        w1_comms = [
            B.clean_btr_listing(_sample_raw("c0001", specials=["4 weeks free"]), regs[0]),
            B.clean_btr_listing(_sample_raw("c0002", specials=["6 weeks free"]), regs[1]),
            B.clean_btr_listing(_sample_raw("c0003", specials=[]), regs[2]),
            B.clean_btr_listing(_sample_raw("c0004", specials=["4 weeks free"]), regs[3]),
        ]
        tr1, diffs1 = B.compute_weekly_tracking("2026-12-14", w1_comms, {})
        self.assertFalse(diffs1["unlocked"])
        self.assertIsNone(diffs1["increased_special"])
        self.assertEqual(tr1["c0001"]["consecutive_weeks_in_concession"], 1)
        self.assertEqual(tr1["c0003"]["consecutive_weeks_in_concession"], 0)
        hist_w1 = B.history_record(w1_comms)

        # Week 2: c0001 increases to 8wk, c0002 drops special, c0003 starts 6wk (new_lease_up), c0004 stays 4wk
        w2_comms = [
            B.clean_btr_listing(_sample_raw("c0001", specials=["8 weeks free"]), regs[0]),
            B.clean_btr_listing(_sample_raw("c0002", specials=[]), regs[1]),
            B.clean_btr_listing(_sample_raw("c0003", specials=["6 weeks free"]), regs[2]),
            B.clean_btr_listing(_sample_raw("c0004", specials=["4 weeks free"]), regs[3]),
        ]
        tr2, diffs2 = B.compute_weekly_tracking("2026-12-21", w2_comms, {"2026-12-14": hist_w1})
        self.assertTrue(diffs2["unlocked"])
        self.assertEqual(diffs2["increased_special"], 1)
        self.assertEqual(diffs2["dropped_special"], 1)
        self.assertEqual(diffs2["new_lease_up"], 1)
        self.assertEqual(tr2["c0001"]["consecutive_weeks_in_concession"], 2)
        self.assertEqual(tr2["c0001"]["diff_status"], "increased_special")
        self.assertEqual(tr2["c0002"]["consecutive_weeks_in_concession"], 0)
        self.assertEqual(tr2["c0002"]["diff_status"], "dropped_special")
        self.assertEqual(tr2["c0003"]["consecutive_weeks_in_concession"], 1)
        self.assertEqual(tr2["c0003"]["diff_status"], "new_lease_up")
        self.assertEqual(tr2["c0004"]["consecutive_weeks_in_concession"], 2)
        self.assertEqual(tr2["c0004"]["diff_status"], "unchanged")


class TestRegistryAndBuiltArtifacts(unittest.TestCase):
    def test_registry_has_150_to_250_verified_communities_across_5_metros(self):
        reg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(len(reg["metros"]), 5)
        slugs = {m["slug"] for m in reg["metros"]}
        self.assertEqual(slugs, {"phoenix-az", "dallas-tx", "atlanta-ga", "charlotte-nc", "tampa-fl"})
        total = len(reg["communities"])
        self.assertTrue(150 <= total <= 250, f"expected 150-250 communities, got {total}")
        counts = {}
        seen_ids = set()
        for c in reg["communities"]:
            self.assertNotIn(c["community_id"], seen_ids)
            seen_ids.add(c["community_id"])
            self.assertTrue(c["apartments_url"].startswith("https://www.apartments.com/"))
            self.assertIn(c["property_format"], B.VALID_FORMATS)
            self.assertTrue(c["operator_brand"])
            self.assertTrue(c["submarket"])
            counts[c["metro_slug"]] = counts.get(c["metro_slug"], 0) + 1
        for s in slugs:
            self.assertGreaterEqual(counts.get(s, 0), 30, f"{s} has <30 verified communities")

    def test_live_snapshot_and_25_row_csvs_are_clean_and_complete(self):
        snap = BB.load_snapshot(DATA_PATH)
        self.assertEqual(len(snap["metros"]), 5)
        for m in snap["metros"]:
            self.assertGreaterEqual(m["n_communities"], 30)
            self.assertEqual(len(m["sample_rows"]), 25)
            csv_file = SAMPLES_DIR / f"{m['slug']}.csv"
            self.assertTrue(csv_file.is_file(), f"missing {csv_file}")
            raw_csv = csv_file.read_text(encoding="utf-8")
            self.assertIsNone(B.CONTACT_RE.search(raw_csv), f"PII leak in {csv_file}")
            rows = list(csv.DictReader(io.StringIO(raw_csv)))
            self.assertEqual(len(rows), 25)
            self.assertNotIn("phone", rows[0])
            self.assertNotIn("email", rows[0])
            self.assertNotIn("raw", rows[0])
            self.assertEqual(rows[0]["snapshot_date"], snap["snapshot_date"])

    def test_rendered_pages_pass_pseo_audit_and_geo_word_count_and_schemas(self):
        snap = BB.load_snapshot(DATA_PATH)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "btr-tracker"
            sm = Path(td) / "sitemap-btr-tracker.xml"
            written, report = BB.build(snap, out, sitemap_path=sm, strict_audit=True, indexable=True)
            self.assertEqual(len(written), 6)
            for u, probs in report.items():
                self.assertEqual(probs, [], f"pseo.audit() failed for {u}: {probs}")
            self.assertTrue(sm.is_file())
            sm_txt = sm.read_text(encoding="utf-8")
            self.assertEqual(sm_txt.count("<loc>"), 6)

        # Verify committed HTML files match and have GTM, comparison rivals, DSCR calc, and Dataset/FAQPage/BreadcrumbList JSON-LD
        hub_html = (OUT_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", hub_html)
        self.assertIn("Yardi Matrix SFR/BTR", hub_html)
        self.assertIn("Zonda Enterprise BTR", hub_html)
        self.assertIn("HelloData", hub_html)
        self.assertIn("RentCast", hub_html)
        self.assertIn('data-btr-dscr', hub_html)
        self.assertIn('"@type":"Dataset"', hub_html)
        self.assertIn('"@type":"FAQPage"', hub_html)
        self.assertIn('"@type":"BreadcrumbList"', hub_html)
        self.assertIn("/feeds/?utm_source=btr_tracker", hub_html)
        self.assertIn("https://listingrail.com/pricing/?utm_source=btr_tracker", hub_html)
        self.assertIn("2 months free", hub_html)
        # Dead-host retirement guard (scripts/retire_stale_copies.py): noindex,follow on github.io, no dead-host sitemap
        self.assertIn('<meta name="robots" content="noindex,follow" />', hub_html)
        self.assertFalse(SITEMAP_PATH.exists())

        # Confirm GEO summary lengths are strictly 130-170 words
        self.assertTrue(130 <= BB.words(BB.hub_summary_text(snap)) <= 170)
        for m in snap["metros"]:
            wc = BB.words(BB.metro_summary_text(m, snap["snapshot_date"]))
            self.assertTrue(130 <= wc <= 170, f"{m['slug']} summary {wc} words")
            page_html = (OUT_DIR / m["slug"] / "index.html").read_text(encoding="utf-8")
            BB.check_page_pii(page_html)
            self.assertIn('<meta name="robots" content="noindex,follow" />', page_html)


if __name__ == "__main__":
    unittest.main()
