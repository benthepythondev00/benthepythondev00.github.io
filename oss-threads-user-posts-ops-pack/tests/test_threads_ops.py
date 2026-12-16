"""Unit, CLI, API and asset tests for the Threads User Posts Ops starter."""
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
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import threads_ops  # noqa: E402

AS_OF = date(2026, 12, 15)
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/fcdxen"
REPO_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
LANDING_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"


def write_csv(path: Path, header: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_cli(*args, input_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "threads_ops.py"), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        input=input_text,
    )


class ParseTests(unittest.TestCase):
    def test_parse_datetime_accepts_z_offset_naive_and_date(self):
        self.assertEqual(threads_ops.iso_z(threads_ops.parse_datetime("2026-12-01T09:00:00Z", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(threads_ops.iso_z(threads_ops.parse_datetime("2026-12-01T11:00:00+02:00", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(threads_ops.iso_z(threads_ops.parse_datetime("2026-12-01T09:00:00", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(threads_ops.iso_z(threads_ops.parse_datetime("2026-12-01", "x", 2)), "2026-12-01T00:00:00Z")

    def test_parse_datetime_rejects_bad_values_with_line_number(self):
        with self.assertRaises(threads_ops.InputError) as ctx:
            threads_ops.parse_datetime("12/01/2026", "posted_at", 7)
        self.assertIn("Line 7", str(ctx.exception))
        with self.assertRaises(threads_ops.InputError):
            threads_ops.parse_datetime("", "posted_at", 7)

    def test_parse_count_accepts_commas_blank_and_rejects_bad_values(self):
        self.assertEqual(threads_ops.parse_count("1,234", "likes", 2), 1234)
        self.assertEqual(threads_ops.parse_count("", "likes", 2), 0)
        with self.assertRaises(threads_ops.InputError):
            threads_ops.parse_count("-1", "likes", 2)
        with self.assertRaises(threads_ops.InputError):
            threads_ops.parse_count("3.5", "likes", 2)

    def test_parse_metric_value_requires_positive_decimal(self):
        self.assertEqual(threads_ops.parse_metric_value("100.00", "metric_value", 2), Decimal("100.00"))
        for bad in ("", "0", "-5", "abc", "NaN"):
            with self.subTest(bad=bad):
                with self.assertRaises(threads_ops.InputError):
                    threads_ops.parse_metric_value(bad, "metric_value", 2)

    def test_parse_currency_and_yes_no(self):
        self.assertEqual(threads_ops.parse_currency("usd", "currency", 2), "USD")
        with self.assertRaises(threads_ops.InputError):
            threads_ops.parse_currency("US", "currency", 2)
        self.assertTrue(threads_ops.parse_yes_no("YES", "is_reply", 2))
        self.assertFalse(threads_ops.parse_yes_no("", "is_reply", 2))
        with self.assertRaises(threads_ops.InputError):
            threads_ops.parse_yes_no("maybe", "is_reply", 2)


class ScoreTests(unittest.TestCase):
    def base_row(self, **overrides):
        row = {
            "post_id": "TH-1",
            "username": "@demo",
            "posted_at": "2026-12-03T14:30:00Z",
            "record_type": "post",
            "likes": "45",
            "replies": "6",
            "reposts": "4",
            "quotes": "1",
            "shares": "0",
            "views": "1000",
            "text": "Sample post",
            "url": "https://www.threads.com/@demo/post/TH-1",
        }
        row.update(overrides)
        return row

    def score(self, **overrides):
        raw = self.base_row(**overrides)
        mapped = threads_ops.map_columns(list(raw.keys()), threads_ops.ALIASES)
        return threads_ops.score_row(raw, mapped, 2, AS_OF, 1000, 1.0)

    def test_base_row_computes_engagement_and_no_flags(self):
        scored = self.score()
        self.assertEqual(scored["total_engagement"], 56)
        self.assertEqual(scored["engagement_rate_pct"], 5.6)
        self.assertEqual(scored["days_since_post"], 12)
        self.assertEqual(scored["engagement_per_day"], 4.67)
        self.assertEqual(scored["flags"], "")
        self.assertEqual(scored["posted_at"], "2026-12-03T14:30:00Z")

    def test_zero_engagement_and_low_rate(self):
        scored = self.score(likes="0", replies="0", reposts="0", quotes="0", shares="0", views="2500")
        flags = scored["flags"].split(",")
        self.assertIn("zero_engagement", flags)
        self.assertIn("low_engagement_rate", flags)
        self.assertEqual(scored["engagement_rate_pct"], 0.0)

    def test_no_views_leaves_rate_blank_and_flags_only_no_views(self):
        scored = self.score(views="0")
        self.assertIsNone(scored["engagement_rate_pct"])
        self.assertEqual(scored["flags"], "no_views")
        self.assertNotIn("low_engagement_rate", scored["flags"].split(","))

    def test_low_rate_and_high_engagement_thresholds(self):
        low = self.score(views="9000")
        self.assertEqual(low["flags"], "low_engagement_rate")
        high = self.score(likes="1200")
        self.assertIn("high_engagement", high["flags"].split(","))
        self.assertEqual(high["total_engagement"], 1211)

    def test_future_post_has_negative_days_and_blank_per_day(self):
        scored = self.score(posted_at="2026-12-20T09:00:00Z")
        self.assertEqual(scored["days_since_post"], -5)
        self.assertIsNone(scored["engagement_per_day"])
        self.assertIn("future_post", scored["flags"].split(","))

    def test_record_types_and_conflicts(self):
        reply = self.score(record_type="reply")
        self.assertIn("reply_post", reply["flags"].split(","))
        repost = self.score(record_type="", is_reply="no", is_repost="yes")
        self.assertEqual(repost["record_type"], "repost")
        self.assertIn("repost", repost["flags"].split(","))
        derived = self.score(record_type="", is_reply="yes", is_repost="no")
        self.assertEqual(derived["record_type"], "reply")
        with self.assertRaises(threads_ops.InputError):
            self.score(record_type="", is_reply="yes", is_repost="yes")
        with self.assertRaises(threads_ops.InputError):
            self.score(record_type="post", is_reply="yes")
        with self.assertRaises(threads_ops.InputError):
            self.score(record_type="quote")

    def test_required_values_and_duplicate_post_id(self):
        mapped = threads_ops.map_columns(list(self.base_row().keys()), threads_ops.ALIASES)
        with self.assertRaises(threads_ops.InputError):
            threads_ops.score_row(self.base_row(post_id=" "), mapped, 3, AS_OF, 1000, 1.0)
        with self.assertRaises(threads_ops.InputError):
            threads_ops.score_row(self.base_row(username=""), mapped, 3, AS_OF, 1000, 1.0)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "dup.csv"
            write_csv(
                bad,
                ["post_id", "username", "posted_at", "likes"],
                [["TH-1", "@a", "2026-12-01T09:00:00Z", "1"], ["TH-1", "@a", "2026-12-02T09:00:00Z", "2"]],
            )
            with self.assertRaises(threads_ops.InputError) as ctx:
                threads_ops.audit_report(str(bad), AS_OF, 1000, 1.0)
            self.assertIn("Line 3", str(ctx.exception))
            self.assertIn("duplicate post_id", str(ctx.exception))

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "missing.csv"
            write_csv(bad, ["post_id", "username"], [["TH-1", "@a"]])
            with self.assertRaises(threads_ops.InputError) as ctx:
                threads_ops.audit_report(str(bad), AS_OF, 1000, 1.0)
            self.assertIn("posted_at", str(ctx.exception))

    def test_alias_columns_are_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "aliases.csv"
            write_csv(
                path,
                ["id", "entity_name", "captured_at", "like_count", "view_count"],
                [["TH-9", "@demo", "2026-12-01T09:00:00Z", "10", "1000"]],
            )
            headers, rows, report = threads_ops.audit_report(str(path), AS_OF, 1000, 1.0)
            self.assertEqual(report["summary"]["total_posts"], 1)
            self.assertEqual(rows[0]["post_id"], "TH-9")
            self.assertIn("engagement_rate_pct", headers)

    def test_example_summary_matches_expected_numbers(self):
        _, rows, report = threads_ops.audit_report(str(ROOT / "examples" / "threads_posts.csv"), AS_OF, 1000, 1.0)
        summary = report["summary"]
        self.assertEqual(summary["total_posts"], 16)
        self.assertEqual(summary["originals"], 13)
        self.assertEqual(summary["replies_posted"], 2)
        self.assertEqual(summary["reposts_posted"], 1)
        self.assertEqual(summary["unique_usernames"], 3)
        self.assertEqual(summary["total_likes"], 6487)
        self.assertEqual(summary["total_replies"], 763)
        self.assertEqual(summary["total_reposts"], 515)
        self.assertEqual(summary["total_quotes"], 112)
        self.assertEqual(summary["total_shares"], 74)
        self.assertEqual(summary["total_views"], 786500)
        self.assertEqual(summary["total_engagement"], 7951)
        self.assertEqual(summary["avg_engagement_per_post"], 496.94)
        self.assertEqual(summary["median_engagement"], 95.0)
        self.assertEqual(summary["avg_engagement_rate_pct"], 1.01)
        self.assertEqual(summary["high_engagement_posts"], 2)
        self.assertEqual(summary["top_post"], {"post_id": "TH-1004", "total_engagement": 3985})
        self.assertEqual(
            summary["flag_counts"],
            {
                "future_post": 1,
                "zero_engagement": 1,
                "no_views": 2,
                "low_engagement_rate": 8,
                "high_engagement": 2,
                "reply_post": 2,
                "repost": 1,
            },
        )
        self.assertEqual(summary["accounts"]["@natgeo_fan"], {"posts": 5, "total_engagement": 6373})
        self.assertEqual(len(rows), 16)

    def test_threshold_options_change_flags(self):
        _, _, report = threads_ops.audit_report(str(ROOT / "examples" / "threads_posts.csv"), AS_OF, 500, 0.5)
        summary = report["summary"]
        self.assertEqual(summary["high_engagement_posts"], 4)
        self.assertEqual(summary["flag_counts"]["low_engagement_rate"], 1)

    def test_empty_csv_with_header_gives_zero_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.csv"
            write_csv(empty, ["post_id", "username", "posted_at"], [])
            _, rows, report = threads_ops.audit_report(str(empty), AS_OF, 1000, 1.0)
            self.assertEqual(rows, [])
            summary = report["summary"]
            self.assertEqual(summary["total_posts"], 0)
            self.assertEqual(summary["avg_engagement_per_post"], 0.0)
            self.assertEqual(summary["avg_engagement_rate_pct"], None)
            self.assertEqual(summary["top_post"], None)
            self.assertEqual(summary["flag_counts"], {})
            self.assertIn("n/a", threads_ops.render_summary_markdown(summary))


class CliTests(unittest.TestCase):
    def test_cli_writes_all_outputs_and_preserves_extra_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "posts.csv"
            write_csv(
                source,
                ["post_id", "username", "posted_at", "likes", "views", "campaign"],
                [["TH-1", "@a", "2026-12-01T09:00:00Z", "10", "1000", "winter"]],
            )
            out_dir = Path(tmp) / "out"
            proc = run_cli(
                "audit",
                str(source),
                "--as-of",
                "2026-12-15",
                "--csv",
                str(out_dir / "audit.csv"),
                "--md",
                str(out_dir / "summary.md"),
                "--json",
                str(out_dir / "report.json"),
                "--quiet",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout, "")
            self.assertTrue((out_dir / "audit.csv").is_file())
            self.assertTrue((out_dir / "summary.md").is_file())
            self.assertTrue((out_dir / "report.json").is_file())
            with (out_dir / "audit.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["campaign"], "winter")
            self.assertEqual(rows[0]["total_engagement"], "10")
            report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["generated_by"], "threads-ops 1.0.0")
            self.assertEqual(report["attribution"]["paid_pack_url"], threads_ops.ATTRIBUTION_URL)
            self.assertIn(PRODUCT_URL, report["attribution"]["paid_pack_url"])

    def test_invalid_row_stops_with_exit_code_2_before_any_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            write_csv(
                bad,
                ["post_id", "username", "posted_at", "likes"],
                [["TH-1", "@a", "2026-12-01T09:00:00Z", "10"], ["TH-2", "@a", "not-a-date", "2"]],
            )
            out_dir = Path(tmp) / "out"
            proc = run_cli(
                "audit",
                str(bad),
                "--as-of",
                "2026-12-15",
                "--csv",
                str(out_dir / "audit.csv"),
                "--md",
                str(out_dir / "summary.md"),
                "--json",
                str(out_dir / "report.json"),
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("Line 3", proc.stderr)
            self.assertFalse((out_dir / "audit.csv").exists())
            self.assertFalse((out_dir / "summary.md").exists())
            self.assertFalse((out_dir / "report.json").exists())

    def test_quiet_suppresses_summary_and_stdin_json_works(self):
        proc = run_cli("audit", str(ROOT / "examples" / "threads_posts.csv"), "--as-of", "2026-12-15", "--quiet")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, "")
        payload = json.dumps(
            [{"post_id": "TH-1", "username": "@a", "posted_at": "2026-12-01T09:00:00Z", "likes": 10, "views": 1000}]
        )
        stdin_proc = run_cli("audit", "-", "--as-of", "2026-12-15", "--quiet", input_text=payload)
        self.assertEqual(stdin_proc.returncode, 0, stdin_proc.stderr)

    def test_committed_examples_match_cli_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            proc = run_cli(
                "audit",
                "examples/threads_posts.csv",
                "--as-of",
                "2026-12-15",
                "--csv",
                str(out / "audit.csv"),
                "--md",
                str(out / "summary.md"),
                "--json",
                str(out / "report.json"),
                "--quiet",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(
                json.loads((out / "report.json").read_text(encoding="utf-8")),
                json.loads((ROOT / "examples" / "sample_report.json").read_text(encoding="utf-8")),
            )
            self.assertEqual(
                (out / "summary.md").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_summary.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "audit.csv").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_audit.csv").read_text(encoding="utf-8"),
            )
            changes = run_cli(
                "changes",
                "examples/pack_schema_sample.csv",
                "--threshold",
                "10",
                "--csv",
                str(out / "changes.csv"),
                "--md",
                str(out / "changes.md"),
                "--json",
                str(out / "changes.json"),
                "--quiet",
            )
            self.assertEqual(changes.returncode, 0, changes.stderr)
            self.assertEqual(
                json.loads((out / "changes.json").read_text(encoding="utf-8")),
                json.loads((ROOT / "examples" / "sample_changes.json").read_text(encoding="utf-8")),
            )
            self.assertEqual(
                (out / "changes.md").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_changes.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (out / "changes.csv").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_changes.csv").read_text(encoding="utf-8"),
            )

    def test_version_and_scaffold(self):
        version = run_cli("--version")
        self.assertEqual(version.returncode, 0)
        self.assertIn("threads-ops 1.0.0", version.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            first = run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((target / "threads_posts.csv").is_file())
            self.assertTrue((target / "pack_schema_sample.csv").is_file())
            second = run_cli("scaffold", str(target))
            self.assertEqual(second.returncode, 2)
            third = run_cli("scaffold", str(target), "--force")
            self.assertEqual(third.returncode, 0, third.stderr)


class ChangesTests(unittest.TestCase):
    def test_example_change_summary_and_rows(self):
        report = json.loads((ROOT / "examples" / "sample_changes.json").read_text(encoding="utf-8"))
        summary = report["summary"]
        self.assertEqual(summary["threshold_pct"], 10.0)
        self.assertEqual(summary["observations_read"], 9)
        self.assertEqual(summary["series"], 3)
        self.assertEqual(summary["comparisons"], 6)
        self.assertEqual(summary["material_changes"], 4)
        self.assertEqual(summary["increases"], 2)
        self.assertEqual(summary["decreases"], 2)
        self.assertEqual(summary["ignored_duplicates"], 0)
        self.assertEqual(summary["top_increase"], {"id": "threads-demo-2", "change_percent": 20.0})
        self.assertEqual(summary["top_decrease"], {"id": "threads-demo-1", "change_percent": -25.45})
        changes = report["changes"]
        self.assertEqual([item["id"] for item in changes], ["threads-demo-1", "threads-demo-2", "threads-demo-3", "threads-demo-1"])
        self.assertEqual(changes[0]["change_percent"], -25.45)
        self.assertEqual(changes[1]["change_percent"], 20.0)
        self.assertEqual(changes[2]["change_percent"], -12.0)
        self.assertEqual(changes[3]["change_percent"], 10.0)
        self.assertEqual(changes[3]["direction"], "increase")

    def test_threshold_boundary_is_inclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "obs.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [
                    ["A", "Demo A", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo A", "110", "USD", "2026-12-02T09:00:00Z"],
                    ["B", "Demo B", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["B", "Demo B", "90", "USD", "2026-12-02T09:00:00Z"],
                ],
            )
            changes, _, report = threads_ops.load_observations(str(path), 10.0)
            self.assertEqual(len(changes), 2)
            self.assertEqual({item["id"] for item in changes}, {"A", "B"})
            self.assertEqual(report["summary"]["material_changes"], 2)
            changes_high, _, report_high = threads_ops.load_observations(str(path), 10.01)
            self.assertEqual(changes_high, [])
            self.assertEqual(report_high["summary"]["material_changes"], 0)

    def test_conflicting_and_duplicate_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            conflict = Path(tmp) / "conflict.csv"
            write_csv(
                conflict,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [
                    ["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "120", "USD", "2026-12-01T09:00:00Z"],
                ],
            )
            with self.assertRaises(threads_ops.InputError) as ctx:
                threads_ops.load_observations(str(conflict), 10.0)
            self.assertIn("Line 3", str(ctx.exception))
            self.assertIn("conflicting observations", str(ctx.exception))
            duplicate = Path(tmp) / "duplicate.csv"
            write_csv(
                duplicate,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [
                    ["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "100.00", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "110", "USD", "2026-12-02T09:00:00Z"],
                ],
            )
            changes, _, report = threads_ops.load_observations(str(duplicate), 10.0)
            self.assertEqual(len(changes), 1)
            self.assertEqual(report["summary"]["ignored_duplicates"], 1)
            self.assertEqual(report["summary"]["comparisons"], 1)

    def test_separate_currencies_are_separate_series(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "currencies.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [
                    ["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "150", "USD", "2026-12-02T09:00:00Z"],
                    ["A", "Demo", "100", "EUR", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "101", "EUR", "2026-12-02T09:00:00Z"],
                ],
            )
            changes, _, report = threads_ops.load_observations(str(path), 10.0)
            self.assertEqual(report["summary"]["series"], 2)
            self.assertEqual(len(changes), 1)
            self.assertEqual(changes[0]["currency"], "USD")

    def test_single_observation_has_no_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "single.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"]],
            )
            changes, _, report = threads_ops.load_observations(str(path), 10.0)
            self.assertEqual(changes, [])
            self.assertEqual(report["summary"]["comparisons"], 0)
            self.assertIn("No material changes", threads_ops.render_changes_markdown(report))

    def test_invalid_change_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, value in (("zero", "0"), ("negative", "-3"), ("text", "abc")):
                path = Path(tmp) / f"{name}.csv"
                write_csv(
                    path,
                    ["id", "entity_name", "metric_value", "currency", "captured_at"],
                    [["A", "Demo", value, "USD", "2026-12-01T09:00:00Z"]],
                )
                with self.subTest(name=name):
                    with self.assertRaises(threads_ops.InputError):
                        threads_ops.load_observations(str(path), 10.0)
            path = Path(tmp) / "bad_currency.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [["A", "Demo", "100", "US", "2026-12-01T09:00:00Z"]],
            )
            with self.assertRaises(threads_ops.InputError):
                threads_ops.load_observations(str(path), 10.0)
            with self.assertRaises(threads_ops.InputError):
                threads_ops.load_observations(str(ROOT / "examples" / "pack_schema_sample.csv"), -1)


class PaybackTests(unittest.TestCase):
    def test_payback_defaults(self):
        result = threads_ops.payback_model(600.0, 65.0, 1.0, 50.0, 59.0)
        self.assertEqual(result["hours_saved_per_month"], 10.0)
        self.assertEqual(result["labor_savings_usd"], 650.0)
        self.assertEqual(result["net_monthly_savings_usd"], 600.0)
        self.assertEqual(result["payback_days"], 2.95)
        self.assertEqual(result["year1_net_usd"], 7141.0)

    def test_payback_custom_values_and_zero_savings(self):
        custom = threads_ops.payback_model(100.0, 60.0, 2.0, 20.0, 59.0)
        self.assertEqual(custom["hours_saved_per_month"], 3.33)
        self.assertEqual(custom["labor_savings_usd"], 200.0)
        self.assertEqual(custom["net_monthly_savings_usd"], 180.0)
        self.assertEqual(custom["payback_days"], 9.83)
        self.assertEqual(custom["year1_net_usd"], 2101.0)
        negative = threads_ops.payback_model(100.0, 60.0, 1.0, 200.0, 59.0)
        self.assertIsNone(negative["payback_days"])
        self.assertEqual(negative["year1_net_usd"], -59.0)
        with self.assertRaises(threads_ops.InputError):
            threads_ops.payback_model(-1.0, 65.0, 1.0, 50.0, 59.0)


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.summary = threads_ops.build_server(
            str(ROOT / "examples" / "threads_posts.csv"), port=0, as_of=AS_OF, high_engagement=1000, min_rate=1.0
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
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}")
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health_and_summary(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "ok"})
        status, body = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(body["total_posts"], 16)
        self.assertEqual(body["high_engagement_posts"], 2)

    def test_list_and_single_post(self):
        status, body = self.get("/posts")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 16)
        self.assertEqual(body["count"], len(body["posts"]))
        status, one = self.get("/posts/TH-1004")
        self.assertEqual(status, 200)
        self.assertEqual(one["post_id"], "TH-1004")
        self.assertEqual(one["total_engagement"], 3985)
        self.assertIn("high_engagement", one["flags"].split(","))

    def test_schema_and_not_found(self):
        status, schema = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("post_id", schema["required_columns"])
        self.assertIn("high_engagement", schema["flags"])
        status, body = self.get("/posts/NOPE")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "post_not_found")
        status, body = self.get("/nope")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")


class AssetTests(unittest.TestCase):
    def test_openapi_is_valid_31_with_all_routes(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(set(spec["paths"]), {"/posts", "/posts/{post_id}", "/summary", "/schema", "/health"})
        self.assertIn("ScoredPost", spec["components"]["schemas"])
        self.assertIn("PostSummary", spec["components"]["schemas"])
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")

    def test_postman_collection_is_v21_with_every_route(self):
        collection = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/posts", "/posts/{{postId}}", "/summary", "/schema", "/health"):
            self.assertIn(route, raw_urls)

    def test_docs_files_point_to_product_and_repo(self):
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        for text in (llms, skill, readme):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("threads-user-posts-ops-pack-starter", text)
            self.assertIn("$59", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))
        self.assertIn("threads_ops.py", json.dumps(context7))
        self.assertEqual(apis["url"], REPO_URL.replace("github.com", "raw.githubusercontent.com") + "/main/apis.json")

    def test_skill_frontmatter_and_skills_copy_match(self):
        root_skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested = (ROOT / "skills" / "threads-user-posts-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(root_skill, nested)
        self.assertTrue(root_skill.startswith("---\nname: threads-user-posts-ops-pack\n"))
        self.assertIn("description:", root_skill)

    def test_license_and_gitignore_present(self):
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("__pycache__/", gitignore)
        self.assertIn("!examples/*.csv", gitignore)


if __name__ == "__main__":
    unittest.main()
