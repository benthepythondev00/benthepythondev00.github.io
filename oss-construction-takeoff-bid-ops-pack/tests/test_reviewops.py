"""Unit, CLI, contract and local API tests for takeoffops review workflows."""

from __future__ import annotations

import http.client
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from takeoffops.budget import budget_payload  # noqa: E402
from takeoffops.core import ValidationError  # noqa: E402
from takeoffops.review import (  # noqa: E402
    review_file,
    review_flags_csv,
    review_json_text,
    review_markdown,
)
from takeoffops.server import build_server  # noqa: E402
from takeoffops.worksheet import (  # noqa: E402
    worksheet_csv,
    worksheet_file,
    worksheet_json_text,
    worksheet_markdown,
    worksheet_needs_follow_up,
)

REVISION_SAMPLE = ROOT / "examples" / "bid_revision_sample.csv"
SAMPLE = ROOT / "examples" / "sample_observations.csv"
WORKSHEET = ROOT / "examples" / "revision_worksheet.csv"
BUDGET = ROOT / "examples" / "time_budget_template.csv"


def request(port: int, path: str, method: str = "GET"):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    connection.request(method, path)
    response = connection.getresponse()
    body = response.read().decode("utf-8")
    headers = {key.lower(): value for key, value in response.getheaders()}
    connection.close()
    return response.status, headers, json.loads(body)


class ReviewSampleTest(unittest.TestCase):
    def test_level2_framing_1_reproduces_listing_example(self):
        report = review_file(REVISION_SAMPLE, threshold=10)
        self.assertEqual(report["summary"]["observations"], 4)
        self.assertEqual(report["summary"]["series"], 1)
        self.assertEqual(report["summary"]["comparisons"], 3)
        self.assertEqual(report["summary"]["material_changes"], 2)
        self.assertEqual(report["summary"]["within_threshold"], 1)
        self.assertEqual(report["summary"]["duplicates_skipped"], 0)
        changes = report["changes"]
        self.assertEqual([item["change_percent"] for item in changes], [20, -25])
        self.assertEqual([item["metric_value"] for item in changes], [18000, 13500])
        self.assertEqual([item["previous"] for item in changes], [15000, 18000])
        self.assertEqual(changes[0]["direction"], "increase")
        self.assertEqual(changes[1]["direction"], "decrease")
        self.assertTrue(changes[0]["summary"].startswith("level-2-framing-1 +20.00%"))
        self.assertTrue(changes[1]["summary"].startswith("level-2-framing-1 -25.00%"))

    def test_sample_summary_boundaries_and_duplicate(self):
        report = review_file(SAMPLE, threshold=10)
        summary = report["summary"]
        self.assertEqual(summary["observations"], 11)
        self.assertEqual(summary["series"], 3)
        self.assertEqual(summary["comparisons"], 8)
        self.assertEqual(summary["material_changes"], 4)
        self.assertEqual(summary["within_threshold"], 4)
        self.assertEqual(summary["duplicates_skipped"], 1)
        self.assertEqual(summary["increases"], 2)
        self.assertEqual(summary["decreases"], 2)
        self.assertEqual(summary["top_increase"]["id"], "level-2-framing-1")
        self.assertEqual(summary["top_increase"]["change_percent"], 20)
        self.assertEqual(summary["top_decrease"]["change_percent"], -25)
        percents = sorted(item["change_percent"] for item in report["changes"])
        self.assertEqual(percents, [-25, -10, 10, 20])
        steel = next(item for item in report["changes"] if item["id"] == "steel-package")
        self.assertEqual(steel["change_percent"], 10)
        concrete = next(item for item in report["changes"] if item["id"] == "concrete-slab")
        self.assertEqual(concrete["change_percent"], -10)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "obs.csv"
            path.write_text(
                "id,entity_name,metric_value,currency,captured_at\n"
                "x,X,100,USD,2026-12-01T00:00:00Z\n"
                "x,X,109.99,USD,2026-12-02T00:00:00Z\n"
                "x,X,100,USD,2026-12-03T00:00:00Z\n",
                encoding="utf-8",
            )
            near = review_file(path, threshold=10)
            self.assertEqual(near["summary"]["material_changes"], 0)
            self.assertEqual(near["summary"]["within_threshold"], 2)
            path.write_text(
                "id,entity_name,metric_value,currency,captured_at\n"
                "x,X,100,USD,2026-12-01T00:00:00Z\n"
                "x,X,90.01,USD,2026-12-02T00:00:00Z\n",
                encoding="utf-8",
            )
            self.assertEqual(review_file(path, threshold=10)["summary"]["material_changes"], 0)

    def test_committed_review_outputs_match_generator(self):
        report = review_file(SAMPLE, threshold=10)
        self.assertEqual(review_json_text(report), (ROOT / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        bridge = review_file(REVISION_SAMPLE, threshold=10)
        self.assertEqual(review_flags_csv(bridge), (ROOT / "examples" / "expected_flags.csv").read_text(encoding="utf-8"))
        self.assertEqual(review_flags_csv(report), (ROOT / "examples" / "sample_flags.csv").read_text(encoding="utf-8"))
        self.assertEqual(review_markdown(report), (ROOT / "examples" / "sample_review_summary.md").read_text(encoding="utf-8"))
        self.assertEqual(report["attribution"]["price_usd"], "139.00")
        self.assertEqual(report["attribution"]["starter_repo"], "https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack")
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])

    def test_header_aliases_and_input_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "alias.csv"
            path.write_text(
                "series_id,Project Name,bid_amount,currency_code,revision_date\n"
                "x,Project X,\"1,500\",eur,2026-12-01\n"
                "x,Project X,1800,eur,2026-12-02T00:00:00Z\n",
                encoding="utf-8",
            )
            report = review_file(path, threshold=10)
            self.assertEqual(report["series"][0]["unit"], "EUR")
            self.assertEqual(report["changes"][0]["change_percent"], 20)
            self.assertEqual(report["changes"][0]["captured_at"], "2026-12-02T00:00:00Z")
            self.assertEqual(report["changes"][0]["previous_captured_at"], "2026-12-01T00:00:00Z")

            cases = {
                "conflict.csv": (
                    "id,entity_name,metric_value,currency,captured_at\n"
                    "x,X,100,USD,2026-12-01T00:00:00Z\n"
                    "x,X,101,USD,2026-12-01T00:00:00Z\n",
                    "conflicting values",
                ),
                "naive.csv": (
                    "id,entity_name,metric_value,currency,captured_at\n"
                    "x,X,100,USD,2026-12-01T00:00:00\n",
                    "time zone",
                ),
                "zero.csv": (
                    "id,entity_name,metric_value,currency,captured_at\n"
                    "x,X,0,USD,2026-12-01T00:00:00Z\n",
                    "greater than 0",
                ),
                "missing_unit.csv": (
                    "id,entity_name,metric_value,captured_at\n"
                    "x,X,100,2026-12-01T00:00:00Z\n",
                    "unit or currency",
                ),
                "entity_change.csv": (
                    "id,entity_name,metric_value,currency,captured_at\n"
                    "x,X,100,USD,2026-12-01T00:00:00Z\n"
                    "x,Y,110,USD,2026-12-02T00:00:00Z\n",
                    "entity_name changed",
                ),
            }
            for name, (content, message) in cases.items():
                path = Path(directory) / name
                path.write_text(content, encoding="utf-8")
                with self.subTest(name=name), self.assertRaises(ValidationError) as ctx:
                    review_file(path)
                self.assertIn(message, str(ctx.exception))


class WorksheetTest(unittest.TestCase):
    def test_sample_worksheet_routing(self):
        report = worksheet_file(WORKSHEET)
        summary = report["summary"]
        self.assertEqual(summary["revisions"], 5)
        self.assertEqual(summary["packages"], 4)
        self.assertEqual(summary["shared_packages"], 1)
        self.assertEqual(summary["expected_mismatches"], 1)
        self.assertEqual(summary["statuses"], {"Scope Review": 2, "Addendum Check": 1, "Ready": 2})
        by_id = {row["revision_id"]: row for row in report["rows"]}
        self.assertEqual(by_id["R01"]["status"], "Scope Review")
        self.assertEqual(by_id["R01"]["flags"], ["trade_mismatch", "shared_package"])
        self.assertEqual(by_id["R02"]["flags"], ["scope_mismatch", "shared_package"])
        self.assertEqual(by_id["R03"]["flags"], ["addendum_unchecked"])
        self.assertEqual(by_id["R04"]["flags"], [])
        self.assertEqual(by_id["R05"]["flags"], ["expected_mismatch"])
        self.assertTrue(worksheet_needs_follow_up(report))
        self.assertEqual(worksheet_csv(report), (ROOT / "examples" / "expected_worksheet.csv").read_text(encoding="utf-8"))
        self.assertEqual(worksheet_markdown(report), (ROOT / "examples" / "sample_worksheet_summary.md").read_text(encoding="utf-8"))
        self.assertEqual(worksheet_json_text(report), (ROOT / "examples" / "sample_worksheet_report.json").read_text(encoding="utf-8"))

    def test_worksheet_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "worksheet.csv"
            path.write_text(
                "revision_id,bid_package,trade_match,scope_match,addendum_checked\n"
                "R1,PKG,1,maybe,1\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValidationError) as ctx:
                worksheet_file(path)
            self.assertIn("scope_match", str(ctx.exception))
            path.write_text(
                "revision_id,bid_package,trade_match,scope_match,addendum_checked\n"
                "R1,PKG,maybe,1,1\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValidationError) as ctx:
                worksheet_file(path)
            self.assertIn("trade_match", str(ctx.exception))
            path.write_text(
                "revision_id,bid_package,trade_match,scope_match,addendum_checked\n"
                "R1,PKG,1,1,1\nR1,PKG,1,1,1\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValidationError) as ctx:
                worksheet_file(path)
            self.assertIn("duplicate revision_id", str(ctx.exception))


class BudgetTest(unittest.TestCase):
    def test_budget_sample_values(self):
        payload = budget_payload(BUDGET, {"minutes_saved": 5, "monthly_expenses_usd": 50})
        self.assertEqual(payload["formula"], "=B2*B3/60*B4-B5")
        self.assertEqual(payload["values"]["monthly_bid_changes"], 120)
        self.assertEqual(payload["values"]["minutes_saved"], 5)
        self.assertEqual(payload["values"]["hourly_cost_usd"], 30)
        self.assertEqual(payload["values"]["monthly_expenses_usd"], 50)
        self.assertEqual(payload["values"]["net_usd"], 250)
        self.assertEqual(payload["derived"]["hours_saved_per_month"], 10)
        self.assertEqual(payload["derived"]["labor_savings_usd"], 300)
        self.assertEqual(payload["pack_price_usd"], 139)
        self.assertEqual(payload["payback_days"], 16.68)
        self.assertEqual(payload["first_year_net_usd"], 2861)
        committed = json.loads((ROOT / "examples" / "sample_budget.json").read_text(encoding="utf-8"))
        self.assertEqual({**payload, "workbook": "examples/time_budget_template.csv"}, committed)

    def test_budget_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "budget.csv"
            path.write_text("input,value\nnet_usd,=B2*2\n", encoding="utf-8")
            with self.assertRaises(ValidationError):
                budget_payload(path, {"missing_label": 1})
            path.write_text("input,value\namount,5\nnet_usd,=B9*2\n", encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                budget_payload(path)
            self.assertIn("B9", str(ctx.exception))
            path.write_text("input,value\nnet_usd,=B2+1\n", encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                budget_payload(path)
            self.assertIn("Circular", str(ctx.exception))
            path.write_text("input,value\nnet_usd,=1/0\n", encoding="utf-8")
            with self.assertRaises(ValidationError) as ctx:
                budget_payload(path)
            self.assertIn("Division by zero", str(ctx.exception))


class LocalApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.state = build_server(SAMPLE, port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def test_health_schema_summary(self):
        status, headers, body = request(self.port, "/health")
        self.assertEqual(status, 200)
        self.assertEqual(headers["content-type"], "application/json; charset=utf-8")
        self.assertEqual(body, {
            "status": "ok", "tool": "takeoffops", "version": "2.0.0",
            "observations": 11, "material_changes": 4,
        })
        status, _, schema = request(self.port, "/schema")
        self.assertEqual(status, 200)
        self.assertEqual(schema["required_columns"], ["id", "metric_value", "captured_at"])
        self.assertIn("/changes", schema["routes"])
        status, _, summary = request(self.port, "/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["summary"]["material_changes"], 4)
        self.assertEqual(summary["attribution"]["price_usd"], "139.00")

    def test_observations_and_series_routes(self):
        status, _, body = request(self.port, "/observations")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 11)
        self.assertEqual(body["returned"], 11)
        status, _, body = request(self.port, "/observations?limit=2")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 11)
        self.assertEqual(body["returned"], 2)
        status, _, body = request(self.port, "/observations?id=level-2-framing-1")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 4)
        status, _, body = request(self.port, "/observations?unit=EUR")
        self.assertEqual(body["count"], 0)
        status, _, body = request(self.port, "/observations/level-2-framing-1")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 4)
        self.assertEqual(body["id"], "level-2-framing-1")
        status, _, body = request(self.port, "/observations/missing")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")
        status, _, body = request(self.port, "/series")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 3)

    def test_changes_filters_and_errors(self):
        status, _, body = request(self.port, "/changes")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 8)
        status, _, body = request(self.port, "/changes?material=true")
        self.assertEqual(body["count"], 4)
        self.assertTrue(all(row["material"] for row in body["changes"]))
        status, _, body = request(self.port, "/changes?material=false")
        self.assertEqual(body["count"], 4)
        self.assertTrue(all(not row["material"] for row in body["changes"]))
        status, _, body = request(self.port, "/changes?direction=decrease")
        self.assertEqual(body["count"], 3)
        status, _, body = request(self.port, "/changes?material=true&direction=decrease")
        self.assertEqual(body["count"], 2)
        status, _, body = request(self.port, "/changes?id=steel-package&limit=1")
        self.assertEqual(body["count"], 2)
        self.assertEqual(body["returned"], 1)
        status, _, body = request(self.port, "/changes?material=maybe")
        self.assertEqual(status, 400)
        self.assertEqual(body["error"], "invalid_query")
        status, _, body = request(self.port, "/changes?limit=0")
        self.assertEqual(status, 400)
        status, _, body = request(self.port, "/changes?direction=sideways")
        self.assertEqual(status, 400)
        status, _, body = request(self.port, "/nope")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")

    def test_non_get_methods_are_405(self):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            status, headers, body = request(self.port, "/health", method=method)
            self.assertEqual(status, 405, method)
            self.assertEqual(headers["allow"], "GET")
            self.assertEqual(body, {"error": "method_not_allowed", "allowed": ["GET"]})


class CliReviewTest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "takeoffops", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_review_outputs_and_strict(self):
        with tempfile.TemporaryDirectory() as directory:
            flags = Path(directory) / "flags.csv"
            report = Path(directory) / "review.json"
            run = self.run_cli(
                "review", "examples/sample_observations.csv", "--threshold", "10",
                "--csv", str(flags), "--json", str(report), "--strict", "--quiet",
            )
            self.assertEqual(run.returncode, 1, run.stderr)
            self.assertEqual(flags.read_text(encoding="utf-8"), (ROOT / "examples" / "sample_flags.csv").read_text(encoding="utf-8"))
            self.assertEqual(report.read_text(encoding="utf-8"), (ROOT / "examples" / "sample_review.json").read_text(encoding="utf-8"))
        ok = self.run_cli("review", "examples/bid_revision_sample.csv", "--threshold", "30", "--strict", "--quiet")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        bad = self.run_cli("review", "examples/missing.csv")
        self.assertEqual(bad.returncode, 2)

    def test_worksheet_budget_and_serve_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            worksheet = Path(directory) / "worksheet.csv"
            run = self.run_cli(
                "worksheet", "examples/revision_worksheet.csv", "--csv", str(worksheet), "--strict", "--quiet",
            )
            self.assertEqual(run.returncode, 1, run.stderr)
            self.assertEqual(worksheet.read_text(encoding="utf-8"), (ROOT / "examples" / "expected_worksheet.csv").read_text(encoding="utf-8"))
        budget = self.run_cli(
            "budget", "examples/time_budget_template.csv", "--set", "minutes_saved=5",
            "--set", "monthly_expenses_usd=50",
        )
        self.assertEqual(budget.returncode, 0, budget.stderr)
        payload = json.loads(budget.stdout)
        self.assertEqual(payload["payback_days"], 16.68)
        self.assertEqual(payload["first_year_net_usd"], 2861)
        bad = self.run_cli("budget", "examples/time_budget_template.csv", "--set", "unknown=1")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("Unknown input label", bad.stderr)
        port = self.run_cli("serve", "examples/sample_observations.csv", "--port", "99999")
        self.assertEqual(port.returncode, 2)


if __name__ == "__main__":
    unittest.main()
