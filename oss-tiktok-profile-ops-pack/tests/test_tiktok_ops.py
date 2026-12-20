"""Unit, CLI, API and asset tests for the TikTok Profile Ops starter."""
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

import tiktok_ops  # noqa: E402

AS_OF = date(2026, 12, 15)
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/zookrm"
REPO_URL = "https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack"


def write_csv(path: Path, header: list, rows: list) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_cli(*args, input_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "tiktok_ops.py"), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        input=input_text,
    )


class ParseTests(unittest.TestCase):
    def test_parse_datetime_accepts_z_offset_naive_and_date(self):
        self.assertEqual(tiktok_ops.iso_z(tiktok_ops.parse_datetime("2026-12-01T09:00:00Z", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(tiktok_ops.iso_z(tiktok_ops.parse_datetime("2026-12-01T11:00:00+02:00", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(tiktok_ops.iso_z(tiktok_ops.parse_datetime("2026-12-01T09:00:00", "x", 2)), "2026-12-01T09:00:00Z")
        self.assertEqual(tiktok_ops.iso_z(tiktok_ops.parse_datetime("2026-12-01", "x", 2)), "2026-12-01T00:00:00Z")

    def test_parse_datetime_rejects_bad_values_with_line_number(self):
        with self.assertRaises(tiktok_ops.InputError) as ctx:
            tiktok_ops.parse_datetime("12/01/2026", "captured_at", 7)
        self.assertIn("Line 7", str(ctx.exception))
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.parse_datetime("", "captured_at", 7)

    def test_parse_count_accepts_commas_blank_and_rejects_bad_values(self):
        self.assertEqual(tiktok_ops.parse_count("1,234", "likes", 2), 1234)
        self.assertIsNone(tiktok_ops.parse_count("", "likes", 2))
        self.assertEqual(tiktok_ops.parse_count("0", "likes", 2), 0)
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.parse_count("-1", "likes", 2)
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.parse_count("3.5", "likes", 2)

    def test_parse_metric_value_requires_positive_decimal(self):
        self.assertEqual(tiktok_ops.parse_metric_value("100.00", "metric_value", 2), Decimal("100.00"))
        self.assertEqual(tiktok_ops.parse_metric_value("4,500", "metric_value", 2), Decimal("4500"))
        for bad in ("", "0", "-5", "abc", "NaN"):
            with self.subTest(bad=bad):
                with self.assertRaises(tiktok_ops.InputError):
                    tiktok_ops.parse_metric_value(bad, "metric_value", 2)

    def test_parse_unit_accepts_currency_and_profile_units(self):
        self.assertEqual(tiktok_ops.parse_unit("usd", "currency", 2), "USD")
        self.assertEqual(tiktok_ops.parse_unit("views", "currency", 2), "VIEWS")
        self.assertEqual(tiktok_ops.parse_unit("AVG_VIEWS_7D", "currency", 2), "AVG_VIEWS_7D")
        for bad in ("", "1X", "TOO_LONG_UNIT_CODE", "US D"):
            with self.subTest(bad=bad):
                with self.assertRaises(tiktok_ops.InputError):
                    tiktok_ops.parse_unit(bad, "currency", 2)

    def test_parse_yes_no_and_url_validation(self):
        self.assertEqual(tiktok_ops.parse_yes_no("YES", "verified", 2), "yes")
        self.assertEqual(tiktok_ops.parse_yes_no("", "verified", 2), "no")
        self.assertEqual(tiktok_ops.parse_yes_no("false", "verified", 2), "no")
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.parse_yes_no("maybe", "verified", 2)
        self.assertTrue(tiktok_ops.is_valid_url("https://www.tiktok.com/@demo"))
        for bad in ("", "not-a-url", "ftp://tiktok.com/@demo", "https://bad host/x"):
            with self.subTest(bad=bad):
                self.assertFalse(tiktok_ops.is_valid_url(bad))


class ScoreTests(unittest.TestCase):
    def base_row(self, **overrides):
        row = {
            "profile_id": "TT-1",
            "username": "@demo",
            "display_name": "Demo Creator",
            "profile_url": "https://www.tiktok.com/@demo",
            "captured_at": "2026-12-03T14:30:00Z",
            "followers": "10000",
            "following": "120",
            "likes": "500000",
            "videos": "50",
            "avg_views": "20000",
            "avg_likes": "1500",
            "verified": "yes",
            "last_post_date": "2026-12-03",
            "bio": "Sample bio",
        }
        row.update(overrides)
        return row

    def score(self, **overrides):
        raw = self.base_row(**overrides)
        mapped = tiktok_ops.map_columns(list(raw.keys()), tiktok_ops.ALIASES)
        return tiktok_ops.score_row(raw, mapped, 2, AS_OF, 100000, 20.0, 30)

    def test_base_row_computes_profile_metrics_and_no_flags(self):
        scored = self.score()
        self.assertEqual(scored["likes_per_video"], 10000.0)
        self.assertEqual(scored["avg_view_rate_pct"], 200.0)
        self.assertEqual(scored["avg_like_rate_pct"], 7.5)
        self.assertEqual(scored["days_since_last_post"], 12)
        self.assertEqual(scored["verified"], "yes")
        self.assertEqual(scored["flags"], "")
        self.assertEqual(scored["captured_at"], "2026-12-03T14:30:00Z")
        self.assertEqual(scored["last_post_date"], "2026-12-03")

    def test_zero_counts_and_missing_average_views(self):
        scored = self.score(followers="0", likes="0", videos="0", avg_views="", avg_likes="")
        flags = scored["flags"].split(",")
        self.assertIn("zero_followers", flags)
        self.assertIn("zero_videos", flags)
        self.assertIn("missing_avg_views", flags)
        self.assertNotIn("missing_videos", flags)
        self.assertIsNone(scored["likes_per_video"])
        self.assertIsNone(scored["avg_view_rate_pct"])
        self.assertIsNone(scored["avg_like_rate_pct"])

    def test_missing_counts_are_flagged_without_division(self):
        scored = self.score(followers="", following="", likes="", videos="", avg_views="9000", avg_likes="")
        flags = scored["flags"].split(",")
        self.assertIn("missing_followers", flags)
        self.assertIn("missing_videos", flags)
        self.assertNotIn("missing_avg_views", flags)
        self.assertIsNone(scored["likes_per_video"])
        self.assertIsNone(scored["avg_view_rate_pct"])
        self.assertIsNone(scored["avg_like_rate_pct"])

    def test_low_view_rate_and_high_views_thresholds(self):
        low = self.score(followers="100000", avg_views="10000", avg_likes="500")
        self.assertEqual(low["avg_view_rate_pct"], 10.0)
        self.assertEqual(low["avg_like_rate_pct"], 5.0)
        self.assertEqual(low["flags"], "low_view_rate")
        high = self.score(avg_views="120000", avg_likes="9000")
        self.assertIn("high_views", high["flags"].split(","))
        self.assertEqual(high["avg_view_rate_pct"], 1200.0)
        self.assertEqual(high["avg_like_rate_pct"], 7.5)

    def test_future_post_has_negative_days_and_no_stale_flag(self):
        scored = self.score(last_post_date="2026-12-20T09:00:00Z")
        self.assertEqual(scored["days_since_last_post"], -5)
        self.assertIn("future_post_date", scored["flags"].split(","))
        self.assertNotIn("stale_profile", scored["flags"].split(","))
        self.assertNotIn("inactive_profile", scored["flags"].split(","))

    def test_stale_and_inactive_profiles_are_distinct(self):
        stale = self.score(last_post_date="2026-11-01")
        self.assertEqual(stale["days_since_last_post"], 44)
        self.assertIn("stale_profile", stale["flags"].split(","))
        self.assertNotIn("inactive_profile", stale["flags"].split(","))
        inactive = self.score(last_post_date="2026-08-15")
        self.assertEqual(inactive["days_since_last_post"], 122)
        self.assertIn("inactive_profile", inactive["flags"].split(","))
        self.assertNotIn("stale_profile", inactive["flags"].split(","))

    def test_missing_last_post_date_is_flagged(self):
        scored = self.score(last_post_date="")
        self.assertIsNone(scored["days_since_last_post"])
        self.assertEqual(scored["last_post_date"], "")
        self.assertIn("no_post_date", scored["flags"].split(","))

    def test_profile_url_flags(self):
        missing = self.score(profile_url="")
        self.assertIn("missing_profile_url", missing["flags"].split(","))
        invalid = self.score(profile_url="not-a-url")
        self.assertIn("invalid_profile_url", invalid["flags"].split(","))

    def test_required_values_and_conflict_handling(self):
        mapped = tiktok_ops.map_columns(list(self.base_row().keys()), tiktok_ops.ALIASES)
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.score_row(self.base_row(profile_id=" "), mapped, 3, AS_OF, 100000, 20.0, 30)
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.score_row(self.base_row(username=""), mapped, 3, AS_OF, 100000, 20.0, 30)
        with tempfile.TemporaryDirectory() as tmp:
            conflict = Path(tmp) / "conflict.csv"
            write_csv(
                conflict,
                ["profile_id", "username", "captured_at", "followers"],
                [
                    ["TT-1", "@a", "2026-12-01T09:00:00Z", "100"],
                    ["TT-1", "@a", "2026-12-01T09:00:00Z", "200"],
                ],
            )
            with self.assertRaises(tiktok_ops.InputError) as ctx:
                tiktok_ops.audit_report(str(conflict), AS_OF)
            self.assertIn("Line 3", str(ctx.exception))
            self.assertIn("conflicting snapshots", str(ctx.exception))

    def test_exact_duplicate_snapshot_is_ignored_and_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.csv"
            write_csv(
                path,
                ["profile_id", "username", "captured_at", "followers", "videos"],
                [
                    ["TT-1", "@a", "2026-12-01T09:00:00Z", "100", "5"],
                    ["TT-1", "@a", "2026-12-01T09:00:00Z", "100", "5"],
                ],
            )
            _, rows, report = tiktok_ops.audit_report(str(path), AS_OF)
            self.assertEqual(len(rows), 1)
            self.assertEqual(report["summary"]["ignored_duplicates"], 1)

    def test_same_profile_at_two_times_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "series.csv"
            write_csv(
                path,
                ["profile_id", "username", "captured_at", "followers"],
                [
                    ["TT-1", "@a", "2026-12-01T09:00:00Z", "100"],
                    ["TT-1", "@a", "2026-12-08T09:00:00Z", "150"],
                ],
            )
            _, rows, report = tiktok_ops.audit_report(str(path), AS_OF)
            self.assertEqual(len(rows), 2)
            self.assertEqual(report["summary"]["profiles"], 1)
            self.assertEqual(report["summary"]["snapshots_reviewed"], 2)
            self.assertEqual(report["summary"]["earliest_snapshot"], "2026-12-01T09:00:00Z")
            self.assertEqual(report["summary"]["latest_snapshot"], "2026-12-08T09:00:00Z")

    def test_missing_required_column_and_empty_input_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.csv"
            write_csv(missing, ["profile_id", "username"], [["TT-1", "@a"]])
            with self.assertRaises(tiktok_ops.InputError) as ctx:
                tiktok_ops.audit_report(str(missing), AS_OF)
            self.assertIn("captured_at", str(ctx.exception))
            empty = Path(tmp) / "empty.csv"
            write_csv(empty, ["profile_id", "username", "captured_at"], [])
            with self.assertRaises(tiktok_ops.InputError):
                tiktok_ops.audit_report(str(empty), AS_OF)

    def test_alias_columns_are_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "aliases.csv"
            write_csv(
                path,
                ["id", "entity_name", "snapshot_date", "follower_count", "video_count", "views_per_video", "average_likes"],
                [["TT-9", "@demo", "2026-12-01T09:00:00Z", "1000", "10", "5000", "300"]],
            )
            headers, rows, report = tiktok_ops.audit_report(str(path), AS_OF)
            self.assertEqual(report["summary"]["snapshots_reviewed"], 1)
            self.assertEqual(rows[0]["profile_id"], "TT-9")
            self.assertEqual(rows[0]["avg_view_rate_pct"], 500.0)
            self.assertEqual(rows[0]["avg_like_rate_pct"], 6.0)
            self.assertIn("avg_view_rate_pct", headers)

    def test_example_summary_matches_expected_numbers(self):
        _, rows, report = tiktok_ops.audit_report(str(ROOT / "examples" / "profile_snapshots.csv"), AS_OF)
        summary = report["summary"]
        self.assertEqual(summary["snapshots_reviewed"], 12)
        self.assertEqual(summary["profiles"], 12)
        self.assertEqual(summary["unique_usernames"], 12)
        self.assertEqual(summary["ignored_duplicates"], 0)
        self.assertEqual(summary["total_followers"], 244000)
        self.assertEqual(summary["avg_followers"], 22181.82)
        self.assertEqual(summary["total_likes"], 5071500)
        self.assertEqual(summary["total_videos"], 675)
        self.assertEqual(summary["avg_views_per_video"], 38690.91)
        self.assertEqual(summary["high_views_profiles"], 2)
        self.assertEqual(
            summary["top_profile"],
            {"profile_id": "TT-1012", "username": "fictional_maker_12", "followers": 98000},
        )
        self.assertEqual(
            summary["flag_counts"],
            {
                "future_post_date": 1,
                "missing_profile_url": 1,
                "invalid_profile_url": 1,
                "missing_followers": 1,
                "zero_followers": 1,
                "zero_videos": 1,
                "missing_avg_views": 1,
                "low_view_rate": 1,
                "high_views": 2,
                "no_post_date": 1,
                "stale_profile": 1,
                "inactive_profile": 1,
            },
        )
        self.assertEqual(len(rows), 12)

    def test_threshold_options_change_flags(self):
        _, _, report = tiktok_ops.audit_report(
            str(ROOT / "examples" / "profile_snapshots.csv"), AS_OF, 200000, 10.0, 60
        )
        summary = report["summary"]
        self.assertEqual(summary["high_views_profiles"], 1)
        self.assertNotIn("low_view_rate", summary["flag_counts"])
        self.assertNotIn("stale_profile", summary["flag_counts"])
        self.assertEqual(summary["flag_counts"]["inactive_profile"], 1)


class CliTests(unittest.TestCase):
    def test_cli_writes_all_outputs_and_preserves_extra_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "profiles.csv"
            write_csv(
                source,
                ["profile_id", "username", "captured_at", "followers", "videos", "avg_views", "campaign"],
                [["TT-1", "@a", "2026-12-01T09:00:00Z", "1000", "10", "2500", "winter"]],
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
            self.assertEqual(rows[0]["avg_view_rate_pct"], "250.0")
            report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["generated_by"], "tiktok-ops 1.0.0")
            self.assertEqual(report["attribution"]["paid_pack_url"], tiktok_ops.ATTRIBUTION_URL)
            self.assertIn(PRODUCT_URL, report["attribution"]["paid_pack_url"])

    def test_invalid_row_stops_with_exit_code_2_before_any_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            write_csv(
                bad,
                ["profile_id", "username", "captured_at", "followers"],
                [["TT-1", "@a", "2026-12-01T09:00:00Z", "10"], ["TT-2", "@a", "not-a-date", "2"]],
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
        proc = run_cli("audit", str(ROOT / "examples" / "profile_snapshots.csv"), "--as-of", "2026-12-15", "--quiet")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout, "")
        payload = json.dumps(
            [{"profile_id": "TT-1", "username": "@a", "captured_at": "2026-12-01T09:00:00Z", "followers": 10}]
        )
        stdin_proc = run_cli("audit", "-", "--as-of", "2026-12-15", "--quiet", input_text=payload)
        self.assertEqual(stdin_proc.returncode, 0, stdin_proc.stderr)

    def test_committed_examples_match_cli_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            proc = run_cli(
                "audit",
                "examples/profile_snapshots.csv",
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
        self.assertIn("tiktok-ops 1.0.0", version.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            first = run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((target / "profile_snapshots.csv").is_file())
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
        self.assertEqual(summary["observations_read"], 10)
        self.assertEqual(summary["series"], 3)
        self.assertEqual(summary["comparisons"], 7)
        self.assertEqual(summary["material_changes"], 4)
        self.assertEqual(summary["increases"], 2)
        self.assertEqual(summary["decreases"], 2)
        self.assertEqual(summary["ignored_duplicates"], 0)
        self.assertEqual(summary["top_increase"], {"id": "maker-profile-1", "change_percent": 20.0})
        self.assertEqual(summary["top_decrease"], {"id": "maker-profile-1", "change_percent": -25.0})
        changes = report["changes"]
        self.assertEqual(
            [(item["id"], item["change_percent"]) for item in changes],
            [
                ("maker-profile-1", -25.0),
                ("maker-profile-1", 20.0),
                ("maker-profile-2", 15.0),
                ("maker-profile-3", -10.0),
            ],
        )
        self.assertEqual([item["direction"] for item in changes], ["decrease", "increase", "increase", "decrease"])
        self.assertEqual(changes[0]["currency"], "VIEWS")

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
            changes, _, report = tiktok_ops.load_observations(str(path), 10.0)
            self.assertEqual(len(changes), 2)
            self.assertEqual({item["id"] for item in changes}, {"A", "B"})
            self.assertEqual(report["summary"]["material_changes"], 2)
            changes_high, _, report_high = tiktok_ops.load_observations(str(path), 10.01)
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
            with self.assertRaises(tiktok_ops.InputError) as ctx:
                tiktok_ops.load_observations(str(conflict), 10.0)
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
            changes, _, report = tiktok_ops.load_observations(str(duplicate), 10.0)
            self.assertEqual(len(changes), 1)
            self.assertEqual(report["summary"]["ignored_duplicates"], 1)
            self.assertEqual(report["summary"]["comparisons"], 1)

    def test_separate_units_are_separate_series(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "units.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [
                    ["A", "Demo", "100", "VIEWS", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "150", "VIEWS", "2026-12-02T09:00:00Z"],
                    ["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["A", "Demo", "101", "USD", "2026-12-02T09:00:00Z"],
                ],
            )
            changes, _, report = tiktok_ops.load_observations(str(path), 10.0)
            self.assertEqual(report["summary"]["series"], 2)
            self.assertEqual(len(changes), 1)
            self.assertEqual(changes[0]["currency"], "VIEWS")

    def test_single_observation_has_no_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "single.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [["A", "Demo", "100", "USD", "2026-12-01T09:00:00Z"]],
            )
            changes, _, report = tiktok_ops.load_observations(str(path), 10.0)
            self.assertEqual(changes, [])
            self.assertEqual(report["summary"]["comparisons"], 0)
            self.assertIn("No material changes", tiktok_ops.render_changes_markdown(report))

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
                    with self.assertRaises(tiktok_ops.InputError):
                        tiktok_ops.load_observations(str(path), 10.0)
            path = Path(tmp) / "bad_currency.csv"
            write_csv(
                path,
                ["id", "entity_name", "metric_value", "currency", "captured_at"],
                [["A", "Demo", "100", "12", "2026-12-01T09:00:00Z"]],
            )
            with self.assertRaises(tiktok_ops.InputError):
                tiktok_ops.load_observations(str(path), 10.0)
            with self.assertRaises(tiktok_ops.InputError):
                tiktok_ops.load_observations(str(ROOT / "examples" / "pack_schema_sample.csv"), -1)


class PaybackTests(unittest.TestCase):
    def test_payback_defaults(self):
        result = tiktok_ops.payback_model(600.0, 65.0, 1.0, 50.0, 59.0)
        self.assertEqual(result["hours_saved_per_month"], 10.0)
        self.assertEqual(result["labor_savings_usd"], 650.0)
        self.assertEqual(result["net_monthly_savings_usd"], 600.0)
        self.assertEqual(result["payback_days"], 2.95)
        self.assertEqual(result["year1_net_usd"], 7141.0)

    def test_payback_custom_values_and_zero_savings(self):
        custom = tiktok_ops.payback_model(100.0, 60.0, 2.0, 20.0, 59.0)
        self.assertEqual(custom["hours_saved_per_month"], 3.33)
        self.assertEqual(custom["labor_savings_usd"], 200.0)
        self.assertEqual(custom["net_monthly_savings_usd"], 180.0)
        self.assertEqual(custom["payback_days"], 9.83)
        self.assertEqual(custom["year1_net_usd"], 2101.0)
        negative = tiktok_ops.payback_model(100.0, 60.0, 1.0, 200.0, 59.0)
        self.assertIsNone(negative["payback_days"])
        self.assertEqual(negative["year1_net_usd"], -59.0)
        with self.assertRaises(tiktok_ops.InputError):
            tiktok_ops.payback_model(-1.0, 65.0, 1.0, 50.0, 59.0)


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.summary = tiktok_ops.build_server(
            str(ROOT / "examples" / "profile_snapshots.csv"), port=0, as_of=AS_OF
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
        self.assertEqual(body, {"status": "ok", "snapshots": 12, "profiles": 12})
        status, body = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(body["snapshots_reviewed"], 12)
        self.assertEqual(body["high_views_profiles"], 2)

    def test_list_and_single_profile(self):
        status, body = self.get("/profiles")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 12)
        self.assertEqual(body["count"], len(body["profiles"]))
        status, one = self.get("/profiles/TT-1004")
        self.assertEqual(status, 200)
        self.assertEqual(one["profile_id"], "TT-1004")
        self.assertEqual(one["count"], 1)
        self.assertEqual(one["profiles"][0]["avg_views"], 150000)
        self.assertIn("high_views", one["profiles"][0]["flags"].split(","))

    def test_schema_and_not_found(self):
        status, schema = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertIn("profile_id", schema["required_columns"])
        self.assertIn("high_views", schema["flags"])
        status, body = self.get("/profiles/NOPE")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "profile_not_found")
        status, body = self.get("/nope")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")


class AssetTests(unittest.TestCase):
    def test_openapi_is_valid_31_with_all_routes(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(set(spec["paths"]), {"/profiles", "/profiles/{profile_id}", "/summary", "/schema", "/health"})
        self.assertIn("ProfileSnapshot", spec["components"]["schemas"])
        self.assertIn("ProfileSummary", spec["components"]["schemas"])
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")

    def test_postman_collection_is_v21_with_every_route(self):
        collection = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/profiles", "/profiles/{{profileId}}", "/summary", "/schema", "/health"):
            self.assertIn(route, raw_urls)

    def test_docs_files_point_to_product_and_repo(self):
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        for text in (llms, skill, readme):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn("oss-tiktok-profile-ops-pack", text)
            self.assertIn("$59", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))
        self.assertIn("tiktok_ops.py", json.dumps(context7))
        self.assertEqual(apis["url"], REPO_URL.replace("github.com", "raw.githubusercontent.com") + "/main/apis.json")

    def test_skill_frontmatter_and_skills_copy_match(self):
        root_skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested = (ROOT / "skills" / "tiktok-profile-ops-pack" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(root_skill, nested)
        self.assertTrue(root_skill.startswith("---\nname: tiktok-profile-ops-pack\n"))
        self.assertIn("description:", root_skill)

    def test_license_and_gitignore_present(self):
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("__pycache__/", gitignore)
        self.assertIn("!examples/*.csv", gitignore)


if __name__ == "__main__":
    unittest.main()
