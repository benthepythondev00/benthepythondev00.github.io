"""Unit tests for the free ugc-rate-ops starter CLI."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ASSET = Path(__file__).resolve().parents[1]
CLI = ASSET / "ugc_rate_ops.py"


def load_module():
    spec = importlib.util.spec_from_file_location("ugc_rate_ops_under_test", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


ugc = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=ASSET,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class QuoteTest(unittest.TestCase):
    def test_default_quote_is_one_video_at_derived_base(self):
        r = run_cli("quote")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["base_fee"], "250.00")
        self.assertEqual(data["base_fee_source"], "avg_views_x_cpm")
        self.assertEqual(data["avg_views"], 10000)
        self.assertEqual(data["cpm"], "25.00")
        self.assertEqual(data["deliverables"], [{"type": "video", "quantity": 1, "multiplier": "1.00", "amount": "250.00"}])
        self.assertEqual(data["total"], "250.00")
        self.assertEqual(data["deposit_due"], "125.00")
        self.assertEqual(data["balance_due"], "125.00")

    def test_explicit_base_fee_and_multipliers(self):
        r = run_cli("quote", "--base-fee", "300", "--deliverable", "video=2", "--deliverable", "story=4", "--deliverable", "photo=2", "--deliverable", "carousel=1", "--deliverable", "blog=1")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["base_fee_source"], "explicit")
        amounts = {row["type"]: row["amount"] for row in data["deliverables"]}
        self.assertEqual(amounts, {"video": "600.00", "story": "300.00", "photo": "240.00", "carousel": "180.00", "blog": "240.00"})
        self.assertEqual(data["deliverables_total"], "1560.00")
        self.assertEqual(data["total"], "1560.00")

    def test_usage_and_exclusivity_are_capped_at_one_hundred_percent(self):
        r = run_cli("quote", "--usage-days", "400", "--exclusivity-days", "400")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["usage_blocks"], 14)
        self.assertEqual(data["usage_rate"], "100.00")
        self.assertEqual(data["usage_fee"], "250.00")
        self.assertEqual(data["exclusivity_rate"], "100.00")
        self.assertEqual(data["exclusivity_fee"], "250.00")
        self.assertEqual(data["total"], "750.00")

    def test_partial_block_rounds_up(self):
        r = run_cli("quote", "--usage-days", "1")
        data = json.loads(r.stdout)
        self.assertEqual(data["usage_blocks"], 1)
        self.assertEqual(data["usage_fee"], "62.50")
        self.assertEqual(data["total"], "312.50")

    def test_documented_sample_matches_committed_example(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "quote-out"
            r = run_cli("quote", "--deliverable", "video=2", "--deliverable", "story=3", "--usage-days", "60", "--exclusivity-days", "30", "--rush", "--discount-pct", "10", "--agency-markup-pct", "15", "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            produced = json.loads((out / "quote.json").read_text(encoding="utf-8"))
            expected = json.loads((ASSET / "examples" / "sample_quote.json").read_text(encoding="utf-8"))
            self.assertEqual(produced, expected)
            self.assertEqual(produced["deliverables_total"], "687.50")
            self.assertEqual(produced["usage_fee"], "343.75")
            self.assertEqual(produced["exclusivity_fee"], "171.88")
            self.assertEqual(produced["subtotal"], "1203.13")
            self.assertEqual(produced["rush_fee"], "240.63")
            self.assertEqual(produced["discount_amount"], "120.31")
            self.assertEqual(produced["agency_markup"], "198.52")
            self.assertEqual(produced["total"], "1521.97")
            self.assertEqual(produced["deposit_due"], "760.99")
            self.assertEqual(produced["balance_due"], "760.98")
            self.assertEqual((out / "rate-card.md").read_text(encoding="utf-8"), (ASSET / "examples" / "sample-rate-card.md").read_text(encoding="utf-8"))

    def test_unknown_deliverable_fails_cleanly(self):
        r = run_cli("quote", "--deliverable", "podcast=1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unknown deliverable type", r.stderr)

    def test_invalid_percentages_fail_cleanly(self):
        r = run_cli("quote", "--deposit-pct", "120")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--deposit-pct must be between 0 and 100", r.stderr)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        r = run_cli("audit", "examples/sample_campaigns.csv", "--out", str(self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.records = [json.loads(line) for line in (self.out / "campaigns.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        self.by_id = {r["campaign_id"]: r for r in self.records}

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_and_counts(self):
        self.assertEqual(self.summary, {"accepted": 20, "duplicates": 2, "out": str(self.out), "rows_read": 22, "warnings_count": 11})
        self.assertEqual(self.report["status_counts"], {
            "canceled": 1, "contracted": 3, "declined": 1, "delivered": 2, "in_production": 1,
            "negotiating": 1, "paid": 2, "posted": 2, "quoted": 6, "unknown": 1,
        })
        self.assertEqual(self.report["currency_counts"], {"EUR": 1, "GBP": 1, "US": 1, "USD": 17})
        self.assertEqual(self.report["platform_counts"], {"instagram": 10, "tiktok": 7, "youtube": 3})
        self.assertEqual(self.report["warning_counts"], {
            "invalid_currency": 1, "invalid_due_date": 1, "invalid_engagement_rate": 1,
            "invalid_fee": 1, "invalid_followers": 1, "invalid_paid": 2, "invalid_views": 1,
            "missing_creator": 1, "paid_exceeds_fee": 1, "unknown_status": 1,
        })
        self.assertEqual(sum(self.report["status_counts"].values()), 20)

    def test_currency_totals(self):
        self.assertEqual(self.report["currency_totals"]["USD"], {"fee_total": "6750.00", "paid_total": "2850.00", "outstanding_total": "3160.00"})
        self.assertEqual(self.report["currency_totals"]["EUR"], {"fee_total": "620.00", "paid_total": "310.00", "outstanding_total": "310.00"})
        self.assertEqual(self.report["currency_totals"]["GBP"], {"fee_total": "380.00", "paid_total": "0.00", "outstanding_total": "380.00"})
        self.assertEqual(self.report["currency_totals"]["US"], {"fee_total": "300.00", "paid_total": "0.00", "outstanding_total": "300.00"})

    def test_status_aliases_and_flagged_values(self):
        self.assertEqual(self.by_id["C-1007"]["status"], "contracted")
        self.assertEqual(self.by_id["C-1009"]["status"], "posted")
        self.assertEqual(self.by_id["C-1010"]["status"], "declined")
        self.assertEqual(self.by_id["C-1018"]["status"], "unknown")
        self.assertEqual(self.by_id["C-1018"]["status_raw"], "on hold")
        self.assertEqual(self.by_id["C-1019"]["status"], "contracted")
        self.assertIsNone(self.by_id["C-1013"]["creator_name"])
        self.assertIsNone(self.by_id["C-1014"]["followers"])
        self.assertIsNone(self.by_id["C-1014"]["avg_views"])
        self.assertIsNone(self.by_id["C-1014"]["engagement_rate"])
        self.assertIsNone(self.by_id["C-1014"]["due_date"])
        self.assertIsNone(self.by_id["C-1014"]["paid_amount"])
        self.assertEqual(self.by_id["C-1014"]["fee"], "120.00")
        self.assertEqual(self.by_id["C-1015"]["currency"], "US")
        self.assertIsNone(self.by_id["C-1021"]["paid_amount"])
        self.assertIsNone(self.by_id["C-1022"]["fee"])

    def test_fee_per_1k_views_and_notion_csv(self):
        self.assertEqual(self.by_id["C-1001"]["fee_per_1k_views"], "25.00")
        self.assertEqual(self.by_id["C-1002"]["fee_per_1k_views"], "15.00")
        rows = list(csv.DictReader(io.StringIO((self.out / "notion.csv").read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 20)
        self.assertEqual(list(rows[0].keys()), ["Campaign ID", "Creator", "Platform", "Deliverable", "Fee", "Currency", "Status", "Due Date", "Paid Amount", "Fee per 1k views"])
        first = rows[0]
        self.assertEqual((first["Campaign ID"], first["Status"], first["Fee per 1k views"]), ("C-1001", "contracted", "25.00"))

    def test_duplicates_csv(self):
        rows = list(csv.DictReader(io.StringIO((self.out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual([(r["row"], r["campaign_id"], r["duplicate_of"], r["reason"]) for r in rows], [
            ("16", "C-1016", "C-1001", "creator_platform_deliverable_due"),
            ("20", "C-1020", "C-1019", "creator_platform_deliverable_due"),
        ])
        self.assertNotIn("C-1016", self.by_id)
        self.assertNotIn("C-1020", self.by_id)

    def test_output_is_deterministic(self):
        other = Path(self.tmp.name) / "out2"
        r = run_cli("audit", "examples/sample_campaigns.csv", "--out", str(other))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("campaigns.jsonl", "notion.csv", "duplicates.csv", "report.json"):
            self.assertEqual((self.out / name).read_text(encoding="utf-8"), (other / name).read_text(encoding="utf-8"), name)

    def test_pack_schema_sample_maps_cleanly(self):
        out = Path(self.tmp.name) / "pack"
        r = run_cli("audit", "examples/pack_schema_sample.csv", "--out", str(out), "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)
        summary = json.loads(r.stdout)
        self.assertEqual(summary, {"accepted": 5, "duplicates": 0, "out": str(out), "rows_read": 5, "warnings_count": 0})
        record = json.loads((out / "campaigns.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(record["campaign_id"], "creator-ugc-sponsorship-ops-pack-0001")
        self.assertEqual(record["creator_name"], "Creator Partnerships Record 1")
        self.assertEqual(record["fee"], "52.75")
        self.assertEqual(record["currency"], "USD")
        self.assertEqual(record["due_date"], "2026-12-01T09:15:00Z")
        self.assertEqual(record["status"], "quoted")

    def test_strict_exits_one_with_warnings(self):
        out = Path(self.tmp.name) / "strict"
        r = run_cli("audit", "examples/sample_campaigns.csv", "--out", str(out), "--strict")
        self.assertEqual(r.returncode, 1)

    def test_stdin_json_and_campaign_id_duplicate(self):
        payload = json.dumps([
            {"id": "X-1", "entity_name": "A", "metric_value": "100", "currency": "usd", "captured_at": "2026-12-01", "status": "done"},
            {"id": "X-1", "entity_name": "B", "metric_value": "200", "currency": "USD", "captured_at": "2026-12-02"},
        ])
        out = Path(self.tmp.name) / "stdin"
        r = run_cli("audit", "-", "--out", str(out), stdin_text=payload)
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["accepted"], 1)
        self.assertEqual(report["duplicates"], 1)
        self.assertEqual(report["currency_counts"], {"USD": 1})
        rows = list(csv.DictReader(io.StringIO((out / "duplicates.csv").read_text(encoding="utf-8"))))
        self.assertEqual((rows[0]["campaign_id"], rows[0]["duplicate_of"], rows[0]["reason"]), ("X-1", "X-1", "campaign_id"))

    def test_audit_without_out_prints_report(self):
        r = run_cli("audit", "examples/pack_schema_sample.csv")
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["accepted"], 5)
        self.assertEqual(report["warnings_count"], 0)


class RoiTest(unittest.TestCase):
    def test_documented_roi_example(self):
        r = run_cli("roi", "--spend", "1200", "--revenue", "4800", "--margin", "0.6", "--views", "250000", "--conversions", "40")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["gross_profit"], "2880.00")
        self.assertEqual(data["net_profit"], "1680.00")
        self.assertEqual(data["roas"], "4.00")
        self.assertEqual(data["roi_pct"], "140.00")
        self.assertEqual(data["breakeven_revenue"], "2000.00")
        self.assertEqual(data["cpm"], "4.80")
        self.assertEqual(data["cpa"], "30.00")

    def test_optional_inputs_are_null(self):
        r = run_cli("roi", "--spend", "1000", "--revenue", "500")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["net_profit"], "-500.00")
        self.assertEqual(data["roi_pct"], "-50.00")
        self.assertIsNone(data["cpm"])
        self.assertIsNone(data["cpa"])
        self.assertEqual(data["breakeven_revenue"], "1000.00")

    def test_zero_spend_is_rejected(self):
        r = run_cli("roi", "--spend", "0", "--revenue", "100")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--spend must be a positive number", r.stderr)

    def test_out_writes_json_and_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "roi-out"
            r = run_cli("roi", "--spend", "1200", "--revenue", "4800", "--margin", "0.6", "--views", "250000", "--conversions", "40", "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads((out / "roi.json").read_text(encoding="utf-8")), json.loads(r.stdout))
            markdown = (out / "roi.md").read_text(encoding="utf-8")
            self.assertIn("ROAS: 4.00x", markdown)
            self.assertIn("CPA: 30.00", markdown)


class PaybackTest(unittest.TestCase):
    def test_default_payback_matches_pack_calculator(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["monthly_time_value"], "1212.40")
        self.assertEqual(data["monthly_value"], "1411.40")
        self.assertEqual(data["payback_weeks"], "0.18")
        self.assertEqual(data["year1_net"], "16877.80")
        self.assertEqual(data["pack_url"], "https://benthepythondev.gumroad.com/l/scekld")

    def test_custom_inputs(self):
        r = run_cli("payback", "--hours-saved-weekly", "2", "--hourly-rate", "50", "--saas-monthly", "0", "--pack-price", "59")
        data = json.loads(r.stdout)
        self.assertEqual(data["monthly_time_value"], "433.00")
        self.assertEqual(data["monthly_value"], "433.00")
        self.assertEqual(data["payback_weeks"], "0.59")
        self.assertEqual(data["year1_net"], "5137.00")


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_writes_templates(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            r = run_cli("scaffold", str(target))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(sorted(p.name for p in target.iterdir()), ["campaigns.csv", "quote.json"])
            rows = list(csv.DictReader(io.StringIO((target / "campaigns.csv").read_text(encoding="utf-8"))))
            self.assertEqual(len(rows), 2)
            quote = json.loads((target / "quote.json").read_text(encoding="utf-8"))
            self.assertEqual(quote["deliverables"][0]["type"], "video")
            r2 = run_cli("audit", str(target / "campaigns.csv"))
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertEqual(json.loads(r2.stdout)["accepted"], 2)

    def test_scaffold_refuses_existing_directory_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            target.mkdir()
            r = run_cli("scaffold", str(target))
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("already exists", r.stderr)
            r2 = run_cli("scaffold", str(target), "--force")
            self.assertEqual(r2.returncode, 0, r2.stderr)


class ModuleTest(unittest.TestCase):
    def test_version_flag(self):
        r = run_cli("--version")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "ugc-rate-ops 1.0.0")

    def test_normalize_date_handles_offsets(self):
        self.assertEqual(ugc.normalize_date("2026-12-01T09:15:00+02:00"), "2026-12-01T07:15:00Z")
        self.assertEqual(ugc.normalize_date("2026-12-01"), "2026-12-01")
        self.assertEqual(ugc.normalize_date("2026-12-01T09:15:00"), "2026-12-01T09:15:00Z")
        self.assertIsNone(ugc.normalize_date("not-a-date"))


if __name__ == "__main__":
    unittest.main()
