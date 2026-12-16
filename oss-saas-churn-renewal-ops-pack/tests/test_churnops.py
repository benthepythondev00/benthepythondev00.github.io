"""Unit and CLI tests for the churnops starter. Standard library only."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ASSET_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSET_ROOT))

from churnops import __version__, core, render  # noqa: E402

SAMPLE = ASSET_ROOT / "templates" / "subscriptions.csv"
AS_OF = date(2026, 12, 15)
HEADER = "customer_id,customer_name,plan,mrr,status,started_at,renews_at,churned_at,previous_mrr,usage_score,support_tickets_30d,payment_failures_30d,days_since_login,contract_months\n"


def write_csv(directory: Path, body: str, header: str = HEADER) -> Path:
    path = directory / "subscriptions.csv"
    path.write_text(header + body, encoding="utf-8")
    return path


class SampleDataTest(unittest.TestCase):
    def test_sample_has_twenty_rows(self):
        rows = core.read_subscriptions(SAMPLE, as_of=AS_OF)
        self.assertEqual(len(rows), 20)
        self.assertEqual(sum(1 for r in rows if r.status == "active"), 16)
        self.assertEqual(sum(1 for r in rows if r.status == "churned"), 4)

    def test_metrics_match_hand_calculated_values(self):
        rows = core.read_subscriptions(SAMPLE, as_of=AS_OF)
        metrics = core.compute_metrics(rows, AS_OF)
        expected = {
            "active_customers": 16,
            "active_mrr": 16250.0,
            "arr": 195000.0,
            "churned_customers_30d": 3,
            "churned_mrr_30d": 1900.0,
            "gross_revenue_churn_rate_pct": 10.47,
            "logo_churn_rate_pct": 15.79,
            "nrr_pct": 90.43,
            "grr_pct": 88.12,
            "high_risk_customers": 2,
            "high_risk_mrr": 2400.0,
        }
        for key, value in expected.items():
            with self.subTest(key=key):
                self.assertEqual(metrics[key], value)
        self.assertEqual(metrics["renewals_due_30d"], {"customers": 7, "mrr": 6600.0})
        self.assertEqual(metrics["renewals_due_60d"], {"customers": 10, "mrr": 8550.0})
        self.assertEqual(metrics["renewals_due_90d"], {"customers": 13, "mrr": 12550.0})

    def test_risk_scores_match_hand_calculated_values(self):
        rows = core.read_subscriptions(SAMPLE, as_of=AS_OF)
        config = core.load_config()
        risks = core.risk_rows(rows, AS_OF, config=config, days=None, min_band="low")
        by_id = {r["customer_id"]: r for r in risks}
        self.assertEqual(by_id["lumen-grid"]["risk_score"], 100)
        self.assertEqual(by_id["lumen-grid"]["risk_band"], "high")
        self.assertEqual(by_id["cobalt-health"]["risk_score"], 85)
        self.assertEqual(by_id["cobalt-health"]["risk_band"], "high")
        self.assertEqual(by_id["cobalt-health"]["next_step"], "Payment recovery: confirm card and retry charge")
        for customer_id in ("granite-ai", "fern-co", "northstar-bi"):
            self.assertEqual(by_id[customer_id]["risk_score"], 30)
            self.assertEqual(by_id[customer_id]["risk_band"], "medium")
            self.assertEqual(by_id[customer_id]["next_step"], "Check in on usage and open tickets")
        self.assertEqual(by_id["acme-analytics"]["risk_score"], 0)
        self.assertEqual(risks[0]["customer_id"], "lumen-grid")
        self.assertEqual(risks[1]["customer_id"], "cobalt-health")

    def test_renewals_are_sorted_by_date_and_windowed(self):
        rows = core.read_subscriptions(SAMPLE, as_of=AS_OF)
        config = core.load_config()
        due = core.renewal_rows(rows, AS_OF, config=config, days=30)
        self.assertEqual(len(due), 7)
        self.assertEqual([r["renews_at"] for r in due], [
            "2026-12-18", "2026-12-20", "2026-12-22", "2026-12-28",
            "2026-12-30", "2027-01-01", "2027-01-05",
        ])
        self.assertEqual(sum(r["mrr"] for r in due), 6600.0)

    def test_committed_examples_are_current(self):
        rows = core.read_subscriptions(SAMPLE, as_of=AS_OF)
        config = core.load_config()
        analysis = core.analyze(rows, AS_OF, config=config)
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-analysis.json").read_text(encoding="utf-8"),
            render.json_text(analysis),
        )
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-report.md").read_text(encoding="utf-8"),
            render.analysis_markdown(analysis),
        )
        risk = core.risk_rows(rows, AS_OF, config=config, days=90, min_band="low")
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-risk.json").read_text(encoding="utf-8"),
            render.json_text(risk),
        )
        renewals = core.renewal_rows(rows, AS_OF, config=config, days=30)
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-renewals.json").read_text(encoding="utf-8"),
            render.json_text(renewals),
        )


class ValidationTest(unittest.TestCase):
    def test_minimal_valid_row_uses_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "c1,One,Starter,100,active,2025-01-01,2026-12-31,,,,,,,\n")
            rows = core.read_subscriptions(path, as_of=AS_OF)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0].previous_mrr, 100.0)
            self.assertEqual(rows[0].usage_score, None)

    def test_missing_header_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "", header="customer_id,mrr\nc1,100\n")
            with self.assertRaises(core.ValidationError) as ctx:
                core.read_subscriptions(path, as_of=AS_OF)
            self.assertTrue(any("status" in e and "started_at" in e for e in ctx.exception.errors))

    def test_row_errors_are_all_collected(self):
        with tempfile.TemporaryDirectory() as tmp:
            body = (
                "c1,One,Starter,-5,active,2025-01-01,2026-12-31,,,,,,,\n"
                "c1,Duplicate,Starter,100,active,2025-01-01,2026-12-31,,,,,,,\n"
                "c2,Bad status,Starter,100,paused,2025-01-01,,,,,,,,\n"
                "c3,No renews,Starter,100,active,2025-01-01,,,,,,,,\n"
                "c4,No churn date,Starter,100,churned,2025-01-01,,,,,,,,\n"
                "c5,Bad usage,Starter,100,active,2025-01-01,2026-12-31,,100,120,0,0,1,12\n"
            )
            path = write_csv(Path(tmp), body)
            with self.assertRaises(core.ValidationError) as ctx:
                core.read_subscriptions(path, as_of=AS_OF)
            text = "\n".join(ctx.exception.errors)
            for needle in ("mrr", "duplicate customer_id", "status must be", "needs renews_at", "needs churned_at", "usage_score"):
                with self.subTest(needle=needle):
                    self.assertIn(needle, text)

    def test_dates_after_as_of_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            body = (
                "c1,Future start,Starter,100,active,2027-01-01,2027-02-01,,,,,,,\n"
                "c2,Future churn,Starter,100,churned,2025-01-01,,2027-01-01,,,,,,,\n"
            )
            path = write_csv(Path(tmp), body)
            with self.assertRaises(core.ValidationError) as ctx:
                core.read_subscriptions(path, as_of=AS_OF)
            text = "\n".join(ctx.exception.errors)
            self.assertIn("started_at", text)
            self.assertIn("churned_at", text)


class RiskConfigTest(unittest.TestCase):
    def test_zero_weights_produce_zero_score_and_custom_bands(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "risk.json"
            cfg_path.write_text(json.dumps({
                "weights": {k: 0 for k in core.DEFAULT_CONFIG["weights"]},
                "bands": {"high": 10, "medium": 5},
            }), encoding="utf-8")
            config = core.load_config(cfg_path)
            row = core.Subscription(
                customer_id="c1", mrr=100, status="active", started_at=date(2025, 1, 1),
                renews_at=date(2026, 12, 20), previous_mrr=100, payment_failures_30d=3,
                usage_score=5, days_since_login=90, support_tickets_30d=9, contract_months=1,
            )
            score, band, next_step, signals = core.score_subscription(row, AS_OF, config)
            self.assertEqual(score, 0)
            self.assertEqual(band, "low")
            self.assertTrue(signals)
            self.assertEqual(next_step, "Payment recovery: confirm card and retry charge")

    def test_unknown_config_key_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "risk.json"
            cfg_path.write_text(json.dumps({"weights": {"typo": 1}}), encoding="utf-8")
            with self.assertRaises(core.ValidationError) as ctx:
                core.load_config(cfg_path)
            self.assertIn("unknown weights key", "\n".join(ctx.exception.errors))

    def test_new_account_and_month_to_month_risk(self):
        row = core.Subscription(
            customer_id="new", mrr=100, status="active", started_at=date(2026, 11, 1),
            renews_at=date(2027, 1, 1), previous_mrr=100, contract_months=1,
        )
        score, band, _, signals = core.score_subscription(row, AS_OF, core.load_config())
        self.assertEqual(score, 20)
        self.assertEqual(band, "low")
        self.assertEqual(len(signals), 2)


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "churnops", *args],
            cwd=ASSET_ROOT,
            capture_output=True,
            text=True,
        )

    def test_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn(__version__, result.stdout)

    def test_validate_ok_and_invalid(self):
        ok = self.run_cli("validate", str(SAMPLE), "--as-of", "2026-12-15")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("20 subscriptions", ok.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            bad = write_csv(Path(tmp), "c1,One,Starter,abc,active,2025-01-01,2026-12-31,,,,,,,\n")
            result = self.run_cli("validate", str(bad), "--as-of", "2026-12-15")
            self.assertEqual(result.returncode, 2)
            self.assertIn("error:", result.stderr)

    def test_analyze_json_matches_core(self):
        result = self.run_cli("analyze", str(SAMPLE), "--as-of", "2026-12-15", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["metrics"]["active_mrr"], 16250.0)
        self.assertEqual(payload["top_risk_accounts"][0]["customer_id"], "lumen-grid")

    def test_analyze_markdown_has_tables_and_formulas(self):
        result = self.run_cli("analyze", str(SAMPLE), "--as-of", "2026-12-15")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| Active MRR | $16,250.00 |", result.stdout)
        self.assertIn("## How the numbers are calculated", result.stdout)

    def test_risk_table_csv_json_and_band_filter(self):
        table = self.run_cli("risk", str(SAMPLE), "--as-of", "2026-12-15", "--days", "90")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("lumen-grid", table.stdout)
        csv_out = self.run_cli("risk", str(SAMPLE), "--as-of", "2026-12-15", "--band", "high", "--format", "csv")
        self.assertEqual(csv_out.returncode, 0, csv_out.stderr)
        lines = csv_out.stdout.strip().splitlines()
        self.assertEqual(lines[0].split(","), [
            "customer_id", "customer_name", "plan", "mrr", "renews_at", "days_to_renewal",
            "risk_score", "risk_band", "next_step", "signals",
        ])
        self.assertEqual(len(lines), 3)
        json_out = self.run_cli("risk", str(SAMPLE), "--as-of", "2026-12-15", "--format", "json")
        payload = json.loads(json_out.stdout)
        self.assertEqual(payload[0]["customer_id"], "lumen-grid")

    def test_renewals_table_and_json(self):
        table = self.run_cli("renewals", str(SAMPLE), "--as-of", "2026-12-15")
        self.assertEqual(table.returncode, 0, table.stderr)
        self.assertIn("2026-12-18", table.stdout)
        as_json = self.run_cli("renewals", str(SAMPLE), "--as-of", "2026-12-15", "--format", "json")
        payload = json.loads(as_json.stdout)
        self.assertEqual(len(payload), 7)

    def test_scaffold_copies_templates_and_respects_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            first = self.run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((target / "subscriptions.csv").is_file())
            self.assertTrue((target / "risk-config.json").is_file())
            self.assertTrue((target / "README.md").is_file())
            (target / "subscriptions.csv").write_text("custom", encoding="utf-8")
            second = self.run_cli("scaffold", str(target))
            self.assertEqual(second.returncode, 2)
            self.assertEqual((target / "subscriptions.csv").read_text(encoding="utf-8"), "custom")
            forced = self.run_cli("scaffold", str(target), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)
            self.assertIn("customer_id", (target / "subscriptions.csv").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
