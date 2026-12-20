"""Unit, CLI, HTTP API and metadata tests for the B2B lead enrichment starter."""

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

ASSET_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ASSET_ROOT))

import lead_ops as lo  # noqa: E402

SAMPLE = ASSET_ROOT / "examples" / "accounts.csv"
RESULTS = ASSET_ROOT / "examples" / "enrichment-results.csv"
CONFIG = ASSET_ROOT / "templates" / "waterfall.json"
AS_OF = date(2026, 12, 15)
HEADER = "account_id,company_name,company_domain,contact_email,industry,employee_band,tech_stack_signal,crm_id,updated_at\n"


def write_csv(directory: Path, body: str, name: str = "accounts.csv", header: str = HEADER) -> Path:
    path = directory / name
    path.write_text(header + body, encoding="utf-8")
    return path


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ASSET_ROOT / "lead_ops.py"), *args],
        cwd=ASSET_ROOT,
        capture_output=True,
        text=True,
    )


class SampleDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.summary, cls.extra = lo.load_accounts(SAMPLE)
        cls.config = lo.load_waterfall_config(CONFIG)

    def test_sample_counts_and_hand_calculated_summary(self):
        self.assertEqual(len(self.rows), 20)
        self.assertEqual(
            self.summary,
            {
                "input_rows": 24,
                "accounts": 20,
                "duplicates_removed": 4,
                "average_completeness": 71.0,
                "status_counts": {"VERIFIED": 7, "NEEDS_REVIEW": 10, "INCOMPLETE": 3},
                "missing_field_counts": {
                    "contact_email": 4,
                    "industry": 2,
                    "employee_band": 9,
                    "tech_stack_signal": 6,
                    "crm_id": 10,
                },
                "ready_for_crm": 7,
            },
        )

    def test_domain_normalization_cases(self):
        rows = {row["account_id"]: row for row in self.rows}
        self.assertEqual(rows["ACC-0001"]["canonical_domain"], "meridianlogistics.example")
        self.assertEqual(rows["ACC-0002"]["canonical_domain"], "kestrelbio.example")
        self.assertEqual(rows["ACC-0004"]["canonical_domain"], "northstarfreight.example")
        self.assertEqual(rows["ACC-0005"]["canonical_domain"], "harborlane.example")
        self.assertEqual(rows["ACC-0006"]["canonical_domain"], "portal.vertexbio.example")
        self.assertEqual(rows["ACC-0001"]["company_domain"], "https://www.meridianlogistics.example/about")

    def test_duplicate_merge_picks_richest_row_and_fills_blanks(self):
        rows = {row["account_id"]: row for row in self.rows}
        self.assertNotIn("ACC-0021", rows)
        self.assertNotIn("ACC-0023", rows)
        self.assertNotIn("ACC-0024", rows)
        self.assertEqual(rows["ACC-0007"]["contact_email"], "ops@lumenanalytics.example")
        self.assertEqual(rows["ACC-0007"]["completeness_score"], 100)
        self.assertEqual(rows["ACC-0007"]["enrichment_status"], "VERIFIED")
        self.assertEqual(rows["ACC-0015"]["employee_band"], "201-500")
        self.assertEqual(rows["ACC-0015"]["completeness_score"], 70)
        self.assertEqual(rows["ACC-0019"]["industry"], "Robotics")
        self.assertEqual(rows["ACC-0019"]["completeness_score"], 50)
        self.assertEqual(rows["ACC-0019"]["missing_fields"], ["employee_band", "tech_stack_signal", "crm_id"])

    def test_specific_scores_statuses_and_priority_actions(self):
        rows = {row["account_id"]: row for row in self.rows}
        self.assertEqual(rows["ACC-0001"]["completeness_score"], 100)
        self.assertEqual(rows["ACC-0001"]["priority_action"], "Ready for CRM sync")
        self.assertEqual(rows["ACC-0008"]["completeness_score"], 70)
        self.assertEqual(rows["ACC-0008"]["enrichment_status"], "NEEDS_REVIEW")
        self.assertEqual(rows["ACC-0008"]["missing_fields"], ["contact_email"])
        self.assertEqual(rows["ACC-0008"]["priority_action"], "Find and verify a work email")
        self.assertEqual(rows["ACC-0011"]["completeness_score"], 65)
        self.assertEqual(rows["ACC-0011"]["missing_fields"], ["employee_band", "crm_id"])
        self.assertEqual(rows["ACC-0014"]["completeness_score"], 50)
        self.assertEqual(rows["ACC-0014"]["priority_action"], "Fill the employee headcount band")
        self.assertEqual(rows["ACC-0017"]["completeness_score"], 30)
        self.assertEqual(rows["ACC-0017"]["enrichment_status"], "INCOMPLETE")
        self.assertEqual(rows["ACC-0020"]["completeness_score"], 35)
        self.assertEqual(rows["ACC-0020"]["priority_action"], "Find and verify a work email")

    def test_tech_stack_is_trimmed_deduplicated_and_sorted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "A1,Alpha,alpha.example,,Software,,Snowflake; hubspot|snowflake ; ,,\n",
            )
            rows, _, _ = lo.load_accounts(path)
            self.assertEqual(rows[0]["tech_stack_signal"], "hubspot; Snowflake")

    def test_committed_audit_examples_are_current(self):
        audit = lo.audit_json(self.rows, self.summary)
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-audit.json").read_text(encoding="utf-8"),
            lo.json_text(audit),
        )
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-report.md").read_text(encoding="utf-8"),
            lo.audit_markdown(self.rows, self.summary),
        )

    def test_waterfall_sample_matches_hand_calculation(self):
        plan = lo.plan_waterfall(self.rows, self.config)
        self.assertEqual(
            plan["summary"],
            {
                "accounts": 20,
                "complete_accounts": 7,
                "accounts_planned": 13,
                "budget_capped_accounts": 0,
                "lookups": 29,
                "total_estimated_cost": 0.48,
                "budget_usd": 10.0,
                "remaining_budget": 9.52,
                "gaps_before": 31,
                "gaps_covered": 31,
                "gaps_unresolved": 0,
            },
        )
        plans = {p["account_id"]: p for p in plan["plans"]}
        self.assertEqual(plans["ACC-0001"]["budget_status"], "COMPLETE")
        self.assertEqual(plans["ACC-0008"]["providers"], ["email_finder"])
        self.assertEqual(plans["ACC-0008"]["estimated_cost_usd"], 0.05)
        self.assertEqual(plans["ACC-0014"]["providers"], ["site_parser", "crm_match", "directory_lookup"])
        self.assertEqual(plans["ACC-0014"]["estimated_cost_usd"], 0.03)
        self.assertEqual(plans["ACC-0014"]["fields_covered"], ["tech_stack_signal", "crm_id", "employee_band"])
        self.assertEqual(plans["ACC-0020"]["providers"], ["crm_match", "directory_lookup", "email_finder"])
        self.assertEqual(plans["ACC-0020"]["estimated_cost_usd"], 0.08)

    def test_committed_waterfall_examples_are_current(self):
        plan = lo.plan_waterfall(self.rows, self.config)
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-waterfall.json").read_text(encoding="utf-8"),
            lo.json_text(plan),
        )
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plan.csv"
            lo.write_plan_csv(out, plan["plans"])
            self.assertEqual(
                (ASSET_ROOT / "examples" / "sample-waterfall.csv").read_text(encoding="utf-8"),
                out.read_text(encoding="utf-8"),
            )


class ValidationTest(unittest.TestCase):
    def test_minimal_valid_row_uses_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "A1,Alpha,alpha.example,,,,,,\n")
            rows, summary, _ = lo.load_accounts(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["completeness_score"], 0)
            self.assertEqual(rows[0]["enrichment_status"], "INCOMPLETE")
            self.assertEqual(rows[0]["missing_fields"], list(lo.ENRICHMENT_FIELDS))
            self.assertEqual(summary["average_completeness"], 0.0)

    def test_missing_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("account_id,company_name\nA1,Alpha\n", encoding="utf-8")
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo.load_accounts(path)
            self.assertIn("missing required columns: company_domain", ctx.exception.errors[0])

    def test_bad_values_report_line_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "A1,Alpha,https://alpha.example/,not-an-email,Software,mega,,,2026-13-40\n",
            )
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo.load_accounts(path)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("line 2: contact_email", joined)
            self.assertIn("line 2: employee_band", joined)
            self.assertIn("line 2: updated_at", joined)

    def test_duplicate_account_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "A1,Alpha,alpha.example,,,,,,\nA1,Beta,beta.example,,,,,,\n")
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo.load_accounts(path)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("duplicate account_id 'A1'", joined)
            self.assertIn("first seen on line 2", joined)

    def test_bad_domain_is_rejected(self):
        for raw in ("", "not a domain", "http://", "localhost"):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    lo.normalize_domain(raw)

    def test_cli_validation_exit_code_two_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = write_csv(Path(tmp), "A1,Alpha,alpha.example,bad-email,,,,,\n")
            out_json = Path(tmp) / "out.json"
            result = run_cli("audit", str(bad), "--json", str(out_json), "--quiet")
            self.assertEqual(result.returncode, 2)
            self.assertIn("error: line 2: contact_email", result.stderr)
            self.assertFalse(out_json.exists())

    def test_extra_columns_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "accounts.csv"
            path.write_text(
                "account_id,company_name,company_domain,owner,region\n"
                "A1,Alpha,alpha.example,Ben,EU\n",
                encoding="utf-8",
            )
            rows, _, extras = lo.load_accounts(path)
            self.assertEqual(extras, ["owner", "region"])
            out = Path(tmp) / "out.csv"
            lo.write_accounts_csv(out, rows, extras)
            with open(out, newline="", encoding="utf-8") as handle:
                written = list(csv.DictReader(handle))
            self.assertEqual(written[0]["owner"], "Ben")
            self.assertEqual(written[0]["region"], "EU")


class DedupeTest(unittest.TestCase):
    def test_highest_score_wins_even_when_later(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "A2,Alpha,alpha.example,,,,,,\n"
                "A1,Alpha,https://www.alpha.example/,a@alpha.example,Software,11-50,AWS,CRM-1,2026-12-01\n",
            )
            rows, summary, _ = lo.load_accounts(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["account_id"], "A1")
            self.assertEqual(rows[0]["completeness_score"], 100)
            self.assertEqual(summary["duplicates_removed"], 1)

    def test_tie_breaks_on_latest_date_then_smallest_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "B1,Alpha,alpha.example,a@alpha.example,,,,,2026-12-01\n"
                "B2,Alpha,www.alpha.example,a@alpha.example,,,,,2026-12-03\n",
            )
            rows, _, _ = lo.load_accounts(path)
            self.assertEqual(rows[0]["account_id"], "B2")
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "B2,Alpha,alpha.example,a@alpha.example,,,,,2026-12-01\n"
                "B1,Alpha,www.alpha.example,a@alpha.example,,,,,2026-12-01\n",
            )
            rows, _, _ = lo.load_accounts(path)
            self.assertEqual(rows[0]["account_id"], "B1")

    def test_conflict_keeps_primary_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "A1,Alpha,alpha.example,a@alpha.example,Software,11-50,,,,2026-12-01\n"
                "A2,Alpha,www.alpha.example,a@alpha.example,Retail,,,,,2026-12-01\n",
            )
            rows, _, _ = lo.load_accounts(path)
            self.assertEqual(rows[0]["industry"], "Software")
            self.assertEqual(rows[0]["completeness_score"], 70)


class WaterfallTest(unittest.TestCase):
    def test_budget_cap_skips_paid_calls_but_runs_free_ones(self):
        rows, _, _ = lo.load_accounts(SAMPLE)
        config = lo.load_waterfall_config(CONFIG)
        plan = lo.plan_waterfall(rows, config, budget_override=Decimal("0"))
        s = plan["summary"]
        self.assertEqual(s["total_estimated_cost"], 0.0)
        self.assertEqual(s["gaps_covered"], 8)
        self.assertEqual(s["gaps_unresolved"], 23)
        self.assertEqual(s["accounts_planned"], 6)
        self.assertEqual(s["lookups"], 6)
        self.assertEqual(s["budget_capped_accounts"], 13)
        statuses = [p["budget_status"] for p in plan["plans"]]
        self.assertIn("PARTIAL", statuses)
        self.assertIn("BUDGET_CAPPED", statuses)
        free = next(p for p in plan["plans"] if p["account_id"] == "ACC-0015")
        self.assertEqual(free["providers"], ["site_parser"])

    def test_partial_budget_marks_unresolved_fields(self):
        rows, _, _ = lo.load_accounts(SAMPLE)
        config = lo.load_waterfall_config(CONFIG)
        plan = lo.plan_waterfall(rows, config, budget_override=Decimal("0.02"))
        self.assertEqual(plan["summary"]["total_estimated_cost"], 0.02)
        self.assertGreater(plan["summary"]["gaps_unresolved"], 0)
        capped = [p for p in plan["plans"] if p["budget_capped"]]
        self.assertTrue(capped)

    def test_unknown_config_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(json.dumps({"budget_usd": 1, "providers": [], "typo": 1}), encoding="utf-8")
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo.load_waterfall_config(path)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("unknown keys: typo", joined)
            self.assertIn("providers must be a non-empty list", joined)

    def test_provider_requirements_are_respected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp), "A1,Alpha,alpha.example,,,,,,\n")
            rows, _, _ = lo.load_accounts(path)
            config = {
                "budget_usd": Decimal("5"),
                "providers": [
                    {
                        "name": "email_needs_existing",
                        "fields": ["crm_id"],
                        "cost": Decimal("0"),
                        "priority": Decimal("1"),
                        "requires": ["contact_email"],
                    }
                ],
            }
            plan = lo.plan_waterfall(rows, config)
            self.assertEqual(plan["plans"][0]["providers"], [])
            self.assertEqual(plan["plans"][0]["budget_status"], "UNRESOLVED")

    def test_budget_cli_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "plan.json"
            result = run_cli(
                "waterfall",
                str(SAMPLE),
                "--config",
                str(CONFIG),
                "--budget",
                "0",
                "--json",
                str(out),
                "--quiet",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["total_estimated_cost"], 0.0)
            self.assertEqual(payload["config"]["budget_usd"], 0.0)

    def test_negative_budget_is_rejected(self):
        result = run_cli("waterfall", str(SAMPLE), "--budget", "-1", "--quiet")
        self.assertEqual(result.returncode, 2)


class ApplyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, _, cls.extras = lo.load_accounts(SAMPLE)
        cls.results = lo._load_results(RESULTS)
        cls.merged, cls.report = lo.apply_results(
            [dict(r) for r in lo.load_accounts(SAMPLE)[0]],
            cls.results,
            min_confidence=0.7,
            overwrite=False,
            as_of=AS_OF,
        )

    def test_sample_apply_summary(self):
        self.assertEqual(
            self.report["summary"],
            {
                "result_rows": 5,
                "applied_rows": 3,
                "unchanged_rows": 0,
                "low_confidence_rows": 1,
                "no_match_rows": 1,
                "fields_updated": 4,
                "accounts_updated": 3,
                "min_confidence": 0.7,
                "overwrite": False,
                "as_of": "2026-12-15",
            },
        )
        applied = {entry["account_id"]: entry for entry in self.report["applied"]}
        self.assertEqual(applied["ACC-0008"]["fields"], ["contact_email"])
        self.assertEqual(applied["ACC-0014"]["fields"], ["tech_stack_signal", "crm_id"])
        reasons = {entry.get("account_id"): entry["reason"] for entry in self.report["skipped"]}
        self.assertEqual(reasons["ACC-0017"], "low_confidence")
        self.assertEqual(reasons["ACC-9999"], "no_match")

    def test_applied_rows_update_metadata_and_metrics(self):
        rows = {row["account_id"]: row for row in self.merged}
        self.assertEqual(rows["ACC-0008"]["completeness_score"], 100)
        self.assertEqual(rows["ACC-0008"]["enrichment_status"], "VERIFIED")
        self.assertEqual(rows["ACC-0008"]["enrichment_source"], "email_finder")
        self.assertEqual(rows["ACC-0008"]["confidence_score"], "0.92")
        self.assertEqual(rows["ACC-0008"]["last_synced"], "2026-12-15")
        self.assertEqual(rows["ACC-0011"]["completeness_score"], 85)
        self.assertEqual(rows["ACC-0011"]["missing_fields"], ["crm_id"])
        self.assertEqual(rows["ACC-0014"]["completeness_score"], 80)
        self.assertEqual(rows["ACC-0017"]["contact_email"], "research@grovelabs.example")
        self.assertEqual(rows["ACC-0017"]["last_synced"], "")

    def test_committed_apply_examples_are_current(self):
        self.assertEqual(
            (ASSET_ROOT / "examples" / "sample-apply-report.json").read_text(encoding="utf-8"),
            lo.json_text(self.report),
        )
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "enriched.csv"
            lo.write_accounts_csv(out, self.merged, self.extras)
            self.assertEqual(
                (ASSET_ROOT / "examples" / "sample-enriched.csv").read_text(encoding="utf-8"),
                out.read_text(encoding="utf-8"),
            )

    def test_no_overwrite_by_default_and_overwrite_flag(self):
        base_rows = lo.load_accounts(SAMPLE)[0]
        results = [
            {
                "_line": 2,
                "account_id": "ACC-0001",
                "canonical_domain": "",
                "confidence_score": 0.95,
                "enrichment_source": "manual",
                "fields": {"industry": "New Industry"},
            }
        ]
        rows, report = lo.apply_results([dict(r) for r in base_rows], results, as_of=AS_OF)
        target = next(r for r in rows if r["account_id"] == "ACC-0001")
        self.assertEqual(target["industry"], "Freight & Logistics")
        self.assertEqual(report["summary"]["applied_rows"], 0)
        self.assertEqual(report["summary"]["unchanged_rows"], 1)
        rows2, report2 = lo.apply_results(
            [dict(r) for r in base_rows], results, overwrite=True, as_of=AS_OF
        )
        target2 = next(r for r in rows2 if r["account_id"] == "ACC-0001")
        self.assertEqual(target2["industry"], "New Industry")
        self.assertEqual(target2["completeness_score"], 100)
        self.assertEqual(report2["summary"]["applied_rows"], 1)

    def test_results_validation_rejects_bad_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "ACC-0001,,not-an-email,,mega,,,1.5,\n",
                name="results.csv",
                header="account_id,company_domain,contact_email,industry,employee_band,tech_stack_signal,crm_id,confidence_score,enrichment_source\n",
            )
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo._load_results(path)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("line 2: contact_email", joined)
            self.assertIn("line 2: employee_band", joined)
            self.assertIn("line 2: confidence_score", joined)

    def test_results_need_enrichment_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp),
                "ACC-0001,alpha.example\n",
                name="results.csv",
                header="account_id,company_domain\n",
            )
            with self.assertRaises(lo.LeadOpsError) as ctx:
                lo._load_results(path)
            self.assertIn("at least one enrichment column", ctx.exception.errors[0])

    def test_cli_apply_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "enriched.csv"
            report = Path(tmp) / "report.json"
            result = run_cli(
                "apply",
                str(SAMPLE),
                str(RESULTS),
                "--out",
                str(out),
                "--json",
                str(report),
                "--as-of",
                "2026-12-15",
                "--quiet",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(out.is_file())
            self.assertEqual(json.loads(report.read_text(encoding="utf-8"))["summary"]["applied_rows"], 3)


class HttpApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.summary, _ = lo.load_accounts(SAMPLE)
        cls.config = lo.load_waterfall_config(CONFIG)
        cls.server = lo.serve(cls.rows, cls.summary, cls.config, port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, path: str):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health_schema_and_summary(self):
        status, health = self.request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(health, {"status": "ok", "accounts": 20, "version": "1.0.0"})

        status, schema = self.request("/schema")
        self.assertEqual(status, 200)
        self.assertEqual(schema["weights"], lo.FIELD_WEIGHTS)
        self.assertEqual(schema["required_columns"], list(lo.REQUIRED_COLUMNS))
        self.assertIn("GET /waterfall", schema["routes"])

        status, summary = self.request("/summary")
        self.assertEqual(status, 200)
        self.assertEqual(summary["accounts"], 20)
        self.assertEqual(summary["average_completeness"], 71.0)

    def test_accounts_listing_filters_and_numbers(self):
        status, payload = self.request("/accounts")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 20)
        self.assertEqual(payload["accounts"][0]["account_id"], "ACC-0001")
        self.assertEqual(payload["accounts"][0]["completeness_score"], 100)
        self.assertIsInstance(payload["accounts"][0]["missing_fields"], list)

        _, verified = self.request("/accounts?status=verified")
        self.assertEqual(verified["count"], 7)
        _, missing_email = self.request("/accounts?missing=contact_email")
        self.assertEqual(missing_email["count"], 4)
        _, industry = self.request("/accounts?industry=biotech")
        self.assertEqual(industry["count"], 2)
        _, domain = self.request("/accounts?domain=https://www.meridianlogistics.example/about")
        self.assertEqual(domain["count"], 1)
        self.assertEqual(domain["accounts"][0]["account_id"], "ACC-0001")

    def test_account_detail_and_errors(self):
        status, account = self.request("/accounts/ACC-0008")
        self.assertEqual(status, 200)
        self.assertEqual(account["enrichment_status"], "NEEDS_REVIEW")
        self.assertEqual(account["missing_fields"], ["contact_email"])

        status, missing = self.request("/accounts/NO-SUCH-ID")
        self.assertEqual(status, 404)
        self.assertEqual(missing["account_id"], "NO-SUCH-ID")

        status, bad_missing = self.request("/accounts?missing=unknown_field")
        self.assertEqual(status, 400)

        status, nope = self.request("/nope")
        self.assertEqual(status, 404)

    def test_waterfall_endpoint_and_budget_override(self):
        status, payload = self.request("/waterfall")
        self.assertEqual(status, 200)
        self.assertEqual(payload["summary"]["lookups"], 29)
        self.assertEqual(payload["summary"]["total_estimated_cost"], 0.48)
        self.assertEqual(len(payload["plans"]), 20)

        status, capped = self.request("/waterfall?budget=0.05")
        self.assertEqual(status, 200)
        self.assertEqual(capped["summary"]["budget_usd"], 0.05)
        self.assertEqual(capped["summary"]["total_estimated_cost"], 0.05)
        self.assertGreater(capped["summary"]["gaps_unresolved"], 0)

        status, bad = self.request("/waterfall?budget=-2")
        self.assertEqual(status, 400)
        status, bad2 = self.request("/waterfall?budget=abc")
        self.assertEqual(status, 400)


class AssetTest(unittest.TestCase):
    def test_metadata_files_are_valid_json(self):
        for name in ("context7.json", "apis.json", "openapi-3.1.json", "postman_collection.json"):
            data = json.loads((ASSET_ROOT / name).read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict, name)

    def test_openapi_and_postman_cover_every_route(self):
        spec = json.loads((ASSET_ROOT / "openapi-3.1.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual(
            set(spec["paths"]),
            {"/accounts", "/accounts/{account_id}", "/summary", "/waterfall", "/schema", "/health"},
        )
        for path_item in spec["paths"].values():
            for operation in path_item.values():
                self.assertIn("operationId", operation)
                self.assertIn("responses", operation)
        components = spec["components"]["schemas"]
        refs = []

        def walk(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    refs.append(node["$ref"])
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(spec)
        self.assertTrue(refs)
        for ref in refs:
            self.assertTrue(ref.startswith("#/components/schemas/"), ref)
            self.assertIn(ref.split("/")[-1], components)

        postman = json.loads((ASSET_ROOT / "postman_collection.json").read_text(encoding="utf-8"))
        self.assertEqual(
            postman["info"]["schema"],
            "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        )
        names = {item["name"] for item in postman["item"]}
        self.assertEqual(
            names,
            {
                "health",
                "schema",
                "accounts",
                "accounts_filtered",
                "account_detail",
                "summary",
                "waterfall",
                "waterfall_budget",
            },
        )

    def test_skill_context7_apis_and_llms_link_the_paid_pack(self):
        skill = (ASSET_ROOT / "SKILL.md").read_text(encoding="utf-8")
        nested_skill = (ASSET_ROOT / "skills" / "b2b-lead-enrichment-ops" / "SKILL.md").read_text(encoding="utf-8")
        readme = (ASSET_ROOT / "README.md").read_text(encoding="utf-8")
        llms = (ASSET_ROOT / "llms.txt").read_text(encoding="utf-8")
        context7 = json.loads((ASSET_ROOT / "context7.json").read_text(encoding="utf-8"))
        apis = json.loads((ASSET_ROOT / "apis.json").read_text(encoding="utf-8"))
        product_url = "https://benthepythondev.gumroad.com/l/rdpjif"
        workspace_url = "https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview"
        dead_docs = "benthepythondev00.github.io/oss-b2b-lead-enrichment-ops-pack"
        self.assertEqual(skill, nested_skill)
        self.assertIn("name: b2b-lead-enrichment-ops", skill)
        self.assertIn(product_url, skill)
        self.assertIn(product_url, readme)
        self.assertIn(product_url, llms)
        self.assertIn("$129", readme)
        self.assertIn("lead_ops.py", context7["rules"][0])
        self.assertEqual(apis["apis"][0]["baseURL"], "http://127.0.0.1:8765")
        self.assertEqual(apis["apis"][0]["humanURL"], product_url)
        prop_urls = {prop["url"] for prop in apis["apis"][0]["properties"]}
        self.assertIn(workspace_url, prop_urls)
        self.assertIn("https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter#readme", prop_urls)
        for text in (skill, readme, llms):
            self.assertNotIn("\u2014", text)
            self.assertNotIn("\u2013", text)
            self.assertNotIn(dead_docs, text)
            self.assertIn(workspace_url, text)

    def test_license_is_mit(self):
        self.assertIn("MIT License", (ASSET_ROOT / "LICENSE").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
