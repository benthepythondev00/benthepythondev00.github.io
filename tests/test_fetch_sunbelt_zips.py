"""Unit tests for scripts/fetch_sunbelt_zips.py (offline, deterministic fixtures only)."""
from __future__ import annotations

import csv
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_sunbelt_zips as F  # noqa: E402
import rent_drops_lib as R  # noqa: E402


def raw_apt(pid: str, z: str, state: str = "NC", price: float = 1800, special: str | None = None,
            beds_list=(1, 2), title: str | None = None) -> dict:
    plans = [
        {"name": f"Plan {b}A", "beds": b, "rentMin": price + (b - 1) * 450, "sqftMin": 720 + (b - 1) * 320}
        for b in beds_list
    ]
    return {
        "id": pid,
        "title": title or f"Property {pid}",
        "city": "Charlotte",
        "region": state,
        "postal_code": z,
        "beds": 1,
        "price": price,
        "area": 720,
        "url": f"https://www.apartments.com/prop-{pid}/abc{pid}/",
        "agent_name": "Jane Leasing Agent",
        "agent_email": "leasing@example.com",
        "agent_phone": "704-555-0199",
        "raw": {
            "name": title or f"Property {pid}",
            "contactPhone": "704-555-0199",
            "contactEmail": "leasing@example.com",
            "moveInSpecials": [special] if special else [],
            "floorPlans": plans,
        },
    }


def parent_metro() -> dict:
    return {
        "slug": "charlotte-nc",
        "label": "Charlotte, NC",
        "city": "Charlotte",
        "state": "NC",
        "snapshot_date": "2026-12-04",
        "concessions": {"share_pct": 55.6, "median_free_weeks": 9.3},
        "rent_per_sqft_median": 1.95,
        "bedrooms": {
            "0": {"label": "Studio", "n": 40, "published": True, "headline_median": 1350.0, "net_effective_median": 1220.0},
            "1": {"label": "1BR", "n": 300, "published": True, "headline_median": 1609.0, "net_effective_median": 1419.56},
            "2": {"label": "2BR", "n": 240, "published": True, "headline_median": 2099.0, "net_effective_median": 1880.36},
            "3": {"label": "3BR", "n": 25, "published": True, "headline_median": 2600.0, "net_effective_median": 2400.0},
        },
    }


class TestExactZipFilter(unittest.TestCase):
    def test_drops_neighbor_zips_and_normalizes_zip4(self):
        rows = [
            raw_apt("a1", "28203"),
            raw_apt("a2", "28203-1234"),
            raw_apt("a3", "28209"),  # adjacent ZIP: must be dropped
            raw_apt("a4", "28204"),  # adjacent ZIP: must be dropped
            raw_apt("a5", "28203", state="SC"),  # wrong state: dropped by clean_apartments_property
        ]
        exact, stats = F.filter_exact_zip(rows, "28203", "NC")
        self.assertEqual([p["id"] for p in exact], ["a1", "a2"])
        self.assertEqual([p["zip"] for p in exact], ["28203", "28203"])
        self.assertEqual(stats["n_exact"], 2)
        self.assertEqual(stats["n_neighbor_dropped"], 2)
        self.assertEqual(stats["exact_purity_pct"], 50.0)
        self.assertEqual(stats["top_neighbor_zips_dropped"], {"28204": 1, "28209": 1})

    def test_dedupes_ids_and_scrubs_contact_pii(self):
        rows = [
            raw_apt("dup1", "28203", title="Call 704-555-0199 South End Lofts leasing@example.com",
                    special="Up to 8 weeks free! Call 704-555-0199"),
            raw_apt("dup1", "28203"),
        ]
        exact, _ = F.filter_exact_zip(rows, "28203", "NC")
        self.assertEqual(len(exact), 1)
        dumped = json.dumps(exact)
        self.assertNotIn("704-555-0199", dumped)
        self.assertNotIn("leasing@example.com", dumped)
        self.assertNotIn("Jane Leasing Agent", dumped)
        self.assertNotIn("contactPhone", dumped)


class TestClusterAndSummary(unittest.TestCase):
    def test_two_zip_cluster_dedupes_and_computes_spread_and_csv(self):
        z1_rows = [
            raw_apt(f"n{i}", "27609", price=1500, special="Up to 6 weeks free on select units" if i < 15 else "Ask about our specials!")
            for i in range(35)
        ]
        z2_rows = [
            raw_apt(f"c{i}", "27612", price=1700, special="1 month free" if i < 10 else None)
            for i in range(30)
        ]
        # Overlap one ID to verify cluster deduplication
        z2_rows.append(raw_apt("n0", "27612", price=1500))

        cfg = {
            "batch": 2,
            "metro_slug": "raleigh-nc",
            "city": "Raleigh",
            "state": "NC",
            "slug": "north-hills-27609-27612",
            "name": "North Hills / Crabtree",
            "zips": ["27609", "27612"],
            "cluster_reason": "Explicit 2-ZIP cluster clearing 60-property floor.",
        }
        pm = parent_metro()
        pm.update({"slug": "raleigh-nc", "label": "Raleigh, NC", "concessions": {"share_pct": 66.0, "median_free_weeks": 8.0}})

        rec, hist = F.summarize_submarket(cfg, [("27609", z1_rows), ("27612", z2_rows)], pm, "2026-12-06", {})
        self.assertTrue(rec["is_cluster"])
        self.assertEqual(rec["zip_display"], "27609 + 27612")
        self.assertEqual(rec["n_apartments_com"], 65)
        self.assertEqual(rec["exact_zip_filter"]["per_zip_counts"], {"27609": 35, "27612": 30})
        # Generic "Ask about our specials!" must NOT count as a verified concession
        self.assertEqual(rec["concessions"]["n_verified"], 25)
        self.assertAlmostEqual(rec["concessions"]["share_pct"], round(25 / 65 * 100, 1))
        # Spread vs metro 66.0%
        self.assertAlmostEqual(rec["metro_spread"]["concession_share_spread_pp"], round(rec["concessions"]["share_pct"] - 66.0, 1))
        # 1BR and 2BR published (65 >= 20), Studio/3BR held (0 < 20)
        self.assertTrue(rec["bedrooms"]["1"]["published"])
        self.assertTrue(rec["bedrooms"]["2"]["published"])
        self.assertFalse(rec["bedrooms"]["0"]["published"])
        self.assertFalse(rec["bedrooms"]["3"]["published"])
        # Rent cuts locked on Week 1
        self.assertFalse(rec["rent_cuts_30d"]["unlocked"])
        self.assertIsNone(rec["rent_cuts_30d"]["count"])
        # 25-row Excel-ready CSV check
        self.assertEqual(len(rec["sample_rows"]), 25)
        text = F.csv_text(rec["sample_rows"])
        reader = list(csv.DictReader(io.StringIO(text)))
        self.assertEqual(len(reader), 25)
        for col in ("zip", "property_name", "beds", "sqft", "asking_rent", "concession_text",
                    "free_weeks", "net_effective_rent", "rent_per_sqft", "snapshot_date"):
            self.assertIn(col, reader[0])
        self.assertNotIn("Ask about our specials", text)
        self.assertNotIn("leasing@example.com", text)
        self.assertNotIn("704-555-0199", text)
        self.assertEqual(len(hist["apartments-com"]), 65)

    def test_week4_rent_cuts_unlock(self):
        z_rows = [raw_apt(f"p{i}", "28203", price=1900 if i < 10 else 2000) for i in range(62)]
        cfg = {
            "batch": 2, "metro_slug": "charlotte-nc", "city": "Charlotte", "state": "NC",
            "slug": "28203-south-end", "name": "South End", "zips": ["28203"],
        }
        prior = {
            "2026-11-08": {"apartments-com": {f"p{i}": 2000.0 for i in range(62)}, "zumper": {}, "plans": {}},
            "2026-11-15": {"apartments-com": {f"p{i}": 2000.0 for i in range(62)}, "zumper": {}, "plans": {}},
            "2026-11-22": {"apartments-com": {f"p{i}": 2000.0 for i in range(62)}, "zumper": {}, "plans": {}},
        }
        rec, _ = F.summarize_submarket(cfg, [("28203", z_rows)], parent_metro(), "2026-12-06", prior)
        self.assertTrue(rec["rent_cuts_30d"]["unlocked"])
        self.assertEqual(rec["rent_cuts_30d"]["count"], 10)
        self.assertEqual(rec["rent_cuts_30d"]["n_matched"], 62)


class TestApiQueryAndBatchMerge(unittest.TestCase):
    def test_api_search_sends_bare_5_digit_zip_payload(self):
        captured = {}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps({"listings": [raw_apt("x1", "78701", state="TX")]}).encode()

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            captured["body"] = json.loads(req.data.decode())
            captured["auth"] = req.headers.get("Authorization", "")
            return FakeResp()

        with patch.object(F.api_search_zip.__globals__["urllib"].request, "urlopen", fake_urlopen):
            rows = F.api_search_zip("test-key", "78701-1234", 100, None)
        self.assertEqual(len(rows), 1)
        self.assertEqual(captured["body"], {"source": "apartments-com", "location": "78701", "type": "rent", "limit": 100})
        self.assertEqual(captured["url"], F.API_URL)
        self.assertEqual(captured["auth"], "Bearer test-key")

    def test_merge_batch_snapshot_preserves_other_batches(self):
        existing = {
            "submarkets": [
                {"batch": 2, "metro_slug": "charlotte-nc", "slug": "28203-south-end"},
                {"batch": 1, "metro_slug": "austin-tx", "slug": "old-austin"},
            ],
            "skipped_below_floor": [{"key": "charlotte-nc/stale", "zips": ["28200"], "n_exact": 10}],
        }
        kept = [{"batch": 1, "metro_slug": "austin-tx", "slug": "78701-downtown"}]
        skipped = [{"key": "austin-tx/78759-arboretum", "zips": ["78759"], "n_exact": 48}]
        processed = {"austin-tx/old-austin", "austin-tx/78701-downtown", "austin-tx/78759-arboretum"}
        merged, merged_skipped = F.merge_batch_snapshot(existing, processed, kept, skipped, batch=1)
        self.assertEqual([(s["batch"], s["slug"]) for s in merged], [(2, "28203-south-end"), (1, "78701-downtown")])
        self.assertEqual([x["key"] for x in merged_skipped], ["charlotte-nc/stale", "austin-tx/78759-arboretum"])

    def test_merge_full_run_replaces_all_configured_submarkets(self):
        existing = {"submarkets": [{"batch": 2, "metro_slug": "old", "slug": "old"}]}
        kept = [{"batch": 2, "metro_slug": "charlotte-nc", "slug": "28203-south-end"}]
        merged, _ = F.merge_batch_snapshot(existing, {"charlotte-nc/28203-south-end"}, kept, [], batch=None)
        self.assertEqual([s["slug"] for s in merged], ["28203-south-end"])


class TestTier1ConfigAndSnapshot(unittest.TestCase):
    TIER1 = {"austin-tx", "phoenix-az", "denver-co", "dallas-tx", "atlanta-ga"}
    PII_RE = F.CONTACT_RE

    def test_config_has_exact_zip_tier1_submarkets(self):
        cfg = json.loads((ROOT / "config" / "sunbelt_zips.json").read_text())
        batch1 = [s for s in cfg["submarkets"] if int(s["batch"]) == 1]
        self.assertEqual({s["metro_slug"] for s in batch1}, self.TIER1)
        slugs = [s["slug"] for s in cfg["submarkets"]]
        self.assertEqual(len(slugs), len(set(slugs)))
        for s in batch1:
            self.assertIn(len(s["zips"]), (1, 2))
            self.assertTrue(all(F.normalize_zip(z) == z for z in s["zips"]))
            if len(s["zips"]) == 2:
                self.assertTrue(s.get("cluster_reason"), s["slug"])
            else:
                self.assertIsNone(s.get("cluster_reason"), s["slug"])
        for metro in self.TIER1:
            self.assertTrue(any(s["metro_slug"] == metro for s in batch1), metro)

    def test_committed_snapshot_clears_floor_scrubs_pii_and_ships_25_row_csvs(self):
        snap = json.loads((ROOT / "data" / "rent-drops" / "zips" / "latest.json").read_text())
        subs = snap["submarkets"]
        self.assertEqual({s["metro_slug"] for s in subs if int(s["batch"]) == 1}, self.TIER1)
        dumped = json.dumps(snap)
        self.assertIsNone(self.PII_RE.search(dumped))
        samples = ROOT / "data" / "rent-drops" / "zips" / "samples"
        for s in subs:
            self.assertGreaterEqual(s["n_apartments_com"], 60, s["slug"])
            self.assertTrue(s["exact_zip_filter"]["strict_postal_match"])
            self.assertEqual(len(s["sample_rows"]), 25, s["slug"])
            self.assertTrue(s["metro_spread"]["metro_slug"], s["slug"])
            if int(s["batch"]) == 1:
                self.assertEqual(s["snapshot_date"], snap["snapshot_date"])
            csv_path = samples / f"{s['metro_slug']}__{s['slug']}.csv"
            self.assertTrue(csv_path.is_file(), csv_path)
            rows = list(csv.DictReader(io.StringIO(csv_path.read_text())))
            self.assertEqual(len(rows), 25, csv_path)
            self.assertIsNone(self.PII_RE.search(csv_path.read_text()))


if __name__ == "__main__":
    unittest.main()
