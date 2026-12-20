"""Unit, CLI, API and asset tests for the rental comps and yield starter."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import rental_comps_ops as ops  # noqa: E402

EXAMPLE = ROOT / "examples" / "rental_readings.csv"
COMPS = ROOT / "examples" / "rental_comps.csv"
YIELD = ROOT / "examples" / "yield_inputs.csv"
PACK = ROOT / "examples" / "pack_schema_sample.csv"
SCRIPT = ROOT / "rental_comps_ops.py"
HEADER = [
    "id",
    "entity_name",
    "metric_value",
    "currency",
    "captured_at",
    "portal",
    "address",
    "bedrooms",
    "area_sqft",
    "lease_months",
    "asking_price",
]


def write_csv(path: Path, header: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )


class ParseTests(unittest.TestCase):
    def test_parse_number_accepts_plain_dollar_and_commas(self):
        self.assertEqual(ops.parse_number("100", "metric_value", 2), Decimal("100"))
        self.assertEqual(ops.parse_number("$2,250.50", "metric_value", 2), Decimal("2250.50"))

    def test_parse_number_rejects_bad_values_with_line_number(self):
        for bad in ("", "abc", "0", "-5", "NaN", "Infinity"):
            with self.subTest(bad=bad):
                with self.assertRaises(ops.InputError) as ctx:
                    ops.parse_number(bad, "metric_value", 7)
                self.assertIn("Line 7", str(ctx.exception))

    def test_parse_number_rejects_above_maximum(self):
        with self.assertRaises(ops.InputError) as ctx:
            ops.parse_number("101", "occupancy_pct", 3, maximum=Decimal("100"))
        self.assertIn("Line 3", str(ctx.exception))

    def test_parse_timestamp_accepts_date_z_and_offset(self):
        dt, canonical = ops.parse_timestamp("2026-12-05", "captured_at", 2)
        self.assertEqual(canonical, "2026-12-05T00:00:00Z")
        self.assertEqual(dt.hour, 0)
        dt2, canonical2 = ops.parse_timestamp("2026-12-01T09:15:00Z", "captured_at", 2)
        self.assertEqual(canonical2, "2026-12-01T09:15:00Z")
        dt3, canonical3 = ops.parse_timestamp("2026-12-01T11:15:00+02:00", "captured_at", 3)
        self.assertEqual(canonical3, "2026-12-01T09:15:00Z")
        self.assertEqual(dt2, dt3)

    def test_parse_timestamp_rejects_naive_and_bad_values(self):
        for bad in ("", "2026-12-01T09:15:00", "yesterday", "2026-13-01"):
            with self.subTest(bad=bad):
                with self.assertRaises(ops.InputError):
                    ops.parse_timestamp(bad, "captured_at", 4)


class LoadTests(unittest.TestCase):
    def test_example_review_summary_and_rows(self):
        fieldnames, records = ops.load_rows(EXAMPLE)
        result = ops.review_records(fieldnames, records, 10.0)
        summary = result["summary"]
        self.assertEqual(summary["observations"], 12)
        self.assertEqual(summary["series"], 5)
        self.assertEqual(summary["changes"], 7)
        self.assertEqual(summary["material_changes"], 3)
        self.assertEqual(summary["within_threshold"], 4)
        self.assertEqual(summary["baselines"], 5)
        self.assertEqual(summary["duplicate_observations"], 1)
        self.assertEqual(summary["currencies"], ["EUR", "USD"])
        self.assertEqual(summary["date_range"]["start"], "2026-12-01T09:00:00Z")
        self.assertEqual(summary["date_range"]["end"], "2026-12-20T09:00:00Z")
        self.assertEqual(summary["largest_increase"]["id"], "r-001")
        self.assertEqual(summary["largest_increase"]["change_percent"], 20.0)
        self.assertEqual(summary["largest_decrease"]["change_percent"], -25.0)
        first = result["observations"][0]
        self.assertEqual(first["flags"], ["baseline"])
        self.assertIsNone(first["previous_metric_value"])
        self.assertEqual(first["portal"], "Zillow")
        second = result["observations"][1]
        self.assertEqual(second["change_percent"], 20.0)
        self.assertEqual(second["material_change"], "yes")
        self.assertEqual(second["flags"], ["material_change", "duplicate_observation"])

    def test_pack_schema_sample_loads_with_dates(self):
        fieldnames, records = ops.load_rows(PACK)
        result = ops.review_records(fieldnames, records, 10.0)
        self.assertEqual(result["summary"]["observations"], 4)
        self.assertEqual(result["summary"]["series"], 4)
        self.assertEqual(result["summary"]["baselines"], 4)
        self.assertEqual(result["observations"][0]["captured_at"], "2026-12-05")
        self.assertEqual(
            result["observations"][0]["metric_value"], 2200.0
        )

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "captured_at"],
                [["c1", "Alpha", "10", "2026-12-01T00:00:00Z"]],
            )
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_rows(path)
            self.assertIn("currency", str(ctx.exception))

    def test_blank_and_invalid_rows_report_csv_line_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            header = list(ops.REQUIRED_COLUMNS)
            write_csv(path, header, [["", "A", "10", "USD", "2026-12-01T00:00:00Z"]])
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))
            write_csv(path, header, [["c1", "A", "abc", "USD", "2026-12-01T00:00:00Z"]])
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))

    def test_more_values_than_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(
                path,
                list(ops.REQUIRED_COLUMNS),
                [["c1", "A", "10", "USD", "2026-12-01T00:00:00Z", "extra"]],
            )
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))

    def test_reserved_computed_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            header = list(ops.REQUIRED_COLUMNS) + ["flags"]
            write_csv(path, header, [["c1", "A", "10", "USD", "2026-12-01T00:00:00Z", "x"]])
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_rows(path)
            self.assertIn("Reserved", str(ctx.exception))

    def test_exact_duplicate_observation_is_collapsed_and_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.csv"
            header = list(ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["c1", "A", "100.00", "USD", "2026-12-01T09:00:00Z"],
                    ["c1", "A", "110", "USD", "2026-12-01T11:00:00Z"],
                ],
            )
            fieldnames, records = ops.load_rows(path)
            result = ops.review_records(fieldnames, records, 10.0)
            self.assertEqual(result["summary"]["duplicate_observations"], 1)
            self.assertEqual(result["summary"]["observations"], 2)
            self.assertIn("duplicate_observation", result["observations"][0]["flags"])
            self.assertEqual(len(result["series"]), 1)
            self.assertEqual(result["series"][0]["observations"], 2)

    def test_conflicting_duplicate_timestamp_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "conflict.csv"
            header = list(ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["c1", "A", "101", "USD", "2026-12-01T09:00:00Z"],
                ],
            )
            fieldnames, records = ops.load_rows(path)
            with self.assertRaises(ops.InputError) as ctx:
                ops.review_records(fieldnames, records, 10.0)
            self.assertIn("Line 3", str(ctx.exception))

    def test_inconsistent_entity_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "names.csv"
            header = list(ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["c1", "Alpha", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["c1", "Beta", "110", "USD", "2026-12-01T11:00:00Z"],
                ],
            )
            fieldnames, records = ops.load_rows(path)
            with self.assertRaises(ops.InputError) as ctx:
                ops.review_records(fieldnames, records, 10.0)
            self.assertIn("entity_name", str(ctx.exception))

    def test_changing_bedrooms_or_area_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "attrs.csv"
            write_csv(
                path,
                HEADER,
                [
                    ["c1", "Alpha", "2000", "USD", "2026-12-01", "Zillow", "1 Main St", "2", "800", "12", ""],
                    ["c1", "Alpha", "2100", "USD", "2026-12-05", "Zillow", "1 Main St", "2", "850", "12", ""],
                ],
            )
            fieldnames, records = ops.load_rows(path)
            with self.assertRaises(ops.InputError) as ctx:
                ops.review_records(fieldnames, records, 10.0)
            self.assertIn("area_sqft", str(ctx.exception))
            self.assertIn("hold bedrooms, area and lease length constant", str(ctx.exception))


class ReviewTests(unittest.TestCase):
    def review(self, rows: list, min_percent: float = 10.0) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            write_csv(path, list(ops.REQUIRED_COLUMNS), rows)
            fieldnames, records = ops.load_rows(path)
            return ops.review_records(fieldnames, records, min_percent)

    def test_threshold_is_inclusive_on_raw_change(self):
        flagged = self.review(
            [
                ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["c1", "A", "110", "USD", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(flagged["summary"]["material_changes"], 1)
        quiet = self.review(
            [
                ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["c1", "A", "109.99", "USD", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(quiet["summary"]["material_changes"], 0)
        self.assertEqual(quiet["observations"][1]["flags"], ["within_threshold"])

    def test_negative_change_and_half_up_rounding(self):
        result = self.review(
            [
                ["c1", "A", "110", "USD", "2026-12-01T09:00:00Z"],
                ["c1", "A", "82", "USD", "2026-12-01T11:00:00Z"],
                ["c1", "A", "200", "USD", "2026-12-01T13:00:00Z"],
                ["c1", "A", "220.01", "USD", "2026-12-01T15:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(result["observations"][1]["change_percent"], -25.45)
        self.assertEqual(result["observations"][3]["change_percent"], 10.01)
        self.assertEqual(result["summary"]["material_changes"], 3)

    def test_series_are_grouped_by_id_and_currency(self):
        result = self.review(
            [
                ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["c1", "A", "50", "EUR", "2026-12-01T09:00:00Z"],
                ["c1", "A", "110", "USD", "2026-12-01T10:00:00Z"],
                ["c1", "A", "60", "EUR", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(result["summary"]["series"], 2)
        self.assertEqual(result["summary"]["changes"], 2)
        by_key = {(row["id"], row["currency"]): row for row in result["observations"]}
        self.assertEqual(by_key[("c1", "USD")]["change_percent"], 10.0)
        self.assertEqual(by_key[("c1", "EUR")]["change_percent"], 20.0)

    def test_out_of_order_timestamps_compare_chronologically(self):
        result = self.review(
            [
                ["c1", "A", "82", "USD", "2026-12-01T13:00:00Z"],
                ["c1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["c1", "A", "110", "USD", "2026-12-01T11:00:00Z"],
            ],
            10.0,
        )
        by_time = {row["captured_at"]: row for row in result["observations"]}
        self.assertEqual(by_time["2026-12-01T09:00:00Z"]["flags"], ["baseline"])
        self.assertEqual(by_time["2026-12-01T11:00:00Z"]["change_percent"], 10.0)
        self.assertEqual(by_time["2026-12-01T13:00:00Z"]["change_percent"], -25.45)


class CompsTests(unittest.TestCase):
    def comps(self, rows: list, **kwargs) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "comps.csv"
            header = [
                "id",
                "entity_name",
                "metric_value",
                "currency",
                "captured_at",
                "address",
                "portal",
                "bedrooms",
                "area_sqft",
                "lease_months",
                "asking_price",
            ]
            write_csv(path, header, rows)
            _, records = ops.load_rows(path)
            return ops.analyze_comps(records, **kwargs)

    def test_sample_comps_with_bedroom_filter_and_targets(self):
        _, records = ops.load_rows(COMPS)
        result = ops.analyze_comps(records, subject_sqft=850, bedrooms=2, lease_months=12)
        summary = result["summary"]
        self.assertEqual(summary["comps"], 4)
        self.assertEqual(summary["duplicates_dropped"], 1)
        self.assertEqual(summary["currency"], "USD")
        self.assertEqual(summary["average_rent"], 2272.5)
        self.assertEqual(summary["average_rent_per_sqft"], 2.48)
        self.assertEqual(summary["min_rent_per_sqft"], 2.4)
        self.assertEqual(summary["max_rent_per_sqft"], 2.57)
        self.assertEqual(summary["spread_per_sqft"], 0.17)
        self.assertEqual(summary["spread_pct"], 6.8)
        self.assertEqual(summary["target_rent_at_average"], 2106.48)
        self.assertEqual(summary["target_rent_at_min"], 2040.0)
        self.assertEqual(summary["target_rent_at_max"], 2183.16)
        self.assertEqual(summary["average_asking_price_per_sqft"], 352.38)
        self.assertEqual(summary["average_gross_yield_pct"], 8.44)
        ids = [row["id"] for row in result["comps"]]
        self.assertEqual(ids, ["comp-001", "comp-003", "comp-004", "comp-005"])
        self.assertEqual(result["comps"][0]["rent_per_sqft"], 2.44)
        self.assertEqual(result["comps"][0]["gross_yield_pct"], 8.52)
        self.assertEqual(result["duplicates"][0]["id"], "comp-002")
        self.assertEqual(result["duplicates"][0]["kept_id"], "comp-001")

    def test_sample_comps_full_uses_latest_reading_per_id(self):
        _, records = ops.load_rows(COMPS)
        result = ops.analyze_comps(records)
        self.assertEqual(result["summary"]["comps"], 6)
        self.assertEqual(result["summary"]["duplicates_dropped"], 1)
        self.assertEqual(result["summary"]["average_rent_per_sqft"], 2.53)
        self.assertEqual(result["summary"]["max_rent_per_sqft"], 2.69)
        comp_005 = next(row for row in result["comps"] if row["id"] == "comp-005")
        self.assertEqual(comp_005["metric_value"], 2400.0)
        self.assertEqual(comp_005["rent_per_sqft"], 2.4)

    def test_syndicated_duplicate_requires_same_attributes(self):
        result = self.comps(
            [
                ["a", "A", "2000", "USD", "2026-12-01", "10 Main St", "Zillow", "2", "800", "12", ""],
                ["b", "B", "2100", "USD", "2026-12-01", "10 main st", "Apartments.com", "2", "800", "12", ""],
                ["c", "C", "1800", "USD", "2026-12-01", "10 Main St", "Craigslist", "1", "800", "12", ""],
            ]
        )
        self.assertEqual(result["summary"]["comps"], 2)
        self.assertEqual(result["summary"]["duplicates_dropped"], 1)
        self.assertEqual(result["duplicates"][0]["kept_id"], "a")

    def test_mixed_currency_comps_are_rejected(self):
        with self.assertRaises(ops.InputError) as ctx:
            self.comps(
                [
                    ["a", "A", "2000", "USD", "2026-12-01", "10 Main St", "Zillow", "2", "800", "12", ""],
                    ["b", "B", "1900", "EUR", "2026-12-01", "20 Main St", "Zillow", "2", "800", "12", ""],
                ]
            )
        self.assertIn("one currency", str(ctx.exception))

    def test_missing_area_sqft_is_rejected(self):
        with self.assertRaises(ops.InputError) as ctx:
            self.comps(
                [["a", "A", "2000", "USD", "2026-12-01", "10 Main St", "Zillow", "2", "", "12", ""]]
            )
        self.assertIn("area_sqft", str(ctx.exception))

    def test_no_matching_comps_is_rejected(self):
        _, records = ops.load_rows(COMPS)
        with self.assertRaises(ops.InputError) as ctx:
            ops.analyze_comps(records, bedrooms=9)
        self.assertIn("No comps match", str(ctx.exception))

    def test_optional_asking_price_and_targets(self):
        result = self.comps(
            [
                ["a", "A", "2000", "USD", "2026-12-01", "10 Main St", "Zillow", "2", "1000", "12", "250000"],
                ["b", "B", "2400", "USD", "2026-12-01", "20 Main St", "Zillow", "2", "1000", "12", ""],
            ],
            subject_sqft=900,
        )
        self.assertEqual(result["summary"]["average_rent_per_sqft"], 2.2)
        self.assertEqual(result["summary"]["target_rent_at_average"], 1980.0)
        self.assertEqual(result["summary"]["target_rent_at_min"], 1800.0)
        self.assertEqual(result["summary"]["target_rent_at_max"], 2160.0)
        self.assertEqual(result["comps"][0]["price_per_sqft"], 250.0)
        self.assertEqual(result["comps"][0]["gross_yield_pct"], 9.6)
        self.assertIsNone(result["comps"][1]["price_per_sqft"])
        self.assertEqual(result["summary"]["average_gross_yield_pct"], 9.6)


class YieldTests(unittest.TestCase):
    def load_yield(self, rows: list, **kwargs) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "yield.csv"
            header = [
                "id",
                "entity_name",
                "monthly_rent",
                "nightly_rate",
                "occupancy_pct",
                "utilities_monthly",
                "insurance_monthly",
                "currency",
                "captured_at",
            ]
            write_csv(path, header, rows)
            records = ops.load_yield_rows(path)
            return ops.underwrite_records(records, **kwargs)

    def test_sample_yield_summary_and_rows(self):
        records = ops.load_yield_rows(YIELD)
        result = ops.underwrite_records(records)
        summary = result["summary"]
        self.assertEqual(summary["properties"], 5)
        self.assertEqual(summary["days_per_month"], 30.0)
        self.assertEqual(summary["max_rent_to_revenue_pct"], 30.0)
        self.assertEqual(summary["verdict_counts"], {"healthy": 1, "thin": 3, "loss": 1})
        self.assertEqual(summary["total_monthly_profit"], 9067.5)
        self.assertEqual(summary["average_monthly_profit"], 1813.5)
        self.assertEqual(summary["below_break_even"], 1)
        self.assertEqual(summary["high_rent_to_revenue"], 4)
        first = result["properties"][0]
        self.assertEqual(first["gross_monthly_revenue"], 5880.0)
        self.assertEqual(first["total_monthly_cost"], 2470.0)
        self.assertEqual(first["monthly_profit"], 3410.0)
        self.assertEqual(first["annual_profit"], 40920.0)
        self.assertEqual(first["break_even_occupancy_pct"], 29.4)
        self.assertEqual(first["rent_to_revenue_pct"], 37.41)
        self.assertEqual(first["verdict"], "thin")
        self.assertEqual(first["flags"], ["high_rent_to_revenue"])
        loss = next(row for row in result["properties"] if row["id"] == "prop-004")
        self.assertEqual(loss["monthly_profit"], -380.0)
        self.assertEqual(loss["break_even_occupancy_pct"], 56.03)
        self.assertEqual(loss["rent_to_revenue_pct"], 101.59)
        self.assertEqual(loss["verdict"], "loss")
        self.assertEqual(
            loss["flags"], ["negative_profit", "below_break_even", "high_rent_to_revenue"]
        )
        healthy = next(row for row in result["properties"] if row["id"] == "prop-005")
        self.assertEqual(healthy["verdict"], "healthy")
        self.assertEqual(healthy["flags"], [])

    def test_days_per_month_and_max_ratio_options(self):
        result = self.load_yield(
            [
                ["p1", "Property", "2000", "200", "50", "0", "0", "USD", "2026-12-15"],
            ],
            days_per_month=31,
            max_rent_to_revenue_pct=40,
        )
        row = result["properties"][0]
        self.assertEqual(row["gross_monthly_revenue"], 3100.0)
        self.assertEqual(row["monthly_profit"], 1100.0)
        self.assertEqual(row["break_even_occupancy_pct"], 32.26)
        self.assertEqual(row["rent_to_revenue_pct"], 64.52)
        self.assertEqual(row["verdict"], "thin")
        self.assertEqual(row["flags"], ["high_rent_to_revenue"])

    def test_optional_expenses_default_to_zero(self):
        result = self.load_yield(
            [["p1", "Property", "1000", "100", "80", "", "", "USD", "2026-12-15"]]
        )
        row = result["properties"][0]
        self.assertEqual(row["utilities_monthly"], 0.0)
        self.assertEqual(row["insurance_monthly"], 0.0)
        self.assertEqual(row["monthly_profit"], 1400.0)
        self.assertEqual(row["rent_to_revenue_pct"], 41.67)
        self.assertEqual(row["verdict"], "thin")
        self.assertEqual(row["flags"], ["high_rent_to_revenue"])

    def test_duplicate_id_and_bad_occupancy_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            header = [
                "id",
                "entity_name",
                "monthly_rent",
                "nightly_rate",
                "occupancy_pct",
                "currency",
                "captured_at",
            ]
            write_csv(
                path,
                header,
                [
                    ["p1", "A", "1000", "100", "50", "USD", "2026-12-15"],
                    ["p1", "A", "1100", "100", "50", "USD", "2026-12-15"],
                ],
            )
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_yield_rows(path)
            self.assertIn("duplicate id", str(ctx.exception))
            write_csv(
                path,
                header,
                [["p1", "A", "1000", "100", "150", "USD", "2026-12-15"]],
            )
            with self.assertRaises(ops.InputError) as ctx:
                ops.load_yield_rows(path)
            self.assertIn("at most 100", str(ctx.exception))


class CliTests(unittest.TestCase):
    def test_validate_commands(self):
        for args, needle in (
            (("validate", str(EXAMPLE)), "Valid: 12 observations"),
            (("validate", str(COMPS), "--dataset", "comps"), "Valid: 6 comps"),
            (("validate", str(YIELD), "--dataset", "yield"), "Valid: 5 yield properties"),
        ):
            result = run_cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(needle, result.stdout)

    def test_review_writes_csv_md_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            result = run_cli(
                "review",
                str(EXAMPLE),
                "--min-percent",
                "10",
                "--csv",
                str(out / "review.csv"),
                "--md",
                str(out / "summary.md"),
                "--json",
                str(out / "review.json"),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Material changes", result.stdout)
            payload = json.loads((out / "review.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["material_changes"], 3)
            self.assertEqual(len(payload["changes"]), 3)
            lines = (out / "review.csv").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 13)
            self.assertIn("change_percent", lines[0])
            self.assertTrue((out / "summary.md").read_text(encoding="utf-8").startswith("# "))

    def test_comps_writes_csv_md_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            result = run_cli(
                "comps",
                str(COMPS),
                "--subject-sqft",
                "850",
                "--bedrooms",
                "2",
                "--lease-months",
                "12",
                "--csv",
                str(out / "comps.csv"),
                "--md",
                str(out / "comps.md"),
                "--json",
                str(out / "comps.json"),
                "--quiet",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            payload = json.loads((out / "comps.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["comps"], 4)
            self.assertIn("target_rent_at_average", payload["summary"])
            self.assertEqual(len((out / "comps.csv").read_text(encoding="utf-8").splitlines()), 5)
            self.assertIn("Rental Comps", (out / "comps.md").read_text(encoding="utf-8"))

    def test_yield_writes_csv_md_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            result = run_cli(
                "yield",
                str(YIELD),
                "--csv",
                str(out / "yield.csv"),
                "--md",
                str(out / "yield.md"),
                "--json",
                str(out / "yield.json"),
                "--quiet",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads((out / "yield.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["verdict_counts"]["healthy"], 1)
            self.assertEqual(len((out / "yield.csv").read_text(encoding="utf-8").splitlines()), 6)
            self.assertIn("Short-Term Rental Yield", (out / "yield.md").read_text(encoding="utf-8"))

    def test_scaffold_copies_examples_and_refuses_non_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "workspace"
            result = run_cli("scaffold", str(dest))
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("rental_readings.csv", "rental_comps.csv", "yield_inputs.csv", "README.md"):
                self.assertTrue((dest / name).is_file(), name)
            again = run_cli("scaffold", str(dest))
            self.assertEqual(again.returncode, 2)
            self.assertIn("not empty", again.stderr)
            forced = run_cli("scaffold", str(dest), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_errors_exit_2_and_version_prints(self):
        result = run_cli("review", "/nonexistent/file.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("error:", result.stderr)
        version = run_cli("--version")
        self.assertEqual(version.returncode, 0)
        self.assertIn(ops.VERSION, version.stdout)


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.results = ops.build_server(
            EXAMPLE, port=0, comps_path=COMPS, yield_path=YIELD, subject_sqft=850
        )
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path: str):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health_schema_summary(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["observations"], 12)
        self.assertTrue(body["comps_loaded"])
        self.assertTrue(body["yield_loaded"])
        status, schema = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("metric_value", schema["required"])
        status, summary = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["material_changes"], 3)

    def test_observations_changes_and_series_routes(self):
        status, body = self.get("/observations")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 12)
        status, body = self.get("/observations/r-001")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 4)
        status, body = self.get("/observations/missing")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "observation_not_found")
        status, body = self.get("/changes")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 3)
        self.assertEqual(body["changes"][0]["id"], "r-001")
        status, body = self.get("/series")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 5)

    def test_comps_duplicates_and_filtered_comps(self):
        status, body = self.get("/comps")
        self.assertEqual(status, 200)
        self.assertEqual(body["summary"]["comps"], 6)
        status, body = self.get("/comps?bedrooms=2&lease_months=12&subject_sqft=850")
        self.assertEqual(status, 200)
        self.assertEqual(body["summary"]["comps"], 4)
        self.assertEqual(body["summary"]["target_rent_at_average"], 2106.48)
        status, body = self.get("/comps/comp-001")
        self.assertEqual(status, 200)
        self.assertEqual(body["rent_per_sqft"], 2.44)
        status, body = self.get("/comps/missing")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "comp_not_found")
        status, body = self.get("/duplicates")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["duplicates"][0]["kept_id"], "comp-001")

    def test_yield_routes_and_missing_routes(self):
        status, body = self.get("/yield")
        self.assertEqual(status, 200)
        self.assertEqual(body["summary"]["properties"], 5)
        status, body = self.get("/yield/prop-005")
        self.assertEqual(status, 200)
        self.assertEqual(body["verdict"], "healthy")
        status, body = self.get("/yield/missing")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "property_not_found")
        status, body = self.get("/nope")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")

    def test_comps_and_yield_not_loaded(self):
        server, _ = ops.build_server(EXAMPLE, port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as response:
                body = json.loads(response.read().decode("utf-8"))
                self.assertFalse(body["comps_loaded"])
            for path, error in (("/comps", "comps_not_loaded"), ("/yield", "yield_not_loaded")):
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5)
                self.assertEqual(ctx.exception.code, 404)
                payload = json.loads(ctx.exception.read().decode("utf-8"))
                self.assertEqual(payload["error"], error)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
