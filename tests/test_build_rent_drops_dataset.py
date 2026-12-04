"""Unit tests for scripts/build_rent_drops_dataset.py. Uses the committed snapshot and panel only.

Run: python -m unittest discover -s tests
"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_rent_drops_dataset as D  # noqa: E402

SNAPSHOT = ROOT / "data" / "rent-drops" / "latest.json"
PANEL = ROOT / "datasets" / "rent-drops" / D.CSV_NAME


def read_csv(path):
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


class RowTest(unittest.TestCase):
    def setUp(self):
        self.snap = D.B.load_snapshot(SNAPSHOT)
        self.metro = next(m for m in self.snap["metros"] if m["slug"] == "austin-tx")
        self.row = D.metro_row(self.snap, self.metro)

    def test_columns_are_complete(self):
        self.assertEqual(list(self.row), D.COLUMNS)

    def test_values_match_snapshot(self):
        m = self.metro
        self.assertEqual(self.row["snapshot_date"], self.snap["snapshot_date"])
        self.assertEqual(self.row["month"], self.snap["snapshot_date"][:7])
        self.assertEqual(self.row["metro"], m["label"])
        self.assertEqual(int(self.row["priced_listings"]), m["n_priced"])
        self.assertEqual(int(self.row["apartments_com_properties"]), m["concessions"]["n_properties"])
        self.assertEqual(float(self.row["concession_share_pct"]), m["concessions"]["share_pct"])
        self.assertEqual(float(self.row["br1_headline_median"]), m["bedrooms"]["1"]["headline_median"])
        self.assertEqual(self.row["metro_page_url"],
                         f"https://benthepythondev00.github.io/rent-drops/{m['slug']}/")

    def test_unpublished_bucket_keeps_count_but_no_median(self):
        ny = next(m for m in self.snap["metros"] if m["slug"] == "new-york-ny")
        row = D.metro_row(self.snap, ny)
        bucket = ny["bedrooms"]["3"]
        self.assertFalse(bucket.get("published"))
        self.assertEqual(int(row["br3_n"]), bucket["n"])
        self.assertEqual(row["br3_headline_median"], "")
        self.assertEqual(row["br3_net_effective_median"], "")

    def test_empty_zumper_spread_is_blank(self):
        m = next(m for m in self.snap["metros"] if m["zumper_spread"]["2"] is None)
        row = D.metro_row(self.snap, m)
        self.assertEqual(row["zumper_br2_spread_pct"], "")


class PanelTest(unittest.TestCase):
    def test_single_snapshot_is_fifty_rows(self):
        snap = D.B.load_snapshot(SNAPSHOT)
        rows = D.build_rows([snap], [])
        self.assertEqual(len(rows), 50)
        self.assertEqual(len({r["month"] for r in rows}), 1)
        self.assertEqual(rows[0]["metro"], min(r["metro"] for r in rows))

    def test_committed_panel_is_two_months(self):
        rows = read_csv(PANEL)
        self.assertEqual(list(rows[0]), D.COLUMNS)
        self.assertEqual(len(rows), 100)
        months = {}
        for r in rows:
            months[r["month"]] = months.get(r["month"], 0) + 1
        self.assertEqual(months, {"2026-11": 50, "2026-12": 50})
        self.assertEqual(len({(r["month"], r["slug"]) for r in rows}), 100)

    def test_rebuild_keeps_other_months_and_replaces_latest(self):
        snap = D.B.load_snapshot(SNAPSHOT)
        existing = read_csv(PANEL)
        rows = D.build_rows([snap], existing)
        self.assertEqual(len(rows), 100)
        self.assertEqual({r["month"] for r in rows}, {"2026-11", "2026-12"})
        self.assertTrue(all(r["snapshot_date"] == snap["snapshot_date"] for r in rows if r["month"] == "2026-12"))


class ValidationTest(unittest.TestCase):
    def test_duplicate_is_rejected(self):
        rows = read_csv(PANEL)
        with self.assertRaises(D.DatasetError):
            D.validate_rows(rows + [rows[0]])

    def test_short_month_is_rejected(self):
        rows = read_csv(PANEL)
        with self.assertRaises(D.DatasetError):
            D.validate_rows(rows[:-1])

    def test_missing_value_is_rejected(self):
        rows = read_csv(PANEL)
        rows[0]["concession_share_pct"] = ""
        with self.assertRaises(D.DatasetError):
            D.validate_rows(rows)


class WriteTest(unittest.TestCase):
    def test_writes_three_valid_files(self):
        snap = D.B.load_snapshot(SNAPSHOT)
        rows = D.build_rows([snap], read_csv(PANEL))
        with tempfile.TemporaryDirectory() as tmp:
            paths = D.write_dataset(rows, Path(tmp))
            self.assertEqual(sorted(p.name for p in paths),
                             ["README.md", "dataset-metadata.json", D.CSV_NAME])
            card = (Path(tmp) / "README.md").read_text()
            self.assertTrue(card.startswith("---\nlicense: cc-by-4.0\n"))
            self.assertIn("path: rent-drops-monthly.csv", card)
            self.assertIn("utm_source=huggingface", card)
            self.assertIn("$199 to $999", card)
            meta = D.kaggle_metadata(D.stats(rows))
            self.assertLessEqual(len(meta["title"]), 50)
            self.assertTrue(20 <= len(meta["subtitle"]) <= 80)
            self.assertEqual(meta["licenses"], [{"name": "CC0-1.0"}])
            self.assertIn("utm_source=kaggle", meta["description"])
            data = read_csv(Path(tmp) / D.CSV_NAME)
            self.assertEqual(len(data), 100)


if __name__ == "__main__":
    unittest.main()
