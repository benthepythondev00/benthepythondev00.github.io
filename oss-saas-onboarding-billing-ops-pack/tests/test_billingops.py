"""Unit and integration tests for billingops.py."""
from __future__ import annotations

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

import billingops  # noqa: E402


class ReviewCommandTests(unittest.TestCase):
    def test_self_serve_sample_matches_committed_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            csv_path = out / "flags.csv"
            md_path = out / "summary.md"
            json_path = out / "review.json"
            rc = billingops.main(
                [
                    "review",
                    str(ROOT / "examples" / "self_serve_signups_sample.csv"),
                    "--threshold",
                    "10",
                    "--csv",
                    str(csv_path),
                    "--md",
                    str(md_path),
                    "--json",
                    str(json_path),
                    "--quiet",
                ]
            )
            self.assertEqual(rc, 0)
            self.assertEqual(
                csv_path.read_text(encoding="utf-8"),
                (ROOT / "examples" / "expected_flags.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                md_path.read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_review_summary.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                json.loads(json_path.read_text(encoding="utf-8")),
                json.loads((ROOT / "examples" / "sample_review.json").read_text(encoding="utf-8")),
            )

    def test_multi_cohort_sample_flags_inclusive_ten_percent_boundary(self):
        obs, dupes = billingops.load_observations(str(ROOT / "examples" / "sample_observations.csv"))
        self.assertEqual(dupes, 0)
        report = billingops.review_observations(obs, threshold=Decimal("10"))
        self.assertEqual(report["summary"]["observations"], 12)
        self.assertEqual(report["summary"]["series"], 3)
        self.assertEqual(report["summary"]["comparisons"], 9)
        self.assertEqual(report["summary"]["material_changes"], 5)
        partner_flags = [f for f in report["flags"] if f["id"] == "partner-reseller-1"]
        self.assertEqual([f["change_percent"] for f in partner_flags], ["10", "-20"])

    def test_five_column_pack_currency_schema_loads_directly(self):
        obs, dupes = billingops.load_observations(str(ROOT / "examples" / "pack_schema_sample.csv"))
        self.assertEqual(dupes, 0)
        report = billingops.review_observations(obs, threshold=Decimal("10"))
        self.assertEqual(report["summary"]["series"], 2)
        self.assertEqual(report["summary"]["material_changes"], 3)
        units = {s["unit"] for s in report["series"]}
        self.assertEqual(units, {"USD", "EUR"})

    def test_json_input_and_timezone_normalization(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "obs.json"
            p.write_text(
                json.dumps(
                    {
                        "observations": [
                            {
                                "cohort_id": "trial-1",
                                "name": "Trial 1",
                                "first_invoices_paid": 80,
                                "unit": "invoices",
                                "timestamp": "2026-12-01T11:00:00+02:00",
                            },
                            {
                                "cohort_id": "trial-1",
                                "name": "Trial 1",
                                "first_invoices_paid": 100,
                                "unit": "invoices",
                                "timestamp": "2026-12-02T09:00:00Z",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            obs, dupes = billingops.load_observations(str(p))
            self.assertEqual(dupes, 0)
            self.assertEqual(obs[0]["captured_at"], "2026-12-01T09:00:00Z")
            report = billingops.review_observations(obs)
            self.assertEqual(report["flags"][0]["change_percent"], "25")

    def test_exact_duplicate_skipped_but_conflicting_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok_csv = Path(tmp) / "dup_ok.csv"
            ok_csv.write_text(
                "id,entity_name,metric_value,unit,captured_at\n"
                "s1,S1,100,invoices,2026-12-01T09:00:00Z\n"
                "s1,S1,100,invoices,2026-12-01T09:00:00Z\n"
                "s1,S1,120,invoices,2026-12-02T09:00:00Z\n",
                encoding="utf-8",
            )
            obs, dupes = billingops.load_observations(str(ok_csv))
            self.assertEqual(dupes, 1)
            self.assertEqual(len(obs), 2)

            bad_csv = Path(tmp) / "dup_conflict.csv"
            bad_csv.write_text(
                "id,entity_name,metric_value,unit,captured_at\n"
                "s1,S1,100,invoices,2026-12-01T09:00:00Z\n"
                "s1,S1,105,invoices,2026-12-01T09:00:00Z\n",
                encoding="utf-8",
            )
            with self.assertRaises(billingops.InputError) as ctx:
                billingops.load_observations(str(bad_csv))
            self.assertIn("Line 3", str(ctx.exception))

    def test_rejects_naive_timestamp_and_non_positive_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            naive = Path(tmp) / "naive.csv"
            naive.write_text(
                "id,entity_name,metric_value,unit,captured_at\n"
                "s1,S1,100,invoices,2026-12-01\n",
                encoding="utf-8",
            )
            with self.assertRaises(billingops.InputError):
                billingops.load_observations(str(naive))

            zero_val = Path(tmp) / "zero.csv"
            zero_val.write_text(
                "id,entity_name,metric_value,unit,captured_at\n"
                "s1,S1,0,invoices,2026-12-01T09:00:00Z\n",
                encoding="utf-8",
            )
            with self.assertRaises(billingops.InputError):
                billingops.load_observations(str(zero_val))

    def test_stdin_review_works(self):
        csv_data = (ROOT / "examples" / "self_serve_signups_sample.csv").read_text(encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "billingops.py"), "review", "-"],
            input=csv_data,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Top increase: self-serve-signups-1 +20.00%", proc.stdout)
        self.assertIn("Top decrease: self-serve-signups-1 -25.00%", proc.stdout)


class ReconcileCommandTests(unittest.TestCase):
    def test_onboarding_worksheet_matches_committed_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            csv_path = out / "reconciled.csv"
            md_path = out / "reconciled.md"
            json_path = out / "reconciled.json"
            rc = billingops.main(
                [
                    "reconcile",
                    str(ROOT / "examples" / "onboarding_worksheet.csv"),
                    "--csv",
                    str(csv_path),
                    "--md",
                    str(md_path),
                    "--json",
                    str(json_path),
                    "--quiet",
                ]
            )
            self.assertEqual(rc, 0)
            self.assertEqual(
                csv_path.read_text(encoding="utf-8"),
                (ROOT / "examples" / "expected_reconciled.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                md_path.read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_reconcile_summary.md").read_text(encoding="utf-8"),
            )
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(
                report,
                json.loads((ROOT / "examples" / "sample_reconcile_report.json").read_text(encoding="utf-8")),
            )
            self.assertEqual(report["summary"]["review_totals_by_currency"], {"EUR": "1180", "USD": "4200"})
            self.assertEqual(report["summary"]["provisioning_totals_by_currency"], {"USD": "2850"})
            self.assertEqual(report["summary"]["expected_mismatches"], 0)

    def test_flags_expected_mismatch_and_duplicate_account(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sheet.csv"
            p.write_text(
                "id,account,amount,currency,stage,expected_review\n"
                "OB-1,Acme Corp,500,USD,Invoice Check,0\n"
                "OB-2,Acme Corp,700,USD,Reconciled,0\n",
                encoding="utf-8",
            )
            rows = billingops.load_reconcile_rows(str(p))
            report = billingops.reconcile_invoices(rows)
            self.assertEqual(report["summary"]["expected_mismatches"], 1)
            self.assertIn("expected_mismatch", report["records"][0]["flags"])
            self.assertIn("duplicate_account", report["records"][0]["flags"])
            self.assertIn("duplicate_account", report["records"][1]["flags"])

    def test_rejects_duplicate_id_and_unknown_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            dup = Path(tmp) / "dup.csv"
            dup.write_text(
                "id,account,amount,currency,stage\n"
                "OB-1,Acme,100,USD,Reconciled\n"
                "OB-1,Beta,200,USD,Reconciled\n",
                encoding="utf-8",
            )
            with self.assertRaises(billingops.InputError):
                billingops.load_reconcile_rows(str(dup))

            bad_stage = Path(tmp) / "bad_stage.csv"
            bad_stage.write_text(
                "id,account,amount,currency,stage\n"
                "OB-1,Acme,100,USD,Pending\n",
                encoding="utf-8",
            )
            with self.assertRaises(billingops.InputError):
                billingops.load_reconcile_rows(str(bad_stage))


class BudgetAndScaffoldTests(unittest.TestCase):
    def test_budget_workbook_with_overrides(self):
        report = billingops.resolve_budget_workbook(
            str(ROOT / "examples" / "time_budget_template.csv"),
            overrides={"minutes_saved": Decimal("5"), "monthly_expenses_usd": Decimal("50")},
        )
        self.assertEqual(report["summary"]["hours_saved_per_month"], "10.00")
        self.assertEqual(report["summary"]["labor_savings_usd"], "300.00")
        self.assertEqual(report["summary"]["net_monthly_usd"], "250.00")
        self.assertEqual(report["summary"]["pack_price_usd"], "89.00")
        self.assertEqual(report["summary"]["payback_days"], "10.68")
        self.assertEqual(report["summary"]["first_year_net_usd"], "2911.00")

    def test_budget_rejects_unsafe_formula_and_circular_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            unsafe = Path(tmp) / "unsafe.csv"
            unsafe.write_text("input,value\na,__import__('os').system('id')\n", encoding="utf-8")
            with self.assertRaises(billingops.InputError):
                billingops.resolve_budget_workbook(str(unsafe))

            circ = Path(tmp) / "circ.csv"
            circ.write_text("input,value\na,=B3\nb,=B2\n", encoding="utf-8")
            with self.assertRaises(billingops.InputError):
                billingops.resolve_budget_workbook(str(circ))

    def test_scaffold_copies_examples_and_respects_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "ws"
            written = billingops.scaffold_workspace(dst)
            self.assertEqual(len(written), 5)
            self.assertTrue((dst / "self_serve_signups_sample.csv").is_file())
            self.assertTrue((dst / "onboarding_worksheet.csv").is_file())
            with self.assertRaises(billingops.InputError):
                billingops.scaffold_workspace(dst, force=False)
            written_again = billingops.scaffold_workspace(dst, force=True)
            self.assertEqual(len(written_again), 5)


class LocalHttpServerTests(unittest.TestCase):
    def test_all_api_routes(self):
        obs, dupes = billingops.load_observations(str(ROOT / "examples" / "self_serve_signups_sample.csv"))
        report = billingops.review_observations(obs, duplicates_skipped=dupes)
        server = billingops.build_http_server(report, host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"
        try:
            def get_json(path: str):
                with urllib.request.urlopen(base + path, timeout=5) as resp:
                    return resp.status, json.loads(resp.read().decode("utf-8"))

            status, health = get_json("/health")
            self.assertEqual(status, 200)
            self.assertEqual(health["status"], "ok")
            self.assertEqual(health["observations"], 4)
            self.assertEqual(health["material_changes"], 2)

            status, schema = get_json("/schema")
            self.assertEqual(status, 200)
            self.assertEqual(schema["tool"], "billingops")

            status, summary = get_json("/summary")
            self.assertEqual(status, 200)
            self.assertEqual(summary["summary"]["top_increase"], "self-serve-signups-1 +20.00%")

            status, observations = get_json("/observations?limit=2")
            self.assertEqual(status, 200)
            self.assertEqual(observations["count"], 2)

            status, series_one = get_json("/observations/self-serve-signups-1")
            self.assertEqual(status, 200)
            self.assertEqual(series_one["count"], 4)
            self.assertEqual(len(series_one["comparisons"]), 3)

            status, series = get_json("/series")
            self.assertEqual(status, 200)
            self.assertEqual(series["count"], 1)

            status, changes = get_json("/changes?material=true")
            self.assertEqual(status, 200)
            self.assertEqual(changes["count"], 2)

            with self.assertRaises(urllib.error.HTTPError) as err_404:
                urllib.request.urlopen(base + "/observations/does-not-exist", timeout=5)
            self.assertEqual(err_404.exception.code, 404)

            with self.assertRaises(urllib.error.HTTPError) as err_400:
                urllib.request.urlopen(base + "/observations?limit=-1", timeout=5)
            self.assertEqual(err_400.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
