"""Checks for stack-ops: detection, change review, CLI, API and committed assets."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "stack_ops.py"
SAMPLE = ROOT / "examples" / "sample_sites.json"
BASELINE = ROOT / "examples" / "sample_baseline.json"
CURRENT = ROOT / "examples" / "sample_current.json"
SAMPLE_SCAN = ROOT / "examples" / "sample_scan.json"
SAMPLE_REVIEW = ROOT / "examples" / "sample_review.json"
PACK_SAMPLE = ROOT / "examples" / "pack_schema_sample.csv"
PACK_URL = "https://benthepythondev.gumroad.com/l/ntqopa"


def load_module():
    spec = importlib.util.spec_from_file_location("stack_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


stack_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=ROOT,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "scan"
        r = run_cli("scan", str(SAMPLE), "--out", str(self.out), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.records = [
            json.loads(line)
            for line in (self.out / "detections.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.rows = list(csv.DictReader(io.StringIO((self.out / "detections.csv").read_text(encoding="utf-8"))))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "detections_count": 61,
            "out": str(self.out),
            "sites_read": 9,
            "sites_scanned": 8,
            "unique_technologies": 53,
            "warnings_count": 1,
        })

    def test_report_counts_match_the_rows(self):
        self.assertEqual(self.report["sites_read"], 9)
        self.assertEqual(self.report["sites_scanned"], 8)
        self.assertEqual(self.report["sites_skipped"], 1)
        self.assertEqual(self.report["detections_count"], 61)
        self.assertEqual(self.report["unique_technologies"], 53)
        self.assertEqual(self.report["warning_counts"], {"missing_url": 1})
        self.assertEqual(self.report["warnings"], [{"site": "row 9", "code": "missing_url", "field": "url"}])
        self.assertEqual(self.report["category_counts"], {
            "Analytics": 8,
            "CDN": 7,
            "CMS": 6,
            "Customer Support": 6,
            "Email Provider": 9,
            "Frontend Framework": 6,
            "Payment": 5,
            "Server": 3,
            "Verified SaaS": 11,
        })
        self.assertEqual(sum(self.report["category_counts"].values()), 61)
        self.assertEqual(self.report["confidence_counts"], {"high": 60, "medium": 1})
        self.assertEqual(self.report["detected_by_counts"], {"dns": 20, "header": 10, "html": 6, "meta": 3, "script": 22})
        self.assertEqual(self.report["version"], "1.0.0")
        self.assertEqual(self.report["tool"], "stack-ops")
        self.assertEqual(self.report["attribution"]["pack_url"].split("?")[0], PACK_URL)
        self.assertEqual(self.report["attribution"]["pack_price_usd"], "99")
        self.assertEqual(len(self.report["sites"]), 8)

    def test_detections_have_versions_evidence_and_categories(self):
        by_key = {(row["domain"], row["technology"]): row for row in self.records}
        self.assertEqual(len(self.records), len(by_key))
        self.assertEqual(by_key[("northwind-roasters.example", "WordPress")]["version"], "6.5")
        self.assertEqual(by_key[("northwind-roasters.example", "WordPress")]["detected_by"], "meta")
        self.assertEqual(by_key[("northwind-roasters.example", "WordPress")]["category"], "CMS")
        self.assertEqual(by_key[("harbor-health.example", "jQuery")]["version"], "3.7.1")
        self.assertEqual(by_key[("harbor-health.example", "Apache")]["version"], "2.4.58")
        self.assertEqual(by_key[("atlas-freight.example", "Angular")]["version"], "17.2.0")
        self.assertEqual(by_key[("harbor-health.example", "Google Workspace")]["detected_by"], "dns")
        self.assertEqual(by_key[("mesa-analytics.example", "Vercel")]["detected_by"], "header")
        self.assertEqual(by_key[("verdant-garden.example", "Wix")]["detected_by"], "html")
        self.assertTrue(by_key[("atlas-freight.example", "Tailwind CSS")]["confidence"] == "medium")
        self.assertEqual(by_key[("harbor-health.example", "DocuSign")]["category"], "Verified SaaS")
        for row in self.records:
            self.assertEqual(row["site_url"].startswith("https://"), True)
            self.assertIn(row["confidence"], ("high", "medium"))
            self.assertTrue(row["evidence"])
            self.assertFalse(row["site_url"].endswith("/"))
        self.assertEqual([row["site_url"] for row in self.records if "row 9" in row["site_url"]], [])

    def test_csv_matches_jsonl_columns_and_order(self):
        self.assertEqual(list(self.rows[0].keys()), list(stack_ops.DETECTION_HEADERS))
        self.assertEqual(len(self.rows), len(self.records))
        self.assertEqual(self.rows[0]["domain"], self.records[0]["domain"])
        self.assertEqual(self.rows[0]["technology"], self.records[0]["technology"])
        self.assertEqual(self.rows[0]["version"], self.records[0]["version"] or "")

    def test_outputs_are_deterministic_and_match_committed_sample(self):
        out2 = Path(self.tmp.name) / "scan2"
        r = run_cli("scan", str(SAMPLE), "--out", str(out2), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("detections.jsonl", "detections.csv", "report.json"):
            self.assertEqual((self.out / name).read_bytes(), (out2 / name).read_bytes(), name)
        committed = json.loads(SAMPLE_SCAN.read_text(encoding="utf-8"))
        self.assertEqual(committed["detections"], self.records)
        expected_report = dict(self.report)
        expected_report["snapshot"] = {"captured_at": "2026-12-15T09:00:00Z", "source": "synthetic-example"}
        self.assertEqual(committed["report"], expected_report)

    def test_strict_and_stdin(self):
        r = run_cli("scan", str(SAMPLE), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(json.loads(r.stdout)["strict_failed"])
        payload = json.dumps([{"url": "example.test", "headers": {"server": "nginx"}}])
        out = Path(self.tmp.name) / "stdin"
        r = run_cli("scan", "-", "--out", str(out), stdin_text=payload)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["detections_count"], 1)
        row = json.loads((out / "detections.jsonl").read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(row["site_url"], "https://example.test")
        self.assertEqual(row["technology"], "nginx")

    def test_bad_rows_and_bad_types_warn_without_crashing(self):
        payload = {
            "sites": [
                "not an object",
                {"url": "https://one.example", "headers": "not a dict", "scripts": "nope", "cookies": 4, "meta": [], "dns": []},
                {"url": "https://two.example", "status_code": 999, "dns": {"mx": "not a list", "txt": [123]}},
                {"url": "https://one.example/", "headers": {"server": "nginx"}},
                {"url": "not a url"},
            ]
        }
        path = Path(self.tmp.name) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        out = Path(self.tmp.name) / "bad"
        r = run_cli("scan", str(path), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads((out / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["sites_read"], 5)
        self.assertEqual(report["sites_scanned"], 2)
        self.assertEqual(report["detections_count"], 0)
        codes = {w["code"] for w in report["warnings"]}
        for code in (
            "invalid_site", "invalid_headers", "invalid_scripts", "invalid_cookies", "invalid_meta",
            "invalid_dns", "invalid_status_code", "invalid_dns_mx", "duplicate_url", "invalid_url",
        ):
            self.assertIn(code, codes)

    def test_empty_and_bad_inputs_exit_2(self):
        bad = Path(self.tmp.name) / "shape.json"
        bad.write_text('{"not": "a list"}', encoding="utf-8")
        r = run_cli("scan", str(bad), "--out", str(Path(self.tmp.name) / "x"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("stack-ops:", r.stderr)
        r = run_cli("scan", str(Path(self.tmp.name) / "missing.json"), "--out", str(Path(self.tmp.name) / "y"))
        self.assertEqual(r.returncode, 2)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "review"
        r = run_cli("review", str(BASELINE), str(CURRENT), "--out", str(self.out), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.review = json.loads((self.out / "review.json").read_text(encoding="utf-8"))
        self.changes = [
            json.loads(line)
            for line in (self.out / "changes.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.csv_rows = list(csv.DictReader(io.StringIO((self.out / "changes.csv").read_text(encoding="utf-8"))))

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_and_counts_are_the_documented_sample(self):
        self.assertEqual(self.summary, {
            "added": 2,
            "changes_count": 5,
            "domains_changed": 3,
            "domains_compared": 5,
            "out": str(self.out),
            "removed": 1,
            "unchanged": 22,
            "version_changed": 2,
            "warnings_count": 0,
        })
        self.assertEqual(self.review["baseline_detections"], 25)
        self.assertEqual(self.review["current_detections"], 26)
        self.assertEqual(self.review["changes_count"], 5)
        self.assertEqual(self.review["unchanged"], 22)
        self.assertEqual(self.review["changes_by_category"], {
            "Analytics": 2,
            "CMS": 1,
            "Customer Support": 1,
            "Frontend Framework": 1,
        })
        self.assertEqual(self.review["domains_changed"], [
            "cedar-and-co.example", "oakridge-lab.example", "riverbend-tools.example",
        ])

    def test_each_change_row_has_the_right_flag_and_versions(self):
        by_key = {(row["domain"], row["technology"]): row for row in self.changes}
        self.assertEqual(set(by_key), {
            ("cedar-and-co.example", "Intercom"),
            ("cedar-and-co.example", "Segment"),
            ("oakridge-lab.example", "jQuery"),
            ("riverbend-tools.example", "Hotjar"),
            ("riverbend-tools.example", "WordPress"),
        })
        self.assertEqual((by_key[("cedar-and-co.example", "Intercom")]["change"], by_key[("cedar-and-co.example", "Intercom")]["flag"]), ("removed", "removed_tool"))
        self.assertEqual((by_key[("cedar-and-co.example", "Segment")]["change"], by_key[("cedar-and-co.example", "Segment")]["flag"]), ("added", "new_tool"))
        self.assertEqual(by_key[("oakridge-lab.example", "jQuery")]["baseline_version"], "3.6.0")
        self.assertEqual(by_key[("oakridge-lab.example", "jQuery")]["current_version"], "3.7.1")
        self.assertEqual(by_key[("oakridge-lab.example", "jQuery")]["flag"], "version_change")
        self.assertEqual(by_key[("riverbend-tools.example", "WordPress")]["baseline_version"], "6.4")
        self.assertEqual(by_key[("riverbend-tools.example", "WordPress")]["current_version"], "6.5")
        self.assertEqual(list(self.csv_rows[0].keys()), list(stack_ops.CHANGE_HEADERS))
        self.assertEqual(len(self.csv_rows), 5)

    def test_summary_markdown_lists_every_change(self):
        md = (self.out / "summary.md").read_text(encoding="utf-8")
        self.assertTrue(md.startswith("# Tech Stack Change Review"))
        self.assertIn("- Changes: 5 (added 2, removed 1, version changed 2)", md)
        for technology in ("Intercom", "Segment", "Hotjar", "WordPress", "jQuery"):
            self.assertIn("| " + technology + " |", md)
        self.assertIn("| oakridge-lab.example | jQuery | Frontend Framework | version_changed | 3.6.0 | 3.7.1 |", md)

    def test_include_unchanged_and_empty_review(self):
        out = Path(self.tmp.name) / "all"
        r = run_cli("review", str(BASELINE), str(CURRENT), "--out", str(out), "--include-unchanged", "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = list(csv.DictReader(io.StringIO((out / "changes.csv").read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 27)
        self.assertEqual(sum(1 for row in rows if row["change"] == "unchanged"), 22)
        self.assertEqual(sum(1 for row in rows if row["change"] != "unchanged"), 5)
        out2 = Path(self.tmp.name) / "same"
        r = run_cli("review", str(BASELINE), str(BASELINE), "--out", str(out2), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        same = json.loads(r.stdout)
        self.assertEqual((same["changes_count"], same["unchanged"], same["domains_changed"]), (0, 25, 0))
        md = (out2 / "summary.md").read_text(encoding="utf-8")
        self.assertIn("No technology changes between the two snapshots.", md)
        r = run_cli("review", str(BASELINE), str(CURRENT), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(json.loads(r.stdout)["strict_failed"])

    def test_committed_sample_review_matches_a_fresh_run(self):
        committed = json.loads(SAMPLE_REVIEW.read_text(encoding="utf-8"))
        self.assertEqual(committed["changes"], self.changes)
        expected = dict(self.review)
        expected["baseline_snapshot"] = {"captured_at": "2026-12-01T09:00:00Z", "source": "synthetic-example"}
        expected["current_snapshot"] = {"captured_at": "2026-12-15T09:00:00Z", "source": "synthetic-example"}
        self.assertEqual(committed["review"], expected)

    def test_warnings_from_both_snapshots_are_reported(self):
        base = Path(self.tmp.name) / "b.json"
        cur = Path(self.tmp.name) / "c.json"
        base.write_text(json.dumps([{"url": "https://a.example", "headers": {"server": "nginx"}}, {"headers": {}}]), encoding="utf-8")
        cur.write_text(json.dumps([{"url": "https://a.example"}, {"url": "bad url"}]), encoding="utf-8")
        out = Path(self.tmp.name) / "warn"
        r = run_cli("review", str(base), str(cur), "--out", str(out), "--now", "2026-12-15T10:00:00Z")
        self.assertEqual(r.returncode, 0, r.stderr)
        review = json.loads((out / "review.json").read_text(encoding="utf-8"))
        self.assertEqual(review["warnings_count"], 2)
        self.assertEqual(review["warnings"][0]["source"], "baseline")
        self.assertEqual(review["warnings"][1]["source"], "current")
        self.assertEqual(review["removed"], 1)


class CatalogAndPaybackTest(unittest.TestCase):
    def test_catalog_matches_documented_counts(self):
        r = run_cli("catalog")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["signature_count"], 73)
        self.assertEqual(len(data["technologies"]), 73)
        self.assertEqual(data["categories"], [
            "Analytics", "CDN", "CMS", "Customer Support", "Email Provider",
            "Frontend Framework", "Payment", "Server", "Verified SaaS",
        ])
        by_name = {item["name"]: item for item in data["technologies"]}
        self.assertEqual(by_name["WordPress"]["category"], "CMS")
        self.assertEqual(by_name["Google Workspace"]["signals"], ["dns"])
        self.assertEqual(by_name["Cloudflare"]["signals"], ["cookie", "header"])

    def test_payback_defaults_and_overrides(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "455.00")
        self.assertEqual(result["monthly_benefit_usd"], "504.00")
        self.assertEqual(result["payback_days"], "5.98")
        self.assertEqual(result["first_year_net_usd"], "5949.00")
        self.assertEqual(result["inputs"]["pack_price_usd"], "99")
        self.assertEqual(result["inputs"]["hours_saved_weekly"], "1.5")
        r = run_cli("payback", "--hours-saved-weekly", "4", "--hourly-rate", "65", "--saas-monthly", "0", "--pack-price", "99")
        self.assertEqual(r.returncode, 0, r.stderr)
        custom = json.loads(r.stdout)
        self.assertEqual(custom["monthly_time_value_usd"], "1126.67")
        self.assertEqual(custom["payback_days"], "2.67")
        self.assertEqual(custom["first_year_net_usd"], "13421.04")
        r = run_cli("payback", "--saas-monthly", "0", "--hours-saved-weekly", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(json.loads(r.stdout)["payback_days"])

    def test_version_flag(self):
        r = run_cli("--version")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("stack-ops 1.0.0", r.stdout)


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.thread = stack_ops.start_server_in_thread(
            str(SAMPLE), port=0, now="2026-12-15T10:00:00Z"
        )
        cls.base = "http://127.0.0.1:" + str(cls.server.server_address[1])

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def get_error(self, path):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(self.base + path, timeout=5)
        return ctx.exception.code, json.loads(ctx.exception.read().decode("utf-8"))

    def test_health_schema_and_summary(self):
        status, health = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(health, {"status": "ok", "tool": "stack-ops", "version": "1.0.0"})
        _, schema = self.get("/schema")
        self.assertEqual(schema["detection_fields"], list(stack_ops.DETECTION_HEADERS))
        self.assertEqual(schema["signature_count"], 73)
        self.assertIn("mx", schema["snapshot"]["site_fields"]["dns"])
        _, summary = self.get("/summary")
        self.assertEqual(summary["detections_count"], 61)
        self.assertEqual(summary["warning_counts"], {"missing_url": 1})

    def test_technologies_sites_and_site_detail(self):
        _, techs = self.get("/technologies")
        self.assertEqual(techs["count"], 61)
        self.assertEqual(len(techs["detections"]), 61)
        _, sites = self.get("/sites")
        self.assertEqual(sites["count"], 8)
        self.assertEqual(len(sites["sites"]), 8)
        _, site = self.get("/sites/northwind-roasters.example")
        self.assertEqual(site["domain"], "northwind-roasters.example")
        self.assertEqual(site["technology_count"], 7)
        self.assertIn("WordPress", site["technologies"])
        code, error = self.get_error("/sites/missing.example")
        self.assertEqual(code, 404)
        self.assertEqual(error, {"error": "site_not_found", "domain": "missing.example"})

    def test_changes_without_baseline_is_empty_with_note_and_query_string_and_404(self):
        _, changes = self.get("/changes")
        self.assertEqual(changes, {
            "changes_count": 0,
            "changes": [],
            "note": "Start the server with --baseline to compute changes.",
        })
        status, again = self.get("/health?probe=1")
        self.assertEqual((status, again["status"]), (200, "ok"))
        code, error = self.get_error("/nope")
        self.assertEqual((code, error["error"]), (404, "not_found"))

    def test_changes_route_with_baseline_returns_five_changes(self):
        server, thread = stack_ops.start_server_in_thread(
            str(CURRENT), port=0, baseline_path=str(BASELINE), now="2026-12-15T10:00:00Z"
        )
        try:
            base = "http://127.0.0.1:" + str(server.server_address[1])
            with urllib.request.urlopen(base + "/changes", timeout=5) as response:
                changes = json.loads(response.read().decode("utf-8"))
            self.assertEqual(changes["changes_count"], 5)
            self.assertEqual(changes["added"], 2)
            self.assertEqual(changes["removed"], 1)
            self.assertEqual(changes["version_changed"], 2)
            self.assertEqual(len(changes["changes"]), 5)
            self.assertEqual(changes["domains_compared"], 5)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_changes_without_baseline_is_empty_with_note(self):
        state = stack_ops.build_api_state(str(SAMPLE), None, "2026-12-15T10:00:00Z")
        code, payload = stack_ops.route_response(state, "/changes")
        self.assertEqual(code, 200)
        self.assertEqual(payload, {
            "changes_count": 0,
            "changes": [],
            "note": "Start the server with --baseline to compute changes.",
        })


class AssetTest(unittest.TestCase):
    def test_openapi_and_postman_are_valid_and_match_routes(self):
        openapi = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertTrue(openapi["openapi"].startswith("3.1."))
        self.assertEqual(set(openapi["paths"]), {
            "/health", "/schema", "/summary", "/technologies", "/sites", "/sites/{domain}", "/changes",
        })
        self.assertEqual(openapi["servers"][0]["url"], "http://127.0.0.1:8765")
        self.assertEqual(openapi["info"]["license"]["name"], "MIT")
        for path_item in openapi["paths"].values():
            self.assertIn("get", path_item)
            self.assertIn("200", path_item["get"]["responses"])
        postman = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertTrue(postman["info"]["schema"].endswith("v2.1.0/collection.json"))
        paths = set()
        for item in postman["item"]:
            path = item["request"]["url"]["path"]
            raw = "/" + "/".join("" if part.startswith("{{") else part for part in path)
            paths.add(raw.rstrip("/") or "/")
            self.assertTrue(any(event["listen"] == "test" for event in item.get("event", [])), item["name"])
        expected = {"/health", "/schema", "/summary", "/technologies", "/sites", "/sites", "/changes"}
        self.assertEqual(paths, expected)
        variables = {var["key"]: var["value"] for var in postman["variable"]}
        self.assertEqual(variables["base_url"], "http://127.0.0.1:8765")
        self.assertEqual(variables["domain"], "northwind-roasters.example")

    def test_docs_manifests_and_skill_are_consistent(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        repo = "https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack"
        self.assertIn(repo, readme)
        self.assertIn(repo, skill)
        self.assertIn(repo, llms)
        self.assertTrue(skill.startswith("---\nname: tech-stack-detector-ops-pack\n"))
        self.assertIn("description:", skill.split("---", 2)[1])
        self.assertEqual(len(context7["rules"]), 8)
        self.assertEqual(context7["$schema"], "https://context7.com/schema/context7.json")
        api = apis["apis"][0]
        self.assertEqual(api["baseURL"], "http://127.0.0.1:8765")
        props = {prop["type"]: prop["url"] for prop in api["properties"]}
        self.assertEqual(set(props), {"OpenAPI", "Documentation", "GitHub", "Postman", "AI Skill"})
        self.assertTrue(props["OpenAPI"].endswith("/openapi-3.1.json"))
        self.assertTrue(props["Postman"].endswith("/postman_collection.json"))
        self.assertTrue(props["AI Skill"].endswith("/SKILL.md"))
        self.assertEqual(apis["aid"], "benthepythondev:oss-tech-stack-detector-ops-pack")
        for text in (readme, skill, llms):
            self.assertIn("$99", text)
            self.assertIn("60-day money-back guarantee", text)
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
        self.assertIn('"detections_count": 61', readme)
        self.assertIn("sites_read 9", llms)

    def test_license_ci_and_pack_schema_examples(self):
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("benthepythondev", license_text)
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest discover -s tests -v", ci)
        self.assertIn("stack_ops.py review examples/sample_baseline.json examples/sample_current.json", ci)
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('requires-python = ">=3.9"', pyproject)
        self.assertIn('stack-ops = "stack_ops:main"', pyproject)
        rows = list(csv.DictReader(io.StringIO(PACK_SAMPLE.read_text(encoding="utf-8"))))
        self.assertEqual(list(rows[0].keys()), ["id", "entity_name", "metric_value", "currency", "captured_at"])
        self.assertEqual(len(rows), 5)
        for row in rows:
            self.assertEqual(row["currency"], "USD")
            self.assertTrue(row["entity_name"].endswith(".example"))
            self.assertTrue(row["metric_value"].isdigit())

    def test_module_catalog_rules_match_detected_categories(self):
        detected = {row["category"] for row in json.loads(SAMPLE_SCAN.read_text(encoding="utf-8"))["detections"]}
        catalog = {item["category"] for item in stack_ops.catalog_data()["technologies"]}
        self.assertTrue(detected <= catalog)
        self.assertEqual(len(detected), 9)


if __name__ == "__main__":
    unittest.main()
