"""Unit, CLI, API and asset tests for the Snapchat story metric review starter."""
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

import story_ops  # noqa: E402

EXAMPLE = ROOT / "examples" / "story_metrics.csv"
SCRIPT = ROOT / "story_ops.py"


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )


class ParseTests(unittest.TestCase):
    def test_parse_metric_accepts_plain_dollar_and_commas(self):
        self.assertEqual(story_ops.parse_metric("100", "metric_value", 2), Decimal("100"))
        self.assertEqual(story_ops.parse_metric("$1,250.50", "metric_value", 2), Decimal("1250.50"))

    def test_parse_metric_rejects_bad_values_with_line_number(self):
        for bad in ("", "abc", "0", "-5", "NaN", "Infinity"):
            with self.subTest(bad=bad):
                with self.assertRaises(story_ops.InputError) as ctx:
                    story_ops.parse_metric(bad, "metric_value", 7)
                self.assertIn("Line 7", str(ctx.exception))

    def test_parse_timestamp_accepts_z_and_offset_and_normalizes_to_utc(self):
        dt, canonical = story_ops.parse_timestamp("2026-12-01T09:15:00Z", "captured_at", 2)
        self.assertEqual(canonical, "2026-12-01T09:15:00Z")
        self.assertEqual(dt.hour, 9)
        dt2, canonical2 = story_ops.parse_timestamp("2026-12-01T11:15:00+02:00", "captured_at", 3)
        self.assertEqual(canonical2, "2026-12-01T09:15:00Z")
        self.assertEqual(dt, dt2)

    def test_parse_timestamp_rejects_naive_and_bad_values(self):
        for bad in ("", "2026-12-01", "2026-12-01T09:15:00", "yesterday"):
            with self.subTest(bad=bad):
                with self.assertRaises(story_ops.InputError):
                    story_ops.parse_timestamp(bad, "captured_at", 4)


class LoadTests(unittest.TestCase):
    def test_example_review_summary_and_rows(self):
        fieldnames, records = story_ops.load_rows(EXAMPLE)
        result = story_ops.review_records(fieldnames, records, 10.0)
        summary = result["summary"]
        self.assertEqual(summary["observations"], 12)
        self.assertEqual(summary["series"], 5)
        self.assertEqual(summary["changes"], 7)
        self.assertEqual(summary["material_changes"], 5)
        self.assertEqual(summary["within_threshold"], 2)
        self.assertEqual(summary["baselines"], 5)
        self.assertEqual(summary["duplicate_observations"], 0)
        self.assertEqual(summary["currencies"], ["EUR", "USD"])
        self.assertEqual(summary["date_range"]["start"], "2026-12-01T09:00:00Z")
        self.assertEqual(summary["date_range"]["end"], "2026-12-02T10:30:00Z")
        self.assertEqual(summary["largest_increase"]["id"], "story-001")
        self.assertEqual(summary["largest_increase"]["change_percent"], 10.0)
        self.assertEqual(summary["largest_decrease"]["change_percent"], -25.45)
        first = result["observations"][0]
        self.assertEqual(first["flags"], ["baseline"])
        self.assertIsNone(first["previous_metric_value"])
        self.assertEqual(first["story_status"], "active")
        second = result["observations"][1]
        self.assertEqual(second["change_percent"], 10.0)
        self.assertEqual(second["material_change"], "yes")
        self.assertEqual(second["flags"], ["material_change"])

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(path, ["id", "entity_name", "metric_value", "captured_at"], [["s1", "A", "10", "2026-12-01T00:00:00Z"]])
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.load_rows(path)
            self.assertIn("currency", str(ctx.exception))

    def test_blank_and_invalid_rows_report_csv_line_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            header = list(story_ops.REQUIRED_COLUMNS)
            write_csv(path, header, [["", "A", "10", "USD", "2026-12-01T00:00:00Z"]])
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))
            write_csv(path, header, [["s1", "A", "abc", "USD", "2026-12-01T00:00:00Z"]])
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))

    def test_more_values_than_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            write_csv(path, list(story_ops.REQUIRED_COLUMNS), [["s1", "A", "10", "USD", "2026-12-01T00:00:00Z", "extra"]])
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.load_rows(path)
            self.assertIn("Line 2", str(ctx.exception))

    def test_reserved_computed_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            header = list(story_ops.REQUIRED_COLUMNS) + ["flags"]
            write_csv(path, header, [["s1", "A", "10", "USD", "2026-12-01T00:00:00Z", "x"]])
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.load_rows(path)
            self.assertIn("Reserved", str(ctx.exception))

    def test_exact_duplicate_observation_is_collapsed_and_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.csv"
            header = list(story_ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["s1", "A", "100.00", "USD", "2026-12-01T09:00:00Z"],
                    ["s1", "A", "110", "USD", "2026-12-01T11:00:00Z"],
                ],
            )
            fieldnames, records = story_ops.load_rows(path)
            result = story_ops.review_records(fieldnames, records, 10.0)
            self.assertEqual(result["summary"]["duplicate_observations"], 1)
            self.assertEqual(result["summary"]["observations"], 2)
            self.assertIn("duplicate_observation", result["observations"][0]["flags"])
            self.assertEqual(len(result["series"]), 1)
            self.assertEqual(result["series"][0]["observations"], 2)

    def test_conflicting_duplicate_timestamp_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "conflict.csv"
            header = list(story_ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["s1", "A", "101", "USD", "2026-12-01T09:00:00Z"],
                ],
            )
            fieldnames, records = story_ops.load_rows(path)
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.review_records(fieldnames, records, 10.0)
            self.assertIn("Line 3", str(ctx.exception))

    def test_inconsistent_entity_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "names.csv"
            header = list(story_ops.REQUIRED_COLUMNS)
            write_csv(
                path,
                header,
                [
                    ["s1", "Alpha", "100", "USD", "2026-12-01T09:00:00Z"],
                    ["s1", "Beta", "110", "USD", "2026-12-01T11:00:00Z"],
                ],
            )
            fieldnames, records = story_ops.load_rows(path)
            with self.assertRaises(story_ops.InputError) as ctx:
                story_ops.review_records(fieldnames, records, 10.0)
            self.assertIn("entity_name", str(ctx.exception))


class ReviewTests(unittest.TestCase):
    def review(self, rows: list[list[str]], min_percent: float = 10.0) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            write_csv(path, list(story_ops.REQUIRED_COLUMNS), rows)
            fieldnames, records = story_ops.load_rows(path)
            return story_ops.review_records(fieldnames, records, min_percent)

    def test_threshold_is_inclusive_on_raw_change(self):
        flagged = self.review(
            [
                ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "110", "USD", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(flagged["summary"]["material_changes"], 1)
        quiet = self.review(
            [
                ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "109.99", "USD", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(quiet["summary"]["material_changes"], 0)
        self.assertEqual(quiet["observations"][1]["flags"], ["within_threshold"])

    def test_negative_change_and_half_up_rounding(self):
        result = self.review(
            [
                ["s1", "A", "110", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "82", "USD", "2026-12-01T11:00:00Z"],
                ["s1", "A", "200", "USD", "2026-12-01T13:00:00Z"],
                ["s1", "A", "220.01", "USD", "2026-12-01T15:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(result["observations"][1]["change_percent"], -25.45)
        self.assertEqual(result["observations"][3]["change_percent"], 10.01)
        self.assertEqual(result["summary"]["material_changes"], 3)

    def test_series_are_grouped_by_id_and_currency(self):
        result = self.review(
            [
                ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "50", "EUR", "2026-12-01T09:00:00Z"],
                ["s1", "A", "110", "USD", "2026-12-01T10:00:00Z"],
                ["s1", "A", "60", "EUR", "2026-12-01T10:00:00Z"],
            ],
            10.0,
        )
        self.assertEqual(result["summary"]["series"], 2)
        self.assertEqual(result["summary"]["changes"], 2)
        by_key = {(row["id"], row["currency"]): row for row in result["observations"]}
        self.assertEqual(by_key[("s1", "USD")]["change_percent"], 10.0)
        self.assertEqual(by_key[("s1", "EUR")]["change_percent"], 20.0)

    def test_out_of_order_timestamps_compare_chronologically(self):
        result = self.review(
            [
                ["s1", "A", "82", "USD", "2026-12-01T13:00:00Z"],
                ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "110", "USD", "2026-12-01T11:00:00Z"],
            ],
            10.0,
        )
        by_time = {row["captured_at"]: row for row in result["observations"]}
        self.assertEqual(by_time["2026-12-01T09:00:00Z"]["flags"], ["baseline"])
        self.assertEqual(by_time["2026-12-01T11:00:00Z"]["change_percent"], 10.0)
        self.assertEqual(by_time["2026-12-01T13:00:00Z"]["change_percent"], -25.45)
        self.assertEqual([row["captured_at"] for row in result["observations"]][0], "2026-12-01T13:00:00Z")

    def test_single_observation_has_no_changes(self):
        result = self.review([["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"]])
        summary = result["summary"]
        self.assertEqual(summary["changes"], 0)
        self.assertEqual(summary["material_changes"], 0)
        self.assertIsNone(summary["largest_increase"])
        self.assertIsNone(summary["largest_decrease"])

    def test_changes_are_sorted_by_magnitude(self):
        result = self.review(
            [
                ["s1", "A", "100", "USD", "2026-12-01T09:00:00Z"],
                ["s1", "A", "105", "USD", "2026-12-01T10:00:00Z"],
                ["s1", "A", "130", "USD", "2026-12-01T11:00:00Z"],
            ],
            10.0,
        )
        changes = result["changes"]
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["change_percent"], 23.81)


class CliTests(unittest.TestCase):
    def test_validate_and_review_example(self):
        valid = run_cli("validate", "examples/story_metrics.csv")
        self.assertEqual(valid.returncode, 0, valid.stderr)
        self.assertIn("Valid: 12 observations, 5 series", valid.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            csv_out = Path(tmp) / "reports" / "review.csv"
            md_out = Path(tmp) / "reports" / "summary.md"
            json_out = Path(tmp) / "reports" / "review.json"
            res = run_cli(
                "review",
                "examples/story_metrics.csv",
                "--min-percent",
                "10",
                "--csv",
                str(csv_out),
                "--md",
                str(md_out),
                "--json",
                str(json_out),
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("Material changes (abs >= 10%): 5", res.stdout)
            with csv_out.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 12)
            self.assertEqual(rows[1]["change_percent"], "10.00")
            self.assertEqual(rows[2]["change_percent"], "-25.45")
            self.assertEqual(rows[1]["material_change"], "yes")
            self.assertEqual(rows[1]["story_status"], "active")
            self.assertIn("Largest decrease: story-001 USD -25.45%", md_out.read_text(encoding="utf-8"))
            payload = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["material_changes"], 5)
            self.assertEqual(len(payload["observations"]), 12)
            self.assertEqual(len(payload["changes"]), 5)

    def test_bad_input_exits_2_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            write_csv(
                bad,
                list(story_ops.REQUIRED_COLUMNS),
                [["s1", "A", "0", "USD", "2026-12-01T09:00:00Z"]],
            )
            out = Path(tmp) / "out.csv"
            res = run_cli("review", str(bad), "--csv", str(out))
            self.assertEqual(res.returncode, 2)
            self.assertIn("Line 2", res.stderr)
            self.assertFalse(out.exists())

    def test_review_quiet_suppresses_stdout(self):
        res = run_cli("review", "examples/story_metrics.csv", "--quiet")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout, "")

    def test_scaffold_creates_workspace_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "workspace"
            first = run_cli("scaffold", str(dest))
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((dest / "story_metrics.csv").is_file())
            self.assertTrue((dest / "README.md").is_file())
            second = run_cli("scaffold", str(dest))
            self.assertEqual(second.returncode, 2)
            third = run_cli("scaffold", str(dest), "--force")
            self.assertEqual(third.returncode, 0, third.stderr)


class ServerTests(unittest.TestCase):
    def test_serve_routes(self):
        server, result = story_ops.build_server(EXAMPLE, port=0, min_percent=10.0)
        self.assertEqual(result["summary"]["observations"], 12)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        host, port = server.server_address[:2]
        base = f"http://{host}:{port}"

        def get(path: str) -> tuple[int, dict]:
            try:
                with urllib.request.urlopen(base + path, timeout=5) as resp:
                    return resp.status, json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                return exc.code, json.loads(exc.read().decode("utf-8"))

        try:
            status, health = get("/health")
            self.assertEqual(status, 200)
            self.assertEqual(health["status"], "ok")
            self.assertEqual(health["observations"], 12)
            status, observations = get("/observations")
            self.assertEqual(status, 200)
            self.assertEqual(observations["count"], 12)
            status, one = get("/observations/story-001")
            self.assertEqual(status, 200)
            self.assertEqual(one["count"], 3)
            status, missing = get("/observations/NOPE")
            self.assertEqual(status, 404)
            self.assertEqual(missing["error"], "observation_not_found")
            status, changes = get("/changes")
            self.assertEqual(status, 200)
            self.assertEqual(changes["count"], 5)
            status, summary = get("/summary")
            self.assertEqual(status, 200)
            self.assertEqual(summary["material_changes"], 5)
            status, series = get("/series")
            self.assertEqual(status, 200)
            self.assertEqual(series["count"], 5)
            status, schema = get("/schema")
            self.assertEqual(status, 200)
            self.assertIn("captured_at", schema["required"])
            status, nope = get("/nope")
            self.assertEqual(status, 404)
            self.assertEqual(nope["error"], "not_found")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


class AssetTests(unittest.TestCase):
    def test_openapi_and_postman_are_valid(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        for path in (
            "/health",
            "/observations",
            "/observations/{id}",
            "/changes",
            "/series",
            "/summary",
            "/schema",
        ):
            self.assertIn(path, spec["paths"])
        postman = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(postman["info"]["schema"], "https://schema.getpostman.com/json/collection/v2.1.0/collection.json")
        self.assertGreaterEqual(len(postman["item"]), 4)

    def test_skill_context7_apis_and_llms(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\n"))
        self.assertIn("name: snapchat-stories-ops-pack", skill)
        self.assertIn("description:", skill)
        self.assertEqual(skill, (ROOT / "skills" / "snapchat-stories-ops-pack" / "SKILL.md").read_text(encoding="utf-8"))
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertEqual(context7["$schema"], "https://context7.com/schema/context7.json")
        self.assertIn("story_ops.py", " ".join(context7["rules"]))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        prop_types = {prop["type"] for prop in api["properties"]}
        self.assertTrue({"OpenAPI", "Documentation", "GitHub", "Postman", "AI Skill"} <= prop_types)
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        postman = "https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview"
        for text in (skill, llms, json.dumps(apis)):
            self.assertNotIn("benthepythondev00.github.io/snapchat-stories-ops-pack", text)
        self.assertIn(postman, skill)
        self.assertIn(postman, llms)
        self.assertIn(postman, json.dumps(apis))
        self.assertIn("Postman Workspace", prop_types)
        for needle in (
            "github.com/benthepythondev00/snapchat-stories-ops-pack-starter",
            "benthepythondev.gumroad.com/l/plwkgl",
            "openapi-3.1.json",
            "postman_collection.json",
            "$59",
        ):
            self.assertIn(needle, llms)

    def test_example_csv_is_fictional_and_covers_all_series(self):
        with EXAMPLE.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(
                reader.fieldnames,
                ["id", "entity_name", "metric_value", "currency", "captured_at", "story_status"],
            )
            rows = list(reader)
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({row["id"] for row in rows}), 5)
        self.assertTrue(all(row["entity_name"].startswith("Example ") for row in rows))
        self.assertTrue(all(row["captured_at"].endswith("Z") for row in rows))
        self.assertTrue(all(row["story_status"] in ("active", "highlight", "expired") for row in rows))

    def test_readme_and_license_and_ci(self):
        postman = "https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview"
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://benthepythondev.gumroad.com/l/plwkgl", readme)
        self.assertIn("$59", readme)
        self.assertIn("MIT", readme)
        self.assertIn("story_ops.py review examples/story_metrics.csv", readme)
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn('"3.9"', ci)
        self.assertIn('"3.12"', ci)
        self.assertIn("unittest discover", ci)
        self.assertIn("ubuntu-24.04", ci)
        self.assertIn(postman, readme)
        self.assertNotIn("benthepythondev00.github.io/snapchat-stories-ops-pack", readme)
        review = (ROOT / ".github" / "workflows" / "story-review.yml").read_text(encoding="utf-8")
        self.assertIn("story_ops.py review", review)

    def test_no_em_or_en_dashes_in_docs(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "apis.json", "context7.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, name)
            self.assertNotIn("\u2013", text, name)


if __name__ == "__main__":
    unittest.main()
