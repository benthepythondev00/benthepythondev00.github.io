"""Unit, CLI, API and asset tests for the Expired Domains Ops Pack starter."""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import domain_ops as do  # noqa: E402

SAMPLE = ROOT / "examples" / "reference_sample.csv"
SAMPLE_SNAPSHOTS = ROOT / "examples" / "sample_snapshots.csv"
BUDGET = ROOT / "examples" / "time_budget_template.csv"
EXPECTED_JSON = ROOT / "examples" / "expected_reference.json"
EXPECTED_CSV = ROOT / "examples" / "expected_reference.csv"
PRODUCT_URL = "https://benthepythondev.gumroad.com/l/yvjml"
REPO_URL = "https://github.com/benthepythondev00/oss-expired-domains-ops-pack"
POSTMAN = "https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview"
SKILLS = "https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops"
RAW = "https://raw.githubusercontent.com/benthepythondev00/oss-expired-domains-ops-pack/main/"
STALE = (
    "price change",
    "price-change",
    "Flag material",
    "+10%",
    "-25.45%",
    "metric_value",
    "captured_at",
    "minimumPercent",
    "onlyPriceDrops",
    "maxMetricValue",
    "START-HERE",
)


def snapshot(domain, observed, status, expiry, line=0):
    return {
        "line": line,
        "domain": domain,
        "observed_date": observed,
        "status": status,
        "expiry_date": expiry,
        "observed": date.fromisoformat(observed),
        "expiry": date.fromisoformat(expiry),
    }


def write(path, text):
    path.write_text(text, encoding="utf-8")


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "domain_ops.py"), *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        input=stdin_text,
    )


def http_json(url, method="GET"):
    request = urllib.request.Request(url, method=method)
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


class DomainOpsCoreTest(unittest.TestCase):
    def test_normalize_domain(self):
        self.assertEqual(do.normalize_domain("Alpha.Example"), "alpha.example")
        self.assertEqual(do.normalize_domain("https://www.alpha.example/path?x=1"), "alpha.example")
        self.assertEqual(do.normalize_domain("alpha.example."), "alpha.example")
        self.assertEqual(do.normalize_domain("  ALPHA.EXAMPLE  "), "alpha.example")
        self.assertEqual(do.normalize_domain("b\u00fccher.example"), "xn--bcher-kva.example")
        for bad in ("", "alpha", "http://", "-bad.example", "bad_name.example", "a..example", "bad-.example"):
            self.assertEqual(do.normalize_domain(bad), "", bad)

    def test_parse_date_value(self):
        parsed, text = do.parse_date_value("2026-12-19", "observed_date", 2)
        self.assertEqual(parsed, date(2026, 12, 19))
        self.assertEqual(text, "2026-12-19")
        for bad in ("", "2026-2-3", "2026-02-30", "2026-12-19T00:00:00Z", "19-12-2026"):
            with self.subTest(bad=bad):
                with self.assertRaises(do.InputError) as ctx:
                    do.parse_date_value(bad, "observed_date", 7)
                self.assertIn("Line 7", str(ctx.exception))

    def test_parse_upcoming_days(self):
        self.assertEqual(do.parse_upcoming_days(30), 30)
        self.assertEqual(do.parse_upcoming_days("0"), 0)
        for bad in (-1, "abc", "", None):
            with self.subTest(bad=bad):
                with self.assertRaises(do.InputError):
                    do.parse_upcoming_days(bad)

    def test_reference_sample_matches_expected_output(self):
        report = do.split_file(str(SAMPLE))
        expected = json.loads(EXPECTED_JSON.read_text(encoding="utf-8"))
        self.assertEqual(report["domains"], expected)
        self.assertEqual(len(expected), 3)
        self.assertEqual(
            [(item["domain"], item["bucket"], item["days_to_expiry"]) for item in expected],
            [
                ("alpha.example", "upcoming_expiry", 6),
                ("beta.example", "status_changed", -9),
                ("gamma.example", "past_expiry_status_unconfirmed", -18),
            ],
        )
        self.assertIsNone(expected[2]["previous_status"])
        for item in expected:
            self.assertIs(item["available_confirmed"], False)
            self.assertEqual(item["availability_note"], do.AVAILABILITY_NOTE)
        summary = report["summary"]
        self.assertEqual(summary["rows_read"], 5)
        self.assertEqual(summary["snapshots"], 5)
        self.assertEqual(summary["domains"], 3)
        self.assertEqual(summary["duplicates_skipped"], 0)
        self.assertEqual(summary["upcoming_days"], 30)
        self.assertEqual(
            summary["buckets"],
            {
                "upcoming_expiry": 1,
                "status_changed": 1,
                "past_expiry_status_unconfirmed": 1,
                "monitored_unchanged": 0,
            },
        )
        self.assertEqual(summary["needs_review"], 3)
        self.assertEqual(summary["available_confirmed_true"], 0)
        attribution = report["attribution"]
        self.assertEqual(attribution["price_usd"], "59.00")
        self.assertEqual(attribution["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", attribution["paid_pack_url"])

    def test_sample_snapshots_cover_all_buckets(self):
        report = do.split_file(str(SAMPLE_SNAPSHOTS))
        summary = report["summary"]
        self.assertEqual(summary["rows_read"], 17)
        self.assertEqual(summary["snapshots"], 16)
        self.assertEqual(summary["domains"], 9)
        self.assertEqual(summary["duplicates_skipped"], 1)
        self.assertEqual(
            summary["buckets"],
            {
                "upcoming_expiry": 3,
                "status_changed": 2,
                "past_expiry_status_unconfirmed": 2,
                "monitored_unchanged": 2,
            },
        )
        self.assertEqual(summary["needs_review"], 7)
        by_domain = {item["domain"]: item for item in report["domains"]}
        self.assertEqual(by_domain["cedar.example"]["bucket"], "upcoming_expiry")
        self.assertEqual(by_domain["cedar.example"]["days_to_expiry"], 30)
        self.assertEqual(by_domain["birch.example"]["bucket"], "monitored_unchanged")
        self.assertEqual(by_domain["birch.example"]["days_to_expiry"], 31)
        self.assertEqual(by_domain["maple.example"]["bucket"], "status_changed")
        self.assertEqual(by_domain["maple.example"]["days_to_expiry"], -4)
        self.assertEqual(by_domain["maple.example"]["previous_status"], "active")
        self.assertEqual(by_domain["maple.example"]["current_status"], "pending_delete")
        self.assertEqual(by_domain["willow.example"]["bucket"], "past_expiry_status_unconfirmed")
        self.assertEqual(by_domain["willow.example"]["days_to_expiry"], -1)
        self.assertEqual(by_domain["spruce.example"]["bucket"], "upcoming_expiry")
        self.assertEqual(by_domain["spruce.example"]["days_to_expiry"], 0)
        self.assertEqual(by_domain["aspen.example"]["bucket"], "status_changed")
        self.assertEqual(by_domain["aspen.example"]["previous_status"], "active")
        self.assertEqual(by_domain["aspen.example"]["current_status"], "inactive")
        self.assertEqual(by_domain["alder.example"]["bucket"], "upcoming_expiry")
        self.assertEqual(by_domain["alder.example"]["days_to_expiry"], 17)
        self.assertEqual(by_domain["linden.example"]["bucket"], "monitored_unchanged")
        self.assertEqual(by_domain["linden.example"]["days_to_expiry"], 72)
        self.assertEqual(by_domain["poplar.example"]["bucket"], "past_expiry_status_unconfirmed")
        self.assertEqual(by_domain["poplar.example"]["days_to_expiry"], -9)

    def test_bucket_precedence_and_boundaries(self):
        rows = [
            snapshot("a.example", "2026-12-18", "active", "2026-12-10"),
            snapshot("a.example", "2026-12-19", "pending_delete", "2026-12-10"),
            snapshot("b.example", "2026-12-19", "active", "2026-12-19"),
            snapshot("c.example", "2026-12-19", "active", "2027-01-18"),
            snapshot("d.example", "2026-12-19", "active", "2027-01-19"),
            snapshot("e.example", "2026-12-19", "active", "2026-12-18"),
        ]
        report = do.build_split(rows, rows_read=6, upcoming_days=30)
        by_domain = {item["domain"]: item for item in report["domains"]}
        self.assertEqual(by_domain["a.example"]["bucket"], "status_changed")
        self.assertEqual(by_domain["b.example"]["bucket"], "upcoming_expiry")
        self.assertEqual(by_domain["b.example"]["previous_status"], None)
        self.assertEqual(by_domain["c.example"]["bucket"], "upcoming_expiry")
        self.assertEqual(by_domain["d.example"]["bucket"], "monitored_unchanged")
        self.assertEqual(by_domain["e.example"]["bucket"], "past_expiry_status_unconfirmed")
        custom = do.build_split(rows, rows_read=6, upcoming_days=5)
        custom_by = {item["domain"]: item for item in custom["domains"]}
        self.assertEqual(custom_by["c.example"]["bucket"], "monitored_unchanged")

    def test_duplicate_and_conflict_handling(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshots.csv"
            write(
                path,
                "domain,observed_date,status,expiry_date\n"
                "alpha.example,2026-12-19,active,2026-12-25\n"
                "alpha.example,2026-12-19,active,2026-12-25\n",
            )
            snapshots, rows_read, duplicates = do.parse_snapshots(str(path))
            self.assertEqual(len(snapshots), 1)
            self.assertEqual(rows_read, 2)
            self.assertEqual(duplicates, 1)
            write(
                path,
                "domain,observed_date,status,expiry_date\n"
                "alpha.example,2026-12-19,active,2026-12-25\n"
                "alpha.example,2026-12-19,pending_delete,2026-12-25\n",
            )
            with self.assertRaises(do.InputError) as ctx:
                do.parse_snapshots(str(path))
            self.assertIn("Line 3", str(ctx.exception))
            self.assertIn("conflicting snapshot", str(ctx.exception))
            write(
                path,
                "domain,observed_date,status,expiry_date\n"
                "alpha.example,2026-12-19,active,2026-12-25\n"
                "alpha.example,2026-12-19,active,2026-12-26\n",
            )
            with self.assertRaises(do.InputError):
                do.parse_snapshots(str(path))

    def test_invalid_rows_stop_with_line_numbers(self):
        cases = [
            ("observed_date,status,expiry_date\nalpha.example,active,2026-12-25\n", "Missing required column"),
            ("domain,observed_date,status,expiry_date\nnot a domain,2026-12-19,active,2026-12-25\n", "Line 2"),
            ("domain,observed_date,status,expiry_date\nalpha.example,2026-02-30,active,2026-12-25\n", "Line 2"),
            ("domain,observed_date,status,expiry_date\nalpha.example,2026-12-19,,2026-12-25\n", "Line 2"),
            ("domain,observed_date,status,expiry_date\nalpha.example,2026-12-19,active,25-12-2026\n", "Line 2"),
            ("", "Input is empty"),
            ("domain,observed_date,status,expiry_date\n", "no snapshots"),
            ("domain,observed_date,status,expiry_date\nalpha.example,2026-12-19,active\n", "expected 4 columns"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            for index, (content, needle) in enumerate(cases):
                path = Path(directory) / f"bad{index}.csv"
                write(path, content)
                with self.subTest(index=index):
                    with self.assertRaises(do.InputError) as ctx:
                        do.parse_snapshots(str(path))
                    self.assertIn(needle, str(ctx.exception))

    def test_aliases_json_jsonl_and_stdin(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "aliases.csv"
            write(
                csv_path,
                "domain_name,snapshot_date,registry_status,expiration_date,extra\n"
                "HTTPS://WWW.Alpha.Example/x,2026-12-19,ACTIVE,2026-12-25,ignored\n",
            )
            report = do.split_file(str(csv_path))
            self.assertEqual(report["domains"][0]["domain"], "alpha.example")
            self.assertEqual(report["domains"][0]["current_status"], "active")
            self.assertEqual(report["domains"][0]["bucket"], "upcoming_expiry")

            json_path = Path(directory) / "snapshots.json"
            write(
                json_path,
                json.dumps(
                    {
                        "snapshots": [
                            {
                                "domain": "alpha.example",
                                "observed_date": "2026-12-19",
                                "status": "active",
                                "expiry_date": "2026-12-25",
                            }
                        ]
                    }
                ),
            )
            report = do.split_file(str(json_path))
            self.assertEqual(report["summary"]["domains"], 1)

            jsonl_path = Path(directory) / "snapshots.jsonl"
            write(
                jsonl_path,
                json.dumps(
                    {
                        "domain": "beta.example",
                        "observed_date": "2026-12-19",
                        "status": "active",
                        "expiry_date": "2026-12-25",
                    }
                )
                + "\n",
            )
            report = do.split_file(str(jsonl_path))
            self.assertEqual(report["domains"][0]["domain"], "beta.example")

        stdin_csv = SAMPLE.read_text(encoding="utf-8")
        result = run_cli("split", "-", "--quiet", stdin_text=stdin_csv)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        stdin_json = json.dumps(
            [
                {
                    "domain": "alpha.example",
                    "observed_date": "2026-12-19",
                    "status": "active",
                    "expiry_date": "2026-12-25",
                }
            ]
        )
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "stdin.json"
            result = run_cli("split", "-", "--quiet", "--json", str(out), stdin_text=stdin_json)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["domains"][0]["domain"], "alpha.example")

    def test_cli_split_writes_outputs_and_strict(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            csv_path = work / "domains.csv"
            md_path = work / "summary.md"
            json_path = work / "report.json"
            result = run_cli(
                "split", str(SAMPLE), "--csv", str(csv_path), "--md", str(md_path), "--json", str(json_path)
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("# Expired Domains Ops Pack: Domain Expiry and Status Split", result.stdout)
            self.assertEqual(csv_path.read_text(encoding="utf-8"), EXPECTED_CSV.read_text(encoding="utf-8"))
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(report["domains"], json.loads(EXPECTED_JSON.read_text(encoding="utf-8")))
            self.assertEqual(report["upcoming_days"], 30)
            self.assertIn("# Expired Domains Ops Pack", md_path.read_text(encoding="utf-8"))

            quiet = run_cli("split", str(SAMPLE), "--quiet")
            self.assertEqual(quiet.returncode, 0, quiet.stderr)
            self.assertEqual(quiet.stdout, "")

            strict = run_cli("split", str(SAMPLE), "--quiet", "--strict")
            self.assertEqual(strict.returncode, 1)

            calm = work / "calm.csv"
            write(calm, "domain,observed_date,status,expiry_date\nalpha.example,2026-12-19,active,2027-06-01\n")
            self.assertEqual(run_cli("split", str(calm), "--quiet", "--strict").returncode, 0)

            missing = work / "missing.csv"
            failed_output = work / "failed.csv"
            result = run_cli("split", str(missing), "--csv", str(failed_output), "--quiet")
            self.assertEqual(result.returncode, 2)
            self.assertIn("error:", result.stderr)
            self.assertFalse(failed_output.exists())


class DomainOpsBudgetTest(unittest.TestCase):
    def test_budget_template_and_overrides(self):
        result = run_cli(
            "budget",
            str(BUDGET),
            "--set",
            "monthly_records=600",
            "--set",
            "minutes_saved_per_record=1",
            "--set",
            "monthly_cost_usd=50",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["formula"], "=C6*C3-C5")
        self.assertEqual(payload["hours_formula"], "=C2*C4/60")
        self.assertEqual(payload["values"]["hours_saved_per_month"], 10.0)
        self.assertEqual(payload["values"]["net_monthly_savings_usd"], 600.0)
        self.assertEqual(payload["values"]["monthly_records"], 600.0)
        self.assertIn("utm_source=cli_report", payload["attribution"]["paid_pack_url"])

        default = run_cli("budget", str(BUDGET), "--quiet")
        self.assertEqual(default.returncode, 0, default.stderr)
        self.assertEqual(default.stdout, "")

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "budget.json"
            written = run_cli("budget", str(BUDGET), "--json", str(out), "--quiet")
            self.assertEqual(written.returncode, 0, written.stderr)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["values"]["hours_saved_per_month"], 0.0)
            self.assertEqual(data["values"]["net_monthly_savings_usd"], 0.0)

    def test_budget_errors(self):
        unknown = run_cli("budget", str(BUDGET), "--set", "missing_label=2", "--quiet")
        self.assertEqual(unknown.returncode, 2)
        formula_override = run_cli("budget", str(BUDGET), "--set", "net_monthly_savings_usd=5", "--quiet")
        self.assertEqual(formula_override.returncode, 2)
        with self.assertRaises(do.InputError):
            do.resolve_budget_grid([["a", "b", "c"], ["x", "y", "=C9+1"]])
        circular = [["input", "value"], ["a", "=B3+1"], ["b", "=B2+1"]]
        with self.assertRaises(do.InputError):
            do.resolve_budget_grid(circular)
        divide = [["input", "value"], ["a", "0"], ["b", "=B3/B2"]]
        with self.assertRaises(do.InputError):
            do.resolve_budget_grid(divide)
        unsupported = [["input", "value"], ["a", "2"], ["b", "=B2**2"]]
        with self.assertRaises(do.InputError):
            do.resolve_budget_grid(unsupported)
        duplicate = [["input", "value"], ["a", "1"], ["a", "2"]]
        with self.assertRaises(do.InputError):
            do.resolve_budget_grid(duplicate)


class DomainOpsApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.state = do.build_server(str(SAMPLE), port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=5)
        cls.server.server_close()

    def url(self, path):
        return f"http://127.0.0.1:{self.port}{path}"

    def test_health_schema_and_summary(self):
        status, payload = http_json(self.url("/health"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["tool"], "domainops")
        self.assertEqual(payload["version"], do.VERSION)
        self.assertEqual(payload["domains"], 3)

        status, payload = http_json(self.url("/schema"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["required_columns"], ["domain", "observed_date", "status", "expiry_date"])
        self.assertEqual(payload["buckets"], list(do.BUCKET_ORDER))
        self.assertIn("/domains/{domain}", payload["routes"])

        status, payload = http_json(self.url("/summary"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["summary"]["domains"], 3)
        self.assertEqual(payload["upcoming_days"], 30)
        self.assertIn("utm_source=cli_report", payload["attribution"]["paid_pack_url"])

    def test_domains_filters_and_detail(self):
        status, payload = http_json(self.url("/domains"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 3)
        self.assertEqual([item["domain"] for item in payload["domains"]], ["alpha.example", "beta.example", "gamma.example"])

        status, payload = http_json(self.url("/domains?bucket=upcoming_expiry"))
        self.assertEqual(status, 200)
        self.assertEqual([item["domain"] for item in payload["domains"]], ["alpha.example"])

        status, payload = http_json(self.url("/domains?status=pending_delete"))
        self.assertEqual(status, 200)
        self.assertEqual([item["domain"] for item in payload["domains"]], ["beta.example"])

        status, payload = http_json(self.url("/domains?q=gamma"))
        self.assertEqual(status, 200)
        self.assertEqual([item["domain"] for item in payload["domains"]], ["gamma.example"])

        status, payload = http_json(self.url("/domains?bucket=bogus"))
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"], "invalid_query")

        status, payload = http_json(self.url("/domains/alpha.example"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["bucket"], "upcoming_expiry")
        self.assertEqual(len(payload["snapshots"]), 2)
        self.assertEqual(payload["snapshots"][0]["observed_date"], "2026-12-18")

        status, payload = http_json(self.url("/domains/GAMMA.EXAMPLE"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["domain"], "gamma.example")

        status, payload = http_json(self.url("/domains/unknown.example"))
        self.assertEqual(status, 404)
        self.assertEqual(payload["error"], "not_found")

    def test_buckets_snapshots_unknown_and_methods(self):
        status, payload = http_json(self.url("/buckets"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["counts"]["upcoming_expiry"], 1)
        self.assertEqual(len(payload["buckets"]["status_changed"]), 1)
        self.assertEqual(payload["buckets"]["monitored_unchanged"], [])

        status, payload = http_json(self.url("/snapshots"))
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 5)
        self.assertEqual(payload["snapshots"][0]["domain"], "alpha.example")

        status, payload = http_json(self.url("/missing"))
        self.assertEqual(status, 404)
        self.assertEqual(payload["error"], "not_found")

        status, payload = http_json(self.url("/domains"), method="POST")
        self.assertEqual(status, 405)
        self.assertEqual(payload["allowed"], ["GET"])

    def test_server_helper_on_fixed_port(self):
        probe = socket.socket()
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        server, state = do.build_server(str(SAMPLE), port=port, upcoming_days=30)
        self.assertEqual(state["summary"]["summary"]["domains"], 3)
        server.server_close()


class DomainOpsCliMiscTest(unittest.TestCase):
    def test_scaffold_and_version(self):
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("domainops 2.0.0", result.stdout)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "workspace"
            first = run_cli("scaffold", str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            for name in (
                "reference_sample.csv",
                "expected_reference.json",
                "expected_reference.csv",
                "sample_snapshots.csv",
                "time_budget_template.csv",
            ):
                self.assertTrue((target / name).is_file(), name)
            second = run_cli("scaffold", str(target))
            self.assertEqual(second.returncode, 2)
            forced = run_cli("scaffold", str(target), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_metadata_assets_and_no_em_dashes(self):
        spec = json.loads((ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {"/health", "/schema", "/summary", "/domains", "/domains/{domain}", "/buckets", "/snapshots"},
        )
        self.assertEqual(spec["info"]["license"]["identifier"], "MIT")
        collection = json.loads((ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            collection["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        raw_urls = json.dumps(collection)
        for route in ("/health", "/schema", "/summary", "/domains", "/domains/{{domain}}", "/buckets", "/snapshots"):
            self.assertIn(route, raw_urls)
        apis = json.loads((ROOT / "apis.json").read_text(encoding="utf-8"))
        self.assertEqual(apis["specificationVersion"], "0.19")
        api = apis["apis"][0]
        self.assertEqual(api["humanURL"], PRODUCT_URL)
        prop_urls = {prop["url"] for prop in api["properties"]}
        for url in (
            RAW + "openapi-3.1.json",
            RAW + "postman_collection.json",
            RAW + "SKILL.md",
            REPO_URL,
            POSTMAN,
            SKILLS,
        ):
            self.assertIn(url, prop_urls)
        context7 = json.loads((ROOT / "context7.json").read_text(encoding="utf-8"))
        self.assertIn("domain_ops.py", json.dumps(context7))
        self.assertGreaterEqual(len(context7["rules"]), 6)
        self.assertIn("MIT", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested = (ROOT / "skills" / "expired-domains-ops" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill, nested)
        self.assertTrue(skill.startswith("---\nname: expired-domains-ops\n"))
        for heading in ("## When to use", "## Run it", "## Input schema", "## What it computes", "## Limits"):
            self.assertIn(heading, skill)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        for text in (readme, skill, llms):
            self.assertIn(PRODUCT_URL, text)
            self.assertIn(REPO_URL, text)
            self.assertIn(POSTMAN, text)
            self.assertIn(SKILLS, text)
            self.assertIn("$59", text)
            self.assertIn("400 synthetic rows", text)
            self.assertIn("available_confirmed", text)
            self.assertIn("upcoming_expiry", text)
        self.assertIn("utm_source=github_oss", readme)
        self.assertIn("utm_source=llms_txt", llms)
        self.assertIn("utm_source=agent-skill", skill)
        self.assertIn("npx skills add benthepythondev00/oss-expired-domains-ops-pack --skill expired-domains-ops", readme)
        for pattern in ("*.html", "*.htm", "*.css", "*.scss", "*.jsx", "*.tsx", "*.vue", "*.svelte", "*.astro", "*.woff", "*.woff2", "*.png"):
            self.assertEqual(list(ROOT.rglob(pattern)), [], pattern)
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix not in (".md", ".txt", ".py", ".json", ".csv", ".yml") and path.name != ".gitignore":
                continue
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text)
                self.assertNotIn("\u2013", text)
                lower = text.lower()
                if not str(path.relative_to(ROOT)).startswith("tests/"):
                    for stale in STALE:
                        self.assertNotIn(stale.lower(), lower)
                    self.assertNotIn("benthepythondev00.github.io/expired-domains-ops-pack", lower)
        self.assertTrue((ROOT / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue((ROOT / ".github" / "workflows" / "expiry-split.yml").is_file())

    def test_committed_sample_outputs_match_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            result = run_cli(
                "split",
                str(SAMPLE_SNAPSHOTS),
                "--csv",
                str(work / "domains.csv"),
                "--md",
                str(work / "summary.md"),
                "--json",
                str(work / "report.json"),
                "--quiet",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                (work / "domains.csv").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_domains.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (work / "summary.md").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_summary.md").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                (work / "report.json").read_text(encoding="utf-8"),
                (ROOT / "examples" / "sample_report.json").read_text(encoding="utf-8"),
            )
        report = json.loads((ROOT / "examples" / "sample_report.json").read_text(encoding="utf-8"))
        self.assertEqual(report["summary"]["rows_read"], 17)
        self.assertEqual(report["summary"]["snapshots"], 16)
        self.assertEqual(report["summary"]["domains"], 9)
        self.assertEqual(report["summary"]["duplicates_skipped"], 1)
        self.assertEqual(report["summary"]["needs_review"], 7)
        self.assertEqual(report["attribution"]["price_usd"], "59.00")
        self.assertEqual(report["attribution"]["starter_repo"], REPO_URL)
        self.assertIn("utm_source=cli_report", report["attribution"]["paid_pack_url"])


if __name__ == "__main__":
    unittest.main()
