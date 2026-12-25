"""Unit, CLI, HTTP API, and contract tests for pet_portrait_ops."""

from __future__ import annotations

from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pet_portrait_ops as ops


class EvaluateOrderTest(unittest.TestCase):
    def test_canonical_print_ready_direct(self):
        res = ops.evaluate_order(
            order_id="ORD-1001",
            image_present=True,
            image_width_px=Decimal("2400"),
            image_height_px=Decimal("3000"),
            print_width_in=Decimal("8"),
            print_height_in=Decimal("10"),
            min_ppi=Decimal("300"),
        )
        self.assertEqual(res["print_status"], "print_ready")
        self.assertEqual(res["reason"], "meets_dimension_threshold")
        self.assertEqual(res["notion_view"], "Print-Ready Queue")
        self.assertEqual(res["effective_ppi"], 300)
        self.assertEqual(res["ppi_deficit"], 0)
        self.assertEqual(res["orientation_mode"], "direct")
        self.assertEqual(res["quality_note"], ops.QUALITY_NOTE)

    def test_rotated_landscape_fits_portrait_frame(self):
        res = ops.evaluate_order(
            order_id="ORD-ROT",
            image_present=True,
            image_width_px=Decimal("3000"),
            image_height_px=Decimal("2400"),
            print_width_in=Decimal("8"),
            print_height_in=Decimal("10"),
            min_ppi=Decimal("300"),
        )
        self.assertEqual(res["print_status"], "print_ready")
        self.assertEqual(res["effective_ppi"], 300)
        self.assertEqual(res["orientation_mode"], "rotated")

    def test_undersized_order_and_boundary(self):
        res = ops.evaluate_order(
            order_id="ORD-2011",
            image_present=True,
            image_width_px=Decimal("2399"),
            image_height_px=Decimal("3000"),
            print_width_in=Decimal("8"),
            print_height_in=Decimal("10"),
            min_ppi=Decimal("300"),
        )
        self.assertEqual(res["print_status"], "insufficient_resolution")
        self.assertEqual(res["reason"], "below_minimum_ppi")
        self.assertEqual(res["notion_view"], "Undersized Orders")
        self.assertEqual(res["effective_ppi"], 299.88)
        self.assertEqual(res["ppi_deficit"], 0.12)

    def test_absent_image_and_missing_dimensions_route_to_manual_review(self):
        for present, w, h in (
            (False, Decimal("2400"), Decimal("3000")),
            (False, None, None),
            (True, None, Decimal("3000")),
            (True, Decimal("0"), Decimal("3000")),
        ):
            res = ops.evaluate_order(
                order_id="ORD-MAN",
                image_present=present,
                image_width_px=w,
                image_height_px=h,
                print_width_in=Decimal("8"),
                print_height_in=Decimal("10"),
                min_ppi=Decimal("300"),
            )
            self.assertEqual(res["print_status"], "manual_review")
            self.assertEqual(res["reason"], "absent_image")
            self.assertEqual(res["notion_view"], "Manual Review")
            self.assertIsNone(res["effective_ppi"])


class CommittedExamplesTest(unittest.TestCase):
    def test_canonical_3_orders_match_expected_workflow_output(self):
        report = ops.triage_file(ROOT / "examples" / "sample_orders_3.csv")
        expected = json.loads((ROOT / "examples" / "expected_output_3.json").read_text(encoding="utf-8"))
        self.assertEqual(report["workflow_output"], expected)

    def test_studio_batch_matches_committed_json_and_md(self):
        report = ops.triage_file(ROOT / "examples" / "sample_studio_batch.csv")
        committed_json = json.loads(
            (ROOT / "examples" / "sample_triage_report.json").read_text(encoding="utf-8")
        )
        self.assertEqual(report, committed_json)
        committed_md = (ROOT / "examples" / "sample_triage_summary.md").read_text(encoding="utf-8")
        self.assertEqual(ops.render_triage_markdown(report), committed_md)

    def test_budget_matches_committed_sample_budget(self):
        budget = ops.evaluate_budget_csv(
            ROOT / "examples" / "calculator_template.csv",
            overrides={
                "minutes_saved_per_record": Decimal("2"),
                "monthly_cost_usd": Decimal("25"),
            },
        )
        committed = json.loads((ROOT / "examples" / "sample_budget.json").read_text(encoding="utf-8"))
        self.assertEqual(budget, committed)
        self.assertEqual(budget["hours_saved_per_month"], 15)
        self.assertEqual(budget["net_monthly_savings_usd"], 950)
        self.assertEqual(budget["payback_days"], 2.49)
        self.assertEqual(budget["first_year_net_usd"], 11321)

    def test_print_matrix_3600x4800(self):
        mat = ops.compute_print_matrix(Decimal("3600"), Decimal("4800"), Decimal("300"))
        self.assertEqual(mat["largest_print_ready_size"], "12x16 in")
        self.assertEqual(mat["print_ready_sizes"], ["5x7 in", "8x10 in", "11x14 in", "12x16 in"])
        by_size = {row["size_label"]: row for row in mat["sizes"]}
        self.assertEqual(by_size["16x20 in"]["effective_ppi"], 225)
        self.assertEqual(by_size["16x20 in"]["print_status"], "insufficient_resolution")


class ValidationAndFormatsTest(unittest.TestCase):
    def test_header_aliases_and_json_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "aliased.csv"
            csv_path.write_text(
                "\ufeffJob ID,Has-Image,Width Px,Height Px,Frame Width In,Frame Height In,Min DPI\n"
                "J-1,yes,2400,3000,8,10,300\n",
                encoding="utf-8",
            )
            report = ops.triage_file(csv_path)
            self.assertEqual(report["summary"]["print_ready"], 1)

            json_path = Path(tmp) / "orders.json"
            json_path.write_text(
                json.dumps(
                    {
                        "orders": [
                            {
                                "order_id": "J-2",
                                "image_present": True,
                                "image_width_px": 1600,
                                "image_height_px": 2000,
                                "print_width_in": 8,
                                "print_height_in": 10,
                                "min_ppi": 300,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            jreport = ops.triage_file(json_path)
            self.assertEqual(jreport["summary"]["insufficient_resolution"], 1)
            self.assertEqual(jreport["orders"][0]["effective_ppi"], 200)

    def test_validation_errors_exit_2_without_writing_outputs(self):
        bad_cases = [
            ("missing_col.csv", "order_id,image_present\nORD-1,true\n"),
            ("empty.csv", "order_id,image_present,image_width_px,image_height_px,print_width_in,print_height_in,min_ppi\n"),
            ("bad_bool.csv", "order_id,image_present,image_width_px,image_height_px,print_width_in,print_height_in,min_ppi\nORD-1,maybe,2400,3000,8,10,300\n"),
            ("neg_size.csv", "order_id,image_present,image_width_px,image_height_px,print_width_in,print_height_in,min_ppi\nORD-1,true,2400,3000,-8,10,300\n"),
            ("conflict_dup.csv", "order_id,image_present,image_width_px,image_height_px,print_width_in,print_height_in,min_ppi\nORD-1,true,2400,3000,8,10,300\nORD-1,true,800,1000,8,10,300\n"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in bad_cases:
                with self.subTest(case=name):
                    in_path = Path(tmp) / name
                    out_json = Path(tmp) / f"{name}.json"
                    in_path.write_text(content, encoding="utf-8")
                    proc = subprocess.run(
                        [
                            sys.executable,
                            str(ROOT / "pet_portrait_ops.py"),
                            "triage",
                            str(in_path),
                            "--json",
                            str(out_json),
                        ],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(proc.returncode, 2, proc.stderr)
                    self.assertFalse(out_json.exists())

    def test_budget_rejects_unsafe_formula_and_unknown_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_calc = Path(tmp) / "bad_calc.csv"
            bad_calc.write_text(
                "section,parameter,default_value,formula_or_notes\n"
                "Inputs,a,10,ok\n"
                "Model,bad,=__import__('os').system('echo hi'),nope\n",
                encoding="utf-8",
            )
            with self.assertRaises(ops.InputValidationError):
                ops.evaluate_budget_csv(bad_calc)

        with self.assertRaises(ops.InputValidationError):
            ops.evaluate_budget_csv(
                ROOT / "examples" / "calculator_template.csv",
                overrides={"nonexistent_param": Decimal("5")},
            )


class CliAndHttpServerTest(unittest.TestCase):
    def test_cli_strict_check_matrix_and_version(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "pet_portrait_ops.py"), "--version"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("2.0.0", proc.stdout)

        strict_proc = subprocess.run(
            [
                sys.executable,
                str(ROOT / "pet_portrait_ops.py"),
                "triage",
                str(ROOT / "examples" / "sample_orders_3.csv"),
                "--strict",
                "--quiet",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(strict_proc.returncode, 1)

        ok_check = subprocess.run(
            [
                sys.executable,
                str(ROOT / "pet_portrait_ops.py"),
                "check",
                "--width-px",
                "2400",
                "--height-px",
                "3000",
                "--print-width-in",
                "8",
                "--print-height-in",
                "10",
                "--min-ppi",
                "300",
                "--json",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(ok_check.returncode, 0)
        self.assertEqual(json.loads(ok_check.stdout)["print_status"], "print_ready")

        bad_check = subprocess.run(
            [
                sys.executable,
                str(ROOT / "pet_portrait_ops.py"),
                "check",
                "--width-px",
                "800",
                "--height-px",
                "1000",
                "--print-width-in",
                "8",
                "--print-height-in",
                "10",
                "--min-ppi",
                "300",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(bad_check.returncode, 1)

    def test_local_http_api_routes_and_errors(self):
        report = ops.triage_file(ROOT / "examples" / "sample_studio_batch.csv")
        server = ops.make_http_server(report, host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"
        try:
            with urlopen(f"{base}/health") as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data["orders_loaded"], 14)

            with urlopen(f"{base}/schema") as resp:
                schema = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(schema["required_columns"], list(ops.REQUIRED_COLUMNS))

            with urlopen(f"{base}/summary") as resp:
                summary = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(summary["summary"]["print_ready"], 7)

            with urlopen(f"{base}/orders?status=insufficient_resolution&limit=2") as resp:
                orders = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(orders["count"], 2)

            with urlopen(f"{base}/orders/ORD-2002") as resp:
                item = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(item["orientation_mode"], "rotated")

            with urlopen(f"{base}/queues") as resp:
                queues = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(queues["counts"]["Print-Ready Queue"], 7)
                self.assertEqual(queues["counts"]["Undersized Orders"], 4)
                self.assertEqual(queues["counts"]["Manual Review"], 3)

            with urlopen(
                f"{base}/check?order_id=LIVE-1&width_px=3000&height_px=2400&print_width_in=8&print_height_in=10&min_ppi=300"
            ) as resp:
                chk = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(chk["print_status"], "print_ready")
                self.assertEqual(chk["orientation_mode"], "rotated")

            with self.assertRaises(HTTPError) as ctx_400:
                urlopen(f"{base}/orders?status=bogus")
            self.assertEqual(ctx_400.exception.code, 400)

            with self.assertRaises(HTTPError) as ctx_404:
                urlopen(f"{base}/orders/DOES-NOT-EXIST")
            self.assertEqual(ctx_404.exception.code, 404)

            req = Request(f"{base}/orders", method="POST", data=b"{}")
            with self.assertRaises(HTTPError) as ctx_405:
                urlopen(req)
            self.assertEqual(ctx_405.exception.code, 405)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
