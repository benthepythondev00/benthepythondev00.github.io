"""Unit and CLI tests for marginop."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ASSET = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSET))

from marginop import __version__  # noqa: E402
from marginop.core import (  # noqa: E402
    Config,
    ValidationError,
    analyze,
    filter_flagged,
    load_config,
    money,
    read_skus,
    sku_metrics,
)
from marginop.render import audit_markdown, json_text, skus_csv  # noqa: E402

SAMPLE = ASSET / "templates" / "shopify_products_sample.csv"
CONFIG = ASSET / "templates" / "audit-config.json"


def run_cli(*args: str, cwd: Path = ASSET) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "marginop", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        env={"PYTHONPATH": str(ASSET), "PATH": "/usr/bin:/bin"},
    )


class SampleMetrics(unittest.TestCase):
    def setUp(self):
        self.config = load_config(CONFIG)
        self.rows = read_skus(SAMPLE, config=self.config)
        self.result = analyze(self.rows, self.config, top=20)
        self.by_sku = {item["sku"]: item for item in self.result["skus"]}

    def test_version(self):
        self.assertEqual(__version__, "1.0.0")

    def test_sample_validates_twenty_skus_with_status_counts(self):
        self.assertEqual(len(self.rows), 20)
        self.assertEqual(self.result["metrics"]["active_skus"], 19)
        self.assertEqual(self.result["metrics"]["draft_skus"], 1)
        self.assertEqual(self.result["metrics"]["archived_skus"], 0)

    def test_committed_summary_numbers(self):
        m = self.result["metrics"]
        self.assertEqual(m["total_skus"], 20)
        self.assertEqual(m["total_units"], 1851)
        self.assertEqual(m["retail_value_usd"], Decimal("41180.50"))
        self.assertEqual(m["inventory_cost_usd"], Decimal("17377.70"))
        self.assertEqual(m["gross_margin_value_usd"], Decimal("23802.80"))
        self.assertEqual(round(float(m["blended_margin_pct"]), 1), 57.8)
        self.assertEqual(m["negative_margin_skus"], 1)
        self.assertEqual(m["below_target_skus"], 3)
        self.assertEqual(m["below_map_skus"], 3)
        self.assertEqual(m["out_of_stock_skus"], 1)
        self.assertEqual(m["low_stock_skus"], 1)
        self.assertEqual(m["zero_price_skus"], 1)
        self.assertEqual(m["flagged_skus"], 7)
        self.assertEqual(m["potential_margin_gain_usd"], Decimal("972.22"))

    def test_below_target_row_margin_and_target_price(self):
        row = self.by_sku["NW-MUG-002"]
        self.assertEqual(row["gross_margin_usd"], Decimal("4.50"))
        self.assertEqual(row["gross_margin_pct"], Decimal("20.5"))
        self.assertEqual(row["markup_pct"], Decimal("25.7"))
        self.assertEqual(row["price_to_target_usd"], Decimal("25.00"))
        self.assertEqual(row["potential_margin_gain_usd"], Decimal("450.00"))
        self.assertTrue(row["below_map"])
        self.assertEqual(row["flag"], "below_target_margin")
        self.assertIn("Reach $25.00 or cut cost $2.10", row["action"])

    def test_negative_margin_and_map_flag(self):
        row = self.by_sku["NW-CAP-001"]
        self.assertEqual(row["gross_margin_usd"], Decimal("-0.40"))
        self.assertEqual(row["gross_margin_pct"], Decimal("-4.7"))
        self.assertTrue(row["below_map"])
        self.assertEqual(row["flag"], "negative_margin")
        self.assertIn("loses $0.40 per sale", row["action"])

    def test_zero_price_row_has_no_percent(self):
        row = self.by_sku["NW-SAMPLE-001"]
        self.assertIsNone(row["gross_margin_pct"])
        self.assertEqual(row["flag"], "zero_price")
        self.assertEqual(row["margin_value_usd"], Decimal("0.00"))

    def test_stock_flags(self):
        self.assertEqual(self.by_sku["NW-BAG-002"]["flag"], "out_of_stock")
        self.assertEqual(self.by_sku["NW-BTL-002"]["flag"], "low_stock")
        self.assertEqual(self.by_sku["NW-TEE-001"]["flag"], "ok")

    def test_flagged_skus_are_sorted_worst_margin_first(self):
        order = [item["sku"] for item in self.result["flagged_skus"]]
        self.assertEqual(order[0], "NW-CAP-001")
        self.assertEqual(order[-1], "NW-SAMPLE-001")
        self.assertEqual(len(order), 7)

    def test_committed_examples_match_recomputed_output(self):
        expected_md = audit_markdown(self.result, "$")
        expected_json = json_text(self.result)
        expected_csv = skus_csv(self.result["skus"])
        self.assertEqual((ASSET / "examples" / "sample-audit.md").read_text(encoding="utf-8"), expected_md)
        self.assertEqual((ASSET / "examples" / "sample-audit.json").read_text(encoding="utf-8"), expected_json)
        self.assertEqual((ASSET / "examples" / "sample-skus.csv").read_text(encoding="utf-8"), expected_csv)
        below = filter_flagged(self.result["skus"], below_margin=True)
        self.assertEqual(
            (ASSET / "examples" / "sample-below-margin.csv").read_text(encoding="utf-8"),
            skus_csv(below),
        )


class ConfigAndValidation(unittest.TestCase):
    def test_config_rejects_unknown_keys_and_bad_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text('{"min_margin_pct": 30, "surprise": true}', encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                load_config(path)
            self.assertIn("unknown config key: surprise", ctx.exception.errors[0])
            path.write_text('{"min_margin_pct": 100}', encoding="utf-8")
            with self.assertRaises(ValidationError):
                load_config(path)
            path.write_text('{"low_stock_threshold": -1}', encoding="utf-8")
            with self.assertRaises(ValidationError):
                load_config(path)

    def test_missing_columns_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "short.csv"
            path.write_text("sku,price\nA-1,10.00\n", encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                read_skus(path)
            self.assertEqual(len(ctx.exception.errors), 3)
            self.assertTrue(all("missing required column" in error for error in ctx.exception.errors))

    def test_row_validation_reports_line_number(self):
        header = "sku,product_title,price,unit_cost,quantity\n"
        status_header = "sku,product_title,price,unit_cost,quantity,status\n"
        cases = [
            (header + "A-1,Tee,10.00,4.00,5\nA-1,Tee Large,12.00,4.00,5\n", "duplicate sku"),
            (header + "A-1,Tee,-1.00,4.00,5\n", "price must be 0 or more"),
            (header + "A-1,Tee,10.00,4.00,2.5\n", "whole number"),
            (status_header + "A-1,Tee,10.00,4.00,5,archived\nA-2,Tee,10.00,4.00,5,paused\n", "status"),
            (header + "A-1,Tee,ten,4.00,5\n", "must be a number"),
            (header + "A-1,Tee,10.00,4.00,\n", "quantity is required"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for index, (body, needle) in enumerate(cases):
                path = Path(tmp) / f"case-{index}.csv"
                path.write_text(body, encoding="utf-8")
                with self.assertRaises(ValidationError, msg=needle) as ctx:
                    read_skus(path)
                joined = " | ".join(ctx.exception.errors)
                self.assertIn(needle, joined)

    def test_shopify_export_headers_are_accepted(self):
        text = (
            "Handle,Title,Option1 Value,Variant SKU,Variant Price,Cost per item,"
            "Variant Inventory Qty,Variant Compare At Price,Type,Vendor\n"
            "tee,Everyday Tee,Small,SHOP-1,32.00,11.50,10,38.00,Apparel,Northwind\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "shopify.csv"
            path.write_text(text, encoding="utf-8")
            rows = read_skus(path)
            self.assertEqual(rows[0].sku, "SHOP-1")
            self.assertEqual(rows[0].product_title, "Everyday Tee")
            self.assertEqual(rows[0].variant_title, "Small")
            self.assertEqual(rows[0].price, Decimal("32.00"))
            self.assertEqual(rows[0].unit_cost, Decimal("11.50"))
            self.assertEqual(rows[0].quantity, 10)

    def test_filters_and_target_override(self):
        config = Config(min_margin_pct=Decimal("75"), low_stock_threshold=5)
        rows = read_skus(SAMPLE, config=config)
        result = analyze(rows, config, top=0)
        below = filter_flagged(result["skus"], below_margin=True)
        self.assertGreater(len(below), result["metrics"]["below_target_skus"])
        default = analyze(read_skus(SAMPLE), Config(), top=0)
        low = filter_flagged(default["skus"], low_stock=True)
        self.assertEqual([item["sku"] for item in low], ["NW-BTL-002"])
        out = filter_flagged(default["skus"], out_of_stock=True)
        self.assertEqual([item["sku"] for item in out], ["NW-BAG-002", "NW-SAMPLE-001"])

    def test_target_price_at_zero_margin_is_unit_cost(self):
        config = Config(min_margin_pct=Decimal("0"))
        row = read_skus(SAMPLE, config=config)[0]
        metrics = sku_metrics(row, config)
        self.assertEqual(metrics["price_to_target_usd"], money(row.unit_cost))


class CliContract(unittest.TestCase):
    def test_validate_prints_ok(self):
        proc = run_cli("validate", str(SAMPLE))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("OK: 20 SKUs validated", proc.stdout)
        self.assertIn("19 active, 1 draft, 0 archived", proc.stdout)

    def test_validate_exits_2_on_bad_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            bad.write_text("sku,price\nA-1,10\n", encoding="utf-8")
            proc = run_cli("validate", str(bad))
            self.assertEqual(proc.returncode, 2)
            self.assertIn("missing required column", proc.stderr)

    def test_audit_markdown_and_json(self):
        md = run_cli("audit", str(SAMPLE), "--config", str(CONFIG))
        self.assertEqual(md.returncode, 0, md.stderr)
        self.assertIn("$41,180.50", md.stdout)
        self.assertIn("57.8%", md.stdout)
        js = run_cli("audit", str(SAMPLE), "--config", str(CONFIG), "--format", "json")
        self.assertEqual(js.returncode, 0, js.stderr)
        payload = json.loads(js.stdout)
        self.assertEqual(payload["metrics"]["total_skus"], 20)
        self.assertEqual(payload["metrics"]["flagged_skus"], 7)
        self.assertAlmostEqual(payload["metrics"]["blended_margin_pct"], 57.8, places=1)

    def test_min_margin_override(self):
        proc = run_cli("audit", str(SAMPLE), "--min-margin", "10", "--format", "json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["config"]["min_margin_pct"], 10.0)
        self.assertEqual(payload["metrics"]["target_margin_pct"], 10.0)

    def test_skus_filters_and_csv_header(self):
        proc = run_cli("skus", str(SAMPLE), "--below-margin")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        parsed = list(csv.DictReader(io.StringIO(proc.stdout)))
        self.assertEqual(len(parsed), 5)
        self.assertIn("gross_margin_pct", parsed[0])
        self.assertEqual(parsed[0]["sku"], "NW-HOOD-003")
        below_map = run_cli("skus", str(SAMPLE), "--below-map", "--format", "json")
        self.assertEqual(below_map.returncode, 0, below_map.stderr)
        rows = json.loads(below_map.stdout)["skus"]
        self.assertEqual(sorted(item["sku"] for item in rows), ["NW-BAG-001", "NW-CAP-001", "NW-MUG-002"])

    def test_scaffold_creates_workspace_and_refuses_non_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "workspace"
            proc = run_cli("scaffold", str(destination))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((destination / "shopify_products_sample.csv").is_file())
            self.assertTrue((destination / "audit-config.json").is_file())
            self.assertTrue((destination / "README.md").is_file())
            check = run_cli("validate", str(destination / "shopify_products_sample.csv"))
            self.assertEqual(check.returncode, 0, check.stderr)
            again = run_cli("scaffold", str(destination))
            self.assertEqual(again.returncode, 2)
            self.assertIn("not empty", again.stderr)


if __name__ == "__main__":
    unittest.main()
