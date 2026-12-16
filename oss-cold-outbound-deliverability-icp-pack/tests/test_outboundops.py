"""Unit and CLI tests for the outboundops local outbound operations toolkit."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ASSET_ROOT = Path(__file__).resolve().parents[1]
if str(ASSET_ROOT) not in sys.path:
    sys.path.insert(0, str(ASSET_ROOT))

from outboundops import __version__  # noqa: E402
from outboundops.core import (  # noqa: E402
    DEFAULT_CONFIG,
    Lead,
    SendingDomain,
    ValidationError,
    analyze_domains,
    build_plan,
    canonical_email,
    clean_leads,
    deliverability_report,
    domain_matches,
    icp_report,
    is_valid_email,
    load_config,
    read_domains,
    read_leads,
    read_suppressions,
    score_lead,
    score_leads,
)
from outboundops.render import (  # noqa: E402
    deliverability_markdown,
    hygiene_markdown,
    icp_markdown,
    plan_markdown,
    rows_csv,
    PLAN_QUEUE_COLUMNS,
)

TEMPLATES = ASSET_ROOT / "templates"
EXAMPLES = ASSET_ROOT / "examples"


def sample_config():
    return load_config(TEMPLATES / "icp-config.json")


def sample_leads():
    return read_leads(TEMPLATES / "leads.csv")


def sample_domains():
    return read_domains(TEMPLATES / "domains.csv")


def sample_suppressions():
    return read_suppressions(TEMPLATES / "suppressions.txt")


def make_lead(**overrides):
    data = dict(
        lead_id="T1",
        email="alex@acme.example",
        company_domain="acme.example",
        industry="B2B SaaS",
        employees=120,
        title="VP of Sales",
        company_name="Acme",
        revenue_band="$1M-$10M",
        tech_stack=("hubspot",),
    )
    data.update(overrides)
    return Lead(**data)


def make_domain(**overrides):
    data = dict(
        domain="send.acme.example",
        sent_30d=500,
        bounced_30d=0,
        complained_30d=0,
        spf=True,
        dkim=True,
        dmarc=True,
        warmup_days=30,
        daily_cap=None,
    )
    data.update(overrides)
    return SendingDomain(**data)


def write_csv(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


class ConfigTests(unittest.TestCase):
    def test_default_config_loads(self):
        config = load_config()
        self.assertEqual(config, DEFAULT_CONFIG)

    def test_partial_override_merges_with_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            path.write_text(json.dumps({"weights": {"industry": 40}, "bands": {"a": 80}}), encoding="utf-8")
            config = load_config(path)
            self.assertEqual(config["weights"]["industry"], 40)
            self.assertEqual(config["weights"]["title"], 20)
            self.assertEqual(config["bands"], {"a": 80, "b": 50, "c": 25})

    def test_unknown_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for payload in (
                {"target_industry": ["saas"]},
                {"weights": {"industy": 25}},
                {"bands": {"top": 75}},
            ):
                path = Path(tmp) / "config.json"
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(ValidationError) as ctx:
                    load_config(path)
                self.assertIn("unknown key", ctx.exception.errors[0])

    def test_invalid_values_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            cases = (
                {"bands": {"a": 50, "b": 50, "c": 25}},
                {"employee_min": 500, "employee_max": 50},
                {"weights": {"industry": -1}},
                {"daily_cap_default": 0},
                {"target_industries": []},
            )
            for payload in cases:
                path = Path(tmp) / "config.json"
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(ValidationError):
                    load_config(path)

    def test_invalid_json_and_missing_file_raise(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{not json", encoding="utf-8")
            with self.assertRaises(ValidationError):
                load_config(path)
            with self.assertRaises(ValidationError):
                load_config(Path(tmp) / "missing.json")


class EmailAndHygieneTests(unittest.TestCase):
    def test_email_validation(self):
        for good in ("a@b.co", "first.last+tag@sub.acme.example", "sales_1@acme-logistics.example"):
            self.assertTrue(is_valid_email(good), good)
        for bad in ("", "no-at", "a@b", "a..b@acme.example", ".a@acme.example", "a@-acme.example", "a@acme..example"):
            self.assertFalse(is_valid_email(bad), bad)

    def test_canonical_email(self):
        self.assertEqual(canonical_email("Jane.Doe+Events@Gmail.com"), "janedoe@gmail.com")
        self.assertEqual(canonical_email("Jane.Doe+Events@Acme.Example"), "jane.doe@acme.example")
        self.assertEqual(canonical_email("sales+x@acme.example"), "sales@acme.example")

    def test_domain_matches_subdomain_only(self):
        self.assertTrue(domain_matches("acme.example", "acme.example"))
        self.assertTrue(domain_matches("mail.acme.example", "acme.example"))
        self.assertFalse(domain_matches("notacme.example", "acme.example"))
        self.assertFalse(domain_matches("acme.example.evil", "acme.example"))

    def test_hygiene_flags_every_reason_and_keeps_first_occurrence(self):
        leads = [
            make_lead(lead_id="A", email="jane.doe+a@gmail.com", company_domain="gmail.com"),
            make_lead(lead_id="B", email="JaneDoe+promo@gmail.com", company_domain="gmail.com"),
            make_lead(lead_id="C", email="sales@acme.example"),
            make_lead(lead_id="D", email="user@mailinator.com"),
            make_lead(lead_id="E", email="user@other.example", company_domain="acme.example"),
            make_lead(lead_id="F", email="bad@@acme.example"),
            make_lead(lead_id="G", email="blocked@acme.example"),
            make_lead(lead_id="H", email="ok@acme.example"),
        ]
        result = clean_leads(leads, {"emails": {"blocked@acme.example"}, "domains": {"blocked.example"}})
        self.assertEqual(result["summary"], {"total": 8, "clean": 1, "suppressed": 7})
        self.assertEqual([row["lead_id"] for row in result["clean"]], ["H"])
        by_id = {row["lead_id"]: row for row in result["suppressed"]}
        self.assertEqual(by_id["A"]["reasons"], ["free_provider"])
        self.assertEqual(by_id["B"]["reasons"], ["duplicate", "free_provider"])
        self.assertEqual(by_id["C"]["reasons"], ["role_based"])
        self.assertEqual(by_id["D"]["reasons"], ["disposable_domain", "domain_mismatch"])
        self.assertEqual(by_id["E"]["reasons"], ["domain_mismatch"])
        self.assertEqual(by_id["F"]["reasons"], ["invalid_email"])
        self.assertEqual(by_id["G"]["reasons"], ["suppressed"])
        self.assertEqual(result["by_reason"]["invalid_email"], 1)
        self.assertEqual(result["by_reason"]["duplicate"], 1)
        self.assertEqual(result["by_reason"]["free_provider"], 2)
        self.assertEqual(result["by_reason"]["domain_mismatch"], 2)

    def test_domain_suppression_matches_subdomains_and_canonical_email(self):
        leads = [
            make_lead(lead_id="A", email="x@sub.blocked.example", company_domain="blocked.example"),
            make_lead(lead_id="B", email="Dana.Silva+promo@acme.example", company_domain="acme.example"),
            make_lead(lead_id="C", email="ok@acme.example"),
        ]
        suppressions = {"emails": {canonical_email("dana.silva@acme.example")}, "domains": {"blocked.example"}}
        result = clean_leads(leads, suppressions)
        self.assertEqual([row["lead_id"] for row in result["clean"]], ["C"])
        reasons = {row["lead_id"]: row["reasons"] for row in result["suppressed"]}
        self.assertEqual(reasons["A"], ["suppressed"])
        self.assertEqual(reasons["B"], ["suppressed"])

    def test_sample_hygiene_matches_committed_output(self):
        result = clean_leads(sample_leads(), sample_suppressions())
        expected = json.loads((EXAMPLES / "sample-hygiene.json").read_text(encoding="utf-8"))
        self.assertEqual(result, expected)
        self.assertEqual(result["summary"], {"total": 24, "clean": 17, "suppressed": 7})
        self.assertEqual(
            result["by_reason"],
            {
                "invalid_email": 0,
                "suppressed": 2,
                "duplicate": 1,
                "role_based": 1,
                "free_provider": 1,
                "disposable_domain": 1,
                "domain_mismatch": 3,
            },
        )
        self.assertEqual(hygiene_markdown(result), hygiene_markdown(expected))


class InputValidationTests(unittest.TestCase):
    def test_read_leads_accepts_sample_and_splits_tech(self):
        leads = sample_leads()
        self.assertEqual(len(leads), 24)
        self.assertEqual(leads[1].tech_stack, ("salesforce", "hubspot", "stripe billing"))
        self.assertEqual(leads[7].tech_stack, ())

    def test_read_leads_reports_schema_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "leads.csv"
            write_csv(
                path,
                "lead_id,email,company_domain,industry,employees,title\n"
                "A,not-an-email,acme.example,SaaS,many,CEO\n"
                "A,ok@acme.example,,SaaS,10,\n",
            )
            with self.assertRaises(ValidationError) as ctx:
                read_leads(path, strict_email=True)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("email is not a valid address", joined)
            self.assertIn("employees: expected a whole number", joined)
            self.assertIn("duplicate lead_id", joined)
            self.assertIn("company_domain is empty", joined)
            self.assertIn("title is empty", joined)

    def test_missing_headers_raise(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(Path(tmp) / "leads.csv", "lead_id,email\nA,a@b.co\n")
            with self.assertRaises(ValidationError) as ctx:
                read_leads(path)
            self.assertIn("missing required column", ctx.exception.errors[0])

    def test_non_strict_email_allows_hygiene_to_suppress(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp) / "leads.csv",
                "lead_id,email,company_domain,industry,employees,title\n"
                "A,broken@@acme.example,acme.example,SaaS,10,CEO\n"
                "B,ok@acme.example,acme.example,SaaS,10,CEO\n",
            )
            leads = read_leads(path, strict_email=False)
            result = clean_leads(leads)
            self.assertEqual(result["summary"], {"total": 2, "clean": 1, "suppressed": 1})
            self.assertEqual(result["by_reason"]["invalid_email"], 1)

    def test_read_domains_validates_fields_and_sample(self):
        domains = sample_domains()
        self.assertEqual(len(domains), 5)
        self.assertEqual(domains[0].domain, "send.brightpath.example")
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp) / "domains.csv",
                "domain,sent_30d,bounced_30d,complained_30d,spf,dkim,dmarc,warmup_days,daily_cap\n"
                "a.example,10,20,0,pass,pass,pass,-1,0\n"
                "a.example,10,0,50,maybe,yes,no,3,5\n",
            )
            with self.assertRaises(ValidationError) as ctx:
                read_domains(path)
            joined = "\n".join(ctx.exception.errors)
            self.assertIn("bounced_30d cannot exceed sent_30d", joined)
            self.assertIn("complained_30d cannot exceed sent_30d", joined)
            self.assertIn("spf: expected pass/fail", joined)
            self.assertIn("duplicate domain", joined)
            self.assertIn("warmup_days: expected an integer >= 0", joined)
            self.assertIn("daily_cap: expected an integer >= 1", joined)

    def test_read_suppressions_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(
                Path(tmp) / "supp.txt",
                "# comment\n\nDana.Silva+x@acme.example\n@Blocked.Example\n*.wild.example\nplain.example\n",
            )
            suppressions = read_suppressions(path)
            self.assertEqual(suppressions["emails"], {"dana.silva@acme.example"})
            self.assertEqual(suppressions["domains"], {"blocked.example", "wild.example", "plain.example"})


class IcpScoringTests(unittest.TestCase):
    def test_hand_calculated_score_and_signals(self):
        config = sample_config()
        lead = make_lead(
            email="x@acme.example",
            industry="B2B SaaS",
            employees=120,
            title="VP of Sales",
            revenue_band="$1M-$10M",
            tech_stack=("hubspot", "salesforce", "stripe billing"),
        )
        row = score_lead(lead, config)
        self.assertEqual(row["icp_score"], 95)
        self.assertEqual(row["icp_tier"], "A")
        self.assertEqual(
            row["signals"],
            [
                {"reason": "target_industry", "points": 25, "detail": "b2b saas"},
                {"reason": "employee_band", "points": 20, "detail": "120 employees"},
                {"reason": "target_revenue", "points": 15, "detail": "$1m-$10m"},
                {"reason": "senior_title", "points": 20, "detail": "vp"},
                {"reason": "tech_stack", "points": 15, "detail": "hubspot, salesforce, stripe billing"},
            ],
        )

    def test_near_employee_band_influencer_title_and_zero_signals(self):
        config = sample_config()
        near = score_lead(make_lead(industry="Retail", employees=900, title="Sales Manager", revenue_band="$1M-$10M", tech_stack=()), config)
        self.assertEqual(near["icp_score"], 10 + 15 + 10)
        self.assertEqual(near["icp_tier"], "C")
        zero = score_lead(make_lead(industry="Retail", employees=5, title="Barista", revenue_band="$0-$1M", tech_stack=()), config)
        self.assertEqual(zero["icp_score"], 0)
        self.assertEqual(zero["icp_tier"], "D")
        self.assertEqual(zero["signals"], [])

    def test_title_matching_uses_word_boundaries(self):
        config = sample_config()
        near_miss = score_lead(
            make_lead(industry="Retail", employees=120, title="Landowner Relations Lead", revenue_band="$0-$1M", tech_stack=()),
            config,
        )
        # "owner" inside "landowner" must not match, while "Lead" matches as an influencer title.
        self.assertEqual([signal["reason"] for signal in near_miss["signals"]], ["employee_band", "influencer_title"])
        self.assertEqual(near_miss["signals"][1]["detail"], "lead")

    def test_score_caps_at_100_and_tech_cap_applies(self):
        config = sample_config()
        config = json.loads(json.dumps(config))
        config["weights"]["industry"] = 80
        lead = make_lead(tech_stack=("hubspot", "salesforce", "shopify", "netsuite", "unknown"))
        row = score_lead(lead, config)
        self.assertEqual(row["icp_score"], 100)
        tech = next(signal for signal in row["signals"] if signal["reason"] == "tech_stack")
        self.assertEqual(tech["points"], 15)

    def test_tier_boundaries(self):
        config = sample_config()
        config = json.loads(json.dumps(config))
        for target, expected in ((75, "A"), (74, "B"), (50, "B"), (49, "C"), (25, "C"), (24, "D")):
            config["weights"] = {key: 0 for key in config["weights"]}
            config["weights"]["industry"] = target
            row = score_lead(make_lead(tech_stack=()), config)
            self.assertEqual(row["icp_score"], target)
            self.assertEqual(row["icp_tier"], expected)

    def test_score_leads_sorts_by_score_then_lead_id(self):
        config = sample_config()
        rows = score_leads(sample_leads(), config)
        keys = [(-row["icp_score"], row["lead_id"]) for row in rows]
        self.assertEqual(keys, sorted(keys))

    def test_icp_report_matches_committed_output(self):
        report = icp_report(sample_leads(), sample_config(), suppressions=sample_suppressions())
        expected = json.loads((EXAMPLES / "sample-icp.json").read_text(encoding="utf-8"))
        self.assertEqual(report, expected)
        self.assertEqual(report["summary"], {"total_leads": 24, "clean_leads": 17, "hygiene_suppressed": 7, "tier_counts": {"A": 5, "B": 7, "C": 4, "D": 1}})
        self.assertEqual(report["leads"][0]["lead_id"], "L002")
        self.assertEqual(report["leads"][0]["icp_score"], 95)
        self.assertEqual(report["leads"][-1]["lead_id"], "L024")
        self.assertEqual(icp_markdown(report), icp_markdown(expected))


class DeliverabilityTests(unittest.TestCase):
    def test_sample_deliverability_matches_committed_output(self):
        report = deliverability_report(sample_domains(), sample_config())
        expected = json.loads((EXAMPLES / "sample-deliverability.json").read_text(encoding="utf-8"))
        self.assertEqual(report, expected)
        self.assertEqual(report["summary"]["daily_capacity"], 70)
        self.assertEqual(report["summary"]["blocked_domains"], 2)
        self.assertEqual(report["summary"]["actions"], {"scale": 1, "ramp": 1, "warmup": 1, "fix_auth": 1, "pause": 1})
        by_domain = {row["domain"]: row for row in report["domains"]}
        self.assertEqual(by_domain["send.newco.example"]["action"], "warmup")
        self.assertEqual(by_domain["send.newco.example"]["daily_cap"], 10)
        self.assertEqual(by_domain["send.newco.example"]["health_score"], 90)
        self.assertEqual(by_domain["send.rampco.example"]["action"], "ramp")
        self.assertEqual(by_domain["send.rampco.example"]["health_score"], 85)
        self.assertEqual(by_domain["send.brightpath.example"]["action"], "scale")
        self.assertEqual(by_domain["send.brightpath.example"]["daily_cap"], 40)
        self.assertEqual(by_domain["send.fixedco.example"]["failed_auth"], ["dkim"])
        self.assertEqual(by_domain["send.fixedco.example"]["daily_cap"], 0)
        self.assertEqual(by_domain["send.pausedco.example"]["action"], "pause")
        self.assertEqual(by_domain["send.pausedco.example"]["health_score"], 40)
        self.assertEqual(deliverability_markdown(report), deliverability_markdown(expected))

    def test_penalties_and_score_clamp(self):
        config = sample_config()
        clean = analyze_domains([make_domain()], config)[0]
        self.assertEqual(clean["health_score"], 100)
        self.assertEqual(clean["action"], "scale")
        self.assertEqual(clean["daily_cap"], 40)

        missing_auth = analyze_domains([make_domain(spf=False, dkim=False, dmarc=False)], config)[0]
        self.assertEqual(missing_auth["health_score"], 55)
        self.assertEqual(missing_auth["action"], "fix_auth")
        self.assertEqual(missing_auth["daily_cap"], 0)
        self.assertEqual(missing_auth["failed_auth"], ["spf", "dkim", "dmarc"])

        bounce_1 = analyze_domains([make_domain(sent_30d=100, bounced_30d=1)], config)[0]
        bounce_2 = analyze_domains([make_domain(sent_30d=100, bounced_30d=2)], config)[0]
        bounce_5 = analyze_domains([make_domain(sent_30d=100, bounced_30d=5)], config)[0]
        self.assertEqual((bounce_1["health_score"], bounce_2["health_score"], bounce_5["health_score"]), (90, 75, 60))
        self.assertEqual(bounce_5["action"], "pause")

        complaint_01 = analyze_domains([make_domain(sent_30d=1000, complained_30d=1)], config)[0]
        complaint_03 = analyze_domains([make_domain(sent_30d=1000, complained_30d=3)], config)[0]
        complaint_05 = analyze_domains([make_domain(sent_30d=1000, complained_30d=5)], config)[0]
        self.assertEqual((complaint_01["health_score"], complaint_03["health_score"], complaint_05["health_score"]), (90, 75, 65))
        self.assertEqual(complaint_03["action"], "pause")

        warmup_6 = analyze_domains([make_domain(warmup_days=6)], config)[0]
        warmup_13 = analyze_domains([make_domain(warmup_days=13)], config)[0]
        warmup_20 = analyze_domains([make_domain(warmup_days=20)], config)[0]
        warmup_21 = analyze_domains([make_domain(warmup_days=21)], config)[0]
        self.assertEqual(warmup_6["health_score"], 80)
        self.assertEqual(warmup_13["health_score"], 90)
        self.assertEqual(warmup_20["health_score"], 95)
        self.assertEqual(warmup_21["health_score"], 100)

    def test_action_caps_respect_base_cap(self):
        config = sample_config()
        warmup_small = analyze_domains([make_domain(warmup_days=10, daily_cap=6)], config)[0]
        self.assertEqual((warmup_small["action"], warmup_small["daily_cap"]), ("warmup", 6))
        ramp_small = analyze_domains([make_domain(warmup_days=18, daily_cap=12)], config)[0]
        self.assertEqual((ramp_small["action"], ramp_small["daily_cap"]), ("ramp", 12))
        low_score_ramp = analyze_domains([make_domain(bounced_30d=2, sent_30d=100)], config)[0]
        self.assertEqual(low_score_ramp["health_score"], 75)
        very_low = analyze_domains(
            [make_domain(sent_30d=100, bounced_30d=2, complained_30d=1, spf=False, dkim=False, dmarc=False, warmup_days=3)],
            config,
        )[0]
        self.assertEqual(very_low["health_score"], 0)

    def test_zero_volume_domain_scores_rates_as_zero(self):
        row = analyze_domains([make_domain(sent_30d=0, bounced_30d=0, complained_30d=0, warmup_days=21)], sample_config())[0]
        self.assertEqual(row["bounce_rate_pct"], 0.0)
        self.assertEqual(row["complaint_rate_pct"], 0.0)
        self.assertEqual(row["health_score"], 100)
        self.assertEqual(row["daily_cap"], 40)


class PlanTests(unittest.TestCase):
    def test_sample_plan_matches_committed_outputs(self):
        plan = build_plan(
            sample_leads(),
            sample_domains(),
            date(2026, 12, 16),
            sample_config(),
            suppressions=sample_suppressions(),
            days=5,
            min_tier="C",
        )
        expected = json.loads((EXAMPLES / "sample-plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan, expected)
        self.assertEqual(
            plan["summary"],
            {
                "total_leads": 24,
                "clean_leads": 17,
                "hygiene_suppressed": 7,
                "below_icp_floor": 1,
                "eligible_leads": 16,
                "queued_leads": 16,
                "unassigned_capacity": 0,
                "daily_capacity": 70,
                "total_capacity": 350,
                "tier_counts": {"A": 5, "B": 7, "C": 4, "D": 1},
            },
        )
        self.assertEqual(plan["queue"][0], {
            "lead_id": "L002",
            "email": "daniel.ortiz@northwind-saas.example",
            "company_domain": "northwind-saas.example",
            "icp_score": 95,
            "icp_tier": "A",
            "assigned_domain": "send.newco.example",
            "day": 1,
        })
        self.assertEqual([row["lead_id"] for row in plan["skipped"]["below_icp_floor"]], ["L024"])
        self.assertEqual(plan_markdown(plan), (EXAMPLES / "sample-report.md").read_text(encoding="utf-8"))
        self.assertEqual(rows_csv(plan["queue"], PLAN_QUEUE_COLUMNS), (EXAMPLES / "sample-queue.csv").read_text(encoding="utf-8"))

    def test_capacity_limit_and_round_robin_days(self):
        config = sample_config()
        leads = [
            make_lead(lead_id="A", email="a@acme.example", company_domain="acme.example"),
            make_lead(lead_id="B", email="b@acme.example", company_domain="acme.example"),
            make_lead(lead_id="C", email="c@acme.example", company_domain="acme.example"),
            make_lead(lead_id="D", email="d@acme.example", company_domain="acme.example"),
            make_lead(lead_id="E", email="e@acme.example", company_domain="acme.example"),
        ]
        domains = [
            make_domain(domain="send.two.example", daily_cap=1),
            make_domain(domain="send.one.example", daily_cap=1, warmup_days=18),
        ]
        plan = build_plan(leads, domains, date(2026, 12, 16), config, days=2, min_tier="C")
        self.assertEqual(plan["summary"]["daily_capacity"], 2)
        self.assertEqual(plan["summary"]["total_capacity"], 4)
        self.assertEqual(plan["summary"]["queued_leads"], 4)
        self.assertEqual(plan["summary"]["unassigned_capacity"], 1)
        self.assertEqual([row["lead_id"] for row in plan["skipped"]["unassigned_capacity"]], ["E"])
        assignments = [(row["day"], row["assigned_domain"], row["lead_id"]) for row in plan["queue"]]
        # Domains sort by health score descending: send.two (100) before send.one (95).
        self.assertEqual(
            assignments,
            [
                (1, "send.two.example", "A"),
                (1, "send.one.example", "B"),
                (2, "send.two.example", "C"),
                (2, "send.one.example", "D"),
            ],
        )

    def test_min_tier_filter_and_no_sending_domains(self):
        config = sample_config()
        domains = [make_domain(daily_cap=0, dkim=False)]
        plan = build_plan(sample_leads(), domains, date(2026, 12, 16), config, suppressions=sample_suppressions(), min_tier="A")
        self.assertEqual(plan["summary"]["eligible_leads"], 5)
        self.assertEqual(plan["summary"]["queued_leads"], 0)
        self.assertEqual(plan["summary"]["unassigned_capacity"], 5)
        self.assertEqual(plan["summary"]["daily_capacity"], 0)

    def test_plan_rejects_bad_days_and_tier(self):
        with self.assertRaises(ValidationError):
            build_plan(sample_leads(), sample_domains(), date(2026, 12, 16), sample_config(), days=0)
        with self.assertRaises(ValidationError):
            build_plan(sample_leads(), sample_domains(), date(2026, 12, 16), sample_config(), min_tier="Z")

    def test_invalid_email_is_skipped_by_hygiene_in_plan(self):
        leads = [
            make_lead(lead_id="A", email="broken@@acme.example", company_domain="acme.example"),
            make_lead(lead_id="B", email="ok@acme.example", company_domain="acme.example"),
        ]
        plan = build_plan(leads, [make_domain()], date(2026, 12, 16), sample_config(), days=1)
        self.assertEqual(plan["summary"]["queued_leads"], 1)
        self.assertEqual(plan["skipped"]["hygiene"][0]["reasons"], ["invalid_email"])


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "outboundops", *args],
            cwd=ASSET_ROOT,
            capture_output=True,
            text=True,
        )

    def test_version_and_help(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), f"outboundops {__version__}")

    def test_validate_ok_and_failure_exit_codes(self):
        result = self.run_cli("validate", "templates/leads.csv", "--domains", "templates/domains.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: 24 leads and 5 sending domains validated")

        result = self.run_cli("validate", "templates/leads.csv")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "OK: 24 leads validated")

        with tempfile.TemporaryDirectory() as tmp:
            bad = write_csv(Path(tmp) / "bad.csv", "lead_id,email,company_domain,industry,employees,title\nA,not-an-email,acme.example,SaaS,10,CEO\n")
            result = self.run_cli("validate", str(bad))
            self.assertEqual(result.returncode, 2)
            self.assertIn("email is not a valid address", result.stderr)

    def test_icp_and_deliverability_formats(self):
        result = self.run_cli("icp", "templates/leads.csv", "--suppressions", "templates/suppressions.txt", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["summary"]["clean_leads"], 17)
        self.assertEqual(payload["leads"][0]["lead_id"], "L002")

        result = self.run_cli("icp", "templates/leads.csv", "--suppressions", "templates/suppressions.txt", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual(len(rows), 17)
        self.assertEqual(rows[0]["lead_id"], "L002")
        self.assertIn("target_industry", rows[0]["signals"])

        for fmt in ("markdown", "table"):
            result = self.run_cli("icp", "templates/leads.csv", "--suppressions", "templates/suppressions.txt", "--format", fmt)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("L002", result.stdout)

        result = self.run_cli("deliverability", "templates/domains.csv", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["summary"]["daily_capacity"], 70)
        result = self.run_cli("deliverability", "templates/domains.csv", "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0]["domain"], "send.newco.example")

    def test_clean_outputs_and_invalid_emails_are_suppressed(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean_path = Path(tmp) / "clean.csv"
            suppressed_path = Path(tmp) / "suppressed.csv"
            result = self.run_cli(
                "clean",
                "templates/leads.csv",
                "--suppressions",
                "templates/suppressions.txt",
                "--format",
                "json",
                "--out-clean",
                str(clean_path),
                "--out-suppressed",
                str(suppressed_path),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"], {"total": 24, "clean": 17, "suppressed": 7})
            clean_rows = list(csv.DictReader(clean_path.read_text(encoding="utf-8").splitlines()))
            suppressed_rows = list(csv.DictReader(suppressed_path.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(len(clean_rows), 17)
            self.assertEqual(len(suppressed_rows), 7)
            self.assertEqual(suppressed_rows[0]["reasons"], "role_based")
            self.assertIn("canonical_email", clean_rows[0])

            bad = write_csv(
                Path(tmp) / "leads.csv",
                "lead_id,email,company_domain,industry,employees,title\n"
                "A,broken@@acme.example,acme.example,SaaS,10,CEO\n"
                "B,ok@acme.example,acme.example,SaaS,10,CEO\n",
            )
            result = self.run_cli("clean", str(bad), "--format", "json")
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"], {"total": 2, "clean": 1, "suppressed": 1})
            self.assertEqual(payload["by_reason"]["invalid_email"], 1)

    def test_plan_cli_formats_and_errors(self):
        base = [
            "plan",
            "templates/leads.csv",
            "templates/domains.csv",
            "--suppressions",
            "templates/suppressions.txt",
            "--as-of",
            "2026-12-16",
        ]
        result = self.run_cli(*base, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["summary"]["queued_leads"], 16)
        self.assertEqual(payload["as_of"], "2026-12-16")

        result = self.run_cli(*base, "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (EXAMPLES / "sample-queue.csv").read_text(encoding="utf-8"))

        result = self.run_cli(*base, "--min-tier", "A", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["queue"].__len__(), 5)

        result = self.run_cli(*base, "--format", "table")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("send.newco.example", result.stdout)

        result = self.run_cli(*base, "--days", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--days", result.stderr)

        result = self.run_cli("plan", "templates/leads.csv", "templates/domains.csv", "--as-of", "not-a-date")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--as-of", result.stderr)

    def test_unknown_config_key_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.json"
            config.write_text(json.dumps({"weights": {"industy": 99}}), encoding="utf-8")
            result = self.run_cli("icp", "templates/leads.csv", "--config", str(config))
            self.assertEqual(result.returncode, 2)
            self.assertIn("unknown key", result.stderr)

    def test_scaffold_copies_templates_and_respects_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "workspace"
            result = self.run_cli("scaffold", str(target))
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = {"leads.csv", "domains.csv", "icp-config.json", "suppressions.txt", "README.md"}
            self.assertEqual({path.name for path in target.iterdir()}, expected)
            self.assertIn("Next: python3 -m outboundops plan", result.stdout)

            result = self.run_cli("scaffold", str(target))
            self.assertEqual(result.returncode, 2)
            self.assertIn("already exists", result.stderr)

            (target / "notes.txt").write_text("keep", encoding="utf-8")
            result = self.run_cli("scaffold", str(target), "--force")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "notes.txt").is_file())

    def test_package_has_no_network_imports(self):
        for source in (ASSET_ROOT / "outboundops").glob("*.py"):
            text = source.read_text(encoding="utf-8")
            for forbidden in ("import urllib", "from urllib", "import requests", "import socket", "import http", "from http"):
                self.assertNotIn(forbidden, text, f"{source.name} imports network code: {forbidden}")


if __name__ == "__main__":
    unittest.main()
