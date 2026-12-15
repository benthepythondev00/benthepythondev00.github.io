#!/usr/bin/env python3
"""Build the FMCSA Freight Broker Intake & Carrier Ops Pack from committed deterministic generators.

Product: FMCSA Freight Broker Intake & Carrier Ops Pack
Gumroad: https://benthepythondev.gumroad.com/l/wycmc ($99 one-time)

The pack ships five files in one ZIP:
  fmcsa-freight-broker-intake-pack_workflow.json  7-node n8n workflow with real scoring code
  fmcsa-freight-broker-intake-pack_sample_600.csv 600-row synthetic carrier intake sample
  NOTION_TEMPLATE.md                              3-database Notion blueprint with formulas
  fmcsa-freight-broker-intake-pack_calculator.csv  spreadsheet ROI model with live formulas
  PLAYBOOK.md                                      setup guide, rules, limits and license

Every carrier row is generated deterministically from fictional company names and public
rule-of-thumb vetting rules. It is schema/test data, not live FMCSA records.

  python3 scripts/build_fmcsa_freight_broker_pack.py           # write sample, docs, ZIP
  python3 scripts/build_fmcsa_freight_broker_pack.py --check   # fail when committed files are stale
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "fmcsa-freight-broker-intake-pack"
ZIP_PATH = PACK / "files" / "fmcsa-freight-broker-intake-pack.zip"
SAMPLE_CSV = PACK / "fmcsa-freight-broker-intake-pack_sample_600.csv"
WORKFLOW = PACK / "fmcsa-freight-broker-intake-pack_workflow.json"
CALCULATOR = PACK / "fmcsa-freight-broker-intake-pack_calculator.csv"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"

ROW_TARGET = 600
AS_OF = date(2026, 12, 15)
ZIP_STAMP = (2026, 12, 15, 0, 0, 0)
PRICE_USD = 99
GUARANTEE_DAYS = 60
SUPPORT_EMAIL = "benthepythondev0@gmail.com"
LISTING_URL = "https://benthepythondev.gumroad.com/l/wycmc"
GUIDE_URL = "https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/"
RULES = {
    "as_of_date": AS_OF.isoformat(),
    "min_insurance_limit_usd": 750000,
    "target_insurance_limit_usd": 1000000,
    "max_new_authority_days": 90,
    "min_fleet_size": 3,
}

COLUMNS = [
    "intake_id", "carrier_legal_name", "mc_number", "dot_number", "state", "fleet_size",
    "authority_status", "authority_granted_date", "insurance_on_file", "insurance_limit_usd",
    "insurance_expiry", "commodity", "intake_source", "last_verified_at",
    "vetting_decision", "risk_score", "hold_reason",
]
PACK_FILES = {
    NOTION: "NOTION_TEMPLATE.md",
    PLAYBOOK: "PLAYBOOK.md",
    WORKFLOW: "fmcsa-freight-broker-intake-pack_workflow.json",
    CALCULATOR: "fmcsa-freight-broker-intake-pack_calculator.csv",
    SAMPLE_CSV: "fmcsa-freight-broker-intake-pack_sample_600.csv",
}

ADJECTIVES = [
    "Alder", "Birch", "Cedar", "Copper", "Crimson", "Dakota", "Delta", "Ember",
    "Flint", "Granite", "Harbor", "Iron", "Juniper", "Keystone", "Lakeside", "Maple",
    "Mesa", "Northstar", "Oakline", "Pioneer", "Prairie", "Redwood", "Ridgeline",
    "Riverbend", "Sagebrush", "Silver", "Summit", "Timberline", "Twin", "Valley",
    "Westgate", "Willow",
]
NOUNS = [
    "Creek", "Ridge", "Haul", "Transport", "Logistics", "Freight", "Carriers",
    "Trucking", "Lines", "Dispatch", "Road", "Cargo", "Fleet", "Express", "Transit",
    "Trailers", "Rail", "Run", "Ways", "Motion",
]
SUFFIXES = ["LLC", "Inc", "Transport LLC", "Trucking LLC", "Logistics LLC", "Haul LLC", "Freight Co"]
STATES = [
    "TX", "CA", "FL", "GA", "IL", "OH", "PA", "TN", "NC", "IN",
    "AZ", "MO", "WI", "CO", "KY", "OK", "OR", "SC", "AL", "LA",
]
COMMODITIES = [
    "General Freight", "Dry Van", "Refrigerated", "Flatbed", "Tanker",
    "Intermodal", "LTL", "Auto Hauling", "Bulk",
]
SOURCES = ["Web Form", "Email", "Carrier Packet", "Referral", "Load Board"]


def parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(str(value).strip())
    except (TypeError, ValueError):
        return None


def evaluate(row: dict, as_of: date = AS_OF, rules: dict = RULES) -> tuple[str, int, str]:
    """Score one carrier intake row with the same rules the n8n Code node applies."""
    hard: list[str] = []
    soft: list[str] = []
    score = 0
    status = str(row.get("authority_status", "")).strip().upper()
    if status != "ACTIVE":
        hard.append(f"authority {status.lower() or 'missing'}")
        score += 40
    if str(row.get("insurance_on_file", "")).strip().lower() != "yes":
        hard.append("missing insurance certificate")
        score += 25
    expiry = parse_date(row.get("insurance_expiry", ""))
    if expiry is not None and expiry < as_of:
        hard.append("insurance expired")
        score += 30
    try:
        limit = int(float(row.get("insurance_limit_usd", 0) or 0))
    except (TypeError, ValueError):
        limit = 0
    if limit < rules["min_insurance_limit_usd"]:
        hard.append("insurance limit below $750k")
        score += 15
    elif limit < rules["target_insurance_limit_usd"]:
        soft.append("insurance limit below $1M underwriting target")
        score += 10
    granted = parse_date(row.get("authority_granted_date", ""))
    authority_days = (as_of - granted).days if granted else 9999
    if authority_days < rules["max_new_authority_days"]:
        soft.append(f"new authority under {rules['max_new_authority_days']} days")
        score += 20
    try:
        fleet = int(float(row.get("fleet_size", 0) or 0))
    except (TypeError, ValueError):
        fleet = 0
    if fleet < rules["min_fleet_size"]:
        soft.append(f"small fleet under {rules['min_fleet_size']} power units")
        score += 10
    score = min(100, score)
    decision = "HOLD" if hard else ("REVIEW" if soft else "PASS")
    return decision, score, "; ".join(hard + soft)


def generate_rows() -> list[dict]:
    rows: list[dict] = []
    seen_names: set[str] = set()
    seen_mc: set[str] = set()
    seen_dot: set[str] = set()
    for i in range(ROW_TARGET):
        name_i = i
        while True:
            adj = ADJECTIVES[(name_i * 7) % len(ADJECTIVES)]
            noun = NOUNS[(name_i * 11) % len(NOUNS)]
            suffix = SUFFIXES[(name_i * 3) % len(SUFFIXES)]
            name = f"{adj} {noun} {suffix}"
            if name not in seen_names:
                seen_names.add(name)
                break
            name_i += 1
        mc_num = 100000 + (i * 7919) % 900000
        while f"MC-{mc_num}" in seen_mc:
            mc_num += 1
        mc = f"MC-{mc_num}"
        seen_mc.add(mc)
        dot_num = 2000000 + (i * 104729) % 7000000
        while str(dot_num) in seen_dot:
            dot_num += 1
        seen_dot.add(str(dot_num))

        rem = i % 40
        status = "REVOKED" if rem == 0 else "PENDING" if rem == 1 else "INACTIVE" if rem == 2 else "ACTIVE"
        insured = "no" if i % 17 == 0 else "yes"
        if i % 12 == 0:
            limit = 500000
        elif i % 7 == 0:
            limit = 1500000
        elif i % 11 == 0:
            limit = 750000
        else:
            limit = 1000000
        if i % 13 == 0:
            expiry = AS_OF - timedelta(days=1 + (i % 45))
        elif i % 23 == 0:
            expiry = AS_OF + timedelta(days=7 + (i % 45))
        else:
            expiry = AS_OF + timedelta(days=60 + (i * 37) % 700)
        if i % 4 == 0:
            granted = AS_OF - timedelta(days=5 + (i * 13) % 80)
        elif i % 5 == 0:
            granted = AS_OF - timedelta(days=95 + (i * 17) % 240)
        else:
            granted = AS_OF - timedelta(days=400 + (i * 29) % 700)
        if i % 6 == 0:
            fleet = 1
        elif i % 5 == 0:
            fleet = 2
        elif i % 4 == 0:
            fleet = 3 + (i % 4)
        else:
            fleet = 5 + (i * 7) % 60
        last_verified = AS_OF - timedelta(days=(i * 3) % 30)
        row = {
            "intake_id": f"CI-{i + 1:04d}",
            "carrier_legal_name": name,
            "mc_number": mc,
            "dot_number": str(dot_num),
            "state": STATES[(i * 5) % len(STATES)],
            "fleet_size": str(fleet),
            "authority_status": status,
            "authority_granted_date": granted.isoformat(),
            "insurance_on_file": insured,
            "insurance_limit_usd": str(limit),
            "insurance_expiry": expiry.isoformat(),
            "commodity": COMMODITIES[(i * 3) % len(COMMODITIES)],
            "intake_source": SOURCES[i % len(SOURCES)],
            "last_verified_at": last_verified.isoformat(),
        }
        decision, score, reason = evaluate(row)
        row.update({"vetting_decision": decision, "risk_score": str(score), "hold_reason": reason})
        rows.append(row)
    return rows


def sample_csv_text(rows: list[dict] | None = None) -> str:
    rows = rows if rows is not None else generate_rows()
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


WORKFLOW_JS = r"""const rules = $('Vetting Rules').first().json;
const today = new Date(rules.as_of_date || '2026-12-15');

function daysBetween(a, b) {
  return Math.floor((b.getTime() - a.getTime()) / 86400000);
}

return $input.all().map((item) => {
  const r = item.json;
  const hard = [];
  const soft = [];
  let score = 0;
  const status = String(r.authority_status || '').trim().toUpperCase();
  if (status !== 'ACTIVE') {
    hard.push(`authority ${status.toLowerCase() || 'missing'}`);
    score += 40;
  }
  if (String(r.insurance_on_file || '').trim().toLowerCase() !== 'yes') {
    hard.push('missing insurance certificate');
    score += 25;
  }
  const expiry = new Date(r.insurance_expiry);
  if (!isNaN(expiry.getTime()) && expiry < today) {
    hard.push('insurance expired');
    score += 30;
  }
  const limit = Number(r.insurance_limit_usd || 0);
  if (limit < Number(rules.min_insurance_limit_usd || 750000)) {
    hard.push('insurance limit below $750k');
    score += 15;
  } else if (limit < Number(rules.target_insurance_limit_usd || 1000000)) {
    soft.push('insurance limit below $1M underwriting target');
    score += 10;
  }
  const granted = new Date(r.authority_granted_date);
  const authorityDays = isNaN(granted.getTime()) ? 9999 : daysBetween(granted, today);
  if (authorityDays < Number(rules.max_new_authority_days || 90)) {
    soft.push(`new authority under ${rules.max_new_authority_days || 90} days`);
    score += 20;
  }
  const fleet = Number(r.fleet_size || 0);
  if (fleet < Number(rules.min_fleet_size || 3)) {
    soft.push(`small fleet under ${rules.min_fleet_size || 3} power units`);
    score += 10;
  }
  score = Math.min(100, score);
  const decision = hard.length ? 'HOLD' : (soft.length ? 'REVIEW' : 'PASS');
  return {
    json: {
      ...r,
      authority_days: authorityDays,
      risk_score: score,
      vetting_decision: decision,
      hold_reason: hard.concat(soft).join('; '),
    },
  };
});"""


def workflow_dict() -> dict:
    def set_assign(name: str, value: object, kind: str = "number") -> dict:
        return {"id": name.replace(" ", "-"), "name": name, "value": value, "type": kind}

    return {
        "name": "FMCSA Freight Broker Intake & Carrier Ops Pack Daily Sync",
        "active": False,
        "pinData": {},
        "settings": {"executionOrder": "v1"},
        "nodes": [
            {
                "id": "node-1",
                "name": "Daily Intake Sync",
                "type": "n8n-nodes-base.scheduleTrigger",
                "typeVersion": 1.2,
                "position": [220, 300],
                "parameters": {
                    "rule": {
                        "interval": [
                            {"field": "days", "daysInterval": 1, "triggerAtHour": 7, "triggerAtMinute": 0}
                        ]
                    }
                },
            },
            {
                "id": "node-2",
                "name": "Vetting Rules",
                "type": "n8n-nodes-base.set",
                "typeVersion": 3.4,
                "position": [440, 300],
                "parameters": {
                    "assignments": {
                        "assignments": [
                            set_assign("as_of_date", RULES["as_of_date"], "string"),
                            set_assign("min_insurance_limit_usd", RULES["min_insurance_limit_usd"]),
                            set_assign("target_insurance_limit_usd", RULES["target_insurance_limit_usd"]),
                            set_assign("max_new_authority_days", RULES["max_new_authority_days"]),
                            set_assign("min_fleet_size", RULES["min_fleet_size"]),
                        ]
                    },
                    "options": {},
                },
            },
            {
                "id": "node-3",
                "name": "Read Carrier Intake",
                "type": "n8n-nodes-base.googleSheets",
                "typeVersion": 4.5,
                "position": [660, 300],
                "parameters": {
                    "operation": "read",
                    "documentId": {"__rl": True, "value": "YOUR_SPREADSHEET_ID", "mode": "id"},
                    "sheetName": {"__rl": True, "value": "Carrier Intake", "mode": "name"},
                    "options": {"headerRow": 1},
                },
            },
            {
                "id": "node-4",
                "name": "Score & Decide",
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [880, 300],
                "parameters": {"jsCode": WORKFLOW_JS},
            },
            {
                "id": "node-5",
                "name": "Is Hold?",
                "type": "n8n-nodes-base.if",
                "typeVersion": 2.2,
                "position": [1100, 300],
                "parameters": {
                    "conditions": {
                        "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict"},
                        "conditions": [
                            {
                                "leftValue": "={{ $json.vetting_decision }}",
                                "rightValue": "HOLD",
                                "operator": {"type": "string", "operation": "equals"},
                            }
                        ],
                        "combinator": "and",
                    },
                    "options": {},
                },
            },
            {
                "id": "node-6",
                "name": "Append Hold Queue",
                "type": "n8n-nodes-base.googleSheets",
                "typeVersion": 4.5,
                "position": [1320, 200],
                "parameters": {
                    "operation": "append",
                    "documentId": {"__rl": True, "value": "YOUR_SPREADSHEET_ID", "mode": "id"},
                    "sheetName": {"__rl": True, "value": "Hold Queue", "mode": "name"},
                    "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": [], "schema": []},
                    "options": {},
                },
            },
            {
                "id": "node-7",
                "name": "Append Vetting Log",
                "type": "n8n-nodes-base.googleSheets",
                "typeVersion": 4.5,
                "position": [1320, 400],
                "parameters": {
                    "operation": "append",
                    "documentId": {"__rl": True, "value": "YOUR_SPREADSHEET_ID", "mode": "id"},
                    "sheetName": {"__rl": True, "value": "Vetting Log", "mode": "name"},
                    "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": [], "schema": []},
                    "options": {},
                },
            },
        ],
        "connections": {
            "Daily Intake Sync": {"main": [[{"node": "Vetting Rules", "type": "main", "index": 0}]]},
            "Vetting Rules": {"main": [[{"node": "Read Carrier Intake", "type": "main", "index": 0}]]},
            "Read Carrier Intake": {"main": [[{"node": "Score & Decide", "type": "main", "index": 0}]]},
            "Score & Decide": {"main": [[{"node": "Is Hold?", "type": "main", "index": 0}]]},
            "Is Hold?": {
                "main": [
                    [{"node": "Append Hold Queue", "type": "main", "index": 0}],
                    [{"node": "Append Vetting Log", "type": "main", "index": 0}],
                ]
            },
        },
    }


def workflow_json_text() -> str:
    return json.dumps(workflow_dict(), indent=2) + "\n"


def calculator_rows() -> list[list[str]]:
    return [
        ["section", "parameter", "value", "unit", "formula_or_notes"],
        ["Input", "carrier_intake_reviews_per_month", "600", "reviews/mo", "Expected monthly carrier intake rows"],
        ["Input", "hourly_ops_rate_usd", "32", "USD/hour", "Blended broker onboarding staff hourly cost"],
        ["Input", "minutes_per_manual_review", "12", "minutes", "Manual FMCSA authority, insurance and packet check"],
        ["Input", "minutes_per_automated_review", "2", "minutes", "Review time after the workflow flags exceptions"],
        ["Input", "carrier_vetting_saas_monthly_usd", "500", "USD/month", "Descartes MyCarrierPortal listed starting price (verify current pricing)"],
        ["Model", "hours_saved_per_month", "=B2*(B4-B5)/60", "hours", "Saved review time"],
        ["Model", "monthly_labor_saving_usd", "=B7*B3", "USD/month", "Value of hours saved"],
        ["Model", "monthly_total_value_usd", "=B8+B6", "USD/month", "Labor saving plus avoided vetting SaaS fee"],
        ["Input", "pack_price_usd", "99", "USD", "One-time Gumroad price"],
        ["Model", "payback_days", "=B10/(B9/30)", "days", "Days to recover the pack price"],
        ["Model", "year1_net_saving_usd", "=B9*12-B10", "USD", "First-year net value after pack price"],
        ["Model", "rows_processed_per_year", "=B2*12", "rows", "Annual intake volume"],
    ]


def calculator_csv_text() -> str:
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(calculator_rows())
    return buf.getvalue()


def notion_md_text() -> str:
    return """# FMCSA Freight Broker Intake & Carrier Ops Pack — Notion Workspace Blueprint

This blueprint sets up three linked Notion databases for carrier intake, vetting decisions and insurance follow-ups. Import the 600-row sample CSV into **Carrier Intake Pipeline** to test every view before connecting your live intake form or spreadsheet.

## Database 1: Carrier Intake Pipeline

| Property | Type | Notes / formula |
|---|---|---|
| Carrier Legal Name | Title | Legal name as shown on the FMCSA record |
| Intake ID | Text | Matches the CSV `intake_id` column |
| MC Number | Text | `MC-` prefix |
| DOT Number | Text | USDOT number |
| State | Select | Two-letter state code |
| Fleet Size | Number | Power units |
| Authority Status | Select | `ACTIVE`, `PENDING`, `REVOKED`, `INACTIVE` |
| Authority Granted Date | Date | Used by the authority-age formula |
| Insurance On File | Checkbox | Checked when a current certificate is on file |
| Insurance Limit USD | Number | Auto liability limit in dollars |
| Insurance Expiry | Date | Used by the expiry countdown formula |
| Commodity | Select | General Freight, Dry Van, Refrigerated, Flatbed, Tanker, Intermodal, LTL, Auto Hauling, Bulk |
| Intake Source | Select | Web Form, Email, Carrier Packet, Referral, Load Board |
| Last Verified | Date | Date the intake row was last checked |
| Vetting Decision | Select | `PASS`, `REVIEW`, `HOLD` |
| Risk Score | Number | 0-100 from the workflow rules |
| Hold Reason | Text | Semicolon-separated reasons from the workflow |
| Authority Age (days) | Formula | `dateBetween(now(), prop("Authority Granted Date"), "days")` |
| Days To Insurance Expiry | Formula | `dateBetween(prop("Insurance Expiry"), now(), "days")` |
| Next Review Date | Formula | `if(prop("Vetting Decision") = "PASS", dateAdd(prop("Last Verified"), 90, "days"), dateAdd(now(), 7, "days"))` |
| Underwriting Target Met | Formula | `if(prop("Insurance Limit USD") >= 1000000, "yes", "no")` |

### Saved views

1. **Needs Review** — filter `Vetting Decision is REVIEW`, sort `Risk Score` descending.
2. **Hold Queue** — filter `Vetting Decision is HOLD`, sort `Insurance Expiry` ascending.
3. **Insurance Expiring Soon** — filter `Days To Insurance Expiry is less than or equal to 30`, sort ascending.
4. **Active Passed Carriers** — filter `Vetting Decision is PASS` and `Authority Status is ACTIVE`, sort `Carrier Legal Name` A to Z.
5. **Intake Source Breakdown** — board grouped by `Intake Source`, showing count per source.
6. **High-Risk New Authorities** — filter `Authority Age (days) is less than 90` and `Risk Score is greater than or equal to 40`.

## Database 2: Vetting Log

| Property | Type | Notes |
|---|---|---|
| Vetting ID | Title | One row per workflow decision |
| Intake ID | Relation | Links to Carrier Intake Pipeline |
| Decision | Select | `PASS`, `REVIEW`, `HOLD` |
| Risk Score | Number | Copied from the workflow output |
| Reasons | Text | `hold_reason` output |
| Reviewed By | Person | Broker ops user who confirmed the decision |
| Reviewed At | Date | Timestamp of the manual check |
| Evidence Link | URL | FMCSA SAFER / QCMobile screenshot or lookup link |

Views: **Latest Decisions** (sort Reviewed At descending), **Holds Awaiting Call** (filter Decision is HOLD and Reviewed At is empty), **Audit Trail** (table sorted by Reviewed At).

## Database 3: Insurance & Authority Follow-Ups

| Property | Type | Notes |
|---|---|---|
| Follow-Up | Title | Short action, e.g. "Request updated COI" |
| Carrier | Relation | Links to Carrier Intake Pipeline |
| Due Date | Date | Follow-up deadline |
| Status | Select | `Open`, `Waiting`, `Done` |
| Channel | Select | Email, Phone, Carrier Portal |
| Notes | Text | Certificate limits, expiry date, contact name |

Views: **Open Follow-Ups** (filter Status is Open, sort Due Date ascending), **This Week** (filter Due Date is within this week), **Closed** (filter Status is Done).

## Setup steps

1. Create the three databases above, or import `fmcsa-freight-broker-intake-pack_sample_600.csv` as a new database and add the formula and relation properties.
2. Import the sample CSV into **Carrier Intake Pipeline** and confirm the select options match the column values.
3. Connect the n8n workflow's **Vetting Log** sheet to Notion later using a Notion API credential or an n8n Notion node if you want automatic sync; the workflow ships with Google Sheets targets so it runs without a Notion API key.
4. Keep **Reviewed By** and **Reviewed At** blank until a broker ops user confirms each PASS or HOLD decision manually.

## Important limit

Notion is the working queue, not the compliance system of record. Verify authority, insurance and safety data on the official FMCSA SAFER / QCMobile sources before booking a carrier, and keep your evidence links in **Vetting Log**. This blueprint is not legal advice.
"""


def playbook_md_text() -> str:
    guarantee_text = (
        f"{GUARANTEE_DAYS}-day money-back guarantee: if the pack does not do what this page says, "
        f"email {SUPPORT_EMAIL} within {GUARANTEE_DAYS} days of purchase with your Gumroad receipt "
        "and the full amount is refunded."
    )
    return f"""# FMCSA Freight Broker Intake & Carrier Ops Pack — Setup Playbook

A one-time ${PRICE_USD} operating kit for US freight brokers, freight forwarders and carrier onboarding teams. It turns raw carrier intake rows into a consistent PASS / REVIEW / HOLD queue using an importable n8n workflow, a 600-row synthetic sample CSV, a Notion blueprint, an ROI calculator and this guide.

## What is in the ZIP

- `fmcsa-freight-broker-intake-pack_workflow.json` — 7-node n8n workflow: daily schedule, editable vetting rules, Google Sheets intake read, scoring Code node, hold decision, and two Google Sheets append targets (Hold Queue and Vetting Log).
- `fmcsa-freight-broker-intake-pack_sample_600.csv` — 600 synthetic carrier intake rows across 17 columns (authority status, insurance limit and expiry, fleet size, commodity, intake source, risk score and decision).
- `NOTION_TEMPLATE.md` — three-database workspace blueprint with property types, saved views and formula text.
- `fmcsa-freight-broker-intake-pack_calculator.csv` — spreadsheet ROI model with live formulas for 600 monthly intakes.
- `PLAYBOOK.md` — this file.

## What the sample CSV is and is not

The 600 rows are generated synthetic sample data for schema and workflow testing. Every company name, MC number and DOT number is fictional. They are not real FMCSA carrier records and do not describe real carriers. Replace them with your own intake rows or lookup output before making onboarding decisions.

## Quickstart (about 15 minutes)

1. Unzip the pack into a folder you control.
2. Open `fmcsa-freight-broker-intake-pack_calculator.csv` in Excel, Google Sheets or LibreOffice. Replace the five Input values with your own volume, hourly rate and review minutes. The default 600 monthly intakes produce 100.00 hours saved per month, $3,200.00 monthly labor value, $3,700.00 monthly total value against a $500/month SaaS starting price, a 0.80-day payback on the $99 pack, and $44,301.00 first-year net value.
3. Create a Google Sheet with three tabs: `Carrier Intake`, `Hold Queue`, `Vetting Log`. Import the sample CSV into `Carrier Intake` so the header row matches the workflow's column names.
4. In n8n (cloud or self-hosted), choose **Workflows > Import from File** and pick `fmcsa-freight-broker-intake-pack_workflow.json`.
5. Connect your Google Sheets credential on the three Google Sheets nodes and replace `YOUR_SPREADSHEET_ID` with your sheet ID.
6. Open the **Vetting Rules** node and adjust the five thresholds to your brokerage's written policy: `as_of_date`, `min_insurance_limit_usd`, `target_insurance_limit_usd`, `max_new_authority_days`, `min_fleet_size`.
7. Click **Test workflow** once. Rows that fail a hard rule land in `Hold Queue`; all other scored rows land in `Vetting Log` with `vetting_decision`, `risk_score`, `authority_days` and `hold_reason` filled in.
8. Review every HOLD and REVIEW row manually against FMCSA SAFER / QCMobile, your insurance certificate requirements and your carrier packet before booking a load.

## How the scoring works

The Code node applies the same rules on every row:

- HOLD (hard rules): authority status is not ACTIVE, insurance is not on file, insurance expiry is before the as-of date, or the insurance limit is below $750,000.
- REVIEW (soft rules): insurance limit is below the $1,000,000 underwriting target, authority was granted fewer than 90 days ago, or fleet size is under 3 power units.
- PASS: no hard or soft rule fired.
- Risk score (0-100): +40 non-ACTIVE authority, +25 missing insurance, +30 expired insurance, +15 limit under $750k, +10 limit under $1M, +20 authority under 90 days, +10 fleet under 3. The score is clamped at 100.

These thresholds are defaults you can edit in one node. They are ordinary operating heuristics, not legal requirements. Your broker's written standards and insurance requirements control.

## Connecting live carrier lookup data

The workflow scores whatever rows are in your `Carrier Intake` tab. It does not include an FMCSA API key. To add live lookups, insert an HTTP Request node before **Score & Decide** that calls the FMCSA QCMobile API with your own webKey (or trigger one of our Apify FMCSA carrier census actors and map its fields into the CSV columns), then map:

- operating authority status to `authority_status`
- original authority grant date to `authority_granted_date`
- insurance on file / certificate data to `insurance_on_file`, `insurance_limit_usd` and `insurance_expiry`
- power units to `fleet_size`
- USDOT and MC numbers to `dot_number` and `mc_number`

## Column dictionary

| Column | Meaning |
|---|---|
| `intake_id` | Unique intake row ID (`CI-0001` style) |
| `carrier_legal_name` | Carrier legal name |
| `mc_number` | Motor carrier MC number |
| `dot_number` | USDOT number |
| `state` | Two-letter state code |
| `fleet_size` | Power units |
| `authority_status` | `ACTIVE`, `PENDING`, `REVOKED` or `INACTIVE` |
| `authority_granted_date` | Date authority was granted (YYYY-MM-DD) |
| `insurance_on_file` | `yes` or `no` |
| `insurance_limit_usd` | Auto liability limit in USD |
| `insurance_expiry` | Certificate expiry date (YYYY-MM-DD) |
| `commodity` | Primary commodity |
| `intake_source` | Web Form, Email, Carrier Packet, Referral or Load Board |
| `last_verified_at` | Date the intake data was last checked |
| `vetting_decision` | `PASS`, `REVIEW` or `HOLD` computed by the rules |
| `risk_score` | 0-100 computed by the rules |
| `hold_reason` | Semicolon-separated rule reasons |

## What this pack is not

- It is not a hosted SaaS portal, a live FMCSA database, or a carrier monitoring subscription. You supply the n8n instance, Google Sheet and any lookup API key you choose.
- It is not legal advice or a substitute for your broker's carrier-vetting policy. FMCSA data changes daily; verify authority, insurance and safety records at the official FMCSA SAFER / QCMobile sources before tendering a load.
- It does not fetch or store real carrier contact lists. The 600-row CSV is synthetic sample data.

## Price, guarantee, support and license

One-time purchase of ${PRICE_USD} with instant ZIP download. Gumroad is the merchant of record and issues the VAT or sales-tax invoice at checkout.

{guarantee_text}

Support: {SUPPORT_EMAIL}. License: one team, unlimited internal carriers; resale or redistribution of the files is not allowed.
"""


def build(write: bool = True) -> dict:
    rows = generate_rows()
    texts = {
        SAMPLE_CSV: sample_csv_text(rows),
        WORKFLOW: workflow_json_text(),
        CALCULATOR: calculator_csv_text(),
        NOTION: notion_md_text(),
        PLAYBOOK: playbook_md_text(),
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(PACK_FILES, key=lambda p: PACK_FILES[p]):
            info = zipfile.ZipInfo(PACK_FILES[path], date_time=ZIP_STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, texts[path].encode("utf-8"))
    zip_bytes = buf.getvalue()
    if write:
        PACK.mkdir(parents=True, exist_ok=True)
        ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        for path, text in texts.items():
            path.write_text(text, encoding="utf-8")
        ZIP_PATH.write_bytes(zip_bytes)
    return {
        "zip": hashlib.sha256(zip_bytes).hexdigest(),
        "zipBytes": len(zip_bytes),
        "rows": len(rows),
        "columns": len(COLUMNS),
        "decisions": {d: sum(1 for r in rows if r["vetting_decision"] == d) for d in ("PASS", "REVIEW", "HOLD")},
    }


def check() -> list[str]:
    bad: list[str] = []
    rows = generate_rows()
    texts = {
        SAMPLE_CSV: sample_csv_text(rows),
        WORKFLOW: workflow_json_text(),
        CALCULATOR: calculator_csv_text(),
        NOTION: notion_md_text(),
        PLAYBOOK: playbook_md_text(),
    }
    for path, text in texts.items():
        if not path.is_file():
            bad.append(f"missing {path.relative_to(ROOT)}")
        elif path.read_text(encoding="utf-8") != text:
            bad.append(f"stale {path.relative_to(ROOT)}")
    if not ZIP_PATH.is_file():
        bad.append(f"missing {ZIP_PATH.relative_to(ROOT)}")
    else:
        with zipfile.ZipFile(io.BytesIO(ZIP_PATH.read_bytes())) as zf:
            if set(zf.namelist()) != set(PACK_FILES.values()):
                bad.append("ZIP contents differ from the promised five files")
            else:
                for path, name in PACK_FILES.items():
                    if zf.read(name).decode("utf-8") != texts[path]:
                        bad.append(f"ZIP member {name} is stale")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail when committed pack files are stale")
    args = ap.parse_args(argv)
    if args.check:
        bad = check()
        if bad:
            print("FAIL")
            for item in bad:
                print(f"  - {item}")
            return 1
        print("PASS committed pack is current")
        return 0
    manifest = build(write=True)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
