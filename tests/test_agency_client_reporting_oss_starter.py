"""Truth checks for the free agency-client-reporting-pack OSS starter (kpi-ops).

Rebuilds nothing: runs the committed CLI on the committed examples and checks the counts,
warnings, files, arithmetic and documentation that a reader is told to expect.
"""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "oss" / "agency-client-reporting-pack"
CLI = STARTER / "kpi_ops.py"
SAMPLE = STARTER / "examples" / "sample_kpis.csv"
EDGE = STARTER / "examples" / "sample_edge_cases.csv"
PACK_SAMPLE = STARTER / "examples" / "pack_schema_sample.csv"
JSON_SAMPLE = STARTER / "examples" / "sample_kpis.json"
PAGE = STARTER / "index.html"
PACK_URL = "https://benthepythondev.gumroad.com/l/vqblwh"
SITE_PAGE = "https://benthepythondev00.github.io/oss/agency-client-reporting-pack/"


def load_module():
    spec = importlib.util.spec_from_file_location("kpi_ops_starter", CLI)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


kpi_ops = load_module()


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=STARTER,
        input=stdin_text,
        capture_output=True,
        text=True,
    )


class EvaluateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "out"
        r = run_cli("evaluate", str(SAMPLE), "--out", str(self.out))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.summary = json.loads(r.stdout)
        self.report = json.loads((self.out / "report.json").read_text(encoding="utf-8"))
        self.alerts_payload = json.loads((self.out / "alerts.json").read_text(encoding="utf-8"))
        self.normalized = list(csv.DictReader(io.StringIO(
            (self.out / "normalized.csv").read_text(encoding="utf-8"))))
        self.alerts = list(csv.DictReader(io.StringIO(
            (self.out / "alerts.csv").read_text(encoding="utf-8"))))
        self.slack = json.loads((self.out / "slack_payload.json").read_text(encoding="utf-8"))
        self.email = (self.out / "email_digest.txt").read_text(encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_summary_is_the_documented_sample_run(self):
        self.assertEqual(self.summary, {
            "accepted": 12,
            "breaches": 3,
            "duplicates": 0,
            "no_data": 1,
            "out": str(self.out),
            "rows_read": 12,
            "warnings_count": 1,
            "warns": 4,
        })

    def test_state_counts_totals_and_warnings_match_the_rows(self):
        self.assertEqual(self.report["state_counts"], {
            "BREACH": 3, "NO_DATA": 1, "OK": 4, "UNKNOWN": 0, "WARN": 4,
        })
        self.assertEqual(self.report["warning_counts"], {"zero_leads": 1})
        self.assertEqual(self.report["rows_read"], 12)
        self.assertEqual(self.report["accepted"], 12)
        self.assertEqual(self.report["duplicates"], [])
        self.assertEqual(self.report["client_count"], 8)
        self.assertEqual(self.report["totals"], {
            "spend_usd": "35920.00",
            "leads": 511,
            "blended_cpl_usd": "70.29",
        })
        self.assertEqual(self.report["warnings"], [{
            "row": 8,
            "code": "zero_leads",
            "detail": "leads is 0, so cost per lead cannot be computed",
        }])

    def test_each_sample_row_gets_the_expected_state(self):
        by_key = {(r["client_id"], r["channel"]): r for r in self.normalized}
        self.assertEqual(by_key[("CL-104", "Google Search")]["alert_state"], "OK")
        self.assertEqual(by_key[("CL-104", "Google Search")]["cpl_usd"], "51.28")
        self.assertEqual(by_key[("CL-118", "Meta Lead Ads")]["alert_state"], "BREACH")
        self.assertEqual(by_key[("CL-118", "Meta Lead Ads")]["cpl_variance_pct"], "29.15")
        self.assertEqual(by_key[("CL-127", "Google Search")]["alert_state"], "WARN")
        self.assertEqual(by_key[("CL-127", "Google Search")]["cpl_variance_pct"], "2.57")
        self.assertEqual(by_key[("CL-146", "SEO")]["alert_state"], "NO_DATA")
        self.assertEqual(by_key[("CL-146", "SEO")]["cpl_variance_pct"], "")
        self.assertEqual(by_key[("CL-161", "LinkedIn Ads")]["alert_state"], "BREACH")

    def test_client_rollup_groups_channels_and_keeps_the_worst_state(self):
        clients = {c["client_id"]: c for c in self.report["clients"]}
        self.assertEqual(clients["CL-104"], {
            "client_id": "CL-104",
            "account_name": "Northwind Dental Group",
            "channels": 2,
            "spend_usd": "6930.00",
            "leads": 135,
            "blended_cpl_usd": "51.33",
            "alert_state": "OK",
        })
        self.assertEqual(clients["CL-161"]["channels"], 2)
        self.assertEqual(clients["CL-161"]["spend_usd"], "6500.00")
        self.assertEqual(clients["CL-161"]["leads"], 90)
        self.assertEqual(clients["CL-161"]["blended_cpl_usd"], "72.22")
        self.assertEqual(clients["CL-161"]["alert_state"], "BREACH")
        self.assertEqual(clients["CL-146"]["blended_cpl_usd"], None)

    def test_alerts_csv_contains_only_non_ok_rows_in_severity_order(self):
        self.assertEqual(len(self.normalized), 12)
        self.assertEqual(len(self.alerts), 8)
        self.assertEqual([r["alert_state"] for r in self.alerts], [
            "BREACH", "BREACH", "BREACH",
            "WARN", "WARN", "WARN", "WARN",
            "NO_DATA",
        ])
        self.assertEqual(self.alerts[0]["client_id"], "CL-118")
        self.assertEqual(self.alerts[-1]["client_id"], "CL-146")

    def test_alerts_json_groups_the_same_rows(self):
        grouped = self.alerts_payload["grouped"]
        self.assertEqual({k: len(v) for k, v in grouped.items()}, {
            "BREACH": 3, "WARN": 4, "NO_DATA": 1, "UNKNOWN": 0,
        })
        self.assertEqual(self.alerts_payload["summary"]["accepted"], 12)
        self.assertEqual(self.alerts_payload["thresholds"], {
            "warn_ratio": "1.0", "breach_ratio": "1.2",
        })
        self.assertEqual(len(self.alerts_payload["alerts"]), 8)

    def test_slack_payload_and_email_digest_carry_the_counts_and_attribution(self):
        self.assertIn("3 BREACH, 4 WARN, 1 NO DATA across 8 clients", self.slack["text"])
        self.assertGreaterEqual(len(self.slack["blocks"]), 4)
        slack_text = json.dumps(self.slack)
        self.assertIn(PACK_URL, slack_text)
        self.assertIn("utm_source=slack_alert", slack_text)
        self.assertTrue(self.email.startswith(
            "Subject: Agency KPI alert digest: 3 BREACH, 4 WARN, 1 NO DATA"))
        self.assertIn("CL-118 Harborline HVAC [Meta Lead Ads]: CPL $83.95 vs target $65.00 (29.15%)", self.email)
        self.assertIn(PACK_URL, self.email)
        self.assertIn("utm_source=email_digest", self.email)

    def test_the_output_is_deterministic_for_the_same_input(self):
        out2 = Path(self.tmp.name) / "out2"
        r = run_cli("evaluate", str(SAMPLE), "--out", str(out2))
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("normalized.csv", "alerts.csv", "alerts.json", "report.json",
                     "slack_payload.json", "email_digest.txt"):
            self.assertEqual((self.out / name).read_bytes(), (out2 / name).read_bytes(), name)

    def test_strict_exits_one_when_alerts_or_warnings_exist(self):
        r = run_cli("evaluate", str(SAMPLE), "--out", str(Path(self.tmp.name) / "strict"), "--strict")
        self.assertEqual(r.returncode, 1)
        r = run_cli("evaluate", str(JSON_SAMPLE), "--out", str(Path(self.tmp.name) / "clean"), "--strict")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_audit_prints_the_same_report_and_writes_nothing(self):
        before = sorted(p.name for p in STARTER.iterdir())
        r = run_cli("audit", str(SAMPLE))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), self.report)
        self.assertEqual(sorted(p.name for p in STARTER.iterdir()), before)


class InputFormatsTest(unittest.TestCase):
    def test_pack_eight_column_schema_maps_directly(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("evaluate", str(PACK_SAMPLE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            summary = json.loads(r.stdout)
            self.assertEqual(summary["rows_read"], 4)
            self.assertEqual(summary["accepted"], 4)
            self.assertEqual(summary["breaches"], 1)
            self.assertEqual(summary["warns"], 1)
            self.assertEqual(summary["warnings_count"], 0)
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["state_counts"], {
                "BREACH": 1, "NO_DATA": 0, "OK": 2, "UNKNOWN": 0, "WARN": 1,
            })
            rows = list(csv.DictReader(io.StringIO(
                (out / "normalized.csv").read_text(encoding="utf-8"))))
            self.assertEqual(rows[0]["client_id"], "CL-104")
            self.assertEqual(rows[0]["cpl_usd"], "51.28")
            self.assertEqual(rows[1]["alert_state"], "BREACH")

    def test_json_aliases_are_accepted_and_clean_json_passes_strict(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("evaluate", str(JSON_SAMPLE), "--out", str(out), "--strict")
            self.assertEqual(r.returncode, 0, r.stderr)
            rows = list(csv.DictReader(io.StringIO((out / "normalized.csv").read_text(encoding="utf-8"))))
            record = rows[1]
            self.assertEqual(record["client_id"], "CL-202")
            self.assertEqual(record["channel"], "Meta Lead Ads")
            self.assertEqual(record["spend_usd"], "900.00")
            self.assertEqual(record["leads"], "20")
            self.assertEqual(record["cpl_usd"], "45.00")
            self.assertEqual(record["alert_state"], "OK")
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["warnings"], [])

    def test_stdin_csv_and_json_object_with_rows_key(self):
        csv_text = SAMPLE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            r = run_cli("evaluate", "-", "--out", str(Path(tmp) / "a"), stdin_text=csv_text)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["accepted"], 12)
            wrapped = json.dumps({"rows": json.loads(JSON_SAMPLE.read_text(encoding="utf-8"))["rows"]})
            r = run_cli("evaluate", "-", "--out", str(Path(tmp) / "b"), stdin_text=wrapped)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["rows_read"], 2)

    def test_bad_input_exits_two_with_a_message(self):
        r = run_cli("evaluate", "/no/such/file.csv", "--out", "/tmp/unused")
        self.assertEqual(r.returncode, 2)
        self.assertIn("not found", r.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            r = run_cli("evaluate", str(bad), "--out", str(Path(tmp) / "out"))
            self.assertEqual(r.returncode, 2)
            self.assertIn("invalid JSON", r.stderr)


class RulesTest(unittest.TestCase):
    def test_edge_cases_flag_bad_rows_and_keep_writing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("evaluate", str(EDGE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["state_counts"], {
                "BREACH": 2, "NO_DATA": 1, "OK": 2, "UNKNOWN": 0, "WARN": 0,
            })
            self.assertEqual(report["warning_counts"], {
                "alert_state_mismatch": 3,
                "cpl_mismatch": 1,
                "invalid_spend": 1,
                "negative_spend": 1,
                "zero_leads": 1,
            })
            self.assertEqual(report["duplicates"], [{
                "row": 2,
                "client_id": "CL-101",
                "channel": "Google Search",
                "duplicate_of": 1,
                "reason": "client_channel",
            }])
            rows = {r["client_id"]: r for r in csv.DictReader(io.StringIO(
                (out / "normalized.csv").read_text(encoding="utf-8")))}
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows["CL-102"]["spend_usd"], "")
            self.assertEqual(rows["CL-102"]["cpl_usd"], "10.00")
            self.assertEqual(rows["CL-103"]["spend_usd"], "")
            self.assertEqual(rows["CL-104"]["alert_state"], "NO_DATA")
            self.assertEqual(rows["CL-105"]["cpl_usd"], "60.00")
            self.assertEqual(rows["CL-105"]["alert_state"], "BREACH")

    def test_threshold_override_changes_the_breach_count(self):
        r = run_cli("audit", str(SAMPLE), "--breach-ratio", "1.5")
        self.assertEqual(r.returncode, 0, r.stderr)
        report = json.loads(r.stdout)
        self.assertEqual(report["state_counts"], {
            "BREACH": 0, "NO_DATA": 1, "OK": 4, "UNKNOWN": 0, "WARN": 7,
        })
        self.assertEqual(report["thresholds"]["breach_ratio"], "1.5")

    def test_invalid_threshold_order_exits_two(self):
        r = run_cli("audit", str(SAMPLE), "--warn-ratio", "1.5", "--breach-ratio", "1.2")
        self.assertEqual(r.returncode, 2)
        self.assertIn("breach-ratio", r.stderr)

    def test_alias_headers_missing_client_id_and_unknown_state(self):
        text = "Client Name,Platform,Ad Spend,Leads,Target CPL,Alert\nAcme,TikTok,500,10,50,weird\n"
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.csv"
            src.write_text(text, encoding="utf-8")
            r = run_cli("audit", str(src))
            self.assertEqual(r.returncode, 0, r.stderr)
            report = json.loads(r.stdout)
            self.assertEqual(report["accepted"], 1)
            self.assertEqual(report["clients"][0]["client_id"], "ROW-0001")
            codes = {w["code"] for w in report["warnings"]}
            self.assertIn("missing_client_id", codes)
            self.assertIn("unknown_alert_state", codes)
            self.assertEqual(report["state_counts"]["OK"], 1)


class PaybackTest(unittest.TestCase):
    def test_default_payback_matches_the_pack_defaults(self):
        r = run_cli("payback")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "1841.67")
        self.assertEqual(result["monthly_benefit_usd"], "1990.67")
        self.assertEqual(result["payback_days"], "0.74")
        self.assertEqual(result["first_year_net_usd"], "23839.00")
        self.assertEqual(result["assumptions"], {
            "hours_saved_weekly": "5.0",
            "hourly_rate_usd": "85",
            "saas_monthly_usd": "149",
            "pack_price_usd": "49",
            "weeks_per_year": 52,
        })

    def test_payback_flags_override_the_assumptions(self):
        r = run_cli("payback", "--hours-saved-weekly", "10", "--hourly-rate", "100",
                    "--saas-monthly", "0", "--pack-price", "49")
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertEqual(result["monthly_time_value_usd"], "4333.33")
        self.assertEqual(result["monthly_benefit_usd"], "4333.33")
        self.assertEqual(result["payback_days"], "0.34")
        self.assertEqual(result["first_year_net_usd"], "51951.00")


class PageAndDocsTest(unittest.TestCase):
    def test_page_has_canonical_metadata_and_clean_structured_data(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn(f'<link rel="canonical" href="{SITE_PAGE}">', html)
        self.assertIn('<meta name="robots" content="noindex,follow">', html)
        self.assertIn("Free agency client KPI alerting CLI", html)
        self.assertEqual(html.count("<h1"), 1)
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        by_type = {node["@type"]: node for node in data["@graph"]}
        self.assertEqual(by_type["SoftwareApplication"]["offers"]["price"], "0")
        self.assertEqual(len(by_type["HowTo"]["step"]), 3)
        self.assertEqual(len(by_type["FAQPage"]["mainEntity"]), 5)
        self.assertEqual(html.count("<details"), 5)

    def test_page_states_the_documented_numbers_and_pack_attribution(self):
        html = PAGE.read_text(encoding="utf-8")
        for text in (
            '{"accepted": 12, "breaches": 3, "duplicates": 0, "no_data": 1, '
            '"out": "out", "rows_read": 12, "warnings_count": 1, "warns": 4}',
            "$1,841.67",
            "$1,990.67",
            "0.74 days",
            "$23,839.00",
            "12-row sample",
            "8 clients",
        ):
            self.assertIn(text, html)
        self.assertIn(f'{PACK_URL}?utm_source=github_oss&amp;utm_medium=page&amp;utm_campaign=factory_bundles', html)
        self.assertIn("https://listingrail.com/packs/agency-client-kpi-alerting/", html)
        for name in ("AgencyAnalytics", "DashThis", "Whatagraph"):
            self.assertIn(name, html)

    def test_relative_links_in_the_page_resolve_to_committed_files(self):
        html = PAGE.read_text(encoding="utf-8")
        hrefs = re.findall(r'href="([^"]+)"', html)
        relative = [h for h in hrefs if not h.startswith(("http://", "https://", "#", "mailto:", "/"))]
        self.assertTrue(relative)
        for href in relative:
            target = (STARTER / href).resolve()
            self.assertTrue(target.is_file(), href)
            self.assertTrue(str(target).startswith(str(STARTER.resolve())), href)

    def test_page_uses_self_hosted_type_dark_tokens_and_the_alert_digest_motif(self):
        html = PAGE.read_text(encoding="utf-8")
        for family in ("Space Grotesk", "IBM Plex Sans", "JetBrains Mono"):
            self.assertIn(f'font-family:"{family}"', html)
        self.assertIn("@media (prefers-color-scheme: dark)", html)
        for fallback in ("system-ui", "-apple-system", "Segoe UI", "Roboto"):
            self.assertNotIn(fallback, html)
        for font in (
            "space-grotesk-600.woff2",
            "space-grotesk-700.woff2",
            "ibm-plex-sans-400.woff2",
            "ibm-plex-sans-600.woff2",
            "jetbrains-mono-400.woff2",
            "jetbrains-mono-600.woff2",
        ):
            font_path = STARTER / "fonts" / font
            self.assertTrue(font_path.is_file(), font)
            self.assertGreater(font_path.stat().st_size, 1000, font)
        self.assertIn('class="digest" data-ui', html)
        self.assertIn("out/email_digest.txt", html)

    def test_alert_digest_board_matches_the_cli_sample_output(self):
        html = PAGE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            r = run_cli("evaluate", str(SAMPLE), "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
            alerts = json.loads((out / "alerts.json").read_text(encoding="utf-8"))
        breaches = alerts["grouped"]["BREACH"]
        self.assertEqual(len(breaches), 3)
        for row in breaches:
            self.assertIn(row["account_name"], html)
            self.assertIn(row["cpl_usd"], html)
        self.assertIn("12 rows, 8 clients", html)
        self.assertIn('data-label="State"', html)

    def test_table_header_and_state_code_css_rules_are_scoped(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertRegex(html, r"thead th\{[^}]*text-transform:uppercase")
        self.assertRegex(html, r"tbody th\[scope=row\]\{[^}]*text-transform:none")
        self.assertNotRegex(html, r"(?m)^\s*th\{")
        self.assertRegex(html, r"\.table-wrap td code\{[^}]*white-space:nowrap")

    def test_day_zero_gtm_and_attribution_forwarding_are_wired(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn("googletagmanager.com/ns.html?id=GTM-PQG7BMFT", html)
        self.assertIn("location.hostname", html)
        self.assertIn('var KEEP = ["gclid","utm_source","utm_medium","utm_campaign","utm_term","utm_content"]', html)
        self.assertIn('sessionStorage.setItem("ie_attr"', html)
        self.assertIn('localStorage.setItem("ie_attr"', html)
        self.assertIn('event:"pricing_view"', html)
        self.assertIn('event:"checkout_start"', html)
        gumroad_links = re.findall(r'<a\b[^>]*href="https://benthepythondev\.gumroad\.com[^"]*"[^>]*>', html)
        self.assertGreaterEqual(len(gumroad_links), 3)
        for tag in gumroad_links:
            self.assertIn("data-cta=", tag)

    def test_llms_report_schema_lists_each_key_once(self):
        llms = (STARTER / "llms.txt").read_text(encoding="utf-8")
        report_line = next(line for line in llms.splitlines() if line.startswith("report.json:"))
        self.assertEqual(report_line.count("duplicates"), 1, report_line)

    def test_readme_skill_and_llms_match_the_cli_contract(self):
        readme = (STARTER / "README.md").read_text(encoding="utf-8")
        skill = (STARTER / "SKILL.md").read_text(encoding="utf-8")
        llms = (STARTER / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("python3 kpi_ops.py evaluate examples/sample_kpis.csv --out out", readme)
        self.assertIn('"breaches": 3', readme)
        self.assertIn("$1,841.67", readme)
        self.assertIn(PACK_URL + "?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles", readme)
        self.assertTrue(skill.startswith("---\nname: agency-client-kpi-alerting-pack\n"))
        self.assertIn("python3 kpi_ops.py evaluate path/to/kpis.csv --out kpi-ops-out", skill)
        self.assertIn("agent-skill", skill)
        self.assertIn("kpi_ops.py evaluate examples/sample_kpis.csv --out out", llms)
        self.assertIn("llms_txt", llms)
        self.assertNotIn("—", readme + skill + llms + PAGE.read_text(encoding="utf-8"))


class HtmlShapeTest(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "a" and "href" in values:
            self.hrefs.append(values["href"])
        if tag == "img" and "src" in values:
            self.images.append(values["src"])


if __name__ == "__main__":
    unittest.main()
