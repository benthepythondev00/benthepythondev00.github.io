#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Relocate.me Jobs Ops Pack
($79 one-time, Gumroad /l/pnjpnt).

Generates under packs/relocate-me-jobs-ops/:
  - index.html                                     (Owned-domain Product Rich Pin landing page)
  - guide/index.html                               (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                        (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                          (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                    (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                         (Structured catalog manifest + SHA256 + dHashes)
  - pin-relocate-change-ledger-2x3.png/.webp       (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-relocate-n8n-pipeline-2x3.png/.webp
  - pin-relocate-year1-cost-2x3.png/.webp
And Markdown twin:
  - packs/relocate-me-jobs-ops.md

Usage:
  python3 scripts/build_relocate_me_jobs_pinterest_assets.py --dry-run
  python3 scripts/build_relocate_me_jobs_pinterest_assets.py --write
  python3 scripts/build_relocate_me_jobs_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "relocate-me-jobs-ops"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/relocate-me-jobs-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/pnjpnt"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-18"
PUBLISHED_ISO = "2026-12-18T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = "Relocate.me Jobs Ops Pack"
PRICE_USD = 79
PRICE_STR = "79.00"
ZIP_SIZE = "6.71 KB"
ZIP_BYTES = 6709
EXTRACTED_BYTES = 54366
CSV_ROWS = 500
CSV_COLS = 5
CSV_SERIES = 167
CSV_FLAGS_AT_10 = 333
CSV_FLAGS_AT_20 = 166
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Live Gumroad cover and all 33 existing sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "gumroad-relocate-cover": "69c989c981191e01",
    "cellwork-all-three-pin-01": "8684b2989a9a8a88",
    "cellwork-all-three-pin-02": "6b7f1d0d3d3e0e61",
    "cellwork-all-three-pin-03": "8880a783c29a5ac5",
    "cellwork-debt-pin-01": "9aa0b427a38c8ca2",
    "cellwork-debt-pin-02": "373f5f5d4f3f7761",
    "cellwork-debt-pin-03": "a6e08390d8da198a",
    "cellwork-trade-pin-01": "737a925fd9aeae8a",
    "cellwork-trade-pin-02": "333b4b3b661b4b47",
    "cellwork-trade-pin-03": "86808684a25b5939",
    "chrome-mv3-pin-01": "8cc4a6c0c8d8889a",
    "chrome-mv3-pin-02": "736f1f0f1f1d5961",
    "chrome-mv3-pin-03": "5d5e028282989884",
    "douyin-pin-01": "46c29809091a5ac4",
    "douyin-pin-02": "357d795937634b2d",
    "douyin-pin-03": "b6d68585b2b64d82",
    "ecom-pricing-pin-01": "66e19a5355434945",
    "ecom-pricing-pin-02": "2d2df2dcf2b3caac",
    "ecom-pricing-pin-03": "6b738388b0259911",
    "wholesaler-ops-pin-01": "82b0a4ea4888a086",
    "wholesaler-ops-pin-02": "7b5f4e4f4f4b2d59",
    "wholesaler-ops-pin-03": "696d82b29898a646",
    "snapchat-stories-pin-01": "8682b89d919a1a83",
    "snapchat-stories-pin-02": "616d715977638c29",
    "snapchat-stories-pin-03": "86a28784849a9a03",
    "tech-stack-pin-01": "5567f2964b96b459",
    "tech-stack-pin-02": "737f1d0d1f4b4b24",
    "tech-stack-pin-03": "998a8282305b6766",
    "threads-pin-01": "91808616a6aa1aa3",
    "threads-pin-02": "6d5d290d33770d09",
    "threads-pin-03": "4d5c82a280cab4b5",
    "yahoo-finance-pin-01": "b1a69aa223238292",
    "yahoo-finance-pin-02": "514d7d5b4f6d3659",
    "yahoo-finance-pin-03": "a6a62383869a9a23",
}

SAMPLE_CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]

# Exact first 12 rows (4 distinct series) of products/relocate-me-jobs-ops-pack/relocate-me-jobs-ops-pack_sample_500.csv
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "relocate-me-jobs-ops-pack-0001", "entity_name": "Synthetic Recruiting Ops Record 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0001", "entity_name": "Synthetic Recruiting Ops Record 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0001", "entity_name": "Synthetic Recruiting Ops Record 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0002", "entity_name": "Synthetic Recruiting Ops Record 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0002", "entity_name": "Synthetic Recruiting Ops Record 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0002", "entity_name": "Synthetic Recruiting Ops Record 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0003", "entity_name": "Synthetic Recruiting Ops Record 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0003", "entity_name": "Synthetic Recruiting Ops Record 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0003", "entity_name": "Synthetic Recruiting Ops Record 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0004", "entity_name": "Synthetic Recruiting Ops Record 4", "metric_value": "400.00", "currency": "USD", "captured_at": "2026-12-01T11:30:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0004", "entity_name": "Synthetic Recruiting Ops Record 4", "metric_value": "440.00", "currency": "USD", "captured_at": "2026-12-01T11:45:00Z"},
    {"id": "relocate-me-jobs-ops-pack-0004", "entity_name": "Synthetic Recruiting Ops Record 4", "metric_value": "328.00", "currency": "USD", "captured_at": "2026-12-01T12:00:00Z"},
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "relocate-jobs-ops-pin-01-change-ledger",
        "stem": "pin-relocate-change-ledger-2x3",
        "rich_pin_type": "product",
        "title": "Relocate.me Jobs Ops Pack ($79 Once): n8n Change Ledger & 500-Row CSV",
        "pinTitle": "Relocate.me Jobs Ops Pack ($79): n8n JSON & 500-Row CSV",
        "description": (
            "Offline manual change-review kit for Recruiting Ops: importable 3-node n8n JSON workflow "
            "(flags +10% and -25.45% with zero credentials), 500-row 5-column synthetic CSV across 167 "
            "series, Notion 3-view blueprint, ROI calculator CSV, and playbook. $79 one-time ZIP."
        ),
        "alt": (
            "Vertical 2:3 Relocation Dispatch Dossier poster for Relocate.me Jobs Ops Pack "
            "showing the 3-step metric signal strip (+10.00% and -25.45% flags), 5 ZIP files, and $79 price"
        ),
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_relocate_change_ledger"
        ),
        "custom_label_0": "relocate_jobs_ops",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "relocate-jobs-ops-pin-02-n8n-pipeline",
        "stem": "pin-relocate-n8n-pipeline-2x3",
        "rich_pin_type": "article",
        "title": "3-Node Offline n8n Relocation Jobs Pipeline & Schema Setup Guide",
        "pinTitle": "3-Node Offline n8n Recruiting Pipeline & Conflict Guard",
        "description": (
            "Step-by-step setup guide: import the 3-node n8n workflow, verify +10.00% and -25.45% "
            "change flags offline with zero API keys, enforce same-timestamp conflict guards, "
            "and wire Notion Table, Pipeline, and Alerts views for Recruiting Ops."
        ),
        "alt": (
            "Vertical 2:3 dark maritime architectural diagram of the 3-node offline n8n pipeline "
            "from Run example through Sample observations to Flag material changes with conflict guard"
        ),
        "link": (
            f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_relocate_n8n_pipeline"
        ),
        "custom_label_0": "n8n_setup_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "relocate-jobs-ops-pin-03-year1-cost",
        "stem": "pin-relocate-year1-cost-2x3",
        "rich_pin_type": "product",
        "title": "Recruiting Ops Software Spend: $79 One-Time Kit vs $3,588-$8,628/Yr SaaS",
        "pinTitle": "Recruiting Ops Cost: $79 Once vs $3,588-$8,628/Yr Suites",
        "description": (
            "Verified Dec 18, 2026 Year-1 software spend comparison: $79 one-time Relocate.me Jobs "
            "Ops Pack versus Workable Standard ($3,588/yr), Ashby Foundations ($4,320/yr), "
            "Workable Premier and Deel EOR ($7,188/yr), and Workable Enterprise ($8,628/yr) with 3.95-day payback."
        ),
        "alt": (
            "Vertical 2:3 Year-1 recruiting software spend benchmark chart comparing the $79 one-time "
            "Relocate.me Jobs Ops Pack against Workable, Ashby, and Deel annual plans with ROI math"
        ),
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_relocate_year1_cost#compare"
        ),
        "custom_label_0": "year1_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

WORKFLOW_SNIPPET = """{
  "name": "Relocate.me Jobs Ops Pack - Review changes",
  "active": false,
  "nodes": [
    { "id": "node-1", "name": "Run example", "type": "n8n-nodes-base.manualTrigger" },
    { "id": "node-2", "name": "Sample observations", "type": "n8n-nodes-base.code",
      "jsCode": "return [100, 110, 82].map((metric_value, i) => ({json: {id: 'demo-1', entity_name: 'Synthetic example', currency: 'USD', metric_value, captured_at: '2026-12-0' + (i+1) + 'T09:00:00Z'}}));" },
    { "id": "node-3", "name": "Flag material changes", "type": "n8n-nodes-base.code",
      "jsCode": "const minimumPercent = 10; /* groups by [id, currency], sorts by captured_at, throws on same-timestamp conflict or non-positive metric_value, flags |change| >= minimumPercent */" }
  ],
  "settings": { "executionOrder": "v1" }
}"""

NOTION_SNIPPET = """# Relocate.me Jobs Ops Pack - Notion Workspace Blueprint

## Relocate.me Jobs Ops Pack - Master Dashboard
- View: Table
- View: Pipeline
- View: Alerts"""

CALCULATOR_SNIPPET = """section,parameter,default_value,formula_or_notes
Inputs,monthly_records,500,Expected records processed per month
Inputs,hourly_analyst_rate_usd,65.00,Blended ops team hourly cost
Inputs,minutes_saved_per_record,0,Enter measured minutes saved per observation
Inputs,monthly_cost_usd,0,Include subscriptions and review time
Model,hours_saved_per_month,=C2*C4/60,Records times minutes divided by 60
Summary,net_monthly_savings_usd,=C6*C3-C5,Labor savings less ongoing cost"""

PLAYBOOK_SNIPPET = """# Relocate.me Jobs Ops Pack - Setup Playbook
- Vertical: recruiting_ops
- Workflow: relocate-me-jobs-ops-pack_workflow.json (2,728 B)
- Dataset: relocate-me-jobs-ops-pack_sample_500.csv (500 rows, 49,770 B)
- Notion blueprint: NOTION_TEMPLATE.md (156 B)
- Calculator CSV: relocate-me-jobs-ops-pack_calculator.csv (477 B)

Quickstart:
1. Open n8n and import the JSON workflow file.
2. Run manually without credentials. Flags +10% and -25.45%. No external request is made.
3. Replace Sample observations with a CSV reader (id, entity_name, metric_value, currency, captured_at).
4. Set minimumPercent in Flag material changes. Conflicting timestamps stop the run.
5. Import the calculator CSV with formulas enabled. 600 records at $65/hr, 1 min/row, $50/mo -> $600 net/mo."""

COMPETITOR_ROWS = [
    ("Relocate.me Jobs Ops Pack", "$79 one-time ZIP", "$79", "Offline n8n change-review + 500-row schema + Notion blueprint + ROI sheet", "No live job feed or hosted ATS"),
    ("Workable Recruiting Standard (1-20 staff)", "$299/mo billed annually", "$3,588", "Hosted ATS + job distribution for small teams", "Recurring annual contract; texting/assessments extra"),
    ("Ashby Foundations (1-25 staff)", "$360/mo billed annually (10% off $400)", "$4,320", "All-in-one ATS, CRM, scheduling, and analytics", "Scales by company headcount up to $900/mo"),
    ("Workable Recruiting Premier (1-20 staff)", "$599/mo billed annually", "$7,188", "ATS + native texting, video interviews, SSO, advanced reporting", "Annual lock-in; scales with headcount brackets"),
    ("Deel Global Hiring EOR (1 hire)", "$599/employee/mo", "$7,188", "Employer of Record payroll and local legal compliance in 130+ countries", "Per-hire monthly fee; excludes gross salary & statutory taxes"),
    ("Workable Recruiting Enterprise (1-20 staff)", "$719/mo billed annually", "$8,628", "Custom reporting suite, multi-source BI links, granular roles", "Annual enterprise spend for teams needing full ATS"),
]

FAQS: list[tuple[str, str]] = [
    (
        "Does the $79 Relocate.me Jobs Ops Pack include a live Relocate.me scraper or job database?",
        "No. The 6.71 KB ZIP is an offline workflow and schema kit with 500 synthetic test rows across 167 series. It makes zero external requests and contains no live job listings, API keys, or data licenses. Bring your own authorized CSV exports or pair it separately with the standalone Apify Relocate.me Jobs Scraper.",
    ),
    (
        "How does the 3-node n8n workflow handle duplicate timestamps or bad rows?",
        "Node 3 (Flag material changes) validates every row for non-empty id, currency, valid ISO-8601 captured_at, and strictly positive metric_value. It groups records by [id, currency] and halts with 'Conflicting observations at one time' if two different numbers share the exact same timestamp, preventing silent overwrites.",
    ),
    (
        "What does the 500-row synthetic CSV test in practice?",
        "The 500 rows represent 167 distinct series (relocate-me-jobs-ops-pack-0001 through -0167) with three timestamped snapshots per series. At the default 10% threshold it triggers 333 material change flags (+10.00% and -25.45%); at 20% it triggers 166 flags (-25.45%). The ungated 12-row sample CSV on this page reproduces the first 4 series.",
    ),
    (
        "How does this pack pair with other Recruiting Ops kits on Listingrail?",
        "Relocate.me Jobs Ops Pack shares the same 5-column change-review contract (id, entity_name, metric_value, currency, captured_at) used across Listingrail's Recruiting Ops workflows, so teams can combine it with the B2B Recruiting Sourcing & ATS Ops Pack or the Remote Jobs Ops Pack without rewriting n8n expressions.",
    ),
    (
        "How is the 3.95-day payback calculated?",
        "Using the playbook's benchmark inputs (600 records/month, $65/hour blended ops rate, 1 minute saved per record, $50/month ongoing review cost), hours_saved_per_month = 600 * 1 / 60 = 10.0 hours and net_monthly_savings_usd = 10.0 * 65 - 50 = $600/month. Dividing the $79 one-time price by $20/day equals 3.95 days.",
    ),
    (
        "Is this pack affiliated with Relocate.me?",
        "No. Relocate.me Jobs Ops Pack is an independent third-party Recruiting Ops workflow kit published by benthepythondev on Gumroad (Merchant of Record). It is not affiliated with, sponsored by, or endorsed by Relocate.me.",
    ),
]


def dhash(image_path: Path) -> str:
    """Compute 64-bit difference hash (16 hex chars)."""
    with Image.open(image_path) as im:
        g = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = []
    for y in range(8):
        for x in range(8):
            bits.append("1" if px[y * 9 + x] > px[y * 9 + x + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_sample_csv_text() -> str:
    lines = [",".join(SAMPLE_CSV_HEADERS)]
    for r in SAMPLE_CSV_ROWS:
        lines.append(",".join(r[c] for c in SAMPLE_CSV_HEADERS))
    return "\n".join(lines) + "\n"


def compute_sample_flags(minimum_percent: float = 10.0) -> list[dict[str, Any]]:
    """Mirror exact Node 3 JS logic on the 12-row sample CSV."""
    series: dict[tuple[str, str], dict[str, tuple[float, dict[str, str]]]] = {}
    for row in SAMPLE_CSV_ROWS:
        val = float(row["metric_value"])
        if val <= 0:
            raise ValueError("metric_value must be positive")
        key = (row["id"], row["currency"])
        pts = series.setdefault(key, {})
        ts = row["captured_at"]
        if ts in pts and pts[ts][0] != val:
            raise ValueError("Conflicting observations at one time")
        pts[ts] = (val, row)

    results: list[dict[str, Any]] = []
    for pts in series.values():
        ordered = sorted(pts.items(), key=lambda kv: kv[0])
        for i in range(1, len(ordered)):
            prev_val = ordered[i - 1][1][0]
            cur_val, cur_row = ordered[i][1]
            pct = round(100.0 * (cur_val - prev_val) / prev_val, 2)
            if abs(pct) >= minimum_percent:
                results.append(
                    {
                        **cur_row,
                        "previous": prev_val,
                        "change_percent": pct,
                    }
                )
    return results


def compute_playbook_roi(
    monthly_records: float = 600.0,
    hourly_rate_usd: float = 65.0,
    minutes_saved_per_record: float = 1.0,
    monthly_cost_usd: float = 50.0,
    pack_price_usd: float = float(PRICE_USD),
) -> dict[str, float]:
    """Mirror exact calculator CSV formulas: C6 = C2*C4/60, C7 = C6*C3-C5."""
    hours_saved = round(monthly_records * minutes_saved_per_record / 60.0, 2)
    net_monthly = round(hours_saved * hourly_rate_usd - monthly_cost_usd, 2)
    payback_days = round(pack_price_usd / (net_monthly / 30.0), 2) if net_monthly > 0 else 0.0
    year1_net = round(net_monthly * 12.0 - pack_price_usd, 2)
    return {
        "hours_saved_per_month": hours_saved,
        "net_monthly_savings_usd": net_monthly,
        "payback_days": payback_days,
        "year1_net_after_pack_usd": year1_net,
    }


def _pinterest_save_url(pin: dict[str, Any]) -> str:
    q = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{q}"


def _font_links() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Bricolage+Grotesque:wght@600;700&family=JetBrains+Mono:wght@400;500;600'
        '&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Poster 1 (1400x2100): Bright Dossier Paper + Consular Cobalt Header + Signal Strip."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_font_links()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F4F6FA; color: #0E1726;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: flex; flex-direction: column;
  }}
  .top-band {{
    background: #1446A0; color: #FFFFFF;
    padding: 76px 86px 72px;
    display: flex; flex-direction: column; gap: 28px;
  }}
  .brand-row {{
    display: flex; justify-content: space-between; align-items: center;
    font-size: 24px; font-weight: 600; letter-spacing: 0.01em; color: #D8E4FA;
  }}
  .price-stamp {{
    background: #FFFFFF; color: #0E1726;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 30px; font-weight: 700;
    padding: 14px 28px;
  }}
  h1 {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 86px; font-weight: 700; line-height: 0.98;
    letter-spacing: -0.03em; color: #FFFFFF;
  }}
  .sub {{
    font-size: 32px; line-height: 1.38; color: #E2ECFF; max-width: 1120px;
  }}
  .main {{
    padding: 64px 86px; flex: 1;
    display: flex; flex-direction: column; justify-content: space-between; gap: 44px;
  }}
  .strip-box {{
    background: #FFFFFF; padding: 48px 52px;
    border-left: 12px solid #1446A0;
  }}
  .strip-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 36px;
  }}
  .strip-title {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 38px; font-weight: 700; color: #0E1726;
  }}
  .strip-meta {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px; color: #475569;
  }}
  .signal-row {{
    display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px;
  }}
  .sig {{
    background: #EBEEF3; padding: 30px 28px;
    display: flex; flex-direction: column; gap: 14px;
  }}
  .sig-up {{ background: #E6F4EE; }}
  .sig-drop {{ background: #FCEAEA; }}
  .sig-ts {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 21px; color: #475569;
  }}
  .sig-val {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 62px; font-weight: 700; color: #0E1726;
    font-variant-numeric: tabular-nums;
  }}
  .sig-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px; font-weight: 600;
  }}
  .tag-base {{ color: #334155; }}
  .tag-up {{ color: #0B6E4F; }}
  .tag-drop {{ color: #B91C1C; }}
  .manifest {{
    background: #0E1726; color: #FFFFFF; padding: 44px 52px;
  }}
  .manifest-h {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 34px; font-weight: 700; margin-bottom: 26px; color: #FFFFFF;
  }}
  .file-grid {{
    display: grid; grid-template-columns: 1.5fr 0.7fr 1.2fr; row-gap: 18px; column-gap: 24px;
    font-size: 24px; align-items: center;
  }}
  .fn {{ font-family: 'JetBrains Mono', monospace; color: #93C5FD; font-size: 22px; }}
  .fs {{ font-family: 'JetBrains Mono', monospace; color: #CBD5E1; font-size: 21px; text-align: right; }}
  .fd {{ color: #F1F5F9; font-size: 23px; }}
  .foot {{
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 24px; border-top: 3px solid #CBD5E1;
    font-size: 26px; font-weight: 600; color: #1E293B;
  }}
  .foot-url {{ font-family: 'JetBrains Mono', monospace; color: #1446A0; font-size: 25px; }}
</style>
</head>
<body>
  <div class="top-band">
    <div class="brand-row">
      <span>Listingrail Ops Packs | Recruiting &amp; Relocation Ops</span>
      <span class="price-stamp">$79 ONE-TIME</span>
    </div>
    <h1>Relocate.me Jobs<br>Ops Pack</h1>
    <p class="sub">Offline n8n change-review workflow, 500-row 5-column test CSV across 167 series, Notion 3-view blueprint, and ROI spreadsheet.</p>
  </div>

  <div class="main">
    <div class="strip-box">
      <div class="strip-head">
        <div class="strip-title">Built-in 3-step metric diff demo</div>
        <div class="strip-meta">minimumPercent = 10% | 0 API keys</div>
      </div>
      <div class="signal-row">
        <div class="sig">
          <div class="sig-ts">2026-12-01 09:00Z</div>
          <div class="sig-val">100.00</div>
          <div class="sig-tag tag-base">BASELINE SERIES</div>
        </div>
        <div class="sig sig-up">
          <div class="sig-ts">2026-12-02 09:00Z</div>
          <div class="sig-val">110.00</div>
          <div class="sig-tag tag-up">+10.00% FLAGGED</div>
        </div>
        <div class="sig sig-drop">
          <div class="sig-ts">2026-12-03 09:00Z</div>
          <div class="sig-val">82.00</div>
          <div class="sig-tag tag-drop">-25.45% FLAGGED</div>
        </div>
      </div>
      <div style="margin-top:30px; padding-top:24px; border-top:2px solid #E2E8F0; display:flex; justify-content:space-between; font-family:'JetBrains Mono',monospace; font-size:21px; color:#334155;">
        <span>Key: [id, currency] + ISO captured_at</span>
        <span>500 rows: 333 flags at 10% | 166 at 20%</span>
      </div>
    </div>

    <div class="manifest">
      <div class="manifest-h">5 verified files inside the 6.71 KB ZIP (54,366 B extracted)</div>
      <div class="file-grid">
        <div class="fn">..._workflow.json</div><div class="fs">2,728 B</div><div class="fd">3-node offline n8n change detector</div>
        <div class="fn">..._sample_500.csv</div><div class="fs">49,770 B</div><div class="fd">500 rows, 167 series, 333 flags at 10%</div>
        <div class="fn">NOTION_TEMPLATE.md</div><div class="fs">156 B</div><div class="fd">Table, Pipeline, and Alerts views</div>
        <div class="fn">..._calculator.csv</div><div class="fs">477 B</div><div class="fd">C6/C7 savings &amp; payback model</div>
        <div class="fn">PLAYBOOK.md</div><div class="fs">1,235 B</div><div class="fd">5-step manual test &amp; rollout guide</div>
      </div>
    </div>

    <div class="foot">
      <span>Free 12-row CSV + live simulator on page</span>
      <span class="foot-url">listingrail.com/packs/relocate-me-jobs-ops/</span>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Poster 2 (1400x2100): Deep Maritime Blueprint of the 3-Node n8n Pipeline + MIT CLI."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_font_links()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #0E1726; color: #F8FAFC;
    font-family: 'Plus Jakarta Sans', sans-serif;
    padding: 84px 86px 76px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .hdr {{ display: flex; flex-direction: column; gap: 22px; }}
  .meta-top {{
    display: flex; justify-content: space-between; align-items: center;
    font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #93C5FD;
  }}
  h1 {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 80px; font-weight: 700; line-height: 1.0; letter-spacing: -0.03em;
    color: #FFFFFF;
  }}
  .lead {{ font-size: 31px; line-height: 1.4; color: #CBD5E1; max-width: 1150px; }}
  .nodes {{ display: flex; flex-direction: column; gap: 28px; }}
  .node {{
    background: #17253B; padding: 38px 44px;
    border-left: 10px solid #3B82F6;
    display: grid; grid-template-columns: 110px 1fr; gap: 28px; align-items: center;
  }}
  .node-3 {{ border-left-color: #10B981; background: #132A2E; }}
  .n-num {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 64px; font-weight: 700; color: #60A5FA; line-height: 1;
  }}
  .node-3 .n-num {{ color: #34D399; }}
  .n-title {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 40px; font-weight: 700; color: #FFFFFF; margin-bottom: 10px;
  }}
  .n-desc {{ font-size: 25px; line-height: 1.42; color: #CBD5E1; }}
  .n-code {{
    margin-top: 14px; font-family: 'JetBrains Mono', monospace;
    font-size: 21px; color: #93C5FD; background: #0B1320; padding: 14px 18px;
  }}
  .guard-grid {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
  }}
  .guard-box {{
    background: #2A161B; border-left: 10px solid #EF4444; padding: 34px 36px;
  }}
  .cli-box {{
    background: #162235; border-left: 10px solid #93C5FD; padding: 34px 36px;
  }}
  .box-h {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 32px; font-weight: 700; color: #FFFFFF; margin-bottom: 14px;
  }}
  .box-p {{ font-size: 24px; line-height: 1.45; color: #E2E8F0; }}
  .foot {{
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 28px; border-top: 2px solid #293952;
    font-size: 25px; color: #94A3B8;
  }}
  .foot strong {{ color: #FFFFFF; font-family: 'JetBrains Mono', monospace; }}
</style>
</head>
<body>
  <div class="hdr">
    <div class="meta-top">
      <span>SETUP GUIDE | ARTICLE RICH PIN</span>
      <span>ZERO CREDENTIALS REQUIRED</span>
    </div>
    <h1>3-Node Offline n8n<br>Relocation Ops Flow</h1>
    <p class="lead">Import one JSON file, validate 500 synthetic job-ops observations offline, and stop conflicting timestamps before they hit Notion.</p>
  </div>

  <div class="nodes">
    <div class="node">
      <div class="n-num">01</div>
      <div>
        <div class="n-title">Run example (Manual Trigger)</div>
        <div class="n-desc">Executes locally on import with zero OAuth tokens, scrapers, or API keys. Swap for a Schedule Trigger in production.</div>
      </div>
    </div>
    <div class="node">
      <div class="n-num">02</div>
      <div>
        <div class="n-title">Sample observations (Code Node)</div>
        <div class="n-desc">Emits the 5-column contract for demo-1 (100, 110, 82 USD). Replace with your CSV Binary Read or Google Sheets node.</div>
        <div class="n-code">id, entity_name, metric_value, currency, captured_at</div>
      </div>
    </div>
    <div class="node node-3">
      <div class="n-num">03</div>
      <div>
        <div class="n-title">Flag material changes (Code Node)</div>
        <div class="n-desc">Groups by [id, currency], sorts by ISO timestamp, and outputs every consecutive swing at or above minimumPercent (10%).</div>
        <div class="n-code">Output: +10.00% (100 -> 110) | -25.45% (110 -> 82)</div>
      </div>
    </div>
  </div>

  <div class="guard-grid">
    <div class="guard-box">
      <div class="box-h">Conflict Halt Guard</div>
      <div class="box-p">Two different values for one [id, currency] at the same captured_at throw an explicit error instead of silently overwriting history.</div>
    </div>
    <div class="cli-box">
      <div class="box-h">Notion 3-View Blueprint</div>
      <div class="box-p">Route flagged rows directly into Table, Pipeline, and Alerts views and pair with the 500-row CSV schema and ROI sheet.</div>
    </div>
  </div>

  <div class="foot">
    <span>Full guide &amp; live browser simulator</span>
    <strong>listingrail.com/packs/relocate-me-jobs-ops/guide/</strong>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Poster 3 (1400x2100): Year-1 Cost Benchmark Split Canvas (Cobalt Left Accent + Data Bars)."""
    bars = [
        ("Relocate.me Jobs Ops Pack", "$79 once", 79, "#1446A0", "#FFFFFF", True),
        ("Workable Standard (1-20 staff)", "$3,588/yr", 3588, "#334155", "#FFFFFF", False),
        ("Ashby Foundations (1-25 staff)", "$4,320/yr", 4320, "#475569", "#FFFFFF", False),
        ("Workable Premier (1-20 staff)", "$7,188/yr", 7188, "#64748B", "#FFFFFF", False),
        ("Deel Global Hiring EOR (1 hire)", "$7,188/yr", 7188, "#64748B", "#FFFFFF", False),
        ("Workable Enterprise (1-20 staff)", "$8,628/yr", 8628, "#0E1726", "#FFFFFF", False),
    ]
    max_val = 8628
    bar_html = []
    for label, price_lbl, val, bg, fg, is_ours in bars:
        pct = max(8, round(val / max_val * 100, 1))
        row_cls = "bar-row ours" if is_ours else "bar-row"
        bar_html.append(
            f'<div class="{row_cls}">'
            f'  <div class="bar-head"><span class="bar-name">{html.escape(label)}</span>'
            f'  <span class="bar-price">{html.escape(price_lbl)}</span></div>'
            f'  <div class="track"><div class="fill" style="width:{pct}%; background:{bg};"></div></div>'
            f'</div>'
        )
    bars_joined = "\n".join(bar_html)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_font_links()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FFFFFF; color: #0E1726;
    font-family: 'Plus Jakarta Sans', sans-serif;
    display: grid; grid-template-columns: 76px 1fr;
  }}
  .rail {{ background: #1446A0; }}
  .canvas {{
    padding: 84px 86px 76px 78px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .top {{ display: flex; flex-direction: column; gap: 22px; }}
  .kicker {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 23px; font-weight: 600; color: #1446A0;
  }}
  h1 {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 80px; font-weight: 700; line-height: 1.0; letter-spacing: -0.03em;
  }}
  .sub {{ font-size: 29px; line-height: 1.4; color: #475569; }}
  .chart {{ display: flex; flex-direction: column; gap: 30px; }}
  .bar-row {{ display: flex; flex-direction: column; gap: 12px; }}
  .bar-row.ours {{ background: #EDF3FF; padding: 26px 28px; }}
  .bar-head {{
    display: flex; justify-content: space-between; align-items: baseline; gap: 16px;
  }}
  .bar-name {{ font-size: 27px; font-weight: 600; color: #0E1726; }}
  .bar-price {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px; font-weight: 600; color: #0E1726;
    font-variant-numeric: tabular-nums;
  }}
  .ours .bar-price {{ color: #1446A0; font-size: 34px; }}
  .track {{ height: 34px; background: #EBEEF3; width: 100%; }}
  .fill {{ height: 100%; }}
  .roi-band {{
    background: #0E1726; color: #FFFFFF; padding: 44px 48px;
    display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 28px;
  }}
  .stat-val {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 56px; font-weight: 700; color: #93C5FD;
    font-variant-numeric: tabular-nums;
  }}
  .stat-lbl {{ font-size: 22px; color: #CBD5E1; margin-top: 8px; line-height: 1.35; }}
  .foot {{
    display: flex; justify-content: space-between; align-items: center; gap: 28px;
    padding-top: 24px; border-top: 3px solid #E2E8F0;
    font-size: 22px; color: #475569;
  }}
  .foot strong {{ font-family: 'JetBrains Mono', monospace; color: #1446A0; white-space: nowrap; font-size: 21px; }}
</style>
</head>
<body>
  <div class="rail"></div>
  <div class="canvas">
    <div class="top">
      <div class="kicker">VERIFIED DEC 18, 2026 | YEAR-1 SOFTWARE SPEND</div>
      <h1>$79 One-Time Kit vs<br>$3,588-$8,628/Yr Suites</h1>
      <p class="sub">When your team only needs repeatable CSV change detection and Notion alerts, you do not need another $299-$719/mo SaaS seat.</p>
    </div>

    <div class="chart">
      {bars_joined}
    </div>

    <div class="roi-band">
      <div>
        <div class="stat-val">3.95 days</div>
        <div class="stat-lbl">Payback at 600 rows/mo, $65/hr, 1 min/row, $50/mo cost</div>
      </div>
      <div>
        <div class="stat-val">$600/mo</div>
        <div class="stat-lbl">Net monthly labor savings from C7 = C6*C3-C5</div>
      </div>
      <div>
        <div class="stat-val">$7,121</div>
        <div class="stat-lbl">Modeled Year-1 net savings after $79 pack cost</div>
      </div>
    </div>

    <div class="foot">
      <span>Pricing verified Dec 18, 2026 (ATS/EOR suites cover wider HR scope)</span>
      <strong>listingrail.com/packs/relocate-me-jobs-ops/</strong>
    </div>
  </div>
</body>
</html>"""


def _render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 1400x2100 PNGs via headless Chromium and encode 1000x1500 WebPs."""
    posters = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }
    render_script = """
const fs = require('fs');
let pw;
for (const p of ['playwright', '/home/paseo/.pw/node_modules/playwright', '/home/paseo/.pw/node_modules/playwright-core']) {
  try { pw = require(p); break; } catch {}
}
if (!pw) { console.error('Playwright not found'); process.exit(1); }
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
(async () => {
  const browser = await pw.chromium.launch({ headless: true, args: ['--disable-dev-shm-usage'] });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1400, height: 2100 }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    for (const job of jobs) {
      await page.goto('file://' + job.htmlPath, { waitUntil: 'networkidle', timeout: 30000 });
      await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
      await page.waitForTimeout(300);
      await page.screenshot({ path: job.pngPath, fullPage: false });
    }
    await ctx.close();
  } finally {
    await browser.close();
  }
})();
"""
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        jobs = []
        for stem, markup in posters.items():
            html_path = tmp / f"{stem}.html"
            html_path.write_text(markup, encoding="utf-8")
            jobs.append({"stem": stem, "htmlPath": str(html_path), "pngPath": str(out_dir / f"{stem}.png")})
        manifest_path = tmp / "jobs.json"
        manifest_path.write_text(json.dumps(jobs), encoding="utf-8")
        script_path = tmp / "render.js"
        script_path.write_text(render_script, encoding="utf-8")
        subprocess.run(["node", str(script_path), str(manifest_path)], check=True)

    meta: dict[str, dict[str, Any]] = {}
    for spec in PIN_SPECS:
        stem = spec["stem"]
        png_path = out_dir / f"{stem}.png"
        webp_path = out_dir / f"{stem}.webp"
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            if rgb.size != PNG_SIZE:
                rgb = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                rgb.save(png_path, format="PNG", optimize=True)
            small = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
            quality = 82
            while quality >= 60:
                small.save(webp_path, format="WEBP", quality=quality, method=6)
                if webp_path.stat().st_size <= MAX_WEBP_BYTES:
                    break
                quality -= 6
        meta[stem] = {
            "pngBytes": png_path.stat().st_size,
            "webpBytes": webp_path.stat().st_size,
            "pngSha256": sha256_file(png_path),
            "webpSha256": sha256_file(webp_path),
            "dhash": dhash(png_path),
        }
    return meta


def _product_jsonld() -> str:
    graph = [
        {
            "@type": "Product",
            "@id": f"{CANONICAL}#product",
            "name": PRODUCT_NAME,
            "sku": "pnjpnt",
            "brand": {"@type": "Brand", "name": BRAND},
            "category": "Software > Business & Productivity Software",
            "description": (
                "Offline manual change-review kit for Recruiting Ops teams tracking international "
                "relocation job metrics. Ships as a 6.71 KB ZIP with a 3-node n8n JSON workflow, "
                "500-row 5-column synthetic CSV across 167 series, Notion 3-view Master Dashboard "
                "blueprint, formula-enabled ROI calculator CSV, and 5-step quickstart playbook."
            ),
            "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
            "url": CANONICAL,
            "offers": {
                "@type": "Offer",
                "url": GUMROAD_URL,
                "priceCurrency": "USD",
                "price": PRICE_STR,
                "availability": "https://schema.org/InStock",
                "itemCondition": "https://schema.org/NewCondition",
                "seller": {"@type": "Organization", "name": "Listingrail"},
            },
        },
        {
            "@type": "SoftwareApplication",
            "name": f"{PRODUCT_NAME} (n8n JSON + CSV Schema)",
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "Cross-platform (n8n, Notion, Excel, Google Sheets)",
            "softwareVersion": "1.0.0",
            "url": CANONICAL,
            "offers": {
                "@type": "Offer",
                "url": GUMROAD_URL,
                "price": PRICE_STR,
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
            },
        },
        {
            "@type": "TechArticle",
            "headline": f"{PRODUCT_NAME}: Offline n8n Recruiting Metric Change Review and Schema Guide",
            "description": (
                "Inspect the 3-node n8n workflow, test threshold changes and conflict guards in your "
                "browser, download an ungated 12-row CSV mirror, and verify Year-1 recruiting software spend."
            ),
            "datePublished": TODAY,
            "dateModified": TODAY,
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
            "mainEntityOfPage": CANONICAL,
            "image": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in FAQS
            ],
        },
    ]
    for p in PIN_SPECS:
        graph.append(
            {
                "@type": "ImageObject",
                "name": p["title"],
                "description": p["alt"],
                "contentUrl": f"{CANONICAL}{p['stem']}.png",
                "url": f"{CANONICAL}{p['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def _guide_jsonld() -> str:
    pin2 = PIN_SPECS[1]
    graph = [
        {
            "@type": "Article",
            "headline": "3-node offline n8n setup guide for Relocate.me Jobs Ops Pack",
            "description": pin2["description"],
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
            "mainEntityOfPage": GUIDE_CANONICAL,
            "image": f"{CANONICAL}{pin2['stem']}.png",
        },
        {
            "@type": "TechArticle",
            "headline": "How to import, test, and extend the Relocate.me Jobs Ops Pack n8n workflow",
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "mainEntityOfPage": GUIDE_CANONICAL,
            "dependencies": "n8n, Notion, spreadsheet software, optional Python 3.9+ for MIT relocate_ops.py CLI",
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
            ],
        },
        {
            "@type": "ImageObject",
            "name": pin2["title"],
            "description": pin2["alt"],
            "contentUrl": f"{CANONICAL}{pin2['stem']}.png",
            "url": f"{CANONICAL}{pin2['stem']}.png",
            "width": PNG_SIZE[0],
            "height": PNG_SIZE[1],
            "encodingFormat": "image/png",
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def build_product_html() -> str:
    pin1, pin2, pin3 = PIN_SPECS
    sample_json = json.dumps(SAMPLE_CSV_ROWS, ensure_ascii=True)
    comp_rows_html = "\n".join(
        f"            <tr{' class=\"ours-row\"' if i == 0 else ''}>"
        f"<th scope=\"row\">{html.escape(r[0])}</th>"
        f"<td>{html.escape(r[1])}</td>"
        f"<td class=\"num\">{html.escape(r[2])}</td>"
        f"<td>{html.escape(r[3])}</td>"
        f"<td>{html.escape(r[4])}</td></tr>"
        for i, r in enumerate(COMPETITOR_ROWS)
    )
    faq_html = "\n".join(
        f"          <div class=\"qa-item\"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>"
        for q, a in FAQS
    )
    pin_cards_html = []
    for idx, p in enumerate(PIN_SPECS):
        save_url = _pinterest_save_url(p)
        img_attrs = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        kind_label = "Product Rich Pin" if p["rich_pin_type"] == "product" else "Article Rich Pin"
        target_href = "../relocate-me-jobs-ops/guide/" if idx == 1 else ("#compare" if idx == 2 else "#simulator")
        target_label = "Open setup guide" if idx == 1 else ("Jump to cost table" if idx == 2 else "Test in simulator")
        pin_cards_html.append(
            f"""        <figure class="pin-item">
          <a class="pin-frame" href="{html.escape(p['stem'])}.png" target="_blank" rel="noopener">
            <picture>
              <source srcset="{html.escape(p['stem'])}.webp" type="image/webp">
              <img src="{html.escape(p['stem'])}.png" alt="{html.escape(p['alt'])}" width="1000" height="1500" {img_attrs}>
            </picture>
          </a>
          <figcaption class="pin-meta">
            <div class="pin-kind">{kind_label} (2:3, 1400x2100 PNG)</div>
            <h3>{html.escape(p['pinTitle'])}</h3>
            <p>{html.escape(p['description'])}</p>
            <div class="pin-actions">
              <a class="btn-inline" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save on Pinterest</a>
              <a class="link-quiet" href="{target_href}">{target_label}</a>
            </div>
          </figcaption>
        </figure>"""
        )
    pins_joined = "\n".join(pin_cards_html)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Relocate.me Jobs Ops Pack ($79 Once): Offline n8n Workflow &amp; 500-Row CSV | Listingrail</title>
  <meta name="description" content="Audit recurring relocation job metric exports offline in n8n. Includes 3-node workflow JSON, 500-row 5-column synthetic CSV (167 series), Notion 3-view blueprint, ROI sheet, and free 12-row sample.">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="{PRODUCT_NAME} Markdown Twin">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{html.escape(pin1['title'])}">
  <meta property="og:description" content="{html.escape(pin1['description'])}">
  <meta property="og:image" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(pin1['pinTitle'])}">
  <meta name="twitter:description" content="{html.escape(pin1['description'])}">
  <meta name="twitter:image" content="{CANONICAL}{pin1['stem']}.png">

  {_font_links()}
  <script type="application/ld+json">{_product_jsonld()}</script>

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->

  <style>
    :root {{
      --paper: #F6F8FA;
      --surface: #FFFFFF;
      --surface-alt: #EBEEF3;
      --ink: #0E1726;
      --ink-muted: #475569;
      --cobalt: #1446A0;
      --cobalt-dark: #0F357A;
      --cobalt-tint: #E9F0FC;
      --up: #0B6E4F;
      --up-bg: #E6F4EE;
      --drop: #B91C1C;
      --drop-bg: #FCEAEA;
      --border: #D5DCE6;
      --font-display: 'Bricolage Grotesque', sans-serif;
      --font-body: 'Plus Jakarta Sans', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 17px;
      line-height: 1.58;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--cobalt); text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {{
      outline: 3px solid var(--cobalt);
      outline-offset: 2px;
    }}
    .skip-link {{
      position: absolute; left: -9999px; top: 0;
      background: var(--ink); color: #fff; padding: 12px 16px; z-index: 100;
    }}
    .skip-link:focus {{ left: 12px; top: 12px; }}
    .wrap {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 0 28px;
    }}

    /* Header */
    header.site-bar {{
      background: var(--surface);
      border-bottom: 1px solid var(--border);
    }}
    .bar-inner {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 20px; min-height: 70px;
    }}
    .wordmark {{
      display: inline-flex; align-items: center; gap: 10px;
      text-decoration: none; color: var(--ink);
      font-family: var(--font-display); font-weight: 700; font-size: 20px;
    }}
    .mark-sq {{
      width: 30px; height: 30px; background: var(--cobalt); color: #fff;
      display: inline-flex; align-items: center; justify-content: center;
      font-size: 14px; font-weight: 700;
    }}
    nav.primary {{
      display: flex; gap: 24px; flex-wrap: wrap; align-items: center;
    }}
    nav.primary a {{
      text-decoration: none; color: var(--ink-muted); font-weight: 500; font-size: 15px;
    }}
    nav.primary a:hover, nav.primary a[aria-current="page"] {{ color: var(--ink); }}
    .btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 46px; padding: 12px 22px;
      background: var(--cobalt); color: #FFFFFF;
      text-decoration: none; font-weight: 600; font-size: 15px;
      border: 0; cursor: pointer;
      transition: background-color 180ms ease, transform 120ms ease;
    }}
    .btn-primary:hover {{ background: var(--cobalt-dark); }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 46px; padding: 12px 20px;
      background: var(--surface); color: var(--ink);
      text-decoration: none; font-weight: 600; font-size: 15px;
      border: 2px solid var(--ink); cursor: pointer;
      transition: background-color 180ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); }}

    /* Breadcrumb */
    .crumb {{
      padding: 20px 0 8px; font-size: 14px; color: var(--ink-muted);
    }}
    .crumb a {{ color: var(--ink-muted); text-decoration: none; }}
    .crumb a:hover {{ color: var(--cobalt); text-decoration: underline; }}

    /* Hero: Asymmetric split with live Relocation Signal Strip */
    .hero {{
      padding: 36px 0 84px;
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
      gap: 56px;
      align-items: start;
    }}
    .hero h1 {{
      font-family: var(--font-display);
      font-size: clamp(2.15rem, 3.8vw, 3.35rem);
      font-weight: 700;
      line-height: 1.05;
      letter-spacing: -0.03em;
      margin: 0 0 22px;
      max-width: 20ch;
    }}
    .hero-lede {{
      font-size: 19px; line-height: 1.56; color: var(--ink);
      margin: 0 0 28px; max-width: 58ch;
    }}
    .hero-actions {{
      display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-bottom: 24px;
    }}
    .hero-facts {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px;
      padding-top: 22px; border-top: 2px solid var(--border);
    }}
    .fact-num {{
      font-family: var(--font-display); font-size: 26px; font-weight: 700;
      font-variant-numeric: tabular-nums;
    }}
    .fact-lbl {{ font-size: 14px; color: var(--ink-muted); margin-top: 2px; }}

    /* Hero interactive Relocation Signal Strip */
    .signal-board {{
      background: var(--ink); color: #FFFFFF;
      padding: 30px 30px 26px;
      border-top: 6px solid var(--cobalt);
    }}
    .board-top {{
      display: flex; justify-content: space-between; align-items: center;
      gap: 12px; flex-wrap: wrap; margin-bottom: 18px;
    }}
    .board-title {{
      font-family: var(--font-display); font-size: 21px; font-weight: 700; margin: 0;
    }}
    .thresh-group {{
      display: inline-flex; gap: 6px;
    }}
    .thresh-btn {{
      min-height: 36px; min-width: 48px; padding: 6px 10px;
      background: #1B2940; color: #CBD5E1;
      border: 1px solid #334866; cursor: pointer;
      font-family: var(--font-mono); font-size: 13px; font-weight: 600;
    }}
    .thresh-btn[aria-pressed="true"] {{
      background: var(--cobalt); color: #FFFFFF; border-color: var(--cobalt);
    }}
    .strip-list {{
      display: flex; flex-direction: column; gap: 12px;
    }}
    .strip-row {{
      background: #162235; padding: 14px 16px;
      display: grid; grid-template-columns: 1fr auto auto; gap: 14px; align-items: center;
    }}
    .strip-id {{ font-family: var(--font-mono); font-size: 13px; color: #93C5FD; }}
    .strip-time {{ font-size: 13px; color: #94A3B8; margin-top: 2px; }}
    .strip-val {{
      font-family: var(--font-mono); font-size: 22px; font-weight: 600;
      font-variant-numeric: tabular-nums;
    }}
    .badge-state {{
      font-family: var(--font-mono); font-size: 13px; font-weight: 600;
      padding: 6px 10px; min-width: 128px; text-align: center;
      background: #24344D; color: #E2E8F0;
    }}
    .badge-state.is-up {{ background: #0B6E4F; color: #FFFFFF; }}
    .badge-state.is-drop {{ background: #B91C1C; color: #FFFFFF; }}
    .badge-state.is-skip {{ background: #334155; color: #CBD5E1; }}
    .board-summary {{
      margin-top: 16px; padding-top: 14px; border-top: 1px solid #2A3B55;
      font-family: var(--font-mono); font-size: 14px; color: #93C5FD;
      display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}

    /* Sections */
    section.band {{ padding: 80px 0; }}
    section.band-white {{ background: var(--surface); }}
    section.band-alt {{ background: var(--surface-alt); }}
    section.band-dark {{ background: var(--ink); color: #F8FAFC; }}
    h2 {{
      font-family: var(--font-display);
      font-size: clamp(1.8rem, 2.8vw, 2.45rem);
      font-weight: 700; line-height: 1.12; letter-spacing: -0.02em;
      margin: 0 0 14px; max-width: 26ch;
    }}
    .sec-intro {{
      font-size: 18px; color: var(--ink-muted); max-width: 66ch; margin: 0 0 40px;
    }}
    .band-dark .sec-intro {{ color: #CBD5E1; }}

    /* Visual catalog 2:3 showcase */
    .pin-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 32px;
      align-items: start;
    }}
    .pin-item {{ margin: 0; display: flex; flex-direction: column; gap: 16px; }}
    .pin-frame {{
      display: block; background: var(--surface-alt); overflow: hidden;
    }}
    .pin-frame img {{
      display: block; width: 100%; height: auto; aspect-ratio: 2 / 3;
    }}
    .pin-kind {{
      font-family: var(--font-mono); font-size: 13px; color: var(--cobalt); font-weight: 600;
    }}
    .pin-meta h3 {{
      font-family: var(--font-display); font-size: 21px; line-height: 1.25; margin: 6px 0 8px;
    }}
    .pin-meta p {{ font-size: 15px; color: var(--ink-muted); margin: 0 0 14px; }}
    .pin-actions {{ display: flex; gap: 16px; align-items: center; flex-wrap: wrap; }}
    .btn-inline {{
      display: inline-flex; align-items: center; min-height: 40px; padding: 8px 14px;
      background: var(--ink); color: #FFFFFF; text-decoration: none;
      font-size: 14px; font-weight: 600;
    }}
    .btn-inline:hover {{ background: var(--cobalt); }}
    .link-quiet {{ font-size: 14px; font-weight: 600; color: var(--cobalt); }}

    /* Live n8n simulator */
    .sim-shell {{
      display: grid; grid-template-columns: 320px minmax(0, 1fr); gap: 36px; align-items: start;
    }}
    .sim-controls {{
      background: var(--paper); padding: 24px;
      display: flex; flex-direction: column; gap: 18px;
    }}
    .field label {{
      display: block; font-size: 14px; font-weight: 600; margin-bottom: 6px;
    }}
    .field select, .field input {{
      width: 100%; min-height: 44px; padding: 8px 12px;
      font-family: var(--font-body); font-size: 15px;
      border: 1px solid var(--border); background: var(--surface); color: var(--ink);
    }}
    .sim-status {{
      font-family: var(--font-mono); font-size: 15px; font-weight: 600;
      padding: 14px 18px; background: var(--cobalt-tint); color: var(--cobalt-dark);
      margin-bottom: 16px;
    }}
    .sim-error {{
      display: none;
      font-family: var(--font-mono); font-size: 14px; font-weight: 600;
      padding: 14px 18px; background: var(--drop-bg); color: var(--drop);
      margin-bottom: 16px;
    }}
    .sim-error.visible {{ display: block; }}

    /* Tables */
    .table-wrap {{ overflow-x: auto; }}
    table {{
      width: 100%; border-collapse: collapse; font-size: 15px;
      background: var(--surface);
    }}
    th, td {{
      padding: 12px 14px; text-align: left;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }}
    thead th {{
      background: var(--surface-alt); font-weight: 700; font-size: 14px;
    }}
    td.num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; white-space: nowrap; }}
    tr.ours-row {{ background: var(--cobalt-tint); }}
    tr.ours-row th, tr.ours-row td {{ font-weight: 600; }}

    /* ZIP artifact tabs */
    .tab-bar {{
      display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px;
    }}
    .tab-btn {{
      min-height: 44px; padding: 10px 16px;
      background: var(--surface); color: var(--ink);
      border: 1px solid var(--border); cursor: pointer;
      font-family: var(--font-mono); font-size: 13px; font-weight: 600;
    }}
    .tab-btn[aria-selected="true"] {{
      background: var(--ink); color: #FFFFFF; border-color: var(--ink);
    }}
    .tab-panel {{ display: none; background: var(--surface); padding: 24px; }}
    .tab-panel.active {{ display: block; }}
    pre.code-box {{
      margin: 0; padding: 18px; background: #0E1726; color: #E2E8F0;
      font-family: var(--font-mono); font-size: 13px; line-height: 1.55;
      overflow-x: auto;
    }}

    /* Raw-grid ROI workbench */
    .roi-grid {{
      display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
      gap: 36px; align-items: start;
    }}
    .roi-inputs {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
      background: var(--surface); padding: 24px;
    }}
    .roi-readout {{
      background: var(--ink); color: #FFFFFF; padding: 28px;
      display: grid; grid-template-columns: 1fr 1fr; gap: 22px;
    }}
    .roi-metric-val {{
      font-family: var(--font-display); font-size: 36px; font-weight: 700;
      color: #93C5FD; font-variant-numeric: tabular-nums;
    }}
    .roi-metric-lbl {{ font-size: 14px; color: #CBD5E1; margin-top: 4px; }}

    /* Companion & FAQ */
    .two-col {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 40px; align-items: start;
    }}
    .qa-grid {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 32px 44px;
    }}
    .qa-item h3 {{
      font-family: var(--font-display); font-size: 20px; line-height: 1.3; margin: 0 0 8px;
    }}
    .qa-item p {{ margin: 0; color: var(--ink-muted); font-size: 16px; }}

    /* Capture & Footer */
    .capture-box {{
      background: #162235; padding: 32px; border-left: 6px solid var(--cobalt);
    }}
    footer.site-foot {{
      background: var(--ink); color: #CBD5E1;
      padding: 52px 0; border-top: 1px solid #24344D; font-size: 14px;
    }}
    .foot-grid {{
      display: flex; justify-content: space-between; align-items: flex-start;
      gap: 32px; flex-wrap: wrap;
    }}
    .foot-links {{ display: flex; gap: 22px; flex-wrap: wrap; }}
    .foot-links a {{ color: #93C5FD; text-decoration: none; }}
    .foot-links a:hover {{ text-decoration: underline; }}

    @media (max-width: 980px) {{
      .hero-grid, .pin-grid, .sim-shell, .roi-grid, .two-col, .qa-grid {{
        grid-template-columns: minmax(0, 1fr);
      }}
      .bar-inner {{ flex-wrap: wrap; padding: 12px 0; }}
      nav.primary {{ order: 3; width: 100%; gap: 14px 18px; padding-top: 8px; border-top: 1px solid var(--border); }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 18px; }}
      .hero {{ padding: 20px 0 52px; }}
      section.band {{ padding: 52px 0; }}
      .hero-facts {{ grid-template-columns: minmax(0, 1fr); }}
      .roi-inputs, .roi-readout {{ grid-template-columns: minmax(0, 1fr); }}
      .strip-row {{ grid-template-columns: minmax(0, 1fr); gap: 8px; }}
      .badge-state {{ text-align: left; min-width: 0; }}
      code {{ overflow-wrap: anywhere; }}
    }}
  </style>
</head>
<body>
  <!-- Google Tag Manager (noscript) -->
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <!-- End Google Tag Manager (noscript) -->

  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-bar">
    <div class="wrap bar-inner">
      <a class="wordmark" href="/">
        <span class="mark-sq" aria-hidden="true">LR</span>
        <span>Listingrail</span>
      </a>
      <nav class="primary" aria-label="Primary">
        <a href="/packs/" aria-current="page">Ops Packs</a>
        <a href="#visual-catalog">Visual Catalog</a>
        <a href="#simulator">Simulator</a>
        <a href="#compare">Cost Benchmark</a>
        <a href="guide/">Setup Guide</a>
      </nav>
      <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Pack ($79)</a>
    </div>
  </header>

  <main id="main">
    <div class="wrap">
      <nav class="crumb" aria-label="Breadcrumb">
        <a href="/">Listingrail</a> / <a href="/packs/">Ops Packs</a> / <span>{PRODUCT_NAME}</span>
      </nav>
    </div>

    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Review relocation job swings offline in n8n</h1>
          <p class="hero-lede">
            Relocate.me Jobs Ops Pack is a $79 one-time Recruiting Ops kit that runs locally with zero API keys.
            Import the 3-node n8n workflow, test threshold alerts on 500 synthetic records across 167 series,
            and route material changes into a 3-view Notion dashboard.
          </p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Buy ZIP on Gumroad ($79)</a>
            <a class="btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download free 12-row CSV</a>
          </div>
          <div class="hero-facts">
            <div>
              <div class="fact-num">500 rows</div>
              <div class="fact-lbl">167 series, 333 flags at 10%</div>
            </div>
            <div>
              <div class="fact-num">3 nodes</div>
              <div class="fact-lbl">Offline n8n JSON, 0 credentials</div>
            </div>
            <div>
              <div class="fact-num">3.95 days</div>
              <div class="fact-lbl">Payback at 600 rows/mo ($65/hr)</div>
            </div>
          </div>
        </div>

        <aside class="signal-board" aria-label="Interactive Relocation Signal Strip">
          <div class="board-top">
            <h2 class="board-title">Live Relocation Signal Strip (demo-1)</h2>
            <div class="thresh-group" role="group" aria-label="Select alert threshold">
              <button type="button" class="thresh-btn" data-hero-thresh="5" aria-pressed="false">5%</button>
              <button type="button" class="thresh-btn" data-hero-thresh="10" aria-pressed="true">10%</button>
              <button type="button" class="thresh-btn" data-hero-thresh="15" aria-pressed="false">15%</button>
              <button type="button" class="thresh-btn" data-hero-thresh="25" aria-pressed="false">25%</button>
            </div>
          </div>
          <div class="strip-list">
            <div class="strip-row">
              <div>
                <div class="strip-id">demo-1 | USD</div>
                <div class="strip-time">2026-12-01T09:00:00Z</div>
              </div>
              <div class="strip-val">100.00</div>
              <div class="badge-state" id="hero-badge-1">BASELINE</div>
            </div>
            <div class="strip-row">
              <div>
                <div class="strip-id">demo-1 | USD</div>
                <div class="strip-time">2026-12-02T09:00:00Z</div>
              </div>
              <div class="strip-val">110.00</div>
              <div class="badge-state is-up" id="hero-badge-2">+10.00% FLAG</div>
            </div>
            <div class="strip-row">
              <div>
                <div class="strip-id">demo-1 | USD</div>
                <div class="strip-time">2026-12-03T09:00:00Z</div>
              </div>
              <div class="strip-val">82.00</div>
              <div class="badge-state is-drop" id="hero-badge-3">-25.45% FLAG</div>
            </div>
          </div>
          <div class="board-summary">
            <span id="hero-spine-summary">2 of 2 moves flagged at 10% threshold</span>
            <span>Conflict guard active</span>
          </div>
        </aside>
      </div>
    </section>

    <section class="band band-white" id="visual-catalog">
      <div class="wrap">
        <h2>2:3 visual reference catalog for Pinterest</h2>
        <p class="sec-intro">
          Save any blueprint directly to your Recruiting Ops or n8n board. Every 2:3 sheet is exported at 1400x2100 PNG
          and fast WebP, and syndicated via <a href="catalog.xml">catalog.xml</a>, <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>,
          and <a href="pinterest-catalog.json">pinterest-catalog.json</a>.
        </p>
        <div class="pin-grid">
{pins_joined}
        </div>
      </div>
    </section>

    <section class="band" id="simulator">
      <div class="wrap">
        <h2>Test the exact Node 3 n8n change-review logic</h2>
        <p class="sec-intro">
          This browser simulator runs the exact grouping, sorting, threshold, and conflict-halt logic shipped inside
          <code>relocate-me-jobs-ops-pack_workflow.json</code>. Switch presets or change <code>minimumPercent</code>
          before downloading.
        </p>
        <div class="sim-shell">
          <div class="sim-controls">
            <div class="field">
              <label for="sim-preset">Input dataset preset</label>
              <select id="sim-preset">
                <option value="sample12">12-row 4-series sample CSV</option>
                <option value="demo3">Built-in 3-row demo (100, 110, 82)</option>
                <option value="single">Single observation (no prior point)</option>
                <option value="conflict">Conflicting observations at same timestamp</option>
                <option value="invalid">Invalid non-positive metric_value</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-threshold">minimumPercent threshold (%)</label>
              <input id="sim-threshold" type="number" min="0" max="100" step="1" value="10">
            </div>
            <a class="btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download 12-row CSV mirror</a>
          </div>
          <div>
            <div class="sim-status" id="sim-summary">8 material changes across 4 series at 10%</div>
            <div class="sim-error" id="sim-error" role="alert"></div>
            <div class="table-wrap">
              <table aria-label="Simulated n8n flagged changes">
                <thead>
                  <tr>
                    <th scope="col">Series ID</th>
                    <th scope="col">Previous</th>
                    <th scope="col">Current</th>
                    <th scope="col">Change %</th>
                    <th scope="col">Captured At (UTC)</th>
                  </tr>
                </thead>
                <tbody id="sim-rows"></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band band-white" id="zip-inspector">
      <div class="wrap">
        <h2>Inspect all 5 verified files inside the 6.71 KB ZIP</h2>
        <p class="sec-intro">
          Measured directly from the local factory archive (6,709 bytes compressed, 54,366 bytes extracted).
          Every file opens offline with no external service dependencies.
        </p>
        <div class="tab-bar" role="tablist" aria-label="ZIP artifact tabs">
          <button type="button" class="tab-btn" id="tab-workflow" role="tab" aria-selected="true" aria-controls="panel-workflow">workflow.json (2,728 B)</button>
          <button type="button" class="tab-btn" id="tab-csv" role="tab" aria-selected="false" aria-controls="panel-csv">sample_500.csv (49,770 B)</button>
          <button type="button" class="tab-btn" id="tab-notion" role="tab" aria-selected="false" aria-controls="panel-notion">NOTION_TEMPLATE.md (156 B)</button>
          <button type="button" class="tab-btn" id="tab-roi" role="tab" aria-selected="false" aria-controls="panel-roi">calculator.csv (477 B)</button>
          <button type="button" class="tab-btn" id="tab-playbook" role="tab" aria-selected="false" aria-controls="panel-playbook">PLAYBOOK.md (1,235 B)</button>
        </div>

        <div class="tab-panel active" id="panel-workflow" role="tabpanel" aria-labelledby="tab-workflow">
          <pre class="code-box">{html.escape(WORKFLOW_SNIPPET)}</pre>
        </div>
        <div class="tab-panel" id="panel-csv" role="tabpanel" aria-labelledby="tab-csv">
          <pre class="code-box">{html.escape(build_sample_csv_text().strip())}
# ... continues through relocate-me-jobs-ops-pack-0167 (500 rows total, 333 flags at 10%, 166 at 20%)</pre>
        </div>
        <div class="tab-panel" id="panel-notion" role="tabpanel" aria-labelledby="tab-notion">
          <pre class="code-box">{html.escape(NOTION_SNIPPET)}</pre>
        </div>
        <div class="tab-panel" id="panel-roi" role="tabpanel" aria-labelledby="tab-roi">
          <pre class="code-box">{html.escape(CALCULATOR_SNIPPET)}</pre>
        </div>
        <div class="tab-panel" id="panel-playbook" role="tabpanel" aria-labelledby="tab-playbook">
          <pre class="code-box">{html.escape(PLAYBOOK_SNIPPET)}</pre>
        </div>
      </div>
    </section>

    <section class="band band-alt" id="roi-workbench">
      <div class="wrap">
        <h2>Model payback with the exact spreadsheet formulas</h2>
        <p class="sec-intro">
          Mirrors <code>relocate-me-jobs-ops-pack_calculator.csv</code> cells <code>C6 = C2*C4/60</code> and
          <code>C7 = C6*C3-C5</code>. Pre-filled with the playbook benchmark (600 records/mo, $65/hr, 1 min/row, $50/mo cost).
        </p>
        <div class="roi-grid">
          <div class="roi-inputs">
            <div class="field">
              <label for="roi-c2">C2: Monthly records reviewed</label>
              <input id="roi-c2" type="number" min="0" step="50" value="600">
            </div>
            <div class="field">
              <label for="roi-c3">C3: Analyst hourly rate (USD)</label>
              <input id="roi-c3" type="number" min="0" step="5" value="65">
            </div>
            <div class="field">
              <label for="roi-c4">C4: Minutes saved per record</label>
              <input id="roi-c4" type="number" min="0" step="0.5" value="1">
            </div>
            <div class="field">
              <label for="roi-c5">C5: Monthly ongoing cost (USD)</label>
              <input id="roi-c5" type="number" min="0" step="10" value="50">
            </div>
          </div>
          <div class="roi-readout" aria-live="polite">
            <div>
              <div class="roi-metric-val" id="roi-out-hours">10.0</div>
              <div class="roi-metric-lbl">C6: Hours saved per month</div>
            </div>
            <div>
              <div class="roi-metric-val" id="roi-out-net">$600</div>
              <div class="roi-metric-lbl">C7: Net monthly savings</div>
            </div>
            <div>
              <div class="roi-metric-val" id="roi-out-payback">3.95 days</div>
              <div class="roi-metric-lbl">Payback on $79 one-time ZIP</div>
            </div>
            <div>
              <div class="roi-metric-val" id="roi-out-yr1">$7,121</div>
              <div class="roi-metric-lbl">Year-1 net after pack price</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band band-white" id="compare">
      <div class="wrap">
        <h2>Year-1 Recruiting Ops software spend comparison</h2>
        <p class="sec-intro">
          Verified Dec 18, 2026 from live public pricing pages (Workable, Ashby, Deel). Full ATS and EOR platforms
          manage candidate pipelines, payroll, and compliance across countries; this $79 kit focuses narrowly on
          repeatable offline CSV metric change review without recurring software seats.
        </p>
        <div class="table-wrap">
          <table aria-label="Year-1 recruiting software spend comparison">
            <thead>
              <tr>
                <th scope="col">Option</th>
                <th scope="col">Published Billing</th>
                <th scope="col">Year-1 Spend</th>
                <th scope="col">Primary Scope</th>
                <th scope="col">Tradeoff</th>
              </tr>
            </thead>
            <tbody>
{comp_rows_html}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="band" id="ecosystem">
      <div class="wrap two-col">
        <div>
          <h2>Built for Recruiting &amp; Global Mobility Ops teams</h2>
          <p>
            Track recurring numeric series from your own authorized CSV exports (open relocation-eligible roles per
            employer, salary band medians, or weekly visa-sponsored counts) without maintaining fragile spreadsheet
            macros. Compare sibling kits like the
            <a href="/packs/b2b-recruiting-sourcing-ats/">B2B Recruiting Sourcing &amp; ATS Ops Pack</a> and
            <a href="/packs/remote-jobs-ops-pack/">Remote Jobs Ops Pack</a>.
          </p>
        </div>
        <div>
          <h2>Optional live collector &amp; explicit boundaries</h2>
          <p>
            All 500 CSV rows inside the $79 ZIP are synthetic test observations, not real vacancies. No live scraping,
            Relocate.me credentials, or legal visa advice is included. For separate live collection, see the standalone
            <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Relocate.me Jobs Scraper</a> or read the
            <a href="guide/">step-by-step n8n setup guide</a>.
          </p>
        </div>
      </div>
    </section>

    <section class="band band-white" id="faq">
      <div class="wrap">
        <h2>Common questions before buying</h2>
        <div class="qa-grid">
{faq_html}
        </div>
      </div>
    </section>

    <section class="band band-dark">
      <div class="wrap two-col">
        <div>
          <h2>Get schema updates and free Recruiting Ops templates</h2>
          <p class="sec-intro">
            Optional GDPR-compliant updates when we ship new offline n8n templates or free MIT Recruiting Ops CLI releases.
          </p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Buy Relocate.me Jobs Ops Pack ($79)</a>
            <a class="btn-secondary" href="guide/">Read setup guide</a>
          </div>
        </div>
        <div class="capture-box">
          <div id="ie-capture-root" data-ie-capture data-source="listingrail-pack-{SLUG}" data-offer="relocate-me-jobs-ops-updates"></div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-foot">
    <div class="wrap foot-grid">
      <div>
        <strong>{PRODUCT_NAME}</strong> by {BRAND} | Verified {TODAY}<br>
        One-time digital workflow ZIP sold via Gumroad Merchant of Record. Not affiliated with Relocate.me.
      </div>
      <div class="foot-links">
        <a href="/packs/">All Ops Packs</a>
        <a href="guide/">Setup Guide</a>
        <a href="../{SLUG}.md">Markdown Twin</a>
        <a href="catalog.xml">Pinterest XML Feed</a>
        <a href="/packs/llms.txt">Packs llms.txt</a>
        <a href="/privacy/">Privacy</a>
        <a href="/terms/">Terms</a>
      </div>
    </div>
  </footer>

  <script>
  (function() {{
    const SAMPLE12 = {sample_json};
    const DEMO3 = [
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '110.00', currency: 'USD', captured_at: '2026-12-02T09:00:00Z' }},
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '82.00', currency: 'USD', captured_at: '2026-12-03T09:00:00Z' }}
    ];
    const SINGLE = [DEMO3[0]];
    const CONFLICT = [
      DEMO3[0],
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '115.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
    ];
    const INVALID = [
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '0', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
    ];

    // 1. Hero Relocation Signal Strip threshold toggle
    const heroBtns = document.querySelectorAll('button[data-hero-thresh]');
    const b2 = document.getElementById('hero-badge-2');
    const b3 = document.getElementById('hero-badge-3');
    const hSum = document.getElementById('hero-spine-summary');
    function updateHero(th) {{
      const upFlag = Math.abs(10.0) >= th;
      const dnFlag = Math.abs(-25.45) >= th;
      b2.textContent = upFlag ? '+10.00% FLAG' : '+10.00% SKIP';
      b2.className = 'badge-state ' + (upFlag ? 'is-up' : 'is-skip');
      b3.textContent = dnFlag ? '-25.45% FLAG' : '-25.45% SKIP';
      b3.className = 'badge-state ' + (dnFlag ? 'is-drop' : 'is-skip');
      const cnt = (upFlag ? 1 : 0) + (dnFlag ? 1 : 0);
      hSum.textContent = cnt + ' of 2 moves flagged at ' + th + '% threshold';
      heroBtns.forEach(btn => btn.setAttribute('aria-pressed', String(Number(btn.dataset.heroThresh) === th)));
    }}
    heroBtns.forEach(btn => btn.addEventListener('click', () => updateHero(Number(btn.dataset.heroThresh))));

    // 2. Exact Node 3 n8n simulator
    const presetEl = document.getElementById('sim-preset');
    const threshEl = document.getElementById('sim-threshold');
    const summaryEl = document.getElementById('sim-summary');
    const errEl = document.getElementById('sim-error');
    const tbodyEl = document.getElementById('sim-rows');

    function runNode3(rows, minimumPercent) {{
      const series = new Map();
      for (const row of rows) {{
        const value = Number(row.metric_value);
        const time = Date.parse(row.captured_at);
        if (!String(row.id || '').trim() || !row.currency || !Number.isFinite(time) || !Number.isFinite(value) || value <= 0) {{
          throw new Error('Check id, currency, captured_at and positive metric_value');
        }}
        const key = JSON.stringify([row.id, row.currency]);
        if (!series.has(key)) series.set(key, new Map());
        const points = series.get(key);
        if (points.has(time) && points.get(time).value !== value) {{
          throw new Error('Conflicting observations at one time');
        }}
        points.set(time, {{ value, row }});
      }}
      const results = [];
      for (const points of series.values()) {{
        const sorted = [...points].sort((a, b) => a[0] - b[0]);
        for (let i = 1; i < sorted.length; i++) {{
          const previous = sorted[i - 1][1].value;
          const {{ value, row }} = sorted[i][1];
          const change = 100 * (value - previous) / previous;
          if (Math.abs(change) >= minimumPercent) {{
            results.push({{ ...row, previous, change_percent: +change.toFixed(2) }});
          }}
        }}
      }}
      return {{ results, seriesCount: series.size }};
    }}

    function renderSim() {{
      const map = {{ sample12: SAMPLE12, demo3: DEMO3, single: SINGLE, conflict: CONFLICT, invalid: INVALID }};
      const rows = map[presetEl.value] || SAMPLE12;
      const th = Number(threshEl.value);
      tbodyEl.innerHTML = '';
      errEl.className = 'sim-error';
      errEl.textContent = '';
      try {{
        const out = runNode3(rows, Number.isFinite(th) ? th : 10);
        summaryEl.textContent = out.results.length + ' material changes across ' + out.seriesCount + ' series at ' + th + '%';
        for (const r of out.results) {{
          const tr = document.createElement('tr');
          const sign = r.change_percent > 0 ? '+' : '';
          tr.innerHTML =
            '<td><code>' + r.id + '</code></td>' +
            '<td class="num">' + r.previous.toFixed(2) + '</td>' +
            '<td class="num">' + Number(r.metric_value).toFixed(2) + '</td>' +
            '<td class="num">' + sign + r.change_percent.toFixed(2) + '%</td>' +
            '<td class="num">' + r.captured_at + '</td>';
          tbodyEl.appendChild(tr);
        }}
      }} catch (e) {{
        summaryEl.textContent = 'Run halted by Node 3 guard';
        errEl.textContent = e.message;
        errEl.className = 'sim-error visible';
      }}
    }}
    presetEl.addEventListener('change', renderSim);
    threshEl.addEventListener('input', renderSim);
    renderSim();

    // 3. ZIP Artifact Inspector tabs
    const tabs = document.querySelectorAll('.tab-btn');
    const panels = document.querySelectorAll('.tab-panel');
    tabs.forEach(tab => {{
      tab.addEventListener('click', () => {{
        tabs.forEach(t => t.setAttribute('aria-selected', String(t === tab)));
        panels.forEach(p => p.classList.toggle('active', p.id === tab.getAttribute('aria-controls')));
      }});
    }});

    // 4. Raw-Grid ROI Formula Workbench
    const c2 = document.getElementById('roi-c2');
    const c3 = document.getElementById('roi-c3');
    const c4 = document.getElementById('roi-c4');
    const c5 = document.getElementById('roi-c5');
    const outH = document.getElementById('roi-out-hours');
    const outN = document.getElementById('roi-out-net');
    const outP = document.getElementById('roi-out-payback');
    const outY = document.getElementById('roi-out-yr1');
    function updateRoi() {{
      const rec = Math.max(0, Number(c2.value) || 0);
      const rate = Math.max(0, Number(c3.value) || 0);
      const mins = Math.max(0, Number(c4.value) || 0);
      const cost = Math.max(0, Number(c5.value) || 0);
      const hours = rec * mins / 60;
      const net = hours * rate - cost;
      const yr1 = net * 12 - {PRICE_USD};
      outH.textContent = hours.toFixed(1);
      outN.textContent = (net < 0 ? '-$' : '$') + Math.round(Math.abs(net)).toLocaleString('en-US');
      outP.textContent = net > 0 ? ({PRICE_USD} / (net / 30)).toFixed(2) + ' days' : 'N/A';
      outY.textContent = (yr1 < 0 ? '-$' : '$') + Math.round(Math.abs(yr1)).toLocaleString('en-US');
    }}
    [c2, c3, c4, c5].forEach(el => el.addEventListener('input', updateRoi));
    updateRoi();
  }})();
  </script>
  <script src="../packs.js" defer></script>
  <script src="/api/public/capture/widget.js" defer></script>
</body>
</html>
"""


def build_guide_html() -> str:
    pin2 = PIN_SPECS[1]
    save_url = _pinterest_save_url(pin2)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node Offline n8n Setup Guide for Relocate.me Jobs Ops Pack | Listingrail</title>
  <meta name="description" content="Step-by-step setup guide for the Relocate.me Jobs Ops Pack: import the 3-node offline n8n JSON workflow, verify +10.00% and -25.45% flags, enforce conflict guards, and wire Notion views.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="{html.escape(pin2['title'])}">
  <meta property="og:description" content="{html.escape(pin2['description'])}">
  <meta property="og:image" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Recruiting & Relocation Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(pin2['pinTitle'])}">
  <meta name="twitter:description" content="{html.escape(pin2['description'])}">
  <meta name="twitter:image" content="{CANONICAL}{pin2['stem']}.png">

  {_font_links()}
  <script type="application/ld+json">{_guide_jsonld()}</script>

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->

  <style>
    :root {{
      --paper: #F6F8FA; --surface: #FFFFFF; --ink: #0E1726;
      --ink-muted: #475569; --cobalt: #1446A0; --cobalt-dark: #0F357A; --border: #D5DCE6;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--paper); color: var(--ink);
      font-family: 'Plus Jakarta Sans', sans-serif; font-size: 17px; line-height: 1.62;
    }}
    a {{ color: var(--cobalt); text-underline-offset: 3px; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 0 24px; }}
    header {{
      background: var(--surface); border-bottom: 1px solid var(--border);
    }}
    .bar {{
      display: flex; justify-content: space-between; align-items: center;
      min-height: 68px; gap: 16px; flex-wrap: wrap;
    }}
    .brand {{
      font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: 20px;
      color: var(--ink); text-decoration: none;
    }}
    .guide-grid {{
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.75fr);
      gap: 48px; padding: 44px 0 80px; align-items: start;
    }}
    .guide-grid > article, .guide-grid > aside {{ min-width: 0; }}
    h1 {{
      font-family: 'Bricolage Grotesque', sans-serif;
      font-size: clamp(1.9rem, 3.4vw, 2.85rem); line-height: 1.08; letter-spacing: -0.025em;
      margin: 0 0 18px;
    }}
    h2 {{
      font-family: 'Bricolage Grotesque', sans-serif;
      font-size: 24px; margin: 36px 0 12px; line-height: 1.2;
    }}
    pre {{
      background: #0E1726; color: #E2E8F0; padding: 18px; max-width: 100%;
      font-family: 'JetBrains Mono', monospace; font-size: 13px; overflow-x: auto;
    }}
    code {{ font-family: 'JetBrains Mono', monospace; font-size: 0.9em; overflow-wrap: anywhere; }}
    .aside-card {{ background: var(--surface); padding: 20px; }}
    .aside-card img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; }}
    .aside-actions {{ display: flex; flex-direction: column; gap: 10px; margin-top: 16px; }}
    .btn-primary {{
      display: inline-flex; justify-content: center; align-items: center; min-height: 46px;
      background: var(--cobalt); color: #FFFFFF; text-decoration: none; font-weight: 600; padding: 10px 16px;
    }}
    .btn-primary:hover {{ background: var(--cobalt-dark); }}
    .btn-outline {{
      display: inline-flex; justify-content: center; align-items: center; min-height: 44px;
      border: 2px solid var(--ink); color: var(--ink); text-decoration: none; font-weight: 600; padding: 8px 14px;
    }}
    footer {{
      background: var(--ink); color: #CBD5E1; padding: 36px 0; font-size: 14px;
    }}
    footer a {{ color: #93C5FD; }}
    @media (max-width: 860px) {{
      .guide-grid {{ grid-template-columns: minmax(0, 1fr); gap: 32px; padding: 28px 0 56px; }}
    }}
    @media (max-width: 560px) {{
      .wrap {{ padding: 0 18px; }}
      .bar {{ padding: 12px 0; }}
    }}
  </style>
</head>
<body>
  <!-- Google Tag Manager (noscript) -->
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <!-- End Google Tag Manager (noscript) -->

  <header>
    <div class="wrap bar">
      <a class="brand" href="/">Listingrail Ops Packs</a>
      <nav aria-label="Guide navigation" style="display:flex; gap:18px; align-items:center;">
        <a href="../">Product Rich Pin</a>
        <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Free 12-Row CSV</a>
        <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Pack ($79)</a>
      </nav>
    </div>
  </header>

  <main class="wrap guide-grid">
    <article>
      <p style="font-size:14px; color:var(--ink-muted); margin-top:0;">
        <a href="/">Listingrail</a> / <a href="/packs/">Ops Packs</a> / <a href="../">{PRODUCT_NAME}</a> / Setup Guide
      </p>
      <h1>3-node offline n8n setup guide for Relocate.me Jobs Ops Pack</h1>
      <p>
        Follow these four steps to import <code>relocate-me-jobs-ops-pack_workflow.json</code>, verify deterministic
        material change flags offline without API keys, connect your own recurring CSV export, and route flagged
        changes into Notion.
      </p>

      <h2>1. Import and run the offline demo</h2>
      <ol>
        <li>Open your n8n workspace and select <strong>Import from File</strong>.</li>
        <li>Choose <code>relocate-me-jobs-ops-pack_workflow.json</code> (2,728 bytes, 3 connected nodes).</li>
        <li>Click <strong>Test workflow</strong> on <strong>Run example</strong>. Zero credentials or network calls are made.</li>
        <li>Inspect Node 3 (<strong>Flag material changes</strong>): confirm two output items appear for <code>demo-1</code>, reporting <code>+10.00%</code> (100 to 110) and <code>-25.45%</code> (110 to 82).</li>
      </ol>

      <h2>2. Validate the 5-column contract and conflict guard</h2>
      <p>
        Every row must supply <code>id</code>, <code>entity_name</code>, strictly positive <code>metric_value</code>,
        <code>currency</code>, and an ISO-8601 UTC <code>captured_at</code> timestamp. Node 3 groups rows by
        <code>[id, currency]</code> and sorts chronologically before evaluating consecutive percent swings.
      </p>
      <p>
        If an upstream export sends two different values for the same <code>[id, currency]</code> at the exact same
        timestamp, Node 3 halts with <code>Conflicting observations at one time</code> so bad imports never corrupt
        downstream Notion alerts.
      </p>

      <h2>3. Connect your own recurring CSV export</h2>
      <p>
        When moving from the 500-row synthetic test dataset to your own authorized Recruiting Ops exports, keep one
        stable <code>id</code> and three-letter <code>currency</code> per series and one row per timestamped
        observation:
      </p>
      <pre>id,entity_name,metric_value,currency,captured_at
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,100.00,USD,2026-12-01T09:15:00Z
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,110.00,USD,2026-12-01T09:30:00Z
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,82.00,USD,2026-12-01T09:45:00Z</pre>

      <h2>4. Wire Notion views and production triggers</h2>
      <ul>
        <li>Create the Master Dashboard database from <code>NOTION_TEMPLATE.md</code> with three views: <strong>Table</strong>, <strong>Pipeline</strong>, and <strong>Alerts</strong>.</li>
        <li>Swap Node 1 (Manual Trigger) for a Schedule Trigger and replace Node 2 (Sample observations) with your own CSV Read Binary File or Google Sheets node.</li>
        <li>Start with <code>minimumPercent = 10</code>, then raise to 15% or 20% if high-volume employer exports generate routine noise.</li>
      </ul>

      <h2>Explicit scope limits</h2>
      <p>
        Neither the $79 ZIP nor the MIT CLI scrapes Relocate.me or stores site credentials. For optional live public
        job collection, pair your workflow separately with your own authorized export or the standalone
        <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Relocate.me Jobs Scraper</a>.
      </p>
    </article>

    <aside class="aside-card">
      <picture>
        <source srcset="../{pin2['stem']}.webp" type="image/webp">
        <img src="../{pin2['stem']}.png" alt="{html.escape(pin2['alt'])}" width="1000" height="1500" fetchpriority="high">
      </picture>
      <div class="aside-actions">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Relocate.me Ops Pack ($79)</a>
        <a class="btn-outline" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save blueprint on Pinterest</a>
        <a class="btn-outline" href="../">Back to Product Rich Pin</a>
      </div>
    </aside>
  </main>

  <footer>
    <div class="wrap" style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:16px;">
      <span>{PRODUCT_NAME} Setup Guide | Listingrail ({TODAY})</span>
      <span><a href="../">Product page</a> | <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Sample CSV</a> | <a href="/packs/">All packs</a></span>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    return f"""# {PRODUCT_NAME} ($79 One-Time)

> Owned-domain Pinterest Product & Article Rich Pin landing page, 2:3 visual search catalog, ungated 12-row sample CSV, and live 3-node n8n change-review simulator for the **{PRODUCT_NAME}** ($79 one-time ZIP on Gumroad).

- Canonical Product Rich Pin URL: {CANONICAL}
- Canonical Setup Guide (Article Rich Pin): {GUIDE_CANONICAL}
- Ungated 12-row Sample CSV: {SAMPLE_URL}
- Gumroad Checkout ($79 one-time, EU VAT handled by Gumroad MoR): {GUMROAD_URL}
- Gumroad Storefront: {GUMROAD_STOREFRONT}
- Related Live Apify Collector (separate product): {APIFY_ACTOR_URL}
- Pinterest Catalog Feeds:
  - CSV: {CANONICAL}pinterest-catalog.csv
  - RSS/XML: {CANONICAL}catalog.xml
  - JSON Manifest: {CANONICAL}pinterest-catalog.json

## Verified ZIP Contents ({ZIP_SIZE}, 5 Files, {EXTRACTED_BYTES:,} Bytes Extracted)

1. `relocate-me-jobs-ops-pack_workflow.json` (2,728 B): 3 connected n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, and same-timestamp conflict error guard.
2. `relocate-me-jobs-ops-pack_sample_500.csv` (49,770 B): 500 synthetic observations across 5 columns (`id, entity_name, metric_value, currency, captured_at`) and 167 series (333 flags at 10%, 166 flags at 20%).
3. `NOTION_TEMPLATE.md` (156 B): Master Dashboard outline with `Table`, `Pipeline`, and `Alerts` views.
4. `relocate-me-jobs-ops-pack_calculator.csv` (477 B): Editable capacity and monthly savings spreadsheet (`C6 = C2*C4/60`, `C7 = C6*C3-C5`; 600 records/mo, $65/hr, 1 min/row, $50/mo cost -> 10.0 hrs/mo, $600 net/mo, 3.95-day payback, $7,121 Year-1 net).
5. `PLAYBOOK.md` (1,235 B): 5-step manual test steps with expected +10.00% and -25.45% sample output and rollout guidance.

## Explicit Limits

- All 500 sample rows are synthetic schema test records, not live Relocate.me job vacancies.
- No live scraping, API credentials, visa legal advice, or third-party data licenses are included in the ZIP.
- Independent third-party workflow pack created and verified in code; not affiliated with Relocate.me.

## Verified Dec 18, 2026 Year-1 Recruiting Ops Software Spend Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
| {PRODUCT_NAME} | $79 one-time ZIP | $79 |
| Workable Recruiting Standard (1-20 staff) | $299/mo billed annually | $3,588 |
| Ashby Foundations (1-25 staff) | $360/mo billed annually | $4,320 |
| Workable Recruiting Premier (1-20 staff) | $599/mo billed annually | $7,188 |
| Deel Global Hiring EOR (1 hire) | $599/employee/mo | $7,188 |
| Workable Recruiting Enterprise (1-20 staff) | $719/mo billed annually | $8,628 |
"""


def build_catalog_files(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    """Write pinterest-catalog.csv, catalog.xml, and pinterest-catalog.json."""
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
        "id",
        "title",
        "description",
        "link",
        "image_link",
        "price",
        "availability",
        "condition",
        "brand",
        "google_product_category",
        "product_type",
        "custom_label_0",
        "custom_label_1",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for pin in PIN_SPECS:
            writer.writerow(
                {
                    "id": pin["id"],
                    "title": pin["title"],
                    "description": pin["description"],
                    "link": pin["link"],
                    "image_link": f"{CANONICAL}{pin['stem']}.png",
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": BRAND,
                    "google_product_category": "Software > Business & Productivity Software",
                    "product_type": "Digital Workflow Kits > Recruiting & Relocation Ops",
                    "custom_label_0": pin["custom_label_0"],
                    "custom_label_1": pin["custom_label_1"],
                }
            )

    g_ns = "http://base.google.com/ns/1.0"
    ET.register_namespace("g", g_ns)
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Owned-domain Pinterest Product and Article Rich Pin catalog for {PRODUCT_NAME} ($79 once)."
    )
    for pin in PIN_SPECS:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, f"{{{g_ns}}}id").text = pin["id"]
        ET.SubElement(item, "title").text = pin["title"]
        ET.SubElement(item, "description").text = pin["description"]
        ET.SubElement(item, "link").text = pin["link"]
        ET.SubElement(item, f"{{{g_ns}}}image_link").text = f"{CANONICAL}{pin['stem']}.png"
        ET.SubElement(item, f"{{{g_ns}}}price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, f"{{{g_ns}}}availability").text = "in stock"
        ET.SubElement(item, f"{{{g_ns}}}condition").text = "new"
        ET.SubElement(item, f"{{{g_ns}}}brand").text = BRAND
        ET.SubElement(item, f"{{{g_ns}}}custom_label_0").text = pin["custom_label_0"]
        ET.SubElement(item, f"{{{g_ns}}}custom_label_1").text = pin["custom_label_1"]
    xml_tree = ET.ElementTree(rss)
    ET.indent(xml_tree, space="  ")
    xml_tree.write(out_dir / "catalog.xml", encoding="utf-8", xml_declaration=True)

    manifest = {
        "slug": SLUG,
        "productName": PRODUCT_NAME,
        "brand": BRAND,
        "priceUsd": PRICE_USD,
        "priceFormatted": f"${PRICE_USD}",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "markdownTwinUrl": MD_URL,
        "sampleCsvUrl": SAMPLE_URL,
        "gumroadUrl": GUMROAD_URL,
        "gumroadStorefrontUrl": GUMROAD_STOREFRONT,
        "apifyActorUrl": APIFY_ACTOR_URL,
        "generatedDate": TODAY,
        "zipSize": ZIP_SIZE,
        "pins": [
            {
                "id": pin["id"],
                "stem": pin["stem"],
                "richPinType": pin["rich_pin_type"],
                "title": pin["title"],
                "pinTitle": pin["pinTitle"],
                "description": pin["description"],
                "alt": pin["alt"],
                "link": pin["link"],
                "imageUrl": f"{CANONICAL}{pin['stem']}.png",
                "webpUrl": f"{CANONICAL}{pin['stem']}.webp",
                "pngSize": list(PNG_SIZE),
                "webpSize": list(WEBP_SIZE),
                **pin_meta[pin["stem"]],
            }
            for pin in PIN_SPECS
        ],
    }
    (out_dir / "pinterest-catalog.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def verify_artifacts(out_dir: Path) -> list[str]:
    """Verify all generated HTML, 2:3 PNG/WebP pins, dHash uniqueness, CSV/XML/JSON feeds, and MD twin."""
    errors: list[str] = []
    required = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / SAMPLE_FILENAME,
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ]
    for p in required:
        if not p.is_file():
            errors.append(f"Missing required artifact: {p}")
    if errors:
        return errors

    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = out_dir / f"{spec['stem']}.png"
        webp = out_dir / f"{spec['stem']}.webp"
        if not png.is_file():
            errors.append(f"Missing PNG: {png}")
            continue
        if not webp.is_file():
            errors.append(f"Missing WebP: {webp}")
            continue
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"WebP exceeds {MAX_WEBP_BYTES} B: {webp.name} ({webp.stat().st_size} B)")
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"PNG wrong size: {png.name} {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"WebP wrong size: {webp.name} {im.size} != {WEBP_SIZE}")
        dh = dhash(png)
        for ref_name, ref_dh in EXISTING_COVER_DHASHES.items():
            dist = hamming(dh, ref_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"dHash collision ({dist} < {DHASH_MIN_DISTANCE}): {png.name} vs {ref_name}")
        for prev_name, prev_dh in hashes:
            dist = hamming(dh, prev_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"dHash collision ({dist} < {DHASH_MIN_DISTANCE}): {png.name} vs {prev_name}")
        hashes.append((png.name, dh))

    for html_path in (out_dir / "index.html", out_dir / "guide" / "index.html"):
        txt = html_path.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in txt:
            errors.append(f"Forbidden github.io host in {html_path}")
        if GTM_ID not in txt:
            errors.append(f"Missing GTM {GTM_ID} in {html_path}")
        if GUMROAD_URL not in txt:
            errors.append(f"Missing Gumroad URL in {html_path}")
        if "\u2014" in txt or "\u2013" in txt:
            errors.append(f"Em/en dash found in {html_path}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Preview generated files and math without writing")
    parser.add_argument("--write", action="store_true", help="Build and write all Rich Pin assets and catalog feeds")
    parser.add_argument("--verify", action="store_true", help="Verify already-built assets under packs/")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        flags10 = compute_sample_flags(10.0)
        roi = compute_playbook_roi()
        print(f"[DRY-RUN] Target pack: {PRODUCT_NAME} (${PRICE_USD}, {GUMROAD_URL})")
        print(f"[DRY-RUN] Output dir: {OUT_DIR}")
        print(f"[DRY-RUN] Canonical: {CANONICAL}")
        print(f"[DRY-RUN] Guide: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Markdown twin: {MD_TWIN}")
        print(f"[DRY-RUN] Sample 12-row flags at 10%: {len(flags10)} (500-row ZIP total: {CSV_FLAGS_AT_10} across {CSV_SERIES} series)")
        print(f"[DRY-RUN] Playbook ROI example: {json.dumps(roi)}")
        print(f"[DRY-RUN] 2:3 Pins to render (1400x2100 PNG + 1000x1500 WebP): {[p['stem'] for p in PIN_SPECS]}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        pin_meta = _render_pins(OUT_DIR)
        (OUT_DIR / SAMPLE_FILENAME).write_text(build_sample_csv_text(), encoding="utf-8")
        (OUT_DIR / "index.html").write_text(build_product_html(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(build_guide_html(), encoding="utf-8")
        MD_TWIN.write_text(build_markdown_twin(), encoding="utf-8")
        build_catalog_files(OUT_DIR, pin_meta)
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print(f"WROTE & VERIFIED {SLUG} Rich Pins, 3x 2:3 PNG/WebP pins, sample CSV, feeds, and MD twin.")
        for stem, info in pin_meta.items():
            print(f"  {stem}: png={info['pngBytes']} B webp={info['webpBytes']} B dhash={info['dhash']}")
        return

    if args.verify:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print(f"VERIFY OK: {SLUG} artifacts clean.")


if __name__ == "__main__":
    main()
