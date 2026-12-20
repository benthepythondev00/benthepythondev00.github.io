#!/usr/bin/env python3
"""Unit and contract tests for the Instagram video insights change-review CLI."""
from __future__ import annotations

import contextlib
import csv
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ASSET = Path(__file__).resolve().parents[1]
CLI = ASSET / "reelops.py"
EXAMPLES = ASSET / "examples"


def load_module():
    spec = importlib.util.spec_from_file_location("reelops_under_test", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


reelops = load_module()


def write_temp(directory: str, name: str, content: str) -> Path:
    path = Path(directory) / name
    path.write_text(content, encoding="utf-8")
    return path


class ReviewSampleTest(unittest.TestCase):
    def test_studio_reel_sample_matches_expected_flags(self):
        report = reelops.review_file(str(EXAMPLES / "studio_reel_sample.csv"))
        self.assertEqual(report["summary"]["observations"], 4)
        self.assertEqual(report["summary"]["series"], 1)
        self.assertEqual(report["summary"]["comparisons"], 3)
        self.assertEqual(report["summary"]["material_changes"], 2)
        self.assertEqual(report["summary"]["within_threshold"], 1)
        self.assertEqual(report["summary"]["duplicates_skipped"], 0)
        self.assertEqual(
            [change["change_percent"] for change in report["changes"]], [20, -25]
        )
        self.assertEqual(
            reelops.flags_csv_text(report["changes"]),
            (EXAMPLES / "expected_flags.csv").read_text(encoding="utf-8"),
        )

    def test_sample_observations_match_committed_review_and_flags(self):
        report = reelops.review_file(str(EXAMPLES / "sample_observations.csv"))
        summary = report["summary"]
        self.assertEqual(summary["observations"], 12)
        self.assertEqual(summary["series"], 3)
        self.assertEqual(summary["comparisons"], 9)
        self.assertEqual(summary["material_changes"], 5)
        self.assertEqual(summary["within_threshold"], 4)
        self.assertEqual(summary["increases"], 3)
        self.assertEqual(summary["decreases"], 2)
        self.assertEqual(summary["top_increase"]["id"], "reel-101")
        self.assertEqual(summary["top_increase"]["change_percent"], 20)
        self.assertEqual(summary["top_decrease"]["change_percent"], -25)
        committed_report = json.loads(
            (EXAMPLES / "sample_review.json").read_text(encoding="utf-8")
        )
        self.assertEqual(committed_report, reelops.report_for_json(report))
        self.assertEqual(
            (EXAMPLES / "sample_flags.csv").read_text(encoding="utf-8"),
            reelops.flags_csv_text(report["changes"]),
        )
        self.assertEqual(
            (EXAMPLES / "sample_summary.md").read_text(encoding="utf-8"),
            reelops.render_markdown(report),
        )
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])

    def test_400_synthetic_observations_produce_200_flags(self):
        lines = ["id,entity_name,video_plays,unit,captured_at"]
        for series_index in range(100):
            row_id = f"reel-{series_index:03d}"
            values = (1000, 1200, 1200, 900)
            for day, value in enumerate(values, 1):
                lines.append(
                    f"{row_id},Reel {series_index},{value},plays,2026-01-0{day}T09:00:00Z"
                )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "observations.csv", "\n".join(lines) + "\n")
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["observations"], 400)
        self.assertEqual(report["summary"]["series"], 100)
        self.assertEqual(report["summary"]["comparisons"], 300)
        self.assertEqual(report["summary"]["material_changes"], 200)
        self.assertEqual(report["summary"]["within_threshold"], 100)

    def test_threshold_is_inclusive_in_both_directions(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1100,plays,2026-01-02T00:00:00Z\n"
            "a,One,990,plays,2026-01-03T00:00:00Z\n"
            "b,Two,1000,plays,2026-01-01T00:00:00Z\n"
            "b,Two,1099,plays,2026-01-02T00:00:00Z\n"
            "c,Three,1000,plays,2026-01-01T00:00:00Z\n"
            "c,Three,899,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path), threshold=10)
        percents = [(item["id"], item["change_percent"]) for item in report["changes"]]
        self.assertEqual(percents, [("a", 10), ("a", -10), ("c", -10.1)])

    def test_percent_rounds_half_up_to_two_decimals(self):
        from decimal import Decimal

        self.assertEqual(
            str(reelops.round2((Decimal(1) - Decimal(3)) / Decimal(3) * Decimal(100))),
            "-66.67",
        )
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,300,plays,2026-01-01T00:00:00Z\n"
            "a,One,331,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["changes"][0]["change_percent"], 10.33)

    def test_out_of_order_rows_are_sorted_by_utc_instant(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,4500,plays,2026-01-02T12:00:00+02:00\n"
            "a,One,5000,plays,2026-01-02T08:00:00Z\n"
            "a,One,6000,plays,2026-01-02T09:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["comparisons"], 2)
        self.assertEqual(
            [item["change_percent"] for item in report["changes"]], [20, -25]
        )

    def test_duplicate_rows_are_skipped_and_counted(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1200,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["duplicates_skipped"], 1)
        self.assertEqual(report["summary"]["observations"], 2)
        self.assertEqual(report["summary"]["material_changes"], 1)

    def test_conflicting_values_at_one_timestamp_fail_with_line_number(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1100,plays,2026-01-01T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            with self.assertRaises(reelops.InputError) as caught:
                reelops.review_file(str(path))
        self.assertIn("Line 3", str(caught.exception))
        self.assertIn("conflicting video_plays", str(caught.exception))

    def test_series_grouped_by_id_and_unit(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1200,plays,2026-01-02T00:00:00Z\n"
            "a,One,1000,promoted_plays,2026-01-01T00:00:00Z\n"
            "a,One,900,promoted_plays,2026-01-02T00:00:00Z\n"
            "b,Two,200,plays,2026-01-01T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["series"], 3)
        self.assertEqual(report["summary"]["material_changes"], 2)
        keys = [(item["id"], item["unit"]) for item in report["changes"]]
        self.assertEqual(keys, [("a", "plays"), ("a", "promoted_plays")])

    def test_flat_series_is_valid_with_no_flags(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1000,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["comparisons"], 1)
        self.assertEqual(report["summary"]["material_changes"], 0)
        self.assertEqual(report["summary"]["top_increase"], None)
        self.assertEqual(report["summary"]["top_decrease"], None)
        self.assertIn(
            "No material changes at or above the threshold.",
            reelops.render_markdown(report),
        )


class ParsingTest(unittest.TestCase):
    def test_header_aliases_are_case_insensitive(self):
        csv_text = (
            "Episode ID,Video Title,Views,Metric-Unit,Timestamp\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1200,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            report = reelops.review_file(str(path))
        self.assertEqual(report["summary"]["observations"], 2)
        self.assertEqual(report["summary"]["material_changes"], 1)

    def test_json_list_wrapper_and_jsonl_inputs(self):
        rows = [
            {
                "id": "a",
                "entity_name": "One",
                "video_plays": 1000,
                "unit": "plays",
                "captured_at": "2026-01-01T00:00:00Z",
            },
            {
                "id": "a",
                "entity_name": "One",
                "video_plays": 1200,
                "unit": "plays",
                "captured_at": "2026-01-02T00:00:00Z",
            },
        ]
        with tempfile.TemporaryDirectory() as directory:
            for name, text in (
                ("list.json", json.dumps(rows)),
                ("wrapped.json", json.dumps({"observations": rows})),
                ("rows.ndjson", "\n".join(json.dumps(row) for row in rows)),
            ):
                path = write_temp(directory, name, text)
                report = reelops.review_file(str(path))
                self.assertEqual(report["summary"]["material_changes"], 1, name)

    def test_stdin_input_via_dash(self):
        csv_text = (
            "id,entity_name,video_plays,unit,captured_at\n"
            "a,One,1000,plays,2026-01-01T00:00:00Z\n"
            "a,One,1200,plays,2026-01-02T00:00:00Z\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(directory, "in.csv", csv_text)
            result = subprocess.run(
                [sys.executable, str(CLI), "review", "-", "--quiet"],
                input=path.read_text(encoding="utf-8"),
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_rows_fail_before_writing_any_output(self):
        bad_inputs = {
            "missing_column.csv": (
                "id,entity_name,unit,captured_at\n"
                "a,One,plays,2026-01-01T00:00:00Z\n",
                "Missing required column(s): video_plays",
            ),
            "blank_id.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                ",One,1000,plays,2026-01-01T00:00:00Z\n",
                "id is required",
            ),
            "zero_plays.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,0,plays,2026-01-01T00:00:00Z\n",
                "positive number",
            ),
            "negative_plays.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,-5,plays,2026-01-01T00:00:00Z\n",
                "positive number",
            ),
            "nan_plays.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,nan,plays,2026-01-01T00:00:00Z\n",
                "positive number",
            ),
            "naive_timestamp.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,1000,plays,2026-01-01T00:00:00\n",
                "time zone",
            ),
            "bad_timestamp.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,1000,plays,not-a-date\n",
                "ISO 8601",
            ),
            "short_row.csv": (
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,1000\n",
                "expected 5 columns",
            ),
            "header_only.csv": (
                "id,entity_name,video_plays,unit,captured_at\n",
                "no observations",
            ),
            "empty.csv": ("", "empty"),
        }
        for name, (content, expected) in bad_inputs.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                path = write_temp(directory, name, content)
                csv_out = Path(directory) / "flags.csv"
                json_out = Path(directory) / "report.json"
                result = subprocess.run(
                    [
                        sys.executable,
                        str(CLI),
                        "review",
                        str(path),
                        "--csv",
                        str(csv_out),
                        "--json",
                        str(json_out),
                        "--quiet",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(expected, result.stderr)
                self.assertFalse(csv_out.exists())
                self.assertFalse(json_out.exists())

    def test_bad_threshold_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_temp(
                directory,
                "in.csv",
                "id,entity_name,video_plays,unit,captured_at\n"
                "a,One,1000,plays,2026-01-01T00:00:00Z\n",
            )
            with self.assertRaises(reelops.InputError):
                reelops.review_file(str(path), threshold=-1)
            result = subprocess.run(
                [sys.executable, str(CLI), "review", str(path), "--threshold", "-1", "--quiet"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)

    def test_missing_input_file_returns_exit_two(self):
        result = subprocess.run(
            [sys.executable, str(CLI), "review", "does-not-exist.csv", "--quiet"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Input file not found", result.stderr)


class BudgetTest(unittest.TestCase):
    def test_default_template_returns_zero_net_and_formula(self):
        grid = reelops.load_grid(str(EXAMPLES / "time_budget_template.csv"))
        resolved = reelops.resolve_budget_grid(grid)
        self.assertEqual(resolved["formula"], "=B2*B3/60*B4-B5")
        self.assertEqual(resolved["values"]["monthly_reviews"], 120.0)
        self.assertEqual(resolved["values"]["minutes_saved"], 0.0)
        self.assertEqual(resolved["values"]["net_usd"], 0.0)

    def test_example_overrides_return_250(self):
        grid = reelops.load_grid(str(EXAMPLES / "time_budget_template.csv"))
        resolved = reelops.resolve_budget_grid(
            grid, {"minutes_saved": 5, "monthly_expenses_usd": 50}
        )
        self.assertEqual(resolved["values"]["net_usd"], 250.0)
        self.assertEqual(resolved["values"]["minutes_saved"], 5.0)
        self.assertEqual(resolved["values"]["monthly_expenses_usd"], 50.0)

    def test_cli_budget_outputs_json_and_writes_file(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "budget.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(CLI),
                    "budget",
                    str(EXAMPLES / "time_budget_template.csv"),
                    "--set",
                    "minutes_saved=5",
                    "--set",
                    "monthly_expenses_usd=50",
                    "--json",
                    str(out),
                    "--quiet",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(payload["values"]["net_usd"], 250.0)
        self.assertEqual(payload["formula"], "=B2*B3/60*B4-B5")
        self.assertEqual(payload["attribution"]["price_usd"], "59.00")

    def test_unknown_override_label_and_bad_override_fail(self):
        grid = reelops.load_grid(str(EXAMPLES / "time_budget_template.csv"))
        with self.assertRaises(reelops.InputError):
            reelops.resolve_budget_grid(grid, {"not_a_label": 1})
        result = subprocess.run(
            [sys.executable, str(CLI), "budget", str(EXAMPLES / "time_budget_template.csv"), "--set", "minutes_saved=x"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)

    def test_custom_grid_supports_parentheses_and_division(self):
        grid = [
            ["input", "value", "extra"],
            ["a", "10", "5"],
            ["b", "4", ""],
            ["net_usd", "=(B2+B3)*B2/2", ""],
        ]
        resolved = reelops.resolve_budget_grid(grid, {"b": 6})
        self.assertEqual(resolved["values"]["net_usd"], 80.0)

    def test_circular_reference_is_rejected(self):
        grid = [["input", "value"], ["a", "=B3+1"], ["b", "=B2+1"]]
        with self.assertRaises(reelops.InputError) as caught:
            reelops.resolve_budget_grid(grid)
        self.assertIn("Circular", str(caught.exception))

    def test_unsafe_formula_is_rejected(self):
        grid = [["input", "value"], ["net_usd", "=__import__('os').system('echo hi')"]]
        with self.assertRaises(reelops.InputError):
            reelops.resolve_budget_grid(grid)


class LocalApiTest(unittest.TestCase):
    def setUp(self):
        self.server, self.state = reelops.build_server(
            str(EXAMPLES / "studio_reel_sample.csv"), port=0
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def get(self, path: str):
        with urlopen(f"{self.base}{path}") as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def test_health_schema_and_summary(self):
        status, health = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(health, {"status": "ok", "tool": "reelops", "version": "1.0.0"})
        status, schema = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertEqual(schema["required_columns"], list(reelops.REQUIRED_COLUMNS))
        self.assertEqual(schema["default_threshold_percent"], 10)
        status, summary = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["summary"]["observations"], 4)
        self.assertEqual(summary["summary"]["material_changes"], 2)
        self.assertEqual(summary["attribution"]["price_usd"], "59.00")

    def test_observations_batches_and_changes(self):
        status, payload = self.get("/observations")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 4)
        self.assertEqual(payload["observations"][0]["id"], "sample-1")
        status, one = self.get("/observations/sample-1")
        self.assertEqual(one["count"], 4)
        self.assertEqual([row["video_plays"] for row in one["observations"]], [5000, 6000, 6000, 4500])
        status, changes = self.get("/changes")
        self.assertEqual(changes["count"], 2)
        self.assertEqual([item["change_percent"] for item in changes["changes"]], [20, -25])
        status, series = self.get("/series")
        self.assertEqual(series["count"], 1)
        self.assertEqual(series["series"][0]["flag_count"], 2)

    def test_unknown_route_and_method_return_json_errors(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(f"{self.base}/nope")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "not_found")
        with self.assertRaises(HTTPError) as caught:
            urlopen(f"{self.base}/observations/missing")
        self.assertEqual(caught.exception.code, 404)
        request = Request(f"{self.base}/summary", method="POST", data=b"{}")
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 405)
        payload = json.loads(caught.exception.read())
        self.assertEqual(payload, {"error": "method_not_allowed", "allowed": ["GET"]})


class CliContractTest(unittest.TestCase):
    def test_review_cli_writes_all_outputs_and_strict_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            directory_path = Path(directory)
            csv_out = directory_path / "flags.csv"
            md_out = directory_path / "summary.md"
            json_out = directory_path / "report.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(CLI),
                    "review",
                    str(EXAMPLES / "studio_reel_sample.csv"),
                    "--csv",
                    str(csv_out),
                    "--md",
                    str(md_out),
                    "--json",
                    str(json_out),
                    "--quiet",
                    "--strict",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(
                csv_out.read_text(encoding="utf-8"),
                (EXAMPLES / "expected_flags.csv").read_text(encoding="utf-8"),
            )
            self.assertIn("Material changes: 2", md_out.read_text(encoding="utf-8"))
            report = json.loads(json_out.read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["material_changes"], 2)
        self.assertNotIn("all_changes", report)
        self.assertNotIn("observations", report)

    def test_review_stdout_markdown_and_deterministic_outputs(self):
        first = subprocess.run(
            [sys.executable, str(CLI), "review", str(EXAMPLES / "studio_reel_sample.csv")],
            capture_output=True,
            text=True,
        )
        second = subprocess.run(
            [sys.executable, str(CLI), "review", str(EXAMPLES / "studio_reel_sample.csv")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(first.returncode, 0)
        self.assertEqual(first.stdout, second.stdout)
        self.assertIn("# Instagram Video Insights Change Review", first.stdout)
        self.assertIn("| sample-1 | Studio reel 1 | plays | 2026-01-02T09:00:00Z | 5,000 | 6,000 | +20.00% |", first.stdout)

    def test_scaffold_copies_examples_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "work"
            result = subprocess.run(
                [sys.executable, str(CLI), "scaffold", str(target)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(len(payload["files"]), 4)
            for name in (
                "studio_reel_sample.csv",
                "expected_flags.csv",
                "time_budget_template.csv",
                "sample_observations.csv",
            ):
                self.assertTrue((target / name).is_file())
            again = subprocess.run(
                [sys.executable, str(CLI), "scaffold", str(target)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(again.returncode, 2)
            forced = subprocess.run(
                [sys.executable, str(CLI), "scaffold", str(target), "--force"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_version_flag(self):
        result = subprocess.run(
            [sys.executable, str(CLI), "--version"], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "reelops 1.0.0")


if __name__ == "__main__":
    unittest.main()
