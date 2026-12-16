"""Unit, CLI, API and asset tests for the Facebook Profile Ops free starter."""

from __future__ import annotations

import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "facebook_profile_ops.py"
SAMPLE = ROOT / "examples" / "sample_profiles.csv"
PACK_SAMPLE = ROOT / "examples" / "pack_schema_sample.csv"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/kltowm"
STARTER = "https://github.com/benthepythondev00/oss-facebook-profile-ops-pack"
LANDING = "https://benthepythondev00.github.io/facebook-profile-ops-pack/"


def load_module():
    spec = importlib.util.spec_from_file_location("facebook_profile_ops", CLI)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mod = load_module()


class FacebookProfileOpsUnitTest(unittest.TestCase):
    def test_header_aliases_and_pack_schema_mapping(self):
        dataset = mod.compute_dataset(str(PACK_SAMPLE), as_of="2026-12-15")
        self.assertEqual(dataset["report"]["rows_read"], 4)
        self.assertEqual(dataset["report"]["profiles_accepted"], 4)
        first = dataset["profiles"][0]
        self.assertEqual(first["profile_id"], "PS-2001")
        self.assertEqual(first["profile_name"], "Clearwater Kayak Rentals")
        self.assertEqual(first["followers"], 9600)
        self.assertEqual(first["currency"], "USD")
        self.assertEqual(first["captured_at"], "2026-12-15")
        self.assertEqual(first["completeness_score"], 10)
        self.assertEqual(first["grade"], "F")
        self.assertIn("missing_profile_url", first["flags_list"])
        self.assertIn("missing_username", first["flags_list"])

    def test_sample_counts_and_averages(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15")
        report = dataset["report"]
        self.assertEqual(report["rows_read"], 12)
        self.assertEqual(report["profiles_accepted"], 10)
        self.assertEqual(report["duplicates_dropped"], 2)
        self.assertEqual(report["warnings_count"], 1)
        self.assertEqual(report["average_completeness_score"], 75.0)
        self.assertEqual(report["average_engagement_rate_pct"], 3.16)
        self.assertEqual(report["grade_counts"], {"A": 3, "B": 4, "C": 1, "D": 2, "F": 0})
        self.assertEqual(report["flag_counts"]["low_engagement"], 2)
        self.assertEqual(report["flag_counts"]["missing_contact"], 3)
        self.assertEqual(report["flag_counts"]["stale_profile"], 2)
        self.assertEqual(report["flag_counts"]["inactive_profile"], 2)
        self.assertEqual(report["flag_counts"]["unverified_profile"], 7)
        self.assertEqual(report["warnings"][0]["code"], "unknown_verified")
        self.assertEqual(report["warnings"][0]["row"], 13)
        self.assertEqual(report["product"]["price_usd"], 59)
        self.assertEqual(report["product"]["url"], PRODUCT_URL)

    def test_scores_and_grades_per_profile(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15")
        by_id = {r["profile_id"]: r for r in dataset["profiles"]}
        expected = {
            "FB-1001": (100, "A"),
            "FB-1002": (90, "A"),
            "FB-1003": (50, "D"),
            "FB-1004": (75, "B"),
            "FB-1005": (65, "C"),
            "FB-1006": (45, "D"),
            "FB-1007": (85, "B"),
            "FB-1008": (90, "A"),
            "FB-1009": (75, "B"),
            "FB-1012": (75, "B"),
        }
        for profile_id, (score, grade) in expected.items():
            self.assertEqual(by_id[profile_id]["completeness_score"], score, profile_id)
            self.assertEqual(by_id[profile_id]["grade"], grade, profile_id)

    def test_flags_for_sample_profiles(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15")
        by_id = {r["profile_id"]: r for r in dataset["profiles"]}
        self.assertEqual(by_id["FB-1001"]["flags_list"], [])
        self.assertEqual(
            by_id["FB-1003"]["flags_list"],
            ["missing_username", "low_engagement", "missing_contact", "stale_profile", "unverified_profile"],
        )
        self.assertEqual(
            by_id["FB-1004"]["flags_list"],
            ["missing_category", "inactive_profile"],
        )
        self.assertEqual(
            by_id["FB-1005"]["flags_list"],
            ["missing_followers", "missing_engagement_metrics", "unverified_profile"],
        )
        self.assertEqual(
            by_id["FB-1007"]["flags_list"],
            ["missing_contact", "invalid_email"],
        )
        self.assertEqual(
            by_id["FB-1008"]["flags_list"],
            ["unverified_profile", "invalid_website"],
        )
        self.assertEqual(
            by_id["FB-1009"]["flags_list"],
            ["no_post_date", "unverified_profile"],
        )
        self.assertEqual(
            by_id["FB-1012"]["flags_list"],
            ["low_engagement", "inactive_profile", "unverified_profile"],
        )

    def test_engagement_rate_and_days_since_last_post(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15")
        by_id = {r["profile_id"]: r for r in dataset["profiles"]}
        self.assertEqual(by_id["FB-1001"]["avg_interactions"], 269.0)
        self.assertEqual(by_id["FB-1001"]["engagement_rate_pct"], 1.46)
        self.assertEqual(by_id["FB-1001"]["days_since_last_post"], 3)
        self.assertEqual(by_id["FB-1004"]["engagement_rate_pct"], 15.27)
        self.assertEqual(by_id["FB-1004"]["days_since_last_post"], 105)
        self.assertIsNone(by_id["FB-1005"]["engagement_rate_pct"])
        self.assertEqual(by_id["FB-1005"]["avg_interactions"], 13.0)
        self.assertIsNone(by_id["FB-1009"]["days_since_last_post"])

    def test_threshold_changes_low_engagement_flag(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15", low_threshold=3.0)
        by_id = {r["profile_id"]: r for r in dataset["profiles"]}
        self.assertIn("low_engagement", by_id["FB-1001"]["flags_list"])
        self.assertIn("low_engagement", by_id["FB-1002"]["flags_list"])
        self.assertNotIn("low_engagement", by_id["FB-1004"]["flags_list"])

    def test_duplicate_detection_by_username_and_url(self):
        dataset = mod.compute_dataset(str(SAMPLE), as_of="2026-12-15")
        self.assertEqual(len(dataset["duplicates"]), 2)
        first, second = dataset["duplicates"]
        self.assertEqual(first["profile_id"], "FB-1010")
        self.assertEqual(first["kept_profile_id"], "FB-1001")
        self.assertEqual(first["matched_on"], "username")
        self.assertEqual(second["profile_id"], "FB-1011")
        self.assertEqual(second["kept_profile_id"], "FB-1002")
        self.assertEqual(second["matched_on"], "url")

    def test_validation_errors_report_line_numbers(self):
        cases = [
            ("profile_id,followers\nA,abc\n", "line 2: invalid followers"),
            ("profile_id,followers\nA,-5\n", "line 2: followers must be a non-negative number"),
            ("profile_id,followers\nA,1.5\n", "line 2: followers must be a whole number"),
            ("profile_id,last_post_date\nA,2026/12/01\n", "line 2: invalid last_post_date"),
            ("profile_id,profile_url\nA,not a url\n", "line 2: invalid profile_url"),
            ("profile_name\n\n", "input has no rows"),
            ("notes\nhello\n", "line 2: row needs at least one of"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for text, expected in cases:
                path = Path(tmp) / "bad.csv"
                path.write_text(text, encoding="utf-8")
                with self.assertRaises((mod.RowError, mod.InputError)) as ctx:
                    mod.compute_dataset(str(path))
                self.assertIn(expected, str(ctx.exception), text)

    def test_derived_profile_id_and_extra_column(self):
        csv_text = "username,profile_name,segment,notes\nnewpage,New Page,watch,hello\n"
        dataset = mod.compute_dataset(io.StringIO(csv_text) if False else self._write_temp(csv_text))
        rec = dataset["profiles"][0]
        self.assertEqual(rec["profile_id"], "newpage")
        self.assertEqual(rec["extras"]["segment"], "watch")
        self.assertEqual(dataset["warnings"][0]["code"], "derived_profile_id")

    def _write_temp(self, text):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return tmp.name

    def test_json_input_list_and_rows_object(self):
        rows = [{"id": "J-1", "entity_name": "JSON Page", "metric_value": "1200", "captured_at": "2026-12-15"}]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profiles.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            dataset = mod.compute_dataset(str(path), as_of="2026-12-15")
            self.assertEqual(dataset["profiles"][0]["followers"], 1200)
            path.write_text(json.dumps({"profiles": rows}), encoding="utf-8")
            dataset = mod.compute_dataset(str(path), as_of="2026-12-15")
            self.assertEqual(dataset["profiles"][0]["profile_id"], "J-1")

    def test_grade_bands(self):
        self.assertEqual([mod.grade_for(s) for s in (100, 90, 89, 75, 74, 60, 59, 40, 39, 0)],
                         ["A", "A", "B", "B", "C", "C", "D", "D", "F", "F"])

    def test_payback_defaults_and_overrides(self):
        values = mod.payback_values(4.5, 75.0, 129.0, 59.0)
        self.assertEqual(values["monthly_value"], 1591.5)
        self.assertEqual(values["payback_days"], 1.11)
        self.assertEqual(values["first_year_net"], 19039.0)
        custom = mod.payback_values(10.0, 50.0, 0.0, 100.0)
        self.assertEqual(custom["monthly_value"], 2166.67)
        self.assertEqual(custom["payback_days"], 1.38)
        self.assertEqual(custom["first_year_net"], 25900.0)


class FacebookProfileOpsCliTest(unittest.TestCase):
    def run_cli(self, *args, input_text=None):
        return subprocess.run(
            [sys.executable, str(CLI), *args],
            capture_output=True,
            text=True,
            input=input_text,
            cwd=ROOT,
        )

    def test_normalize_writes_six_files_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli("normalize", str(SAMPLE), "--out", tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads(result.stdout)
            self.assertEqual(summary["accepted"], 10)
            self.assertEqual(summary["duplicates"], 2)
            self.assertEqual(summary["rows_read"], 12)
            self.assertEqual(summary["warnings_count"], 1)
            names = sorted(p.name for p in Path(tmp).iterdir())
            self.assertEqual(names, [
                "duplicates.csv",
                "notion_handoff.csv",
                "profiles.jsonl",
                "profiles_enriched.csv",
                "report.json",
                "report.md",
            ])
            report = json.loads((Path(tmp) / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["average_completeness_score"], 75.0)
            enriched = (Path(tmp) / "profiles_enriched.csv").read_text(encoding="utf-8")
            self.assertIn("segment", enriched.splitlines()[0])
            self.assertIn("FB-1001", enriched)
            self.assertIn("Tidewater Swim School", enriched)
            jsonl = [json.loads(line) for line in (Path(tmp) / "profiles.jsonl").read_text().splitlines()]
            self.assertEqual(len(jsonl), 10)
            self.assertIsInstance(jsonl[0]["flags"], list)
            self.assertEqual(jsonl[0]["extra"]["segment"], "priority")
            notion = (Path(tmp) / "notion_handoff.csv").read_text(encoding="utf-8")
            self.assertTrue(notion.startswith("Profile,Username,Category,Followers,Engagement Rate %,Completeness %,Grade,Flags,Profile URL\n"))
            self.assertIn("1.46,100,A", notion)
            dups = (Path(tmp) / "duplicates.csv").read_text(encoding="utf-8")
            self.assertIn("FB-1010,Harborlight Coffee Co,FB-1001,username", dups)
            self.assertIn("FB-1011,Northwind Bicycle Repair,FB-1002,url", dups)
            md = (Path(tmp) / "report.md").read_text(encoding="utf-8")
            self.assertIn("Average completeness: 75.0 / 100", md)
            self.assertIn("Average engagement rate: 3.16%", md)
            self.assertIn("Paid pack: Facebook Profile Ops Pack at $59 one time", md)

    def test_audit_prints_report_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(CLI), "audit", str(SAMPLE), "--as-of", "2026-12-15"],
                capture_output=True,
                text=True,
                cwd=tmp,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["profiles_accepted"], 10)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_strict_and_validation_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli("audit", str(SAMPLE), "--as-of", "2026-12-15", "--strict")
            self.assertEqual(result.returncode, 1)
            bad = Path(tmp) / "bad.csv"
            bad.write_text("profile_id,followers\nA,oops\n", encoding="utf-8")
            out = Path(tmp) / "out"
            result = self.run_cli("normalize", str(bad), "--out", str(out))
            self.assertEqual(result.returncode, 2)
            self.assertIn("line 2: invalid followers", result.stderr)
            self.assertFalse(out.exists())

    def test_serve_prints_ready_line_and_routes_work(self):
        proc = subprocess.Popen(
            [sys.executable, str(CLI), "serve", str(SAMPLE), "--port", "0", "--as-of", "2026-12-15"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=ROOT,
        )
        try:
            line = proc.stdout.readline().strip()
            self.assertIn("serving 10 profiles on http://127.0.0.1:", line)
            base = line.rsplit(" ", 1)[-1]
            with urllib.request.urlopen(base + "/health", timeout=5) as response:
                self.assertEqual(json.load(response)["status"], "ok")
        finally:
            proc.terminate()
            proc.wait(timeout=5)
            proc.stdout.close()
            proc.stderr.close()


class FacebookProfileOpsApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd, cls.dataset = mod.create_server(str(SAMPLE), port=0, as_of="2026-12-15")
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def get(self, path):
        request = urllib.request.Request(self.base + path)
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as exc:
            return exc.code, json.load(exc)

    def test_health_summary_and_schema(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"as_of": "2026-12-15", "profiles": 10, "status": "ok"})
        status, body = self.get("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(body["profiles_accepted"], 10)
        status, body = self.get("/schema")
        self.assertEqual(status, 200)
        self.assertEqual(sum(body["weights"].values()), 100)
        self.assertIn("low_engagement", body["flags"])
        self.assertIn("metric_value", body["aliases"]["followers"])

    def test_profiles_list_and_filters(self):
        status, body = self.get("/profiles")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 10)
        self.assertEqual(body["total"], 10)
        status, body = self.get("/profiles?flag=low_engagement")
        self.assertEqual(body["total"], 2)
        self.assertEqual({r["profile_id"] for r in body["profiles"]}, {"FB-1003", "FB-1012"})
        status, body = self.get("/profiles?category=Coffee%20shop")
        self.assertEqual(body["total"], 1)
        status, body = self.get("/profiles?grade=A")
        self.assertEqual(body["total"], 3)
        status, body = self.get("/profiles?q=old%20mill")
        self.assertEqual([r["profile_id"] for r in body["profiles"]], ["FB-1004"])
        status, body = self.get("/profiles?min_followers=10000&max_followers=20000")
        self.assertEqual({r["profile_id"] for r in body["profiles"]}, {"FB-1001", "FB-1006"})
        status, body = self.get("/profiles?limit=2&offset=1")
        self.assertEqual(body["count"], 2)
        self.assertEqual(body["total"], 10)
        self.assertEqual(body["profiles"][0]["profile_id"], "FB-1002")

    def test_profile_detail_and_errors(self):
        status, body = self.get("/profiles/FB-1001")
        self.assertEqual(status, 200)
        self.assertEqual(body["profile_id"], "FB-1001")
        self.assertEqual(body["completeness_score"], 100)
        self.assertEqual(body["flags"], [])
        status, body = self.get("/profiles/fb-1001")
        self.assertEqual(status, 200)
        status, body = self.get("/profiles/NOPE")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "profile_not_found")
        status, body = self.get("/unknown")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "not_found")
        status, body = self.get("/profiles?limit=abc")
        self.assertEqual(status, 400)
        self.assertEqual(body["error"], "invalid_query")
        request = urllib.request.Request(self.base + "/profiles", data=b"{}", method="POST",
                                         headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(request, timeout=5)
        self.assertEqual(ctx.exception.code, 405)


class FacebookProfileOpsAssetTest(unittest.TestCase):
    def test_openapi_and_postman_match_api_routes(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(set(spec["paths"]), {"/health", "/schema", "/summary", "/profiles", "/profiles/{profile_id}"})
        collection = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(collection["info"]["schema"], "https://schema.getpostman.com/json/collection/v2.1.0/collection.json")
        paths = set()
        for item in collection["item"]:
            raw = item["request"]["url"]["raw"]
            path = raw.replace("{{baseUrl}}", "").split("?")[0]
            self.assertIn(item["request"]["method"], ("GET", "POST"))
            self.assertTrue(item["event"][0]["script"]["exec"])
            paths.add(path)
        self.assertEqual(paths, {"/health", "/schema", "/summary", "/profiles", "/profiles/{{profileId}}", "/profiles/UNKNOWN-9999"})
        text = json.dumps(spec)
        for flag in mod.FLAGS:
            self.assertIn(flag, text)

    def test_metadata_files_link_live_product_and_starter(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertIn(PRODUCT_URL, readme)
        self.assertIn(PRODUCT_URL, skill)
        self.assertIn(PRODUCT_URL, llms)
        self.assertIn("$59", readme)
        self.assertIn("$59", skill)
        self.assertIn("$59", llms)
        self.assertIn(LANDING, readme)
        self.assertIn(LANDING, llms)
        self.assertIn(STARTER, readme)
        self.assertIn(STARTER, skill)
        self.assertIn(STARTER, llms)
        self.assertTrue(skill.startswith("---\nname: facebook-profile-ops\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## Scoring rules", "## Limits"):
            self.assertIn(heading, skill)
        self.assertEqual(context7["projectTitle"], "Facebook Profile Ops CLI")
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertEqual(apis["aid"], "benthepythondev:facebook-profile-ops-pack")
        self.assertEqual(apis["apis"][0]["humanURL"], PRODUCT_URL)
        self.assertIn("openapi-3.1.json", json.dumps(apis))
        self.assertIn("postman_collection.json", json.dumps(apis))
        self.assertIn("SKILL.md", json.dumps(apis))
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_no_em_or_en_dashes_in_prose_and_metadata(self):
        for name in ("README.md", "SKILL.md", "llms.txt", "context7.json", "apis.json"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, name)
            self.assertNotIn("\u2013", text, name)

    def test_sample_files_are_fictional_and_small(self):
        sample = SAMPLE.read_text(encoding="utf-8")
        self.assertEqual(len(sample.strip().splitlines()), 13)
        self.assertIn("Fictional sample page", sample)
        self.assertNotIn("\u2014", sample)
        pack = PACK_SAMPLE.read_text(encoding="utf-8")
        self.assertTrue(pack.startswith("id,entity_name,metric_value,currency,captured_at\n"))
        self.assertEqual(len(pack.strip().splitlines()), 5)


if __name__ == "__main__":
    unittest.main()
