"""Unit tests for scripts/fetch_sunbelt_zips.py (offline, deterministic fixtures only)."""
from __future__ import annotations

import csv
import io
import json
import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
