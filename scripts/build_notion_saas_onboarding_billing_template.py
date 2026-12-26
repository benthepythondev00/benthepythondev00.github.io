#!/usr/bin/env python3
"""Build the free Notion template kit and public preview page for the
SaaS Onboarding & Billing Ops Pack (Gumroad /l/iaftw, $89 one-time).

Outputs:
  products/saas-onboarding-billing-ops-pack/notion/template/*
  products/saas-onboarding-billing-ops-pack/notion/{listing.json,status.json,README.md,notion-template.zip}
  notion-templates/saas-onboarding-billing-ops-pack/{index.html,style.css,rule.js,app.js,attrib.js,llms.txt,
      start-here.md,custom-agent-billing-review-watch.md,first-invoices-change-review-sample.csv,
      onboarding-invoice-queue-sample.csv,saas-onboarding-billing-notion-template.zip}

Usage:
  python3 scripts/build_notion_saas_onboarding_billing_template.py --dry-run
  python3 scripts/build_notion_saas_onboarding_billing_template.py --write
  python3 scripts/build_notion_saas_onboarding_billing_template.py --check
"""
from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import sys
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "saas-onboarding-billing-ops-pack"
PRODUCT_DIR = ROOT / "products" / SLUG
NOTION_DIR = PRODUCT_DIR / "notion"
PUBLIC_DIR = ROOT / "notion-templates" / SLUG
OSS_DIR = ROOT / "oss-saas-onboarding-billing-ops-pack"
OBS_SAMPLE_CSV = OSS_DIR / "examples" / "sample_observations.csv"
PACK_SCHEMA_CSV = OSS_DIR / "examples" / "pack_schema_sample.csv"
ONBOARDING_WORKSHEET_CSV = OSS_DIR / "examples" / "onboarding_worksheet.csv"
CONFIG_JSON = ROOT / "config" / f"{SLUG}.json"

ENGINE_PRODUCT_ID = "prd_3ac192472717461e"
GUMROAD_PRODUCT_ID = "7ulwvZyREkiKaJZPURVBHg=="
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/iaftw"
OSS_REPO_URL = "https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack"
CANONICAL = f"https://benthepythondev00.github.io/notion-templates/{SLUG}/"
SITE_ORIGIN = "https://benthepythondev00.github.io"
TODAY = "2026-12-24"
GTM_ID = "GTM-PQG7BMFT"

PACK_NAME = "SaaS Onboarding & Billing Ops Pack"
LISTING_TITLE = "SaaS onboarding and billing review for n8n (manual kit)"
TEMPLATE_NAME = "SaaS Onboarding & Billing Review Board"
REVIEW_DB_NAME = "First-Invoices Change Review"
QUEUE_DB_NAME = "Onboarding Invoice Queue"
AGENT_NAME = "Billing Review Watch"
AGENT_PAGE = "Custom Agent - Billing Review Watch.md"
ZIP_FILENAME = "saas-onboarding-billing-notion-template.zip"
REVIEW_CSV_NAME = "first-invoices-change-review-sample.csv"
QUEUE_CSV_NAME = "onboarding-invoice-queue-sample.csv"
PACK_PRICE_USD = 89
DEFAULT_THRESHOLD = Decimal("10")

TITLE = "Free Notion SaaS Onboarding & Billing Review Template"
META_DESC = (
    "Free Notion template for SaaS onboarding and billing review: flag 10% "
    "first-invoice shifts and separate open invoice checks by currency."
)

DIRECT_ANSWER = (
    "This is a free Notion workspace template for SaaS finance and RevOps teams "
    "reviewing onboarding invoices and first invoices paid. It pairs with the $89 "
    "SaaS onboarding and billing review for n8n manual kit on Gumroad. The kit "
    "ships two importable databases, five formulas, five views and one read-only "
    "Custom Agent instruction page. First-Invoices Change Review holds 18 synthetic "
    "cohort readings across five series and flags consecutive moves of 10% or more "
    "in either direction, including the tested Self-serve signups 1 example from "
    "100 to 120 invoices (+20%), flat at 120, then 90 (-25%). Onboarding Invoice "
    "Queue holds five fictional accounts and separates open Invoice Check balances "
    "by currency (EUR 1,180 and USD 4,200) while keeping Provisioning accounts out "
    "of the open queue. Synthetic sample data only. No live billing feed, Stripe "
    "connector, scraper, scheduled sync or Google Sheets integration is included."
)

SHORT_DESCRIPTION = (
    "Free Notion kit for SaaS billing review: flag 10% first-invoice changes and "
    "separate open onboarding invoices by currency with 5 formulas."
)

FULL_DESCRIPTION = (
    "A free Notion workspace template for B2B SaaS RevOps and billing teams that "
    "audit first-invoice-paid shifts and reconcile open onboarding invoices. It "
    f"pairs with the $89 {LISTING_TITLE} on Gumroad. The template includes two "
    "importable databases: First-Invoices Change Review (18 synthetic readings "
    "across 5 series with 3 formulas: Change (%), Review Status and Direction) "
    "and Onboarding Invoice Queue (5 fictional multi-currency accounts with 2 "
    "formulas: Review Amount and Queue Flag). Consecutive changes of 10% or more "
    "in either direction flag as material_change, matching the tested Self-serve "
    "signups 1 sequence (100 to 120 +20%, flat 120, then 90 -25%). Open Invoice "
    "Check rows group by 3-letter ISO currency code (EUR 1,180 and USD 4,200) so "
    "currencies are never summed together, and Provisioning accounts stay visible "
    "in their own view. Includes a read-only Custom Agent brief (Billing Review "
    "Watch) with strict guardrails. Synthetic sample data only; no live billing "
    "API, scraper, scheduled sync or connected Google Sheets integration is "
    f"included. Companion kit link: {GUMROAD_URL}."
)

TAGS = [
    "saas onboarding",
    "billing review",
    "invoice reconciliation",
    "revops",
    "saas operations",
    "first invoices paid",
    "Notion template",
]

CHANGE_PCT_FORMULA = (
    'if(!empty(prop("Previous Value")) and prop("Previous Value") > 0 and '
    '!empty(prop("Metric Value")) and prop("Metric Value") > 0, '
    'round(((prop("Metric Value") - prop("Previous Value")) / '
    'prop("Previous Value")) * 100, 2), "")'
)
REVIEW_STATUS_FORMULA = (
    'if(empty(prop("Previous Value")), "baseline", '
    'if(prop("Previous Value") <= 0 or empty(prop("Metric Value")) or '
    'prop("Metric Value") <= 0 or empty(prop("Threshold (%)")) or '
    'prop("Threshold (%)") <= 0, "needs_data_check", '
    'if(abs(prop("Change (%)")) >= prop("Threshold (%)"), '
    '"material_change", "within_threshold")))'
)
DIRECTION_FORMULA = (
    'if(prop("Review Status") == "baseline", "baseline", '
    'if(prop("Review Status") == "needs_data_check", "invalid_input", '
    'if(prop("Change (%)") > 0, "increase", '
    'if(prop("Change (%)") < 0, "decrease", "flat"))))'
)
REVIEW_AMOUNT_FORMULA = (
    'if(prop("Stage") == "Invoice Check", prop("Amount"), 0)'
)
QUEUE_FLAG_FORMULA = (
    'if(prop("Stage") == "Invoice Check", "invoice_check", '
    'if(prop("Stage") == "Provisioning", "provisioning_open", "reconciled"))'
)

REVIEW_PROPERTIES = [
    ("Observation Key", "Title", "Series ID and UTC snapshot date, unique per observation."),
    ("Series ID", "Text", "Stable cohort or record key used to group consecutive readings."),
    ("Entity Name", "Text", "Human-readable cohort or account group label."),
    ("Unit", "Select", "invoices, USD, EUR or another 3-letter ISO currency code."),
    ("Captured At", "Text", "Timezone-aware ISO 8601 UTC timestamp (YYYY-MM-DDTHH:MM:SSZ)."),
    ("Previous Value", "Number", "Prior reading in the same Series ID and Unit; blank for baseline rows."),
    ("Metric Value", "Number", "Current reading (> 0), such as first invoices paid or invoice total."),
    ("Threshold (%)", "Number", "Inclusive material-change cutoff in percent; defaults to 10."),
    ("Change (%)", "Formula", CHANGE_PCT_FORMULA),
    ("Review Status", "Formula", REVIEW_STATUS_FORMULA),
    ("Direction", "Formula", DIRECTION_FORMULA),
    ("Triage State", "Select", "To review, Retry checked, Resolved."),
    ("Owner", "Text", "Person or team inspecting payment retries or onboarding changes."),
    ("Notes", "Text", "Cohort window, retry check result or evidence note."),
]

QUEUE_PROPERTIES = [
    ("Invoice ID", "Title", "Unique onboarding invoice identifier (for example OB-1043)."),
    ("Account", "Text", "Customer or account name."),
    ("Amount", "Number", "Positive invoice amount in the row currency."),
    ("Currency", "Select", "3-letter ISO currency code (USD, EUR, GBP). Never mix across currencies."),
    ("Stage", "Select", "Invoice Check, Provisioning or Reconciled."),
    ("Expected Review", "Number", "Reference check column from the sample worksheet."),
    ("Review Amount", "Formula", REVIEW_AMOUNT_FORMULA),
    ("Queue Flag", "Formula", QUEUE_FLAG_FORMULA),
    ("Owner", "Text", "Billing or onboarding owner assigned to follow up."),
    ("Notes", "Text", "Payment retry status or reconciliation check note."),
]

VIEWS = [
    (
        "Material Changes (>=10%)",
        REVIEW_DB_NAME,
        "Review Status is material_change",
        "Captured At descending",
        "Every consecutive move at or above the 10% threshold in either direction.",
    ),
    (
        "Drops to Inspect",
        REVIEW_DB_NAME,
        "Review Status is material_change and Direction is decrease",
        "Change (%) ascending",
        "Largest drops in first invoices paid first, so payment retries are checked before changing onboarding.",
    ),
    (
        "All Cohort Readings",
        REVIEW_DB_NAME,
        "Grouped by Series ID",
        "Captured At ascending",
        "Full chronological audit trail per cohort and unit, including baselines and flat readings.",
    ),
    (
        "Open Invoice Checks by Currency",
        QUEUE_DB_NAME,
        "Stage is Invoice Check, grouped by Currency",
        "Amount descending",
        "Open invoice balances totaled per ISO currency (EUR 1,180 and USD 4,200 on the sample), never summed across currencies.",
    ),
    (
        "Provisioning Watch",
        QUEUE_DB_NAME,
        "Stage is Provisioning",
        "Amount descending",
        "Accounts still provisioning (such as OB-1042, USD 2,850) kept visible without inflating the open invoice queue.",
    ),
]

REVIEW_CSV_COLUMNS = [
    "Observation Key",
    "Series ID",
    "Entity Name",
    "Unit",
    "Captured At",
    "Previous Value",
    "Metric Value",
    "Threshold (%)",
    "Change (%)",
    "Review Status",
    "Direction",
    "Triage State",
    "Owner",
    "Notes",
]

QUEUE_CSV_COLUMNS = [
    "Invoice ID",
    "Account",
    "Amount",
    "Currency",
    "Stage",
    "Expected Review",
    "Review Amount",
    "Queue Flag",
    "Owner",
    "Notes",
]

FAQS = [
    (
        "What is this free Notion template?",
        "It is a free Notion workspace template paired with the $89 SaaS onboarding and billing review for n8n manual kit on Gumroad. It ships two importable databases (First-Invoices Change Review with 18 synthetic rows and Onboarding Invoice Queue with 5 fictional multi-currency accounts), five formulas, five views and a read-only Custom Agent instruction page.",
    ),
    (
        "How does the 10% first-invoices-paid change rule work?",
        "Each reading is compared with the previous reading in the same Series ID and Unit using round(((metric - previous) / previous) * 100, 2). Any move whose absolute change is 10% or greater flags as material_change in either direction. On the built-in Self-serve signups 1 example, 100 to 120 flags at +20.00%, 120 to 120 stays within_threshold at 0.00%, and 120 to 90 flags at -25.00%.",
    ),
    (
        "Why does Onboarding Invoice Queue group open totals by currency?",
        "Summing USD, EUR and GBP invoices into one blended number produces a meaningless open balance. The Open Invoice Checks by Currency view filters Stage to Invoice Check and groups by Currency, keeping EUR 1,180 (OB-1043) separate from USD 4,200 (OB-1047), while OB-1042 (USD 2,850) stays in Provisioning.",
    ),
    (
        "Does this template connect to Stripe, Paddle, n8n or Google Sheets automatically?",
        "No. It works from the included synthetic sample rows and your own authorized CSV exports. Neither this free Notion kit nor the $89 manual kit includes a live billing feed, scraper, downloader, scheduled sync or connected Google Sheets integration.",
    ),
    (
        "What does the $89 Gumroad kit add on top of this free Notion template?",
        "The $89 one-time manual kit at https://benthepythondev.gumroad.com/l/iaftw adds the 450-row synthetic observation CSV, an inactive 3-node n8n workflow with four built-in observations that run without credentials, an expected flags CSV, a time-budget spreadsheet calculator and a setup guide. The free MIT billingops CLI is also available on GitHub for local CSV and JSON checks.",
    ),
    (
        "Do I need a paid Notion plan to import and use the template?",
        "No paid Notion plan is required to import the Markdown and CSV files, use the two databases, apply the five formulas or create the five views. Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.",
    ),
    (
        "Is the Notion Marketplace listing live yet?",
        "The Notion Marketplace listing is staged and waiting on creator account login before submission, so the zip on this page contains the exact tested files ready to import via Notion Settings -> Import -> Markdown & CSV. The companion $89 pack is live on Gumroad.",
    ),
    (
        "What should a team check before changing onboarding after a flagged drop?",
        "Compare equal trial cohorts over the same payment window and inspect payment retries, card failures and invoice timing before altering onboarding steps. The Custom Agent brief keeps all suggested follow-ups as read-only drafts for a human reviewer.",
    ),
]


def format_decimal(value: Decimal) -> str:
    normalized = value.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        return "0"
    return text


def evaluate_change(
    previous_value: Decimal | None,
    metric_value: Decimal,
    threshold: Decimal = DEFAULT_THRESHOLD,
) -> dict[str, str]:
    if previous_value is None:
        return {
            "change_pct": "",
            "review_status": "baseline",
            "direction": "baseline",
        }
    if previous_value <= 0 or metric_value <= 0 or threshold <= 0:
        return {
            "change_pct": "",
            "review_status": "needs_data_check",
            "direction": "invalid_input",
        }
    pct = ((metric_value - previous_value) / previous_value * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    status = "material_change" if abs(pct) >= threshold else "within_threshold"
    if pct > 0:
        direction = "increase"
    elif pct < 0:
        direction = "decrease"
    else:
        direction = "flat"
    return {
        "change_pct": format_decimal(pct),
        "review_status": status,
        "direction": direction,
    }


def evaluate_invoice(stage: str, amount: Decimal) -> dict[str, str]:
    if stage == "Invoice Check":
        return {"review_amount": format_decimal(amount), "queue_flag": "invoice_check"}
    if stage == "Provisioning":
        return {"review_amount": "0", "queue_flag": "provisioning_open"}
    return {"review_amount": "0", "queue_flag": "reconciled"}


def load_review_rows() -> list[dict[str, str]]:
    """Build the 18-row change-review database seed directly from OSS examples."""
    raw: list[dict[str, str]] = []
    with OBS_SAMPLE_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            raw.append(
                {
                    "id": row["id"].strip(),
                    "entity_name": row["entity_name"].strip(),
                    "metric_value": row["metric_value"].strip(),
                    "unit": row["unit"].strip(),
                    "captured_at": row["captured_at"].strip(),
                }
            )
    with PACK_SCHEMA_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            raw.append(
                {
                    "id": row["id"].strip(),
                    "entity_name": row["entity_name"].strip(),
                    "metric_value": row["metric_value"].strip(),
                    "unit": row["currency"].strip().upper(),
                    "captured_at": row["captured_at"].strip(),
                }
            )

    grouped: dict[tuple[str, str], list[dict[str, str]]] = {}
    order_keys: list[tuple[str, str]] = []
    for item in raw:
        key = (item["id"], item["unit"])
        if key not in grouped:
            grouped[key] = []
            order_keys.append(key)
        grouped[key].append(item)

    rows: list[dict[str, str]] = []
    for key in order_keys:
        series_items = sorted(grouped[key], key=lambda r: r["captured_at"])
        prev: Decimal | None = None
        for item in series_items:
            curr = Decimal(item["metric_value"])
            res = evaluate_change(prev, curr, DEFAULT_THRESHOLD)
            date_part = item["captured_at"][:10]
            note = (
                "Baseline reading for cohort."
                if res["review_status"] == "baseline"
                else (
                    "Inspect payment retries and cohort window before changing onboarding."
                    if res["review_status"] == "material_change"
                    else "Within 10% inclusive threshold."
                )
            )
            triage = (
                "To review"
                if res["review_status"] == "material_change"
                else "Resolved"
            )
            rows.append(
                {
                    "Observation Key": f"{item['id']} @ {date_part}",
                    "Series ID": item["id"],
                    "Entity Name": item["entity_name"],
                    "Unit": item["unit"],
                    "Captured At": item["captured_at"],
                    "Previous Value": "" if prev is None else format_decimal(prev),
                    "Metric Value": format_decimal(curr),
                    "Threshold (%)": format_decimal(DEFAULT_THRESHOLD),
                    "Change (%)": res["change_pct"],
                    "Review Status": res["review_status"],
                    "Direction": res["direction"],
                    "Triage State": triage,
                    "Owner": "RevOps",
                    "Notes": note,
                }
            )
            prev = curr
    return rows


def load_queue_rows() -> list[dict[str, str]]:
    """Build the 5-row onboarding invoice queue directly from the canonical worksheet."""
    rows: list[dict[str, str]] = []
    with ONBOARDING_WORKSHEET_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            inv_id = row["id"].strip()
            account = row["account"].strip()
            amount = Decimal(row["amount"].strip())
            currency = row["currency"].strip().upper()
            stage = row["stage"].strip()
            expected = Decimal(row["expected_review"].strip())
            res = evaluate_invoice(stage, amount)
            note = (
                "Open invoice check; verify payment capture in row currency."
                if stage == "Invoice Check"
                else (
                    "Account still provisioning; keep outside open invoice total."
                    if stage == "Provisioning"
                    else "First invoice paid and reconciled."
                )
            )
            rows.append(
                {
                    "Invoice ID": inv_id,
                    "Account": account,
                    "Amount": format_decimal(amount),
                    "Currency": currency,
                    "Stage": stage,
                    "Expected Review": format_decimal(expected),
                    "Review Amount": res["review_amount"],
                    "Queue Flag": res["queue_flag"],
                    "Owner": "Billing Ops",
                    "Notes": note,
                }
            )
    return rows


def review_counts(rows: list[dict[str, str]]) -> dict[str, int]:
    counts = {
        "rows": len(rows),
        "series": len({(r["Series ID"], r["Unit"]) for r in rows}),
        "baseline": 0,
        "material_change": 0,
        "within_threshold": 0,
        "increase": 0,
        "decrease": 0,
        "flat": 0,
    }
    for r in rows:
        st = r["Review Status"]
        if st in counts:
            counts[st] += 1
        if st == "material_change":
            counts[r["Direction"]] += 1
    return counts


def queue_summary(rows: list[dict[str, str]]) -> dict[str, object]:
    stages = {"Invoice Check": 0, "Provisioning": 0, "Reconciled": 0}
    open_by_currency: dict[str, Decimal] = {}
    provisioning_by_currency: dict[str, Decimal] = {}
    for r in rows:
        stages[r["Stage"]] += 1
        amt = Decimal(r["Amount"])
        cur = r["Currency"]
        if r["Stage"] == "Invoice Check":
            open_by_currency[cur] = open_by_currency.get(cur, Decimal("0")) + amt
        elif r["Stage"] == "Provisioning":
            provisioning_by_currency[cur] = provisioning_by_currency.get(cur, Decimal("0")) + amt
    return {
        "rows": len(rows),
        "stages": stages,
        "open_by_currency": {k: format_decimal(v) for k, v in sorted(open_by_currency.items())},
        "provisioning_by_currency": {
            k: format_decimal(v) for k, v in sorted(provisioning_by_currency.items())
        },
    }


def render_csv(columns: list[str], rows: list[dict[str, str]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row[c] for c in columns})
    return buf.getvalue()


def deterministic_zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(filename=name, date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    return buf.getvalue()


def render_start_here(r_counts: dict[str, int], q_sum: dict[str, object]) -> str:
    rev_props = "\n".join(f"| {n} | {t} | {d} |" for n, t, d in REVIEW_PROPERTIES)
    q_props = "\n".join(f"| {n} | {t} | {d} |" for n, t, d in QUEUE_PROPERTIES)
    views_md = "\n".join(f"| {v} | {db} | {flt} | {srt} | {p} |" for v, db, flt, srt, p in VIEWS)
    return f"""# {TEMPLATE_NAME}

> Free Notion workspace template for SaaS finance and RevOps teams. Companion to the {LISTING_TITLE} on Gumroad (${PACK_PRICE_USD} one-time).

## What this template includes
- **Database 1: {REVIEW_DB_NAME}** seeded with {r_counts['rows']} synthetic cohort observations across {r_counts['series']} series ({r_counts['baseline']} baselines, {r_counts['material_change']} `material_change` flags: {r_counts['increase']} increases and {r_counts['decrease']} decreases, plus {r_counts['within_threshold']} `within_threshold` rows).
- **Database 2: {QUEUE_DB_NAME}** seeded with {q_sum['rows']} fictional multi-currency onboarding invoices ({q_sum['stages']['Invoice Check']} `Invoice Check`, {q_sum['stages']['Provisioning']} `Provisioning`, {q_sum['stages']['Reconciled']} `Reconciled`; open invoice checks separated as EUR 1,180 and USD 4,200).
- Five live Notion Formula 2.0 properties across both databases and setup steps for five operational views.
- One companion page, **{AGENT_PAGE}**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the four files from `{ZIP_FILENAME}`: `Start Here.md`, `{AGENT_PAGE}`, `{REVIEW_DB_NAME}.csv` and `{QUEUE_DB_NAME}.csv`.
2. Drag both imported databases into this standalone page so your workspace stays self-contained.
3. Confirm the property types listed in the two tables below. Both CSV files ship with pre-computed columns so your filtered views work immediately.
4. Convert the five computed columns into live Formula properties (`Change (%)`, `Review Status`, `Direction` on `{REVIEW_DB_NAME}`; `Review Amount`, `Queue Flag` on `{QUEUE_DB_NAME}`) and paste the expressions from the Formulas section below.
5. Add the five views from the Views table below, paying special attention to grouping **Open Invoice Checks by Currency** by `Currency` so EUR and USD are never summed together.
6. Optional: open `{AGENT_PAGE}` and paste the Instructions block into a Notion Custom Agent connected to this page and both databases.

## Formulas (Notion Formula 2.0)
Paste these expressions into live Notion Formula properties:

```
# Database 1: {REVIEW_DB_NAME}
Change (%) = {CHANGE_PCT_FORMULA}
Review Status = {REVIEW_STATUS_FORMULA}
Direction = {DIRECTION_FORMULA}

# Database 2: {QUEUE_DB_NAME}
Review Amount = {REVIEW_AMOUNT_FORMULA}
Queue Flag = {QUEUE_FLAG_FORMULA}
```

## Views
| View | Database | Filter / Grouping | Sort | Purpose |
| --- | --- | --- | --- | --- |
{views_md}

## Properties: {REVIEW_DB_NAME}
| Property | Type | Notes |
| --- | --- | --- |
{rev_props}

## Properties: {QUEUE_DB_NAME}
| Property | Type | Notes |
| --- | --- | --- |
{q_props}

## Built-in tested examples

### 1. First-invoices-paid change review (`self-serve-signups-1`, threshold 10% inclusive)
| Captured At | Previous | Metric Value | Change (%) | Review Status | Direction |
| --- | --- | --- | --- | --- | --- |
| 2026-12-01T09:00:00Z | - | 100 | - | baseline | baseline |
| 2026-12-02T09:00:00Z | 100 | 120 | 20 | material_change | increase |
| 2026-12-03T09:00:00Z | 120 | 120 | 0 | within_threshold | flat |
| 2026-12-04T09:00:00Z | 120 | 90 | -25 | material_change | decrease |

Notice the inclusive boundary on `partner-reseller-1`: moving from 50 to 55 invoices (+10%) flags as `material_change` because `abs(10) >= 10`.

### 2. Multi-currency onboarding invoice queue (`OB-1041` to `OB-1047`)
| Invoice ID | Account | Amount | Currency | Stage | Review Amount | Queue Flag |
| --- | --- | --- | --- | --- | --- | --- |
| OB-1041 | Northstar Cloud Analytics | 1490 | USD | Reconciled | 0 | reconciled |
| OB-1042 | Kestrel Logistics Software | 2850 | USD | Provisioning | 0 | provisioning_open |
| OB-1043 | Rheinwerk Data GmbH | 1180 | EUR | Invoice Check | 1180 | invoice_check |
| OB-1044 | Bramwell FinOps Ltd | 940 | GBP | Reconciled | 0 | reconciled |
| OB-1047 | Cinder Robotics Corp | 4200 | USD | Invoice Check | 4200 | invoice_check |

Open invoice checks total **EUR 1,180** and **USD 4,200** separately. `OB-1042` stays in `Provisioning` (`USD 2,850`) rather than inflating the open invoice queue.

## Use your own authorized export
- For change review, export consecutive readings with columns `id, entity_name, metric_value, unit, captured_at` (or `currency` as a 3-letter ISO code). Keep equal trial cohorts and the same payment window before comparing periods.
- For invoice reconciliation, keep one unique `Invoice ID` per row and always group open totals by 3-letter ISO currency code.
- Inspect payment retries and failed card attempts before modifying onboarding flows after a flagged decrease.

## Limits and disclosure
- All 18 change-review rows and 5 invoice rows are synthetic and fictional.
- No live billing feed, Stripe/Paddle connector, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.
- Designed with AI assistance and verified in code against `billingops.py`.

## Attribution and full pack
Need the 450-row synthetic observation CSV, the inactive 3-node n8n workflow with four built-in test rows, expected flags CSV, time-budget spreadsheet calculator and setup guide? View the ${PACK_PRICE_USD} one-time companion kit: [{LISTING_TITLE} on Gumroad]({GUMROAD_URL})

Template version 1.0, checked {TODAY}.
"""


def render_agent_page() -> str:
    return f"""# {AGENT_NAME}

Use this page as the instruction source for a Notion Custom Agent connected to **{REVIEW_DB_NAME}** and **{QUEUE_DB_NAME}**. Create the agent in Notion, connect this workspace page and both databases, then paste the Instructions section below into the agent instructions field.

## Instructions for the Notion Custom Agent
You are {AGENT_NAME}, a read-only billing review assistant for the {REVIEW_DB_NAME} and {QUEUE_DB_NAME} databases on this page.

### Scope
- Read only `{REVIEW_DB_NAME}`, `{QUEUE_DB_NAME}` and the pages in this template.
- Do not browse the web, call Stripe, Paddle, n8n, Google Sheets or external billing APIs, or pull outside metrics unless a person explicitly connects them and asks.
- Never invent an observation, series ID, invoice ID, account name, amount, currency, timestamp, percent change or status.

### Daily review steps
1. Read every row in `{REVIEW_DB_NAME}`. Re-check the rule on every row you report: `change_percent = round(((metric - previous) / previous) * 100, 2)`. A blank `Previous Value` is `baseline`; non-positive values are `needs_data_check`; `abs(change_percent) >= threshold` (default 10%, inclusive) is `material_change`; smaller moves are `within_threshold`.
2. Report counts for baselines, material changes (increases and decreases separately) and within-threshold readings.
3. List every `material_change` row sorted by `Change (%)` ascending (largest drops first), showing Series ID, Unit, Captured At, Previous Value, Metric Value, Change (%) and a draft next step reminding the reviewer to check payment retries and equal cohort windows.
4. Read every row in `{QUEUE_DB_NAME}`. Compute `Review Amount = Amount` only when `Stage == "Invoice Check"`, otherwise `0`.
5. Group open `Invoice Check` totals strictly by 3-letter ISO `Currency` code. Never add USD, EUR and GBP into one combined sum.
6. List `Provisioning` accounts separately in a Provisioning Watch table so they stay visible without inflating open invoice totals.

### Output format
Return four short sections: `Summary` (change-review counts plus open invoice totals separated by currency), `Material changes to inspect` (markdown table), `Open invoice checks by currency` (markdown table grouped by currency) and `Provisioning watch` (markdown table). Add `Needs data check` only if invalid rows exist. Label every suggested follow-up as a draft for a human.

### Guardrails
- Read-only by default. Never edit statuses, amounts, owners or notes, and never send emails, Slack messages or customer notices without explicit human approval.
- Never sum amounts across different currencies.
- Remind the team to compare equal trial cohorts and inspect payment retries before changing onboarding flows.
- Never claim the data is live or scraped. State clearly that it comes from the workspace databases (synthetic in the template seed, or the user's own authorized CSV export after replacement).

### Tested example (built-in fixtures)
- On the 4-row `self-serve-signups-1` sequence (100, 120, 120, 90 invoices at 10% threshold): 1 baseline, 2 `material_change` flags (`2026-12-02T09:00:00Z` 100 -> 120, +20.00%, increase; `2026-12-04T09:00:00Z` 120 -> 90, -25.00%, decrease), and 1 `within_threshold` (`2026-12-03T09:00:00Z` 120 -> 120, 0.00%, flat).
- On the 5-row `{QUEUE_DB_NAME}` sample (`OB-1041` to `OB-1047`): 2 `Invoice Check` rows totaling **EUR 1,180** (`OB-1043`, Rheinwerk Data GmbH) and **USD 4,200** (`OB-1047`, Cinder Robotics Corp), 1 `Provisioning` row (`OB-1042`, Kestrel Logistics Software, USD 2,850) and 2 `Reconciled` rows (`OB-1041` USD 1,490 and `OB-1044` GBP 940).

## Sample prompts
- Run the daily SaaS billing review across both databases.
- Which cohorts dropped by 10% or more on first invoices paid, and what retry checks should we draft?
- Summarize open onboarding invoice checks by currency without mixing EUR and USD.

## Limits
- Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.
- Works only on rows stored in these two Notion databases; no live billing provider integration is included.
"""


def render_listing(r_counts: dict[str, int], q_sum: dict[str, object]) -> dict[str, object]:
    return {
        "destination": "Notion Marketplace (Templates and Community AI Agents)",
        "creatorProfile": "https://app.notion.com/profile",
        "creatorDashboard": "https://app.notion.com/profile/templates",
        "updatedAt": TODAY,
        "product": {
            "source": "factory_bundles",
            "slug": SLUG,
            "engineProductId": ENGINE_PRODUCT_ID,
            "name": LISTING_TITLE,
            "packName": PACK_NAME,
            "priceUsd": PACK_PRICE_USD,
            "checkoutUrl": GUMROAD_URL,
            "gumroadPermalink": "iaftw",
            "gumroadProductId": GUMROAD_PRODUCT_ID,
            "liveAsset": GUMROAD_URL,
            "ossStarterUrl": OSS_REPO_URL,
        },
        "submission": {
            "status": "staged",
            "type": "free",
            "templateName": TEMPLATE_NAME,
            "templateSiteUrl": None,
            "marketplaceUrl": None,
            "category": "Work",
            "categoryCandidate": "Operations",
            "language": "en-US",
            "priceUsd": 0,
            "sellWith": None,
            "thirdPartyPaymentSupported": True,
            "accessLocking": "Open",
            "emailRequirement": "None",
            "shortDescription": SHORT_DESCRIPTION,
            "fullDescription": FULL_DESCRIPTION,
            "tags": TAGS,
            "screenshots": [],
            "screenshotPlan": [
                "Published template home with Start Here instructions and clean attribution block (desktop 1920x1200 and mobile 1125x2436).",
                "First-Invoices Change Review database showing Material Changes (>=10%) view with Change (%) and Direction columns.",
                "Onboarding Invoice Queue showing Open Invoice Checks by Currency view with EUR 1,180 and USD 4,200 separated.",
                "Custom Agent - Billing Review Watch instruction page with guardrails and tested fixture output.",
            ],
            "attributionUrl": GUMROAD_URL,
            "attributionPlacement": "One clean link in the Start Here attribution section and visible links to the exact offer on the public preview page.",
        },
        "template": {
            "name": TEMPLATE_NAME,
            "pageType": "standalone page",
            "databases": [
                {
                    "name": REVIEW_DB_NAME,
                    "sampleRows": r_counts["rows"],
                    "seriesCount": r_counts["series"],
                    "counts": r_counts,
                    "sampleSource": "oss-saas-onboarding-billing-ops-pack/examples/sample_observations.csv + pack_schema_sample.csv",
                    "columns": REVIEW_CSV_COLUMNS,
                },
                {
                    "name": QUEUE_DB_NAME,
                    "sampleRows": q_sum["rows"],
                    "summary": q_sum,
                    "sampleSource": "oss-saas-onboarding-billing-ops-pack/examples/onboarding_worksheet.csv",
                    "columns": QUEUE_CSV_COLUMNS,
                },
            ],
            "formulas": {
                "Change (%)": CHANGE_PCT_FORMULA,
                "Review Status": REVIEW_STATUS_FORMULA,
                "Direction": DIRECTION_FORMULA,
                "Review Amount": REVIEW_AMOUNT_FORMULA,
                "Queue Flag": QUEUE_FLAG_FORMULA,
            },
            "views": [
                {
                    "name": v,
                    "database": db,
                    "filter": flt,
                    "sort": srt,
                    "purpose": p,
                }
                for v, db, flt, srt, p in VIEWS
            ],
            "agent": {
                "name": AGENT_NAME,
                "page": AGENT_PAGE,
                "readOnly": True,
            },
            "downloadZip": f"{CANONICAL}{ZIP_FILENAME}",
        },
        "premise": {
            "checkedOn": TODAY,
            "duplicateCheck": {
                "method": "Live Notion template search __NEXT_DATA__ read on 2026-12-24 for templates, agents, skills and creators",
                "queries": {
                    "benthepythondev": {"templates": 0, "agents": 0, "skills": 0, "creators": 0},
                    "saas onboarding billing review": {"templates": 6, "agents": 0, "skills": 0, "matching": 0},
                    "saas onboarding billing": {"templates": 13, "agents": 0, "skills": 0, "matching": 0},
                    "saas billing reconciliation": {"templates": 0, "agents": 0, "skills": 0, "matching": 0},
                    "saas onboarding invoice": {"templates": 19, "agents": 0, "skills": 0, "matching": 0},
                    "first invoices paid": {"templates": 309, "agents": 1, "skills": 2, "matching": 0},
                    "saas onboarding": {"templates": 115, "agents": 0, "skills": 0, "matching": 0},
                    "billing reconciliation": {"templates": 39, "agents": 0, "skills": 0, "matching": 0},
                    "n8n saas": {"templates": 3, "agents": 0, "skills": 0, "matching": 0},
                    "invoice reconciliation": {"templates": 95, "agents": 0, "skills": 1, "matching": 0},
                },
                "result": "No existing Notion template, agent or creator profile under benthepythondev. Zero templates exist for 'saas billing reconciliation', and none of the 13 results for 'saas onboarding billing' implements the 10% inclusive first-invoices-paid change-review rule plus currency-separated onboarding invoice reconciliation and a read-only Custom Agent brief.",
            },
            "newListing": True,
        },
        "rulesChecked": [
            "https://www.notion.com/help/selling-on-marketplace",
            "https://www.notion.com/help/template-gallery-guidelines-and-terms",
            "https://www.notion.com/help/import-data-into-notion",
            "https://www.notion.com/help/duplicate-public-pages",
            "https://www.notion.com/help/formula-syntax",
        ],
        "rightsAndCompliance": {
            "originalContent": True,
            "rights": "Synthetic sample rows and original template instructions derived from our own $89 manual kit and MIT billingops starter; no third-party brand, logo, screenshot or copied template content.",
            "spamFree": True,
            "standalonePage": True,
            "clearInstructions": True,
            "limitationsDisclosed": True,
            "aiAssisted": True,
        },
        "blocker": {
            "reason": "Notion Marketplace publish and creator-dashboard submission require a signed-in Notion account; no Notion token, cookie session or saved browser profile exists in the engine.",
            "owner": "Ben",
            "needsBenStep": "Log in to Notion once (cookies session web_notion_com)",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def render_status(r_counts: dict[str, int], q_sum: dict[str, object]) -> dict[str, object]:
    return {
        "product": SLUG,
        "source": "factory_bundles",
        "engineProductId": ENGINE_PRODUCT_ID,
        "destination": "Notion Marketplace Templates & Community AI Agents",
        "updatedAt": TODAY,
        "lifecycle": {
            "staged": {
                "status": True,
                "path": f"products/{SLUG}/notion/",
                "publicPreview": CANONICAL,
                "verifiedBy": "tests/test_notion_saas_onboarding_billing_template.py",
            },
            "submitted": {
                "status": False,
                "submittedAt": None,
                "destinationTemplateId": None,
                "note": "No upload, post, signup or outreach was performed. Submission needs a signed-in Notion account in the engine live browser (session web_notion_com).",
            },
            "verified_public": {
                "status": False,
                "verifiedAt": None,
                "publicBuyerUrl": None,
                "note": "Only a public https://www.notion.com/templates/<slug> page for this exact template counts as live. Direct GitHub Pages preview is staged distribution, not a live Notion Marketplace listing.",
            },
        },
        "outcomes": {
            "referral": {
                "count": 0,
                "sourceParam": "utm_source=notion_template_kit",
            },
            "first_use": {
                "count": 0,
                "definition": "Notion template duplications (public marketplaceListing.installation_count) plus direct kit downloads; record separately once live.",
            },
            "paid": {
                "count": 0,
                "currency": "USD",
                "grossRevenue": 0,
            },
        },
        "eligibility": {
            "fit": True,
            "fitReason": "The live $89 Gumroad listing explicitly names a review worksheet for spreadsheets or Notion. This free kit provides two importable Notion databases, five Formula 2.0 properties, five views and a read-only Custom Agent brief, eligible for passive free discovery with no Stripe onboarding.",
            "platformLimits": "Free listing, standalone page, clear instructions, no spam, third-party companion link supported cleanly; paid direct checkout needs waitlist and Stripe onboarding, which this free kit deliberately avoids.",
            "duplicateListing": "No matching template, agent or creator profile on Notion Marketplace search (2026-12-24); see listing.json premise.",
            "approvalsPauses": "Notion Marketplace review and Ben's Notion login are external; no account, token or listing was created in this job.",
        },
        "verified": {
            "liveGumroad": {
                "url": GUMROAD_URL,
                "productId": GUMROAD_PRODUCT_ID,
                "title": LISTING_TITLE,
                "priceUsd": PACK_PRICE_USD,
                "published": True,
                "salesCount": 0,
                "checkedOn": TODAY,
            },
            "billingopsParity": {
                "cli": "oss-saas-onboarding-billing-ops-pack/billingops.py",
                "reviewCounts": r_counts,
                "queueSummary": q_sum,
            },
        },
        "blocker": {
            "reason": "Notion login is not held by the engine; publish and submission need Ben's Notion account.",
            "owner": "Ben",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def render_readme(r_counts: dict[str, int], q_sum: dict[str, object]) -> str:
    return f"""# Notion Marketplace package: {PACK_NAME}

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `{ENGINE_PRODUCT_ID}`, target asset `{SLUG}`, live checkout {GUMROAD_URL}).

## Why this package exists
The live ${PACK_PRICE_USD} Gumroad listing ({LISTING_TITLE}) includes a review worksheet for spreadsheets or Notion, but no standalone, import-ready Notion database kit, Formula 2.0 setup or Community AI Agent brief existed for Notion Marketplace discovery. This package ships a complete free two-database Notion template kit, a read-only Custom Agent brief and an indexable public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property tables, 5 Formula 2.0 expressions, 5 view definitions, tested fixtures, limits and one clean attribution link.
- `template/{REVIEW_DB_NAME}.csv`: {r_counts['rows']} synthetic cohort observations across {r_counts['series']} series ({r_counts['baseline']} baselines, {r_counts['material_change']} `material_change` flags: {r_counts['increase']} increases, {r_counts['decrease']} decreases; {r_counts['within_threshold']} `within_threshold`).
- `template/{QUEUE_DB_NAME}.csv`: {q_sum['rows']} fictional multi-currency onboarding invoices (open invoice checks separated as EUR 1,180 and USD 4,200; OB-1042 USD 2,850 in Provisioning).
- `template/{AGENT_PAGE}`: read-only Notion Custom Agent brief covering both databases.
- `notion-template.zip`: deterministic ZIP of the four import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: complete Notion creator dashboard submission fields and live duplicate-check evidence.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
{CANONICAL}
Files are published there on merge (GitHub Pages).

## Verified facts ({TODAY})
- Live Gumroad listing read through the Gumroad API: `{LISTING_TITLE}`, ${PACK_PRICE_USD} one-time (8900 cents USD), published true, 0 sales, URL `{GUMROAD_URL}`.
- Verified 100% parity against `oss-saas-onboarding-billing-ops-pack/billingops.py` (`review` and `reconcile`) on all {r_counts['rows']} change-review rows and all {q_sum['rows']} onboarding invoice rows, including the inclusive 10% threshold boundary (`partner-reseller-1`: 50 -> 55 = +10.00% `material_change`).
- Live Notion Marketplace search (`__NEXT_DATA__`) confirmed 0 templates/agents/creators under `benthepythondev` and 0 templates for `saas billing reconciliation`.

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `{TEMPLATE_NAME}`, import the four files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, convert the 5 formula columns and add the 5 views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, en-US, Work / Operations, tags, descriptions and screenshots captured from the published page).
5. Read back the public `https://www.notion.com/templates/<slug>` URL, confirm HTTP 200 and visible attribution link to `{GUMROAD_URL}`, then call the engine `record_route` callback with that URL.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one `needs_ben` cookie step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, `publicBuyerUrl`: null.
- Referral: 0. First use: 0 measured before live. Paid conversion: 0 (Gumroad listing live at ${PACK_PRICE_USD}).
"""


def render_llms(r_counts: dict[str, int], q_sum: dict[str, object]) -> str:
    return f"""# {TITLE}

> Free Notion workspace template for B2B SaaS RevOps and billing teams: flags consecutive first-invoice-paid changes of 10% or more and separates open onboarding invoice checks by ISO currency. Pairs with the ${PACK_PRICE_USD} {LISTING_TITLE} on Gumroad.

Canonical URL: {CANONICAL}
Companion pack: {GUMROAD_URL} (${PACK_PRICE_USD} one-time)
OSS CLI starter: {OSS_REPO_URL} (MIT, Python 3.9+ stdlib only)
Checked: {TODAY}

## What it does
- Database 1: {REVIEW_DB_NAME}, seeded with {r_counts['rows']} synthetic readings across {r_counts['series']} series ({r_counts['baseline']} baselines, {r_counts['material_change']} material_change flags, {r_counts['within_threshold']} within_threshold).
- Database 2: {QUEUE_DB_NAME}, seeded with {q_sum['rows']} fictional multi-currency accounts (open Invoice Check totals: EUR 1,180 and USD 4,200; Provisioning: USD 2,850; Reconciled: USD 1,490 and GBP 940).
- Five Notion Formula 2.0 properties: Change (%), Review Status, Direction, Review Amount and Queue Flag.
- Five views: Material Changes (>=10%), Drops to Inspect, All Cohort Readings, Open Invoice Checks by Currency and Provisioning Watch.
- One read-only Custom Agent brief: {AGENT_PAGE}.
- Tested change-review example (`self-serve-signups-1`, unit `invoices`, 10% inclusive threshold): 100 -> 120 (+20.00%, material_change, increase), 120 -> 120 (0.00%, within_threshold, flat), 120 -> 90 (-25.00%, material_change, decrease).

## Files
- [Start Here]({CANONICAL}start-here.md): setup steps, properties, 5 Notion formulas, 5 views, tested rows and limits.
- [First-Invoices Change Review CSV]({CANONICAL}{REVIEW_CSV_NAME}): {r_counts['rows']} synthetic cohort observations with computed columns.
- [Onboarding Invoice Queue CSV]({CANONICAL}{QUEUE_CSV_NAME}): {q_sum['rows']} fictional multi-currency onboarding invoices.
- [{AGENT_NAME}]({CANONICAL}custom-agent-billing-review-watch.md): read-only Notion Custom Agent instructions.
- [Notion template zip]({CANONICAL}{ZIP_FILENAME}): four-file import kit for Notion Settings -> Import -> Markdown & CSV.
- [Full ${PACK_PRICE_USD} pack on Gumroad]({GUMROAD_URL}): 450 synthetic observations, inactive 3-node n8n workflow with 4 built-in test rows, expected flags CSV, review worksheet, time-budget calculator and setup guide.

## Limits
Synthetic sample data only. No live billing feed, Stripe/Paddle connector, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Compare equal trial cohorts and check payment retries before changing onboarding flows. The Notion Marketplace listing is staged and is not yet live.
"""


STYLE_CSS = """/* Free Notion SaaS Onboarding & Billing Review Template: flat architectural ledger system */
:root {
  --paper: #f5f4ef;
  --surface: #ffffff;
  --surface-tint: #eceae1;
  --ink: #171715;
  --ink-muted: #4b4b45;
  --ink-subtle: #64645c;
  --rule: #171715;
  --rule-soft: #cfcdc2;
  --signal: #f5be2e;
  --signal-hover: #ffd14d;
  --code-bg: #141413;
  --code-ink: #ecebe4;
  --link: #124e38;
  --ok: #1b6345;
  --warn: #9a4a12;
  --danger: #8a1c1c;
  --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'Public Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --max-w: 1180px;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font-body); font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased; }
::selection { background: var(--signal); color: var(--ink); }
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.skip-link { position: absolute; left: -9999px; top: 0; background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 100; }
.skip-link:focus { left: 12px; top: 12px; }
.wrap { max-width: var(--max-w); margin: 0 auto; padding: 0 24px; }
.site-header { border-bottom: 2px solid var(--rule); background: var(--paper); }
.header-inner { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 68px; flex-wrap: wrap; padding-top: 10px; padding-bottom: 10px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 1.12rem; }
.brand-mark { display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--ink); color: var(--signal); font-size: 0.84rem; letter-spacing: 0.04em; }
.site-nav { display: flex; gap: 20px; flex-wrap: wrap; align-items: center; }
.site-nav a { color: var(--ink); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 6px 2px; }
.site-nav a:hover { text-decoration: underline; }
.nav-cta { display: inline-flex; align-items: center; justify-content: center; background: var(--ink); color: var(--surface); text-decoration: none; font-weight: 600; font-size: 0.9rem; padding: 10px 16px; min-height: 44px; }
.nav-cta:hover { background: #2c2c28; }
.crumb { margin: 22px 0 0; font-size: 0.9rem; color: var(--ink-muted); }
.crumb a { color: var(--ink-muted); }
.hero { padding: 40px 0 36px; border-bottom: 2px solid var(--rule); }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr); gap: 36px; align-items: start; }
.hero-grid > *, .two-col > *, .rule-grid > * { min-width: 0; }
h1, h2, h3 { font-family: var(--font-display); letter-spacing: -0.025em; line-height: 1.08; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.05rem, 1.35rem + 2.5vw, 3.2rem); font-weight: 700; }
h2 { font-size: clamp(1.5rem, 1.15rem + 1.05vw, 2.05rem); font-weight: 700; margin-bottom: 14px; }
h3 { font-size: 1.14rem; font-weight: 700; margin-bottom: 8px; }
.lede { font-size: 1.06rem; color: var(--ink-muted); max-width: 65ch; margin: 14px 0 24px; }
.answer-block { background: var(--surface); border: 2px solid var(--rule); padding: 18px 20px; margin: 20px 0 0; max-width: 68ch; }
.answer-block h2 { font-size: 1.12rem; margin: 0 0 8px; }
.answer-block p { margin: 0; color: var(--ink); }
.answer-src { margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }
.cta-row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.hero .cta-row { margin: 18px 0 0; }
.btn-primary { display: inline-flex; align-items: center; justify-content: center; background: var(--signal); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 1rem; padding: 12px 20px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease, transform 120ms ease; }
.btn-primary:hover { background: var(--signal-hover); }
.btn-primary:active { transform: translateY(1px); }
.btn-secondary { display: inline-flex; align-items: center; justify-content: center; background: var(--surface); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 600; font-size: 0.95rem; padding: 11px 18px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease; }
.btn-secondary:hover { background: var(--surface-tint); }
.spec-box { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.spec-box-head { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px; gap: 12px; }
.spec-price { font-family: var(--font-display); font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.spec-term { font-size: 0.9rem; color: var(--ink-muted); }
.spec-dl { margin: 0 0 18px; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.93rem; }
.spec-dl dt { color: var(--ink-subtle); font-weight: 500; }
.spec-dl dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.spec-note { font-size: 0.85rem; color: var(--ink-muted); margin: 12px 0 0; }
.proof-strip { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 2px solid var(--rule); background: var(--surface); }
.proof-cell { padding: 18px 20px; border-right: 1px solid var(--rule-soft); }
.proof-cell:last-child { border-right: none; }
.proof-val { display: block; font-family: var(--font-display); font-weight: 700; font-size: 1.42rem; font-variant-numeric: tabular-nums; line-height: 1.15; }
.proof-lbl { display: block; font-size: 0.88rem; color: var(--ink-muted); margin-top: 4px; }
.band { padding: 48px 0; border-bottom: 1px solid var(--rule-soft); }
.two-col { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.rule-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 28px; align-items: start; }
.panel-sheet { background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px; }
.panel-sheet p { margin: 0 0 12px; }
.panel-sheet p:last-child { margin-bottom: 0; }
.check-list { margin: 12px 0 0; padding-left: 20px; }
.check-list li { margin-bottom: 10px; overflow-wrap: anywhere; }
.table-wrap { overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }
table { width: 100%; border-collapse: collapse; font-size: 0.92rem; }
th, td { padding: 11px 13px; text-align: left; border-bottom: 1px solid var(--rule-soft); vertical-align: top; overflow-wrap: anywhere; }
thead th { background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 0.86rem; }
.ledger-table th, .ledger-table td { padding: 9px 9px; }
.ledger-table thead th { white-space: normal; overflow-wrap: normal; }
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
.num { font-family: var(--font-mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ledger-head { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }
.ledger-head h3 { margin: 0; }
.ledger-tag { font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }
.status-tag { display: inline-block; font-family: var(--font-mono); font-size: 0.8rem; font-weight: 600; padding: 3px 8px; border: 1.5px solid currentColor; background: var(--surface); white-space: nowrap; }
.status-material_change { color: var(--danger); }
.status-within_threshold { color: var(--ok); }
.status-baseline { color: var(--ink-muted); }
.status-invoice_check { color: var(--danger); }
.status-provisioning_open { color: var(--warn); }
.status-reconciled { color: var(--ok); }
.code-well { background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; overflow-x: auto; font-family: var(--font-mono); font-size: 0.78rem; line-height: 1.65; margin: 12px 0 16px; white-space: pre-wrap; overflow-wrap: anywhere; }
.code-well code { font-family: inherit; }
.source-line { font-size: 0.88rem; color: var(--ink-muted); margin: 14px 0 0; overflow-wrap: anywhere; }
.workbench { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.workbench h3 { margin: 0 0 8px; }
.workbench .hint { margin: 0 0 14px; font-size: 0.9rem; color: var(--ink-muted); }
.mode-tabs { display: flex; border: 2px solid var(--rule); margin-bottom: 16px; background: var(--paper); }
.mode-tab { flex: 1 1 0; min-height: 44px; padding: 8px 12px; border: none; border-right: 2px solid var(--rule); background: transparent; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 0.9rem; cursor: pointer; }
.mode-tab:last-child { border-right: none; }
.mode-tab[aria-selected="true"] { background: var(--signal); color: var(--ink); }
.mode-panel[hidden] { display: none; }
.check-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 12px; margin-bottom: 16px; }
.check-field label { display: block; font-size: 0.82rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }
.check-field input, .check-field select { width: 100%; min-height: 44px; padding: 8px 10px; border: 2px solid var(--rule); background: var(--paper); color: var(--ink); font-family: var(--font-mono); font-size: 0.92rem; }
.check-output { display: grid; gap: 8px; border-top: 2px solid var(--rule); padding-top: 14px; }
.check-output div { display: grid; grid-template-columns: 142px minmax(0, 1fr); gap: 10px; align-items: baseline; }
.check-output strong { display: block; font-family: var(--font-mono); font-size: 0.96rem; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.check-output span { display: block; font-size: 0.82rem; color: var(--ink-muted); }
.check-note { margin: 12px 0 0; font-size: 0.86rem; color: var(--ink-muted); }
.form-error { margin: 8px 0 0; color: var(--danger); font-size: 0.9rem; font-weight: 600; min-height: 1.4em; }
.fixture-list { display: grid; gap: 10px; }
.fixture-ticket { border: 2px solid var(--rule); background: var(--paper); padding: 11px 14px; }
.ticket-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.ticket-head strong { font-family: var(--font-display); font-size: 0.98rem; }
.ticket-spec { margin: 5px 0 0; font-size: 0.88rem; color: var(--ink-muted); }
.ticket-result { margin: 4px 0 0; font-family: var(--font-mono); font-size: 0.81rem; overflow-wrap: anywhere; }
.currency-strip { margin-top: 16px; border: 2px solid var(--rule); background: var(--surface-tint); }
.currency-strip h3 { margin: 0; padding: 10px 14px; font-size: 0.94rem; border-bottom: 2px solid var(--rule); }
.currency-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.currency-cell { padding: 12px 14px; border-right: 1px solid var(--rule-soft); }
.currency-cell:last-child { border-right: none; }
.currency-cell strong { display: block; font-family: var(--font-display); font-size: 1.05rem; font-variant-numeric: tabular-nums; }
.currency-cell span { display: block; font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); margin-top: 2px; }
.sub-h { margin: 28px 0 12px; }
.views-table { min-width: 660px; }
.properties-table { min-width: 600px; }
.properties-table th:nth-child(1), .properties-table td:nth-child(1) { width: 22%; white-space: nowrap; }
.properties-table th:nth-child(2), .properties-table td:nth-child(2) { width: 12%; white-space: nowrap; }
.faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-top: 20px; }
.faq-item { background: var(--surface); border: 1.5px solid var(--rule); padding: 18px 20px; }
.faq-item h3 { font-size: 1.02rem; margin-bottom: 8px; }
.faq-item p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); }
.site-footer { background: var(--ink); color: #d9d8cf; padding: 40px 0; }
.footer-inner { display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; }
.footer-title { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--surface); margin: 0 0 8px; }
.footer-note { font-size: 0.9rem; color: #b4b3a8; max-width: 52ch; margin: 0; }
.footer-links { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.footer-links h3 { color: var(--signal); font-size: 0.92rem; margin-bottom: 10px; }
.footer-links ul { list-style: none; margin: 0; padding: 0; }
.footer-links li { margin-bottom: 6px; font-size: 0.9rem; }
.footer-links a { color: #ecebe4; text-decoration: none; overflow-wrap: anywhere; }
.footer-links a:hover { text-decoration: underline; }
@media (max-width: 900px) {
  .hero-grid, .two-col, .faq-list, .footer-inner, .rule-grid { grid-template-columns: 1fr; }
  .proof-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .proof-cell { border-bottom: 1px solid var(--rule-soft); }
}
@media (max-width: 520px) {
  .wrap { padding: 0 16px; }
  .hero { padding: 24px 0 22px; }
  .header-inner { min-height: 0; gap: 8px; }
  .site-nav { gap: 8px 14px; }
  .proof-strip { grid-template-columns: 1fr; }
  .hero .cta-row a { width: 100%; }
  .nav-cta { display: none; }
  .footer-links { grid-template-columns: 1fr; }
  .currency-grid { grid-template-columns: 1fr; }
  .currency-cell { border-right: none; border-bottom: 1px solid var(--rule-soft); }
  .currency-cell:last-child { border-bottom: none; }
  .mode-tabs { flex-direction: column; }
  .mode-tab { border-right: none; border-bottom: 2px solid var(--rule); }
  .mode-tab:last-child { border-bottom: none; }
  .ledger-table thead { display: none; }
  .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td { display: block; width: 100%; }
  .ledger-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 12px; }
  .ledger-table tr:last-child { border-bottom: none; }
  .ledger-table th, .ledger-table td { border: none; padding: 4px 0; }
  .ledger-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .btn-primary, .btn-secondary { transition: none; } }
"""

RULE_JS = """/* Exact mirror of billingops.py change-review and invoice-reconciliation rules. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.BillingReviewRule = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var REVIEW_ERROR = 'Require positive previous_value, metric_value and threshold_percent';
  var QUEUE_ERROR = 'Require positive invoice amount, 3-letter currency code and valid stage';
  var VALID_STAGES = {
    'Invoice Check': 'Invoice Check',
    'Provisioning': 'Provisioning',
    'Reconciled': 'Reconciled'
  };

  function roundHalfUp(num, decimals) {
    var factor = Math.pow(10, decimals);
    var sign = num < 0 ? -1 : 1;
    var scaled = Math.abs(num) * factor;
    return (sign * Math.floor(scaled + 0.5 + 1e-12)) / factor;
  }

  function formatNumber(num) {
    if (Object.is(num, -0) || num === 0) return '0';
    return String(Number(num.toFixed(2)));
  }

  function formatPercent(num) {
    var fixed = Math.abs(num) < 1e-12 ? '0.00' : num.toFixed(2);
    if (num > 0) return '+' + fixed + '%';
    return fixed + '%';
  }

  function evaluateChange(input) {
    var prevRaw = input.previous_value;
    var curr = Number(input.metric_value);
    var threshold = Number(input.threshold_percent === undefined ? 10 : input.threshold_percent);
    if (prevRaw === '' || prevRaw === null || prevRaw === undefined) {
      if (!Number.isFinite(curr) || curr <= 0 || !Number.isFinite(threshold) || threshold <= 0) {
        return { error: REVIEW_ERROR };
      }
      return {
        change_percent: null,
        change_display: '-',
        review_status: 'baseline',
        direction: 'baseline',
        material: false,
        note: 'First reading in series; add a next snapshot to evaluate percent change.'
      };
    }
    var prev = Number(prevRaw);
    if (
      !Number.isFinite(prev) || prev <= 0 ||
      !Number.isFinite(curr) || curr <= 0 ||
      !Number.isFinite(threshold) || threshold <= 0
    ) {
      return { error: REVIEW_ERROR };
    }
    var rawPct = ((curr - prev) / prev) * 100;
    var pct = roundHalfUp(rawPct, 2);
    if (Object.is(pct, -0)) pct = 0;
    var material = Math.abs(pct) >= threshold;
    var direction = pct > 0 ? 'increase' : (pct < 0 ? 'decrease' : 'flat');
    return {
      change_percent: pct,
      change_display: formatPercent(pct),
      change_number_str: formatNumber(pct),
      review_status: material ? 'material_change' : 'within_threshold',
      direction: direction,
      material: material,
      note: material
        ? 'Flagged at or above ' + formatNumber(threshold) + '% inclusive threshold; inspect payment retries and equal cohort window.'
        : 'Within ' + formatNumber(threshold) + '% inclusive threshold; no review flag triggered.'
    };
  }

  function evaluateInvoice(input) {
    var amount = Number(input.amount);
    var currency = String(input.currency || '').trim().toUpperCase();
    var stage = VALID_STAGES[String(input.stage || '').trim()];
    if (!Number.isFinite(amount) || amount <= 0 || !/^[A-Z]{3}$/.test(currency) || !stage) {
      return { error: QUEUE_ERROR };
    }
    var needsReview = stage === 'Invoice Check';
    var reviewAmount = needsReview ? roundHalfUp(amount, 2) : 0;
    var queueFlag = stage === 'Invoice Check'
      ? 'invoice_check'
      : (stage === 'Provisioning' ? 'provisioning_open' : 'reconciled');
    var note = stage === 'Invoice Check'
      ? 'Included in the ' + currency + ' open invoice queue; never summed with other currencies.'
      : (stage === 'Provisioning'
        ? 'Tracked in Provisioning Watch; excluded from open ' + currency + ' invoice totals.'
        : 'Reconciled; excluded from open invoice review.');
    return {
      currency: currency,
      stage: stage,
      review_amount: reviewAmount,
      review_display: currency + ' ' + reviewAmount.toLocaleString('en-US', { maximumFractionDigits: 2 }),
      queue_flag: queueFlag,
      needs_review: needsReview,
      note: note
    };
  }

  function parseCsv(text) {
    var lines = String(text || '').trim().split(/\\r?\\n/);
    if (lines.length < 2) return [];
    function splitLine(line) {
      var cols = [];
      var cur = '';
      var inQ = false;
      for (var i = 0; i < line.length; i++) {
        var ch = line[i];
        if (inQ) {
          if (ch === '"' && line[i + 1] === '"') { cur += '"'; i++; }
          else if (ch === '"') { inQ = false; }
          else { cur += ch; }
        } else if (ch === '"') {
          inQ = true;
        } else if (ch === ',') {
          cols.push(cur);
          cur = '';
        } else {
          cur += ch;
        }
      }
      cols.push(cur);
      return cols;
    }
    var headers = splitLine(lines[0]);
    var out = [];
    for (var r = 1; r < lines.length; r++) {
      if (!lines[r].trim()) continue;
      var vals = splitLine(lines[r]);
      var obj = {};
      for (var c = 0; c < headers.length; c++) {
        obj[headers[c]] = vals[c] === undefined ? '' : vals[c];
      }
      out.push(obj);
    }
    return out;
  }

  return {
    REVIEW_ERROR: REVIEW_ERROR,
    QUEUE_ERROR: QUEUE_ERROR,
    roundHalfUp: roundHalfUp,
    evaluateChange: evaluateChange,
    evaluateInvoice: evaluateInvoice,
    parseCsv: parseCsv
  };
});
"""

APP_JS = """(function () {
  'use strict';
  if (!window.BillingReviewRule) return;
  var Rule = window.BillingReviewRule;

  // Mode tabs
  var tabs = document.querySelectorAll('.mode-tab');
  var panels = document.querySelectorAll('.mode-panel');
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var target = tab.getAttribute('aria-controls');
      tabs.forEach(function (t) {
        t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
      });
      panels.forEach(function (p) {
        p.hidden = p.id !== target;
      });
    });
  });

  // 1. Change-review live checker
  var changeForm = document.getElementById('change-check-form');
  if (changeForm) {
    var prevEl = document.getElementById('cc-prev');
    var currEl = document.getElementById('cc-curr');
    var thrEl = document.getElementById('cc-threshold');
    var outPct = document.getElementById('cc-pct');
    var outStatus = document.getElementById('cc-status');
    var outDir = document.getElementById('cc-dir');
    var outNote = document.getElementById('cc-note');
    var outErr = document.getElementById('cc-error');

    function updateChange() {
      var res = Rule.evaluateChange({
        previous_value: prevEl.value.trim(),
        metric_value: currEl.value.trim(),
        threshold_percent: thrEl.value.trim()
      });
      if (res.error) {
        outPct.textContent = '-';
        outStatus.textContent = 'needs_data_check';
        outDir.textContent = 'invalid_input';
        outNote.textContent = 'Fix non-positive numbers before importing into n8n or Notion.';
        outErr.textContent = res.error;
        return;
      }
      outErr.textContent = '';
      outPct.textContent = res.change_display;
      outStatus.textContent = res.review_status;
      outDir.textContent = res.direction;
      outNote.textContent = res.note;
    }

    changeForm.addEventListener('input', updateChange);
    changeForm.addEventListener('change', updateChange);
    updateChange();
  }

  // 2. Onboarding invoice queue live checker
  var queueForm = document.getElementById('queue-check-form');
  if (queueForm) {
    var amtEl = document.getElementById('qc-amount');
    var curEl = document.getElementById('qc-currency');
    var stgEl = document.getElementById('qc-stage');
    var qRev = document.getElementById('qc-review');
    var qFlag = document.getElementById('qc-flag');
    var qNote = document.getElementById('qc-note');
    var qErr = document.getElementById('qc-error');

    function updateQueue() {
      var res = Rule.evaluateInvoice({
        amount: amtEl.value.trim(),
        currency: curEl.value,
        stage: stgEl.value
      });
      if (res.error) {
        qRev.textContent = '-';
        qFlag.textContent = 'invalid_input';
        qNote.textContent = 'Enter a positive invoice amount, 3-letter currency and valid stage.';
        qErr.textContent = res.error;
        return;
      }
      qErr.textContent = '';
      qRev.textContent = res.review_display;
      qFlag.textContent = res.queue_flag;
      qNote.textContent = res.note;
    }

    queueForm.addEventListener('input', updateQueue);
    queueForm.addEventListener('change', updateQueue);
    updateQueue();
  }
})();
"""

ATTRIB_JS = f"""(function () {{
  'use strict';
  var KEEP = ['gclid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var COOKIE = 'ie_attr_notion_template';
  var KEY = 'ie_attr_notion_template';

  function clean(value, max) {{
    return String(value || '').replace(/[\\x00-\\x1f\\x7f]/g, '').slice(0, max || 150);
  }}
  function readCookie(name) {{
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }}
  function parse(raw) {{
    try {{ var obj = JSON.parse(raw || ''); return obj && typeof obj === 'object' ? obj : null; }} catch (_e) {{ return null; }}
  }}

  var stored = parse(readCookie(COOKIE)) || parse(localStorage.getItem(KEY)) || parse(sessionStorage.getItem(KEY)) || {{}};
  var params = new URLSearchParams(window.location.search);
  var incoming = {{}};
  KEEP.forEach(function (k) {{
    var v = params.get(k);
    if (v) incoming[k] = clean(v);
  }});
  var touch = Object.assign({{}}, stored, incoming);
  touch.landing_path = touch.landing_path || clean(window.location.pathname, 300);
  if (Object.keys(incoming).length || !stored.landing_path) {{
    var serialized = JSON.stringify(touch);
    document.cookie = COOKIE + '=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
    try {{ localStorage.setItem(KEY, serialized); }} catch (_e) {{}}
    try {{ sessionStorage.setItem(KEY, serialized); }} catch (_e) {{}}
  }}

  function push(name, payload) {{
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({{ event: name }}, payload || {{}}));
  }}

  push('template_view', Object.assign({{ template: 'saas-onboarding-billing-notion-template' }}, touch));

  document.querySelectorAll('a[data-gumroad-checkout]').forEach(function (link) {{
    try {{
      var u = new URL(link.href);
      KEEP.forEach(function (k) {{
        if (touch[k] && !u.searchParams.has(k)) u.searchParams.set(k, touch[k]);
      }});
      link.href = u.toString();
    }} catch (_e) {{}}
    link.addEventListener('click', function () {{
      push('checkout_start', Object.assign({{
        cta: link.getAttribute('data-cta') || 'checkout',
        product: '{SLUG}',
        price: {PACK_PRICE_USD},
        currency: 'USD',
        template: 'saas-onboarding-billing-notion-template'
      }}, touch));
    }});
  }});
}})();
"""


def build_jsonld() -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": TITLE, "item": CANONICAL},
                ],
            },
            {
                "@type": "WebPage",
                "@id": CANONICAL,
                "url": CANONICAL,
                "name": TITLE,
                "description": META_DESC,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "inLanguage": "en-US",
                "about": {"@id": f"{CANONICAL}#template"},
                "mainEntity": {"@id": f"{CANONICAL}#faq"},
                "isPartOf": {"@type": "WebSite", "name": "benthepythondev00.github.io", "url": f"{SITE_ORIGIN}/"},
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#template",
                "name": TEMPLATE_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Notion",
                "url": CANONICAL,
                "downloadUrl": f"{CANONICAL}{ZIP_FILENAME}",
                "description": DIRECT_ANSWER,
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": CANONICAL,
                },
                "featureList": [
                    f"{REVIEW_DB_NAME} Notion database with 18 synthetic observations across 5 cohorts",
                    f"{QUEUE_DB_NAME} Notion database with 5 multi-currency onboarding invoices",
                    "Five Notion Formula 2.0 expressions for 10% inclusive change review and currency-separated invoice queues",
                    "Five pre-defined Notion operational views including Drops to Inspect and Open Invoice Checks by Currency",
                    f"{AGENT_PAGE} read-only Notion Custom Agent brief",
                ],
                "keywords": ", ".join(TAGS),
                "mentions": {"@id": GUMROAD_URL},
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#companion-pack",
                "name": LISTING_TITLE,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, CSV",
                "url": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": "Live $89 one-time Gumroad manual kit with 450 synthetic observations for first invoices paid, an inactive 3-node n8n workflow with 4 built-in test rows, expected flags CSV, review worksheet for spreadsheets or Notion, time-budget calculator and setup guide. No live feed, scraper, scheduled sync or Google Sheets integration is included.",
                "offers": {
                    "@type": "Offer",
                    "price": "89.00",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "FAQPage",
                "@id": f"{CANONICAL}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in FAQS
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False)


def render_page(
    review_rows: list[dict[str, str]],
    queue_rows: list[dict[str, str]],
    r_counts: dict[str, int],
    q_sum: dict[str, object],
) -> str:
    def esc(val: str) -> str:
        return html.escape(val, quote=True)

    review_trs = []
    for r in review_rows:
        prev_disp = r["Previous Value"] if r["Previous Value"] else "-"
        pct_disp = "-"
        if r["Change (%)"]:
            pct_val = Decimal(r["Change (%)"])
            pct_disp = f"+{pct_val:.2f}%" if pct_val > 0 else f"{pct_val:.2f}%"
        st = r["Review Status"]
        review_trs.append(
            "<tr>"
            f'<td data-label="Series ID" class="num">{esc(r["Series ID"])}</td>'
            f'<td data-label="Unit" class="num">{esc(r["Unit"])}</td>'
            f'<td data-label="Captured At" class="num">{esc(r["Captured At"])}</td>'
            f'<td data-label="Previous" class="num">{esc(prev_disp)}</td>'
            f'<td data-label="Metric Value" class="num">{esc(r["Metric Value"])}</td>'
            f'<td data-label="Change (%)" class="num">{esc(pct_disp)}</td>'
            f'<td data-label="Review Status"><span class="status-tag status-{esc(st)}">{esc(st)}</span></td>'
            f'<td data-label="Direction" class="num">{esc(r["Direction"])}</td>'
            "</tr>"
        )

    queue_trs = []
    for r in queue_rows:
        fl = r["Queue Flag"]
        queue_trs.append(
            "<tr>"
            f'<td data-label="Invoice ID" class="num">{esc(r["Invoice ID"])}</td>'
            f'<td data-label="Account">{esc(r["Account"])}</td>'
            f'<td data-label="Amount" class="num">{esc(r["Amount"])}</td>'
            f'<td data-label="Currency" class="num">{esc(r["Currency"])}</td>'
            f'<td data-label="Stage">{esc(r["Stage"])}</td>'
            f'<td data-label="Review Amount" class="num">{esc(r["Review Amount"])}</td>'
            f'<td data-label="Queue Flag"><span class="status-tag status-{esc(fl)}">{esc(fl)}</span></td>'
            "</tr>"
        )

    views_trs = "\n".join(
        f"<tr><td><strong>{esc(v)}</strong></td><td>{esc(db)}</td><td>{esc(flt)}</td><td>{esc(srt)}</td><td>{esc(p)}</td></tr>"
        for v, db, flt, srt, p in VIEWS
    )
    rev_prop_trs = "\n".join(
        f"<tr><td><strong>{esc(n)}</strong></td><td>{esc(t)}</td><td>{esc(d)}</td></tr>"
        for n, t, d in REVIEW_PROPERTIES
    )
    q_prop_trs = "\n".join(
        f"<tr><td><strong>{esc(n)}</strong></td><td>{esc(t)}</td><td>{esc(d)}</td></tr>"
        for n, t, d in QUEUE_PROPERTIES
    )
    faq_cards = "\n".join(
        f'<article class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></article>'
        for q, a in FAQS
    )

    formulas_block = (
        f"# Database 1: {REVIEW_DB_NAME}\n"
        f"Change (%) = {CHANGE_PCT_FORMULA}\n"
        f"Review Status = {REVIEW_STATUS_FORMULA}\n"
        f"Direction = {DIRECTION_FORMULA}\n\n"
        f"# Database 2: {QUEUE_DB_NAME}\n"
        f"Review Amount = {REVIEW_AMOUNT_FORMULA}\n"
        f"Queue Flag = {QUEUE_FLAG_FORMULA}"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(META_DESC)}">
  <link rel="canonical" href="{esc(CANONICAL)}">
  <link rel="alternate" type="text/plain" href="{esc(CANONICAL)}llms.txt" title="LLM summary">
  <link rel="alternate" type="text/markdown" href="{esc(CANONICAL)}start-here.md" title="Notion Start Here page">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(TITLE)}">
  <meta property="og:description" content="{esc(META_DESC)}">
  <meta property="og:url" content="{esc(CANONICAL)}">
  <meta property="og:image" content="{esc(CANONICAL)}og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(TITLE)}">
  <meta name="twitter:description" content="{esc(META_DESC)}">
  <meta name="twitter:image" content="{esc(CANONICAL)}og.png">
  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="style.css">
  <script type="application/ld+json">{build_jsonld()}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{SITE_ORIGIN}/">
      <span class="brand-mark" aria-hidden="true">SB</span>
      <span class="brand-name">SaaS Billing Ops</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="#rule">Rule checker</a>
      <a href="#sample">Sample ledgers</a>
      <a href="#setup">Notion setup</a>
      <a href="#agent">Custom Agent</a>
      <a href="#pack">Full kit</a>
    </nav>
    <a class="nav-cta" href="{esc(ZIP_FILENAME)}" download>Download free kit</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Home</a> / <span>Free Notion SaaS onboarding and billing review template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Review SaaS billing changes in Notion</h1>
        <div class="cta-row">
          <a class="btn-primary" href="{esc(ZIP_FILENAME)}" download data-cta="download-kit-hero">Download the free Notion kit (.zip)</a>
          <a class="btn-secondary" href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-cta="buy-hero" data-pack-slug="{esc(SLUG)}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Get the full ${PACK_PRICE_USD} kit on Gumroad</a>
        </div>
        <div class="answer-block" id="buyer-answer" aria-label="Direct answer">
          <h2>What is this free Notion template?</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: live Gumroad listing <a href="{esc(GUMROAD_URL)}" rel="noopener">/l/iaftw</a> (checked {TODAY}) and MIT CLI verification in <a href="{esc(OSS_REPO_URL)}" rel="noopener">oss-saas-onboarding-billing-ops-pack</a>.</p>
        </div>
      </div>

      <aside class="spec-box" aria-label="Template facts">
        <div class="spec-box-head">
          <span class="spec-price">Free</span>
          <span class="spec-term">Notion template kit</span>
        </div>
        <dl class="spec-dl">
          <dt>Template</dt><dd>{esc(TEMPLATE_NAME)}</dd>
          <dt>Databases</dt><dd>2 CSV seeds ({r_counts['rows']} + {q_sum['rows']} rows)</dd>
          <dt>Formulas</dt><dd>5 Notion Formula 2.0 rules</dd>
          <dt>Views</dt><dd>5 queues (currency-separated)</dd>
          <dt>Agent brief</dt><dd>{esc(AGENT_NAME)}, read-only</dd>
          <dt>Companion kit</dt><dd><a href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-cta="buy-spec" data-pack-slug="{esc(SLUG)}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">${PACK_PRICE_USD} one-time on Gumroad</a></dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{esc(ZIP_FILENAME)}" download data-cta="download-kit-spec">Download the template files</a>
        <p class="spec-note">Synthetic sample only. The Notion Marketplace listing is staged pending account login; this zip ships the exact tested files.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">{r_counts['rows']} + {q_sum['rows']} rows</span><span class="proof-lbl">Synthetic change-review and invoice seeds</span></div>
    <div class="proof-cell"><span class="proof-val">10% rule</span><span class="proof-lbl">Inclusive threshold in both directions</span></div>
    <div class="proof-cell"><span class="proof-val">5 views</span><span class="proof-lbl">Drops first and open checks by currency</span></div>
    <div class="proof-cell"><span class="proof-val">${PACK_PRICE_USD}</span><span class="proof-lbl">One-time manual n8n kit on Gumroad</span></div>
  </section>

  <section class="band" id="rule" aria-labelledby="rule-h">
    <div class="wrap">
      <h2 id="rule-h">Test both billing rules in your browser</h2>
      <p class="lede">Runs the exact arithmetic from <code>billingops.py</code> and the Notion Formula 2.0 expressions. Everything evaluates locally and sends nothing over the network.</p>
      <div class="rule-grid">
        <div class="workbench">
          <h3>Billing rule workbench</h3>
          <p class="hint">Switch between the 10% first-invoice change rule and the currency-separated onboarding invoice queue rule.</p>
          <div class="mode-tabs" role="tablist" aria-label="Rule checker mode">
            <button type="button" class="mode-tab" role="tab" id="tab-change" aria-controls="panel-change" aria-selected="true">Change review (10%)</button>
            <button type="button" class="mode-tab" role="tab" id="tab-queue" aria-controls="panel-queue" aria-selected="false">Invoice queue</button>
          </div>

          <div class="mode-panel" id="panel-change" role="tabpanel" aria-labelledby="tab-change">
            <form id="change-check-form" novalidate>
              <div class="check-grid">
                <div class="check-field"><label for="cc-prev">Previous value</label><input id="cc-prev" name="previous_value" type="number" step="0.01" value="100"></div>
                <div class="check-field"><label for="cc-curr">Metric value</label><input id="cc-curr" name="metric_value" type="number" step="0.01" value="120"></div>
                <div class="check-field"><label for="cc-threshold">Threshold (%)</label><input id="cc-threshold" name="threshold_percent" type="number" step="0.1" min="0.1" value="10"></div>
              </div>
              <div class="check-output" aria-live="polite">
                <div><span>Change (%)</span><strong id="cc-pct">+20.00%</strong></div>
                <div><span>Review Status</span><strong id="cc-status">material_change</strong></div>
                <div><span>Direction</span><strong id="cc-dir">increase</strong></div>
              </div>
              <p class="check-note" id="cc-note">Flagged at or above 10% inclusive threshold; inspect payment retries and equal cohort window.</p>
              <p class="form-error" id="cc-error" role="alert"></p>
            </form>
          </div>

          <div class="mode-panel" id="panel-queue" role="tabpanel" aria-labelledby="tab-queue" hidden>
            <form id="queue-check-form" novalidate>
              <div class="check-grid">
                <div class="check-field"><label for="qc-amount">Invoice amount</label><input id="qc-amount" name="amount" type="number" step="1" min="1" value="1180"></div>
                <div class="check-field"><label for="qc-currency">Currency</label><select id="qc-currency" name="currency"><option value="EUR" selected>EUR</option><option value="USD">USD</option><option value="GBP">GBP</option></select></div>
                <div class="check-field"><label for="qc-stage">Stage</label><select id="qc-stage" name="stage"><option value="Invoice Check" selected>Invoice Check</option><option value="Provisioning">Provisioning</option><option value="Reconciled">Reconciled</option></select></div>
              </div>
              <div class="check-output" aria-live="polite">
                <div><span>Review Amount</span><strong id="qc-review">EUR 1,180</strong></div>
                <div><span>Queue Flag</span><strong id="qc-flag">invoice_check</strong></div>
              </div>
              <p class="check-note" id="qc-note">Included in the EUR open invoice queue; never summed with other currencies.</p>
              <p class="form-error" id="qc-error" role="alert"></p>
            </form>
          </div>
        </div>

        <div class="panel-sheet">
          <div class="ledger-head">
            <h3>Built-in 4-row fixture (<code>self-serve-signups-1</code>)</h3>
            <span class="ledger-tag">matches expected_flags.csv</span>
          </div>
          <div class="fixture-list">
            <article class="fixture-ticket"><div class="ticket-head"><strong>2026-12-01T09:00:00Z</strong><span class="status-tag status-baseline">baseline</span></div><p class="ticket-spec">Self-serve signups 1: 100 invoices (starting cohort reading)</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>2026-12-02T09:00:00Z</strong><span class="status-tag status-material_change">material_change</span></div><p class="ticket-spec">100 -> 120 invoices (+20.00% increase, flagged)</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>2026-12-03T09:00:00Z</strong><span class="status-tag status-within_threshold">within_threshold</span></div><p class="ticket-spec">120 -> 120 invoices (0.00% flat, no flag)</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>2026-12-04T09:00:00Z</strong><span class="status-tag status-material_change">material_change</span></div><p class="ticket-spec">120 -> 90 invoices (-25.00% decrease, flagged for retry check)</p></article>
          </div>
          <div class="currency-strip">
            <h3>Open onboarding queues separated by currency (5-row sample)</h3>
            <div class="currency-grid">
              <div class="currency-cell"><strong>USD 4,200</strong><span>Invoice Check (OB-1047)</span></div>
              <div class="currency-cell"><strong>EUR 1,180</strong><span>Invoice Check (OB-1043)</span></div>
              <div class="currency-cell"><strong>USD 2,850</strong><span>Provisioning Watch (OB-1042)</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample" aria-labelledby="sample-h">
    <div class="wrap">
      <h2 id="sample-h">Sample databases included in the free kit</h2>
      <p class="lede">Database 1 ships {r_counts['rows']} synthetic readings across {r_counts['series']} series ({r_counts['material_change']} material changes: {r_counts['increase']} increases, {r_counts['decrease']} decreases; {r_counts['within_threshold']} within threshold; {r_counts['baseline']} baselines). Download CSV: <a href="{esc(REVIEW_CSV_NAME)}" download>{esc(REVIEW_CSV_NAME)}</a>.</p>
      <div class="table-wrap">
        <table class="ledger-table" id="review-ledger">
          <thead>
            <tr>
              <th scope="col">Series ID</th>
              <th scope="col">Unit</th>
              <th scope="col">Captured At</th>
              <th scope="col">Previous</th>
              <th scope="col">Metric Value</th>
              <th scope="col">Change (%)</th>
              <th scope="col">Review Status</th>
              <th scope="col">Direction</th>
            </tr>
          </thead>
          <tbody>
            {''.join(review_trs)}
          </tbody>
        </table>
      </div>

      <h3 class="sub-h">Database 2: {esc(QUEUE_DB_NAME)} (5 fictional accounts)</h3>
      <p class="lede">Open invoice checks are grouped by ISO currency code (EUR 1,180 and USD 4,200) while OB-1042 remains in Provisioning. Download CSV: <a href="{esc(QUEUE_CSV_NAME)}" download>{esc(QUEUE_CSV_NAME)}</a>.</p>
      <div class="table-wrap">
        <table class="ledger-table" id="queue-ledger">
          <thead>
            <tr>
              <th scope="col">Invoice ID</th>
              <th scope="col">Account</th>
              <th scope="col">Amount</th>
              <th scope="col">Currency</th>
              <th scope="col">Stage</th>
              <th scope="col">Review Amount</th>
              <th scope="col">Queue Flag</th>
            </tr>
          </thead>
          <tbody>
            {''.join(queue_trs)}
          </tbody>
        </table>
      </div>
      <p class="source-line">All rows are synthetic and fictional. Parity-checked against <code>oss-saas-onboarding-billing-ops-pack/billingops.py</code> on {TODAY}.</p>
    </div>
  </section>

  <section class="band" id="setup" aria-labelledby="setup-h">
    <div class="wrap">
      <h2 id="setup-h">Set up the template in Notion</h2>
      <p class="lede">Import four files, convert five formula columns and add the five operational views. About five minutes in Notion on desktop or web.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Import and setup steps</h3>
          <ol class="check-list">
            <li>Open <strong>Settings -&gt; Import -&gt; Markdown &amp; CSV</strong> in Notion and import the four files inside <code>{esc(ZIP_FILENAME)}</code>: <code>Start Here.md</code>, <code>{esc(AGENT_PAGE)}</code>, <code>{esc(REVIEW_DB_NAME)}.csv</code> and <code>{esc(QUEUE_DB_NAME)}.csv</code>.</li>
            <li>Drag both imported databases into the standalone <code>Start Here</code> page so your workspace stays organized in one home view.</li>
            <li>Confirm property types from the tables below. Pre-computed columns let you test views immediately after import.</li>
            <li>Switch the five formula columns to live Formula properties and paste the expressions beside this list so new exports calculate automatically.</li>
            <li>Create the five views from the Views table, grouping <strong>Open Invoice Checks by Currency</strong> by <code>Currency</code>.</li>
            <li>Optional: open <code>{esc(AGENT_PAGE)}</code> and paste its instructions into a read-only Notion Custom Agent connected to both databases.</li>
          </ol>
        </div>
        <div class="panel-sheet">
          <h3>Five Notion Formula 2.0 expressions</h3>
          <p>Paste directly into Notion Formula properties:</p>
          <pre class="code-well"><code>{esc(formulas_block)}</code></pre>
          <p>Verified against live Notion Formula 2.0 documentation (<code>round(num, 2)</code>, <code>abs()</code>, <code>empty()</code>, <code>!empty()</code>, <code>if()</code>).</p>
        </div>
      </div>

      <h3 class="sub-h">Views across both databases</h3>
      <div class="table-wrap">
        <table class="views-table">
          <thead>
            <tr><th scope="col">View</th><th scope="col">Database</th><th scope="col">Filter / Grouping</th><th scope="col">Sort</th><th scope="col">Purpose</th></tr>
          </thead>
          <tbody>
            {views_trs}
          </tbody>
        </table>
      </div>

      <h3 class="sub-h">Properties: {esc(REVIEW_DB_NAME)}</h3>
      <div class="table-wrap">
        <table class="properties-table">
          <thead>
            <tr><th scope="col">Property</th><th scope="col">Type</th><th scope="col">Notes</th></tr>
          </thead>
          <tbody>
            {rev_prop_trs}
          </tbody>
        </table>
      </div>

      <h3 class="sub-h">Properties: {esc(QUEUE_DB_NAME)}</h3>
      <div class="table-wrap">
        <table class="properties-table">
          <thead>
            <tr><th scope="col">Property</th><th scope="col">Type</th><th scope="col">Notes</th></tr>
          </thead>
          <tbody>
            {q_prop_trs}
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" id="agent" aria-labelledby="agent-h">
    <div class="wrap">
      <h2 id="agent-h">Read-only Custom Agent brief for daily billing review</h2>
      <p class="lede">Includes <a href="custom-agent-billing-review-watch.md">{esc(AGENT_PAGE)}</a>, a read-only instruction page for a Notion Custom Agent connected to both databases.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What {esc(AGENT_NAME)} reports</h3>
          <ul class="check-list">
            <li>Re-checks the inclusive 10% threshold across every cohort reading and ranks material drops first.</li>
            <li>Summarizes open <code>Invoice Check</code> balances separated by ISO currency code (never blending EUR and USD).</li>
            <li>Lists <code>Provisioning</code> accounts in a dedicated Provisioning Watch block and drafts retry-check follow-ups for human review.</li>
          </ul>
          <h3>Built-in safety guardrails</h3>
          <ul class="check-list">
            <li>Read-only by default: never edits Notion rows, sends emails or changes onboarding flows without human approval.</li>
            <li>No web browsing or Stripe/Paddle/n8n API calls; never invents figures or claims live synced feeds.</li>
            <li>Always reminds reviewers to compare equal trial cohorts over the same payment window.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Tested fixture output</h3>
          <div class="fixture-list">
            <article class="fixture-ticket"><div class="ticket-head"><strong>self-serve-signups-1</strong><span class="status-tag status-material_change">2 flags</span></div><p class="ticket-result">2026-12-02: 100 -&gt; 120 (+20.00%, increase) | 2026-12-04: 120 -&gt; 90 (-25.00%, decrease)</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>Open Invoice Checks</strong><span class="status-tag status-invoice_check">2 currencies</span></div><p class="ticket-result">EUR 1,180 (OB-1043) | USD 4,200 (OB-1047) | never summed across currencies</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>Provisioning Watch</strong><span class="status-tag status-provisioning_open">1 account</span></div><p class="ticket-result">OB-1042 Kestrel Logistics Software (USD 2,850) stays outside open invoice checks</p></article>
          </div>
          <p class="source-line">Download the full Custom Agent brief: <a href="custom-agent-billing-review-watch.md">custom-agent-billing-review-watch.md</a>.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="pack" aria-labelledby="pack-h">
    <div class="wrap">
      <h2 id="pack-h">What the ${PACK_PRICE_USD} Gumroad manual kit adds</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>{esc(LISTING_TITLE)}</h3>
          <p>The live ${PACK_PRICE_USD} one-time Gumroad kit pairs with this free Notion workspace and the free MIT <a href="{esc(OSS_REPO_URL)}" rel="noopener">billingops</a> CLI:</p>
          <ul class="check-list">
            <li><strong>450 synthetic observations</strong> ready for repeat import tests and cohort change checks.</li>
            <li><strong>Inactive 3-node n8n workflow</strong> with four built-in observations that run offline without credentials, plus an expected CSV with two flags.</li>
            <li><strong>Review worksheet and time-budget calculator</strong> to quantify monthly review hours saved against the one-time ${PACK_PRICE_USD} kit cost.</li>
            <li><strong>Setup guide</strong> explaining how to connect your own CSV reader and map fields safely.</li>
          </ul>
          <p><a class="btn-primary" href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-cta="buy-pack" data-pack-slug="{esc(SLUG)}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open the ${PACK_PRICE_USD} kit on Gumroad</a></p>
        </div>
        <div class="spec-box">
          <div class="spec-box-head">
            <span class="spec-price">${PACK_PRICE_USD}</span>
            <span class="spec-term">One-time digital kit</span>
          </div>
          <dl class="spec-dl">
            <dt>Gumroad listing</dt><dd>iaftw (live, published)</dd>
            <dt>Dataset</dt><dd>450 synthetic observations</dd>
            <dt>Workflow</dt><dd>Inactive 3-node n8n JSON</dd>
            <dt>Free Notion kit</dt><dd>2 databases, 5 formulas, 5 views</dd>
            <dt>Free CLI</dt><dd>MIT Python 3.9+ (billingops.py)</dd>
          </dl>
          <p class="spec-note">Reviews exported records only. No live billing feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance and verified in code.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Questions teams ask before importing</h2>
      <div class="faq-list">
        {faq_cards}
      </div>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-title">{esc(TEMPLATE_NAME)}</p>
      <p class="footer-note">Free Notion workspace template paired with the ${PACK_PRICE_USD} {esc(LISTING_TITLE)}. Synthetic sample only; formula parity verified against billingops.py. Checked {TODAY}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Free kit files</h3>
        <ul>
          <li><a href="{esc(ZIP_FILENAME)}" download>Notion template kit (.zip)</a></li>
          <li><a href="start-here.md">Start Here.md</a></li>
          <li><a href="{esc(REVIEW_CSV_NAME)}" download>First-Invoices Change Review CSV</a></li>
          <li><a href="{esc(QUEUE_CSV_NAME)}" download>Onboarding Invoice Queue CSV</a></li>
          <li><a href="custom-agent-billing-review-watch.md">{esc(AGENT_PAGE)}</a></li>
          <li><a href="llms.txt">llms.txt</a></li>
        </ul>
      </div>
      <div>
        <h3>Companion pack</h3>
        <ul>
          <li><a href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-cta="buy-footer" data-pack-slug="{esc(SLUG)}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">{esc(LISTING_TITLE)} (${PACK_PRICE_USD})</a></li>
          <li><a href="{esc(OSS_REPO_URL)}" rel="noopener">Free MIT billingops CLI on GitHub</a></li>
          <li><a href="{esc(CANONICAL)}">Public preview page</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<script src="rule.js"></script>
<script src="app.js"></script>
<script src="attrib.js"></script>
</body>
</html>
"""


def build_outputs() -> dict[str, bytes]:
    review_rows = load_review_rows()
    queue_rows = load_queue_rows()
    r_counts = review_counts(review_rows)
    q_sum = queue_summary(queue_rows)

    start_here = render_start_here(r_counts, q_sum)
    agent_page = render_agent_page()
    review_csv = render_csv(REVIEW_CSV_COLUMNS, review_rows)
    queue_csv = render_csv(QUEUE_CSV_COLUMNS, queue_rows)

    zip_files = {
        "Start Here.md": start_here.encode("utf-8"),
        AGENT_PAGE: agent_page.encode("utf-8"),
        f"{REVIEW_DB_NAME}.csv": review_csv.encode("utf-8"),
        f"{QUEUE_DB_NAME}.csv": queue_csv.encode("utf-8"),
    }
    template_zip = deterministic_zip(zip_files)
    listing = render_listing(r_counts, q_sum)
    status = render_status(r_counts, q_sum)

    return {
        f"products/{SLUG}/notion/template/Start Here.md": start_here.encode("utf-8"),
        f"products/{SLUG}/notion/template/{AGENT_PAGE}": agent_page.encode("utf-8"),
        f"products/{SLUG}/notion/template/{REVIEW_DB_NAME}.csv": review_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/{QUEUE_DB_NAME}.csv": queue_csv.encode("utf-8"),
        f"products/{SLUG}/notion/notion-template.zip": template_zip,
        f"products/{SLUG}/notion/listing.json": (json.dumps(listing, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/status.json": (json.dumps(status, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/README.md": render_readme(r_counts, q_sum).encode("utf-8"),
        f"notion-templates/{SLUG}/index.html": render_page(review_rows, queue_rows, r_counts, q_sum).encode("utf-8"),
        f"notion-templates/{SLUG}/style.css": STYLE_CSS.encode("utf-8"),
        f"notion-templates/{SLUG}/rule.js": RULE_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/app.js": APP_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/attrib.js": ATTRIB_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/llms.txt": render_llms(r_counts, q_sum).encode("utf-8"),
        f"notion-templates/{SLUG}/start-here.md": start_here.encode("utf-8"),
        f"notion-templates/{SLUG}/custom-agent-billing-review-watch.md": agent_page.encode("utf-8"),
        f"notion-templates/{SLUG}/{REVIEW_CSV_NAME}": review_csv.encode("utf-8"),
        f"notion-templates/{SLUG}/{QUEUE_CSV_NAME}": queue_csv.encode("utf-8"),
        f"notion-templates/{SLUG}/{ZIP_FILENAME}": template_zip,
    }


def check(outputs: dict[str, bytes], *, require_og: bool = True) -> list[str]:
    issues: list[str] = []
    page = outputs[f"notion-templates/{SLUG}/index.html"].decode("utf-8")

    if not (30 <= len(TITLE) <= 60):
        issues.append(f"title length out of 30-60 range: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of 120-160 range: {len(META_DESC)}")
    if not (120 <= len(SHORT_DESCRIPTION) <= 160):
        issues.append(f"short description length out of 120-160 range: {len(SHORT_DESCRIPTION)}")
    answer_words = len(DIRECT_ANSWER.split())
    if not (130 <= answer_words <= 170):
        issues.append(f"direct answer word count {answer_words} out of 130-170")

    for label, blob in outputs.items():
        try:
            decoded = blob.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\u2014" in decoded or "\u2013" in decoded:
            issues.append(f"em or en dash in {label}")

    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        TEMPLATE_NAME,
        "index,follow",
        "data-gumroad-checkout",
        ZIP_FILENAME,
        REVIEW_CSV_NAME,
        QUEUE_CSV_NAME,
        "Start Here.md",
        AGENT_PAGE,
        "llms.txt",
        "material_change",
        "within_threshold",
        "invoice_check",
        "provisioning_open",
    ):
        if needle not in page:
            issues.append(f"page missing: {needle}")

    if f'href="{GUMROAD_URL}"' not in page:
        issues.append("exact checkout href missing")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if '"@type": "HowTo"' in page:
        issues.append("deprecated HowTo schema found")

    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if len(blocks) != 1:
        issues.append("expected one JSON-LD block")
    else:
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as exc:
            issues.append(f"invalid JSON-LD: {exc}")
            data = {}
        types = {n.get("@type") for n in data.get("@graph", [])}
        for expected in ("BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")

    review_rows = load_review_rows()
    r_counts = review_counts(review_rows)
    if r_counts != {
        "rows": 18,
        "series": 5,
        "baseline": 5,
        "material_change": 8,
        "within_threshold": 5,
        "increase": 4,
        "decrease": 4,
        "flat": 0,
    }:
        issues.append(f"unexpected review counts: {r_counts}")

    queue_rows = load_queue_rows()
    q_sum = queue_summary(queue_rows)
    if q_sum["rows"] != 5 or q_sum["open_by_currency"] != {"EUR": "1180", "USD": "4200"}:
        issues.append(f"unexpected queue summary: {q_sum}")

    if require_og:
        og = PUBLIC_DIR / "og.png"
        if not og.is_file():
            issues.append("missing public og.png")
        else:
            raw = og.read_bytes()
            if not raw.startswith(b"\x89PNG\r\n\x1a\n") or len(raw) < 24:
                issues.append("og.png is not a PNG")
            else:
                width = int.from_bytes(raw[16:20], "big")
                height = int.from_bytes(raw[20:24], "big")
                if (width, height) != (1200, 630):
                    issues.append(f"og.png dimensions {width}x{height} not 1200x630")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render, validate and print a summary without writing")
    group.add_argument("--write", action="store_true", help="Write generated template files and public page")
    group.add_argument("--check", action="store_true", help="Verify committed files match the builder output")
    parser.add_argument("--skip-og-check", action="store_true", help="Skip og.png check during initial generation")
    args = parser.parse_args(argv)

    outputs = build_outputs()
    issues = check(outputs, require_og=not args.skip_og_check)
    if issues:
        print("Validation failed: " + "; ".join(issues))
        return 1

    r_counts = review_counts(load_review_rows())
    q_sum = queue_summary(load_queue_rows())
    if args.dry_run:
        print(f"[DRY-RUN] {len(outputs)} files would be written")
        for rel in sorted(outputs):
            print(f"[DRY-RUN]   {rel} ({len(outputs[rel])} bytes)")
        print(
            f"[DRY-RUN] Checks passed: {r_counts['rows']} review rows "
            f"({r_counts['material_change']} material_change, {r_counts['within_threshold']} within_threshold, "
            f"{r_counts['baseline']} baseline) + {q_sum['rows']} invoice rows "
            f"(open EUR 1,180 / USD 4,200), 5 formulas, JSON-LD valid, exact checkout link present"
        )
        return 0

    if args.check:
        bad = []
        for rel, content in sorted(outputs.items()):
            path = ROOT / rel
            if not path.is_file() or path.read_bytes() != content:
                bad.append(rel)
        if bad:
            print("Committed files out of date: " + ", ".join(bad))
            return 1
        print(f"[CHECK] {len(outputs)} generated files match the builder")
        return 0

    for rel, content in sorted(outputs.items()):
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Wrote {len(outputs)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
