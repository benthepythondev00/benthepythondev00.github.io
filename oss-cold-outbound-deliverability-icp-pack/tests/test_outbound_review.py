"""Unit, CLI, API and asset tests for the cold outbound delivery review starter."""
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

import outbound_review as review  # noqa: E402

OBSERVATIONS = ROOT / "examples" / "observations.csv"
PARTNER = ROOT / "examples" / "partner_cohort.csv"
EXPECTED = ROOT / "examples" / "expected_flags.csv"
PACK = ROOT / "examples" / "pack_schema_sample.csv"
SCRIPT = ROOT / "outbound_review.py"


def write_csv(path: Path, header: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_cli(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=30,
    )


class ParseTests(unittest.TestCase):
    def test_parse_number_accepts_plain_dollar_commas_and_zero(self):
        self.assertEqual(review.parse_number("100", "metric_value", 2), Decimal("100"))
        self.assertEqual(review.parse_number("$1,250.50", "metric_value", 2), Decimal("1250.50"))
        self.assertEqual(review.parse_number("0", "metric_value", 2), Decimal("0"))

    def test_parse_number_rejects_bad_values_with_line_number(self):
        for bad in ("", "abc", "-1", "NaN", "Infinity"):
            with self.subTest(bad=bad):
                with self.assertRaises(review.InputError) as ctx:
                    review.parse_number(bad, "metric_value", 9)
                self.assertIn("Line 9", str(ctx.exception))

    def test_parse_number_rejects_zero_when_not_allowed(self):
        with self.assertRaises(review.InputError) as ctx:
            review.parse_number("0", "metric_value", 3, allow_zero=False)
        self.assertIn("greater than 0", str(ctx.exception))

    def test_parse_timestamp_accepts_date_z_and_offset(self):
        dt, canonical = review.parse_timestamp("2026-12-05", "captured_at", 2)
        self.assertEqual(canonical, "2026-12-05T00:00:00Z")
        self.assertEqual(dt.hour, 0)
        dt2, canonical2 = review.parse_timestamp("2026-12-01T09:15:00Z", "captured_at", 2)
        self.assertEqual(canonical2, "2026-12-01T09:15:00Z")
        dt3, canonical3 = review.parse_timestamp("2026-12-01T11:15:00+02:00", "captured_at", 3)
        self.assertEqual(canonical3, "2026-12-01T09:15:00Z")
        self.assertEqual(dt2, dt3)

    def test_parse_timestamp_rejects_naive_and_bad_values(self):
        for bad in ("", "2026-12-01T09:15:00", "yesterday", "2026-13-01"):
            with self.subTest(bad=bad):
                with self.assertRaises(review.InputError):
                    review.parse_timestamp(bad, "captured_at", 4)


class LoadTests(unittest.TestCase):
    def test_example_review_summary_and_rows(self):
        fieldnames, records = review.load_rows(OBSERVATIONS)
        result = review.review_records(fieldnames, records, 10.0)
        summary = result["summary"]
        self.assertEqual(summary["observations"], 12)
        self.assertEqual(summary["series"], 5)
        self.assertEqual(summary["changes"], 7)
        self.assertEqual(summary["material_changes"], 3)
        self.assertEqual(summary["within_threshold"], 4)
        self.assertEqual(summary["baselines"], 5)
        self.assertEqual(summary["duplicate_observations"], 1)
        self.assertEqual(summary["units"], ["complaints", "hard_bounces", "soft_bounces"])
        self.assertEqual(summary["date_range"]["start"], "2026-12-01T09:00:00Z")
        self.assertEqual(summary["date_range"]["end"], "2026-12-20T09:00:00Z")
        self.assertEqual(summary["largest_increase"]["id"], "send.brightpath.example")
        self.assertEqual(summary["largest_increase"]["change_percent"], 20.0)
        self.assertEqual(summary["largest_decrease"]["change_percent"], -8.33)
        by_key = {
            (row["id"], row["unit"], row["captured_at"], row["metric_value"]): row
            for row in result["observations"]
        }
        baseline = by_key[("send.brightpath.example", "hard_bounces", "2026-12-01T09:00:00Z", 20.0)]
        self.assertEqual(baseline["flags"], ["baseline"])
        self.assertIsNone(baseline["previous_metric_value"])
        self.assertEqual(baseline["direction"], "baseline")
        rise = by_key[("send.brightpath.example", "hard_bounces", "2026-12-05T09:00:00Z", 24.0)]
        self.assertEqual(rise["change_percent"], 20.0)
        self.assertEqual(rise["material_change"], "yes")
        self.assertEqual(rise["direction"], "up")
        self.assertEqual(rise["flags"], ["material_change", "duplicate_observation"])
        within = by_key[("send.rampco.example", "hard_bounces", "2026-12-16T09:00:00Z", 276.0)]
        self.assertEqual(within["change_percent"], -8.0)
        self.assertEqual(within["material_change"], "no")
        self.assertEqual(within["flags"], ["within_threshold"])
        self.assertEqual(within["note"], "Within threshold")

    def test_partner_cohort_matches_committed_expected_flags(self):
        fieldnames, records = review.load_rows(PARTNER)
        result = review.review_records(fieldnames, records, 10.0)
        self.assertEqual(result["summary"]["observations"], 4)
        self.assertEqual(result["summary"]["changes"], 3)
        self.assertEqual(result["summary"]["material_changes"], 2)
        self.assertEqual(result["summary"]["within_threshold"], 1)
        self.assertEqual(len(result["changes"]), 2)
        with EXPECTED.open(newline="", encoding="utf-8") as handle:
            expected_rows = list(csv.DictReader(handle))
        self.assertEqual(len(expected_rows), 2)
        actual = {
            (
                row["captured_at"],
                str(int(row["metric_value"])),
                str(int(row["previous_metric_value"])),
                f"{row['change_percent']:.2f}",
                row["direction"],
            )
            for row in result["changes"]
        }
        wanted = {
            (
                row["captured_at"],
                row["metric_value"],
                row["previous_metric_value"],
                row["change_percent"],
                row["direction"],
            )
            for row in expected_rows
        }
        self.assertEqual(actual, wanted)

    def test_pack_schema_sample_loads_with_currency_as_unit(self):
        fieldnames, records = review.load_rows(PACK)
        result = review.review_records(fieldnames, records, 10.0)
        self.assertEqual(result["summary"]["observations"], 4)
        self.assertEqual(result["summary"]["series"], 4)
        self.assertEqual(result["summary"]["baselines"], 4)
        self.assertEqual(result["summary"]["units"], ["USD"])
        self.assertEqual(result["observations"][0]["captured_at"], "2026-12-01T09:15:00Z")
        self.assertEqual(result["observations"][0]["metric_value"], 52.75)
        self.assertEqual(result["observations"][0]["currency"], "USD")

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(
                path,
                ["id", "entity_name", "unit", "captured_at"],
                [["c1", "Alpha", "bounces", "2026-12-01T00:00:00Z"]],
            )
            with self.assertRaises(review.InputError) as ctx:
                review.load_rows(path)
            self.assertIn("metric_value", str(ctx.exception))

    def test_reserved_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(
                path,
                ["id", "metric_value", "captured_at", "material_change"],
                [["c1", "10", "2026-12-01T00:00:00Z", "yes"]],
            )
            with self.assertRaises(review.InputError) as ctx:
                review.load_rows(path)
            self.assertIn("material_change", str(ctx.exception))

    def test_more_values_than_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text(
                "id,metric_value,captured_at\nc1,10,2026-12-01T00:00:00Z,extra\n",
                encoding="utf-8",
            )
            with self.assertRaises(review.InputError) as ctx:
                review.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))

    def test_empty_file_and_no_rows_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.csv"
            empty.write_text("", encoding="utf-8")
            with self.assertRaises(review.InputError):
                review.load_rows(empty)
            header_only = Path(tmp) / "header.csv"
            header_only.write_text("id,metric_value,captured_at\n", encoding="utf-8")
            with self.assertRaises(review.InputError):
                review.load_rows(header_only)

    def test_entity_name_defaults_to_id_and_unit_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.csv"
            write_csv(
                path,
                ["id", "metric_value", "captured_at"],
                [["series-x", "10", "2026-12-01"], ["series-x", "11", "2026-12-02"]],
            )
            fieldnames, records = review.load_rows(path)
            result = review.review_records(fieldnames, records)
            self.assertEqual(result["observations"][0]["entity_name"], "series-x")
            self.assertEqual(result["observations"][0]["unit"], "default")
            self.assertEqual(result["summary"]["material_changes"], 1)


class ReviewRuleTests(unittest.TestCase):
    def review_rows(self, rows: list, header: list = None, min_percent: float = 10.0):
        header = header or ["id", "entity_name", "unit", "metric_value", "captured_at"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.csv"
            write_csv(path, header, rows)
            fieldnames, records = review.load_rows(path)
            return review.review_records(fieldnames, records, min_percent)

    def test_exact_ten_percent_is_flagged_in_both_directions(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "100", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "110", "2026-12-02T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "99", "2026-12-03T00:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["material_changes"], 2)
        self.assertEqual([row["change_percent"] for row in result["changes"]], [10.0, -10.0])
        self.assertEqual([row["direction"] for row in result["changes"]], ["up", "down"])

    def test_below_threshold_is_not_flagged(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "100", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "109.99", "2026-12-02T00:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["material_changes"], 0)
        self.assertEqual(result["summary"]["within_threshold"], 1)
        self.assertEqual(result["changes"], [])

    def test_custom_threshold_changes_flags(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "100", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "105", "2026-12-02T00:00:00Z"],
            ],
            min_percent=5.0,
        )
        self.assertEqual(result["summary"]["material_changes"], 1)
        self.assertEqual(result["changes"][0]["change_percent"], 5.0)

    def test_zero_previous_value_flags_from_zero(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "0", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "5", "2026-12-02T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "5", "2026-12-03T00:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["material_changes"], 1)
        self.assertEqual(result["summary"]["within_threshold"], 1)
        self.assertEqual(len(result["changes"]), 1)
        row = result["changes"][0]
        self.assertIsNone(row["change_percent"])
        self.assertEqual(row["direction"], "up")
        self.assertEqual(row["flags"], ["material_change", "from_zero"])
        self.assertEqual(result["observations"][2]["flags"], ["within_threshold"])

    def test_zero_to_zero_is_flat_and_within_threshold(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "0", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "0", "2026-12-02T00:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["material_changes"], 0)
        row = result["observations"][1]
        self.assertEqual(row["change_percent"], 0.0)
        self.assertEqual(row["direction"], "flat")
        self.assertEqual(row["flags"], ["within_threshold"])

    def test_change_percent_rounds_half_up_to_two_decimals(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "3", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "4", "2026-12-02T00:00:00Z"],
            ]
        )
        self.assertEqual(result["changes"][0]["change_percent"], 33.33)

    def test_series_group_by_id_and_unit_and_sorted_by_time(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "20", "2026-12-03T00:00:00Z"],
                ["s1", "S1", "hard_bounces", "10", "2026-12-01T00:00:00Z"],
                ["s1", "S1", "complaints", "4", "2026-12-01T00:00:00Z"],
                ["s2", "S2", "hard_bounces", "50", "2026-12-01T00:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["series"], 3)
        self.assertEqual(result["summary"]["baselines"], 3)
        self.assertEqual(result["summary"]["material_changes"], 1)
        row = result["changes"][0]
        self.assertEqual(row["id"], "s1")
        self.assertEqual(row["unit"], "hard_bounces")
        self.assertEqual(row["previous_metric_value"], 10.0)
        self.assertEqual(row["metric_value"], 20.0)
        self.assertEqual(row["change_percent"], 100.0)
        self.assertEqual(result["summary"]["largest_increase"]["change_percent"], 100.0)

    def test_equal_timestamps_near_utc_are_detected_across_offsets(self):
        result = self.review_rows(
            [
                ["s1", "S1", "hard_bounces", "10", "2026-12-01T11:00:00+02:00"],
                ["s1", "S1", "hard_bounces", "10", "2026-12-01T09:00:00Z"],
                ["s1", "S1", "hard_bounces", "12", "2026-12-01T10:00:00Z"],
            ]
        )
        self.assertEqual(result["summary"]["baselines"], 1)
        self.assertEqual(result["summary"]["duplicate_observations"], 1)
        self.assertEqual(result["changes"][0]["change_percent"], 20.0)

    def test_conflicting_observations_at_same_timestamp_are_rejected(self):
        with self.assertRaises(review.InputError) as ctx:
            self.review_rows(
                [
                    ["s1", "S1", "hard_bounces", "10", "2026-12-01T09:00:00Z"],
                    ["s1", "S1", "hard_bounces", "12", "2026-12-01T09:00:00Z"],
                ]
            )
        self.assertIn("Line 3", str(ctx.exception))
        self.assertIn("conflicting", str(ctx.exception))

    def test_entity_name_change_inside_series_is_rejected(self):
        with self.assertRaises(review.InputError) as ctx:
            self.review_rows(
                [
                    ["s1", "Alpha", "hard_bounces", "10", "2026-12-01T00:00:00Z"],
                    ["s1", "Beta", "hard_bounces", "12", "2026-12-02T00:00:00Z"],
                ]
            )
        self.assertIn("Line 3", str(ctx.exception))
        self.assertIn("entity_name", str(ctx.exception))

    def test_negative_threshold_is_rejected(self):
        with self.assertRaises(review.InputError):
            review.review_records(
                *review.load_rows(PARTNER),
                min_percent=-1,
            )

    def test_no_changes_markdown_message(self):
        result = self.review_rows(
            [["s1", "S1", "hard_bounces", "10", "2026-12-01T00:00:00Z"]]
        )
        markdown = review.review_markdown(result)
        self.assertIn("Largest increase: n/a", markdown)
        self.assertIn("None at or above 10%.", markdown)

    def test_output_columns_preserve_extra_fields(self):
        fieldnames, records = review.load_rows(OBSERVATIONS)
        result = review.review_records(fieldnames, records, 10.0)
        self.assertEqual(
            result["columns"],
            [
                "id",
                "entity_name",
                "unit",
                "metric_value",
                "captured_at",
                "previous_metric_value",
                "change_percent",
                "direction",
                "material_change",
                "flags",
                "note",
            ],
        )


class RenderAndCliTests(unittest.TestCase):
    def test_review_markdown_contains_verified_summary(self):
        result = review.review_records(*review.load_rows(OBSERVATIONS), min_percent=10.0)
        markdown = review.review_markdown(result)
        for line in (
            "- Observations: 12",
            "- Series: 5",
            "- Changes reviewed: 7",
            "- Material changes (abs >= 10%): 3",
            "- Within threshold: 4",
            "- Baselines: 5",
            "- Duplicate observations skipped: 1",
            "- Units: complaints, hard_bounces, soft_bounces",
            "- Date range: 2026-12-01T09:00:00Z to 2026-12-20T09:00:00Z",
            "- Largest increase: send.brightpath.example hard_bounces +20.00% (2026-12-05T09:00:00Z)",
            "- Largest decrease: send.brightpath.example hard_bounces -8.33% (2026-12-15T09:00:00Z)",
        ):
            self.assertIn(line, markdown)

    def test_rows_csv_formats_flags_and_numbers(self):
        result = review.review_records(*review.load_rows(PARTNER), min_percent=10.0)
        text = review.rows_csv(result["observations"], result["columns"])
        lines = text.strip().splitlines()
        self.assertEqual(
            lines[0],
            "id,entity_name,unit,metric_value,captured_at,previous_metric_value,change_percent,direction,material_change,flags",
        )
        self.assertIn("cohort-1,Partner cohort 1,hard_bounces,24,2026-12-02T09:00:00Z,20,20.00,up,yes,material_change", lines)
        self.assertIn("cohort-1,Partner cohort 1,hard_bounces,24,2026-12-03T09:00:00Z,24,0.00,flat,no,within_threshold", lines)

    def test_cli_validate_ok_and_errors(self):
        ok = run_cli("validate", str(OBSERVATIONS))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("OK: 12 observations across 5 series validated", ok.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            write_csv(
                bad,
                ["id", "metric_value", "captured_at"],
                [["s1", "12", "2026-12-01T09:00:00Z"], ["s1", "12", "2026-12-01T09:00:00Z"]],
            )
            result = run_cli("validate", str(bad))
            self.assertEqual(result.returncode, 0, result.stderr)
            write_csv(
                bad,
                ["id", "metric_value", "captured_at"],
                [["s1", "abc", "2026-12-01T09:00:00Z"]],
            )
            bad_result = run_cli("validate", str(bad))
            self.assertEqual(bad_result.returncode, 2)
            self.assertIn("Line 2", bad_result.stderr)

    def test_cli_review_writes_csv_md_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "reports"
            result = run_cli(
                "review",
                str(OBSERVATIONS),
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
            self.assertIn("- Material changes (abs >= 10%): 3", result.stdout)
            csv_text = (out / "review.csv").read_text(encoding="utf-8")
            self.assertEqual(len(csv_text.strip().splitlines()), 13)
            self.assertIn("material_change", csv_text)
            md_text = (out / "summary.md").read_text(encoding="utf-8")
            self.assertIn("## Flagged changes", md_text)
            payload = json.loads((out / "review.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["material_changes"], 3)
            self.assertEqual(len(payload["changes"]), 3)
            self.assertEqual(len(payload["series"]), 5)
            self.assertEqual(len(payload["observations"]), 12)

    def test_cli_review_quiet_and_missing_file(self):
        unique = review.review_records(*review.load_rows(PARTNER), min_percent=10.0)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.json"
            result = run_cli("review", str(PARTNER), "--json", str(out), "--quiet")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"], unique["summary"])
        missing = run_cli("review", "does-not-exist.csv")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("Cannot open", missing.stderr)

    def test_cli_review_invalid_threshold_exits_2(self):
        result = run_cli("review", str(PARTNER), "--min-percent", "-5")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--min-percent", result.stderr)

    def test_cli_scaffold_copies_templates_and_guards_existing_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            created = run_cli("scaffold", str(target))
            self.assertEqual(created.returncode, 0, created.stderr)
            for name in ("partner_cohort.csv", "expected_flags.csv", "README.md"):
                self.assertTrue((target / name).is_file(), name)
            self.assertEqual(
                (target / "partner_cohort.csv").read_text(encoding="utf-8"),
                PARTNER.read_text(encoding="utf-8"),
            )
            refused = run_cli("scaffold", str(target))
            self.assertEqual(refused.returncode, 2)
            self.assertIn("already exists", refused.stderr)
            forced = run_cli("scaffold", str(target), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_cli_version(self):
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("outbound-review 1.0.0", result.stdout)


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = review.review_records(*review.load_rows(OBSERVATIONS), min_percent=10.0)
        cls.server = review.build_server(cls.result, 10.0, host="127.0.0.1", port=0)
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

    def test_health(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["observations"], 12)
        self.assertEqual(body["series"], 5)
        self.assertEqual(body["min_percent"], 10.0)

    def test_schema(self):
        status, body = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertEqual(body["required"], ["id", "metric_value", "captured_at"])
        self.assertIn("x-review-rules", body)

    def test_summary(self):
        status, body = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(body["material_changes"], 3)
        self.assertEqual(body["changes"], 7)

    def test_observations_and_filtered_id(self):
        status, body = self.get("/observations")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 12)
        self.assertEqual(len(body["observations"]), 12)
        status, filtered = self.get("/observations/send.newco.example")
        self.assertEqual(status, 200)
        self.assertEqual(filtered["id"], "send.newco.example")
        self.assertEqual(filtered["count"], 2)
        self.assertEqual(filtered["observations"][0]["unit"], "soft_bounces")

    def test_missing_observation_returns_404_json(self):
        status, body = self.get("/observations/unknown-series")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "observation_not_found")

    def test_changes_sorted_by_magnitude(self):
        status, body = self.get("/changes")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 3)
        values = [row["change_percent"] for row in body["changes"]]
        self.assertEqual(values, [20.0, 20.0, 13.64])

    def test_series(self):
        status, body = self.get("/series")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 5)
        ids = {row["id"] for row in body["series"]}
        self.assertIn("send.brightpath.example", ids)

    def test_unknown_route_returns_404_json(self):
        status, body = self.get("/nope")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")


class AssetContractTests(unittest.TestCase):
    def test_manifests_match_server_routes(self):
        openapi = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertEqual(
            set(openapi["paths"]),
            {
                "/health",
                "/schema",
                "/summary",
                "/observations",
                "/observations/{id}",
                "/changes",
                "/series",
            },
        )
        postman = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw = json.dumps(postman)
        for route in (
            "/health",
            "/schema",
            "/summary",
            "/observations",
            "/observations/{{seriesId}}",
            "/changes",
            "/series",
        ):
            self.assertIn(route, raw)
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        self.assertEqual(apis["apis"][0]["humanURL"], review.PRODUCT_URL)
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("outbound_review.py", " ".join(context7["rules"]))
        self.assertGreaterEqual(len(context7["rules"]), 6)

    def test_readme_skill_and_llms_link_live_product_and_starter(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested = (ROOT / "skills" / "cold-outbound-deliverability-icp-ops" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        self.assertTrue(skill.startswith("---\nname: cold-outbound-deliverability-icp-ops\n"))
        for text in (readme, skill, llms):
            self.assertIn(review.PRODUCT_URL, text)
            self.assertIn("$99", text)
            self.assertIn(
                "https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack",
                text,
            )
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)
        self.assertIn("10%", readme)
        self.assertIn("650 synthetic observations", readme)

    def test_no_web_ui_files_in_starter(self):
        for pattern in (
            "*.html",
            "*.htm",
            "*.css",
            "*.scss",
            "*.jsx",
            "*.tsx",
            "*.vue",
            "*.svelte",
            "*.astro",
            "*.woff",
            "*.woff2",
            "*.png",
        ):
            self.assertEqual(list(ROOT.rglob(pattern)), [], pattern)


if __name__ == "__main__":
    unittest.main()
