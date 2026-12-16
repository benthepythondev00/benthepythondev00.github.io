"""Unit and CLI tests for returnops and its committed sample outputs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ASSET = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSET))

from returnops import core  # noqa: E402
from returnops.render import analysis_markdown, json_text  # noqa: E402

AS_OF = date(2026, 12, 15)
ORDERS = ASSET / "templates" / "orders.csv"
RETURNS = ASSET / "templates" / "returns.csv"


class ReturnOpsTests(unittest.TestCase):
    def setUp(self):
        self.orders, self.returns = core.load_dataset(ORDERS, RETURNS, as_of=AS_OF)

    def test_sample_analysis_matches_committed_json(self):
        result = core.analyze(self.orders, self.returns, AS_OF)
        committed = json.loads((ASSET / "examples" / "sample-analysis.json").read_text(encoding="utf-8"))
        self.assertEqual(result, committed)
        metrics = result["metrics"]
        self.assertEqual(metrics["units_sold"], 234)
        self.assertEqual(metrics["returned_units"], 17)
        self.assertEqual(metrics["gross_revenue"], 8674.0)
        self.assertEqual(metrics["refunded_amount"], 742.0)
        self.assertEqual(metrics["return_shipping"], 75.5)
        self.assertEqual(metrics["recovered_total"], 219.3)
        self.assertEqual(metrics["gross_return_cost"], 817.5)
        self.assertEqual(metrics["net_margin_leak"], 598.2)
        self.assertEqual(metrics["units_return_rate_pct"], 7.26)
        self.assertEqual(metrics["recovery_rate_pct"], 26.83)
        self.assertEqual(metrics["open_returns"], 6)
        self.assertEqual(metrics["open_refund_exposure"], 244.0)
        self.assertEqual(metrics["high_return_skus"], 4)
        self.assertEqual(metrics["high_leak_skus"], 3)

    def test_sample_sku_rows_and_flags(self):
        rows = core.sku_rows(self.orders, self.returns)
        committed = json.loads((ASSET / "examples" / "sample-skus.json").read_text(encoding="utf-8"))
        self.assertEqual(rows, committed)
        self.assertEqual([row["sku"] for row in rows[:4]], ["SKU-1001", "SKU-1006", "SKU-1004", "SKU-1003"])
        by_sku = {row["sku"]: row for row in rows}
        self.assertEqual(by_sku["SKU-1001"]["flags"], ["high_return", "high_leak"])
        self.assertEqual(by_sku["SKU-1004"]["flags"], ["high_return"])
        self.assertEqual(by_sku["SKU-1002"]["flags"], [])
        self.assertEqual(by_sku["SKU-1006"]["top_reason"], "damaged_in_transit")
        self.assertEqual(by_sku["SKU-1001"]["top_reason"], "changed_mind")

    def test_sample_queue_and_actions(self):
        rows = core.queue_rows(self.orders, self.returns, AS_OF)
        committed = json.loads((ASSET / "examples" / "sample-queue.json").read_text(encoding="utf-8"))
        self.assertEqual(rows, committed)
        self.assertEqual([row["return_id"] for row in rows], ["R-3006", "R-3007", "R-3010", "R-3014", "R-3016", "R-3015"])
        actions = {row["return_id"]: row["action"] for row in rows}
        self.assertEqual(actions["R-3006"], "assign_disposition")
        self.assertEqual(actions["R-3007"], "chase_return")
        self.assertEqual(actions["R-3014"], "await_return")
        self.assertEqual(rows[0]["priority"], 134.0)

    def test_sample_report_matches_committed_markdown(self):
        result = core.analyze(self.orders, self.returns, AS_OF)
        html = analysis_markdown(result)
        committed = (ASSET / "examples" / "sample-report.md").read_text(encoding="utf-8")
        self.assertEqual(html, committed)
        self.assertIn("$598.20", html)
        self.assertIn("26.83%", html)

    def test_config_rejects_unknown_keys_and_bad_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text('{"unknown": 1}', encoding="utf-8")
            with self.assertRaises(core.ValidationError):
                core.load_config(path)
            path.write_text('{"aging_days": -1}', encoding="utf-8")
            with self.assertRaises(core.ValidationError):
                core.load_config(path)
            path.write_text('{"aging_days": 1.5}', encoding="utf-8")
            with self.assertRaises(core.ValidationError):
                core.load_config(path)
            path.write_text('{"high_return_rate_pct": 50}', encoding="utf-8")
            config = core.load_config(path)
            self.assertEqual(config["high_return_rate_pct"], 50.0)
            rows = core.sku_rows(self.orders, self.returns, config)
            self.assertFalse(any("high_return" in row["flags"] for row in rows))

    def test_aging_days_override_changes_queue_actions(self):
        rows = core.queue_rows(self.orders, self.returns, AS_OF, {"aging_days": 3})
        actions = {row["return_id"]: row["action"] for row in rows}
        self.assertEqual(actions["R-3014"], "chase_return")
        self.assertEqual(actions["R-3016"], "await_return")

    def _write_pair(self, tmp: str, orders: str, returns: str) -> tuple:
        orders_path = Path(tmp) / "orders.csv"
        returns_path = Path(tmp) / "returns.csv"
        orders_path.write_text(orders, encoding="utf-8")
        returns_path.write_text(returns, encoding="utf-8")
        return orders_path, returns_path

    def test_validation_reports_row_errors(self):
        base_orders = ORDERS.read_text(encoding="utf-8")
        base_returns = RETURNS.read_text(encoding="utf-8")
        order_row = "O-2001,SKU-1001,Ceramic Pour-Over Set,20,960.00,2026-10-12"
        return_row = "R-3001,O-2001,SKU-1001,damaged_in_transit,2026-11-20,2026-11-24,1,48.00,7.50,0.00,0.00,scrap"
        cases = [
            (base_orders.replace(order_row, order_row + "\n" + order_row, 1), base_returns, "duplicate order_id"),
            (base_orders, base_returns.replace("O-2010", "O-9999", 1), "unknown order_id"),
            (base_orders, base_returns.replace(",scrap", ",burn", 1), "disposition must be one of"),
            (base_orders, base_returns.replace("2026-11-24", "2026-11-19", 1), "before requested_at"),
            (base_orders, base_returns.replace("2026-11-20,2026-11-24", "2026-09-01,2026-11-24", 1), "before order shipped_at"),
            (base_orders, base_returns.replace("R-3016", "R-3001", 1), "duplicate return_id"),
            (base_orders.replace(",20,960.00,", ",0,960.00,", 1), base_returns, "units_sold"),
            (base_orders, base_returns.replace(return_row, "R-3001,O-2001,SKU-1001,damaged_in_transit,2026-11-20,,1,48.00,7.50,0.00,0.00,restock", 1), "requires received_at"),
        ]
        for orders_text, returns_text, needle in cases:
            with self.subTest(needle=needle), tempfile.TemporaryDirectory() as tmp:
                orders_path, returns_path = self._write_pair(tmp, orders_text, returns_text)
                dataset = core.read_dataset(orders_path, returns_path, as_of=AS_OF)
                self.assertTrue(dataset.errors, needle)
                self.assertIn(needle, " | ".join(dataset.errors))

    def test_validation_warns_when_restock_has_no_resale_value(self):
        base_returns = RETURNS.read_text(encoding="utf-8").replace(
            "R-3002,O-2002,SKU-1002,wrong_size,2026-11-21,2026-11-26,1,32.00,5.00,3.20,22.00,restock",
            "R-3002,O-2002,SKU-1002,wrong_size,2026-11-21,2026-11-26,1,32.00,5.00,3.20,0.00,restock",
        )
        with tempfile.TemporaryDirectory() as tmp:
            orders_path, returns_path = self._write_pair(tmp, ORDERS.read_text(encoding="utf-8"), base_returns)
            dataset = core.read_dataset(orders_path, returns_path, as_of=AS_OF)
            self.assertEqual(dataset.errors, [])
            self.assertEqual(len(dataset.warnings), 1)
            self.assertIn("resale_value 0.00", dataset.warnings[0])

    def test_cli_commands_end_to_end(self):
        def run(*args):
            return subprocess.run(
                [sys.executable, "-m", "returnops", *args],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )

        result = run("validate", str(ORDERS), str(RETURNS), "--as-of", "2026-12-15")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK: orders 10 rows / 234 units / $8,674.00", result.stdout)

        result = run("analyze", str(ORDERS), str(RETURNS), "--as-of", "2026-12-15", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (ASSET / "examples" / "sample-analysis.json").read_text(encoding="utf-8"))

        result = run("sku", str(ORDERS), str(RETURNS), "--as-of", "2026-12-15", "--format", "csv", "--flag", "high_leak")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith("sku,product_name,"))
        self.assertIn("SKU-1001", result.stdout)

        result = run("queue", str(ORDERS), str(RETURNS), "--as-of", "2026-12-15", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("R-3007,O-2006,SKU-1006", result.stdout)

        result = run("queue", str(ORDERS), str(RETURNS), "--as-of", "2026-12-15", "--aging-days", "-1")
        self.assertEqual(result.returncode, 2)

        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            bad.write_text("order_id,sku\nO-1,SKU-1\n", encoding="utf-8")
            result = run("validate", str(bad), str(RETURNS), "--as-of", "2026-12-15")
            self.assertEqual(result.returncode, 2)
            self.assertIn("missing required column", result.stderr)

    def test_scaffold_creates_runnable_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            result = subprocess.run(
                [sys.executable, "-m", "returnops", "scaffold", str(target)],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            for name in ("orders.csv", "returns.csv", "recovery-config.json", "README.md"):
                self.assertTrue((target / name).is_file(), name)
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "returnops",
                    "analyze",
                    "orders.csv",
                    "returns.csv",
                    "--as-of",
                    "2026-12-15",
                    "--config",
                    "recovery-config.json",
                    "--format",
                    "json",
                ],
                cwd=target,
                capture_output=True,
                text=True,
                env={"PYTHONPATH": str(ASSET)},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["metrics"]["net_margin_leak"], 598.2)

            second = subprocess.run(
                [sys.executable, "-m", "returnops", "scaffold", str(target)],
                cwd=ASSET,
                capture_output=True,
                text=True,
            )
            self.assertEqual(second.returncode, 2)

    def test_multi_order_sku_aggregation(self):
        orders_csv = (
            "order_id,sku,product_name,units_sold,gross_revenue,shipped_at\n"
            "O-1,SKU-A,Merino Crew,4,200.00,2026-11-01\n"
            "O-2,SKU-A,Merino Crew,6,300.00,2026-11-10\n"
        )
        returns_csv = (
            "return_id,order_id,sku,reason,requested_at,received_at,quantity,refund_amount,return_shipping,restocking_fee,resale_value,disposition\n"
            "R-1,O-1,SKU-A,wrong_size,2026-11-15,2026-11-18,1,50.00,6.00,5.00,25.00,restock\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            orders_path, returns_path = self._write_pair(tmp, orders_csv, returns_csv)
            orders, returns = core.load_dataset(orders_path, returns_path, as_of=AS_OF)
            rows = core.sku_rows(orders, returns)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["units_sold"], 10)
            self.assertEqual(rows[0]["gross_revenue"], 500.0)
            self.assertEqual(rows[0]["units_return_rate_pct"], 10.0)
            self.assertEqual(rows[0]["net_margin_leak"], 26.0)
            self.assertEqual(rows[0]["leak_ratio_pct"], 5.2)
            self.assertEqual(rows[0]["flags"], ["high_return"])


if __name__ == "__main__":
    unittest.main()
