#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, and Pinterest Catalog feeds (CSV, RSS/XML, JSON)
for the Yahoo Finance Ops Pack ($129 one-time, Gumroad /l/fdgec).

Generates under packs/yahoo-finance-ops-pack/:
  - index.html                             (Owned-domain Product Rich Pin landing page)
  - guide/index.html                       (Owned-domain Article Rich Pin walkthrough)
  - pinterest-catalog.csv                  (Pinterest Visual Catalog CSV feed)
  - catalog.xml                            (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                 (Structured catalog manifest + SHA256 + dHashes)
  - pin-ledger-schema-2x3.png / .webp      (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-n8n-sync-architecture-2x3.png/.webp
  - pin-year1-cost-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/yahoo-finance-ops-pack.md

Usage:
  python3 scripts/build_yahoo_finance_pinterest_assets.py --dry-run
  python3 scripts/build_yahoo_finance_pinterest_assets.py --write
  python3 scripts/build_yahoo_finance_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "yahoo-finance-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
STARTER_REPO_URL = "https://github.com/benthepythondev00/yahoo-finance-ops-pack-starter"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/yahoo-finance-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/fdgec"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-16"
PUBLISHED_ISO = "2026-12-16T00:00:00Z"

PRODUCT_NAME = "Yahoo Finance Ops Pack"
PRICE_USD = 129
PRICE_STR = "129.00"
ZIP_SIZE = "9.11 KB"
CSV_ROWS = 800
CSV_COLS = 5
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover/preview and sibling pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "bundle-yahoo-finance-ops-pack-hero": "3565657171317176",
    "bundle-yahoo-finance-ops-pack-preview": "b7178888535918b6",
    "ecom-pin-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pin-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pin-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-pin-deal-pipeline": "6d4f5b1533775e71",
    "wholesaler-pin-roi-comparison": "96907d4d676749a9",
    "wholesaler-pin-workflow-architecture": "84a0b0b0a0a4d286",
}

# Verbatim rows from the delivered yahoo-finance-ops-pack_sample_800.csv inside yahoo-finance-ops-pack.zip
SAMPLE_CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "yahoo-finance-ops-pack-0001", "entity_name": "Private Capital Ops Record 1", "metric_value": "52.75", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "yahoo-finance-ops-pack-0002", "entity_name": "Private Capital Ops Record 2", "metric_value": "56.50", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "yahoo-finance-ops-pack-0003", "entity_name": "Private Capital Ops Record 3", "metric_value": "60.25", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "yahoo-finance-ops-pack-0004", "entity_name": "Private Capital Ops Record 4", "metric_value": "64.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "yahoo-finance-ops-pack-0005", "entity_name": "Private Capital Ops Record 5", "metric_value": "67.75", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "yahoo-finance-ops-pack-0006", "entity_name": "Private Capital Ops Record 6", "metric_value": "71.50", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "yahoo-finance-ops-pack-0007", "entity_name": "Private Capital Ops Record 7", "metric_value": "75.25", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "yahoo-finance-ops-pack-0008", "entity_name": "Private Capital Ops Record 8", "metric_value": "79.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
]

CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "800", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Model", "hours_saved_per_month", "14.0", "Automated sync and alerting time savings"),
    ("Summary", "estimated_monthly_roi_usd", "910.00", "=hours_saved_per_month * hourly_analyst_rate_usd"),
]

WORKFLOW_JSON_PREVIEW = json.dumps(
    {
        "name": "Yahoo Finance Ops Pack Daily Sync",
        "active": False,
        "nodes": [
            {"id": "node-1", "name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1, "position": [240, 300], "parameters": {}},
            {"id": "node-2", "name": "Fetch Data", "type": "n8n-nodes-base.httpRequest", "typeVersion": 1, "position": [500, 300], "parameters": {}},
            {"id": "node-3", "name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets", "typeVersion": 1, "position": [760, 300], "parameters": {}},
        ],
        "connections": {
            "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
            "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
        "meta": {"instanceId": "factory-core-yahoo-finance-ops-pack"},
    },
    indent=2,
)

NOTION_BLUEPRINT_TEXT = """# Yahoo Finance Ops Pack - Notion Workspace Blueprint

## Yahoo Finance Ops Pack - Master Dashboard
- View: Table
- View: Pipeline
- View: Alerts"""

PLAYBOOK_TEXT = """# Yahoo Finance Ops Pack - Setup Playbook

- Vertical: private_capital_ops
- Included workflow: yahoo-finance-ops-pack_workflow.json (import directly into n8n)
- Included dataset: yahoo-finance-ops-pack_sample_800.csv (800 rows)
- Included Notion blueprint: NOTION_TEMPLATE.md
- Included spreadsheet calculator: yahoo-finance-ops-pack_calculator.csv

## Quickstart
1. Open n8n and import the JSON workflow file.
2. Connect your HTTP source and Google Sheets credentials.
3. Load the sample CSV and calculator CSV to verify schema mapping before enabling the schedule trigger."""

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "yahoo-finance-pin-01-ledger-schema",
        "stem": "pin-ledger-schema-2x3",
        "rich_pin_type": "product",
        "title": "Yahoo Finance Ops Pack: 800-Row Ledger Schema & n8n Kit ($129 One-Time)",
        "pin_title": "Yahoo Finance Ops Pack: 800-Row CSV, n8n JSON & Notion Kit ($129)",
        "description": (
            "Structured Private Capital Ops workflow pack for Yahoo Finance metric tracking: "
            "800-row 5-column sample CSV, 3-node n8n daily sync JSON, Notion 3-view Master Dashboard blueprint, "
            "ROI savings calculator CSV, and quickstart playbook. Instant 9.11 KB ZIP on Gumroad ($129 one-time)."
        ),
        "alt": (
            "Vertical 2:3 financial ledger preview of the Yahoo Finance Ops Pack showing the 5-column 800-row "
            "sample dataset schema, 5 included files, and $129 one-time pricing on mineral alabaster paper."
        ),
        "caption": "Product Rich Pin mockup: 5-column 800-row sample CSV ledger and 5-file ZIP manifest.",
        "destination": CANONICAL,
        "utm_content": "pin_01_ledger_schema",
        "custom_label_0": "ledger_schema_csv",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "yahoo-finance-pin-02-n8n-sync-architecture",
        "stem": "pin-n8n-sync-architecture-2x3",
        "rich_pin_type": "article",
        "title": "3-Node n8n Yahoo Finance Daily Sync & Notion 3-View Ops Guide",
        "pin_title": "3-Node n8n Yahoo Finance Daily Sync to Google Sheets & Notion Guide",
        "description": (
            "Step-by-step rollout guide for the Yahoo Finance Ops Pack: import the 3-node n8n daily sync JSON "
            "(Schedule Trigger, Fetch Data HTTP Request, Upsert Sheet), map the 5-column schema, set up Notion "
            "Table, Pipeline, and Alerts views, and run the free MIT snapshot audit CLI."
        ),
        "alt": (
            "Vertical 2:3 dark slate-navy blueprint illustrating the 3-node Yahoo Finance Ops Pack Daily Sync "
            "n8n pipeline, Notion Master Dashboard 3 views, and free MIT snapshot audit CLI companion."
        ),
        "caption": "Article Rich Pin mockup: 3-node n8n daily sync blueprint and Notion Master Dashboard setup.",
        "destination": GUIDE_CANONICAL,
        "utm_content": "pin_02_n8n_sync_architecture",
        "custom_label_0": "n8n_daily_sync_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "yahoo-finance-pin-03-year1-cost-benchmark",
        "stem": "pin-year1-cost-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "$129 One-Time Financial Ops Pack vs $468-$3,588/Yr Market Data SaaS",
        "pin_title": "$129 One-Time Yahoo Finance Ops Pack vs $468-$3,588/Yr Data SaaS",
        "description": (
            "Verified Dec 2026 Year-1 cost comparison pitting the one-time $129 Yahoo Finance Ops Pack against "
            "recurring subscriptions (Koyfin $39-$299/mo, Financial Modeling Prep $19-$99/mo annual, Alpha Vantage "
            "$49.99-$249.99/mo) with editable 14 hrs/month analyst ROI payback math."
        ),
        "alt": (
            "Vertical 2:3 Year-1 cost comparison bar chart comparing the $129 one-time Yahoo Finance Ops Pack "
            "against Financial Modeling Prep, Koyfin, and Alpha Vantage annual subscription totals."
        ),
        "caption": "Visual search benchmark pin: verified Dec 2026 Year-1 cost comparison and ROI payback math.",
        "destination": f"{CANONICAL}#compare",
        "utm_content": "pin_03_year1_cost_benchmark",
        "custom_label_0": "year1_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

DELIVERABLES: list[tuple[str, str, str]] = [
    (
        "Importable n8n Workflow (yahoo-finance-ops-pack_workflow.json)",
        "1,234 B, 3 connected nodes",
        "Named Yahoo Finance Ops Pack Daily Sync. Connects Schedule Trigger -> Fetch Data (HTTP Request) -> "
        "Upsert Sheet (Google Sheets) so you plug in your preferred Yahoo Finance HTTP endpoint and sheet ID.",
    ),
    (
        "Structured Sample Dataset (yahoo-finance-ops-pack_sample_800.csv)",
        "73,445 B, 800 rows, 5 columns",
        "Populated synthetic schema benchmark across id, entity_name, metric_value (49.00 to 495.25), currency (USD), "
        "and ISO-8601 captured_at timestamps (2026-12-01 to 2026-12-09) for dry-run sheet mapping.",
    ),
    (
        "Notion Workspace Blueprint (NOTION_TEMPLATE.md)",
        "Master Dashboard, 3 views",
        "Defines the core Master Dashboard structure for Private Capital Ops teams: Table ledger, Pipeline review "
        "board, and Alerts view for exception triage.",
    ),
    (
        "ROI Spreadsheet Calculator (yahoo-finance-ops-pack_calculator.csv)",
        "Editable 4-row savings model",
        "Models monthly_records (800), hourly_analyst_rate_usd ($65.00), hours_saved_per_month (14.0), and "
        "estimated_monthly_roi_usd ($910.00) in Excel or Google Sheets.",
    ),
    (
        "Quickstart Setup Playbook (PLAYBOOK.md)",
        "3-step rollout checklist",
        "Covers n8n JSON import, HTTP data source plus Google Sheets credential wiring, and sample CSV validation "
        "before activating your recurring schedule.",
    ),
]

# All competitor pricing verified live on Dec 16, 2026 via Playwright capture
COMPETITORS: list[tuple[str, str, str, str, str, str]] = [
    (
        "Yahoo Finance Ops Pack (Gumroad)",
        "$129 once",
        "$129",
        "3-node n8n JSON + 800-row CSV + Notion + ROI CSV",
        "Private capital and finance ops teams wiring a self-owned sheet and alert workflow without seat fees",
        "You supply your own n8n instance and live HTTP market data source",
    ),
    (
        "Financial Modeling Prep API",
        "$19-$99/mo (annual)",
        "$228-$1,188",
        "Hosted equity & fundamentals REST API ($29-$139/mo monthly)",
        "Developers needing licensed 5Y-30Y historical financials, ratios, and 13F endpoints",
        "API subscription only; commercial display license separate; no n8n or Notion ops boilerplate",
    ),
    (
        "Koyfin",
        "$39-$299/mo (annual)",
        "$468-$3,588",
        "Hosted web terminal (Plus $39, Premium $79, Advisor $209-$299)",
        "Analysts and RIAs wanting interactive charting, 10Y estimates, and client PDF decks",
        "Recurring per-seat SaaS inside Koyfin; no self-hosted n8n JSON pipeline",
    ),
    (
        "Alpha Vantage Premium",
        "$49.99-$249.99/mo",
        "$499-$2,499",
        "Hosted market & options API key (75 to 1,200 req/min)",
        "Quant and data teams needing high-throughput US equity and options API keys",
        "Raw API access only; ops teams still build schedule sync, sheet upsert, and alert tracking",
    ),
]

TRADEOFFS: list[tuple[str, str]] = [
    (
        "Bring your own HTTP market data source",
        "The Fetch Data node in yahoo-finance-ops-pack_workflow.json ships with empty parameters so you can bind "
        "your own HTTP feed (such as the benthepythondev/yahoo-finance-scraper Apify actor, an internal gateway, "
        "or a licensed market API) without hard-coded secrets.",
    ),
    (
        "800-row CSV is synthetic schema test data",
        "Every record in yahoo-finance-ops-pack_sample_800.csv uses structured benchmark rows (Private Capital Ops "
        "Record 1 through 800, 49.00 to 495.25 USD) so you can validate Google Sheets upsert columns and downstream "
        "formulas before attaching live tickers.",
    ),
    (
        "Lightweight starter scaffold, not a hosted terminal",
        "The entire ZIP is 9.11 KB across 5 plain files (JSON, CSV, Markdown). There is no hosted dashboard, no "
        "bundled OAuth connectors, and no per-seat cloud login on our servers.",
    ),
    (
        "Pair with our free MIT snapshot audit CLI before buying",
        "If you want to verify snapshot drift, stale feeds, duplicate timestamps, or currency flips in Python right "
        "now at $0, start with the open-source yahoo-finance-ops-pack-starter repository first.",
    ),
]

FAQS: list[tuple[str, str]] = [
    (
        "What exact files come inside the Yahoo Finance Ops Pack ZIP?",
        "The 9.11 KB instant download ZIP contains five files: yahoo-finance-ops-pack_workflow.json (3-node n8n "
        "workflow), yahoo-finance-ops-pack_sample_800.csv (800-row 5-column sample CSV), NOTION_TEMPLATE.md "
        "(Master Dashboard blueprint with Table, Pipeline, and Alerts views), yahoo-finance-ops-pack_calculator.csv "
        "(4-row ROI model), and PLAYBOOK.md (3-step setup checklist).",
    ),
    (
        "Does the pack include a live Yahoo Finance API key or live stock prices?",
        "No. The 800-row CSV is synthetic benchmark data for verifying column mapping, and the n8n Fetch Data HTTP "
        "Request node ships ready for your own endpoint URL and credentials. For live Yahoo Finance quotes, "
        "fundamentals, and OHLCV history without API keys, teams commonly point the HTTP node at the "
        "benthepythondev/yahoo-finance-scraper Apify actor.",
    ),
    (
        "How does the one-time $129 price compare to Koyfin, FMP, or Alpha Vantage?",
        "Koyfin ($39-$299/mo billed annually), Financial Modeling Prep ($19-$99/mo annual, $29-$139/mo monthly), "
        "and Alpha Vantage Premium ($49.99-$249.99/mo) are recurring subscriptions for hosted terminals or raw API "
        "feeds. Yahoo Finance Ops Pack is a one-time $129 operational workflow template pack sold via Gumroad "
        "Merchant of Record with EU VAT and tax invoicing handled at checkout.",
    ),
    (
        "Can I test the snapshot audit workflow for free before paying $129?",
        "Yes. The companion open-source yahoo-finance-ops-pack-starter on GitHub (MIT license, zero third-party "
        "Python dependencies) lets you audit metric snapshot CSVs for stale feeds, large moves, currency changes, "
        "and duplicates locally before purchasing the n8n, Notion, and ROI bundle.",
    ),
    (
        "What is the license and refund policy?",
        "Gumroad acts as Merchant of Record with instant ZIP delivery and automatic VAT or sales tax invoices. "
        "One purchase covers internal team use inside your organization; resale or redistribution of the files is "
        "not permitted. Email benthepythondev0@gmail.com with your Gumroad receipt within 60 days for a refund.",
    ),
]


def dhash(image_path: Path, hash_size: int = 8) -> str:
    """Compute 64-bit difference hash (16-char hex) for near-duplicate checks."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(gray.getdata())
    bits = 0
    for row in range(hash_size):
        offset = row * (hash_size + 1)
        for col in range(hash_size):
            bits = (bits << 1) | (1 if pixels[offset + col] < pixels[offset + col + 1] else 0)
    return f"{bits:016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pin_utm_url(dest: str, utm_content: str) -> str:
    base, frag = (dest.split("#", 1) + [""])[:2]
    sep = "&" if "?" in base else "?"
    qs = urllib.parse.urlencode(
        {
            "utm_source": "pinterest",
            "utm_medium": "rich_pin",
            "utm_campaign": SLUG,
            "utm_content": utm_content,
        }
    )
    return f"{base}{sep}{qs}" + (f"#{frag}" if frag else "")


def _pin_save_button_url(pin: dict[str, Any]) -> str:
    media = f"{CANONICAL}{pin['stem']}.png"
    target = _pin_utm_url(pin["destination"], pin["utm_content"])
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {
            "url": target,
            "media": media,
            "description": f"{pin['pin_title']} | {pin['description']}",
        }
    )


def _pin_1_html() -> str:
    """Pin 1 (Mineral Alabaster Institutional Ledger): 800-Row Schema & 5-File ZIP Manifest."""
    rows_html = []
    for idx, r in enumerate(SAMPLE_CSV_ROWS):
        delta = "+3.75" if idx > 0 else "BASE"
        delta_cls = "pos" if idx > 0 else "base"
        rows_html.append(
            f"<tr>"
            f"<td class='mono idcell'>{html.escape(r['id'])}</td>"
            f"<td class='name'>{html.escape(r['entity_name'])}</td>"
            f"<td class='num mono bold'>${html.escape(r['metric_value'])}</td>"
            f"<td class='center mono {delta_cls}'>{delta}</td>"
            f"<td class='mono ts'>{html.escape(r['captured_at'])}</td>"
            f"</tr>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #F6F7F4; color: #111820; font-family: 'IBM Plex Sans', system-ui, sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; display: flex; flex-direction: column; justify-content: space-between; background: #F6F7F4; }}
  .band {{ background: #0E4D64; color: #F6F7F4; padding: 48px 76px; display: flex; justify-content: space-between; align-items: center; }}
  .brand {{ font-family: 'Newsreader', Georgia, serif; font-size: 40px; font-weight: 700; letter-spacing: -0.02em; }}
  .price-box {{ background: #F6F7F4; color: #0E4D64; padding: 16px 30px; font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 34px; }}
  .body-pad {{ padding: 54px 76px 50px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; }}
  h1 {{ font-family: 'Newsreader', Georgia, serif; font-weight: 700; font-size: 92px; line-height: 1.02; letter-spacing: -0.03em; color: #111820; }}
  .lead {{ margin-top: 28px; font-size: 34px; line-height: 1.42; color: #364552; max-width: 1200px; }}
  .ledger {{ margin-top: 40px; background: #FFFFFF; border: 3px solid #111820; }}
  .ledger-top {{ background: #111820; color: #F6F7F4; padding: 24px 30px; display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 23px; }}
  .ledger-top .accent {{ color: #8BD3E6; font-weight: 700; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 23px; }}
  th {{ text-align: left; padding: 22px 18px; background: #ECEFE9; border-bottom: 3px solid #111820; font-weight: 700; color: #111820; }}
  td {{ padding: 26px 18px; border-bottom: 1px solid #CFD6D0; }}
  tr:last-child td {{ border-bottom: none; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .idcell {{ font-size: 19px; color: #0E4D64; font-weight: 700; }}
  .name {{ font-weight: 600; color: #111820; }}
  .bold {{ font-weight: 700; }}
  .num {{ text-align: right; }}
  .center {{ text-align: center; }}
  .pos {{ color: #166534; font-weight: 700; }}
  .base {{ color: #42505D; font-weight: 600; }}
  .ts {{ font-size: 19px; color: #42505D; }}
  .manifest {{ margin-top: 38px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; }}
  .mitem {{ background: #ECEFE9; padding: 22px 18px; border-top: 5px solid #0E4D64; }}
  .mitem b {{ display: block; font-size: 26px; font-weight: 700; color: #111820; line-height: 1.15; }}
  .mitem span {{ display: block; margin-top: 8px; font-size: 19px; color: #42505D; line-height: 1.3; }}
  .summary-strip {{ margin-top: 34px; background: #FFFFFF; border: 2px solid #CFD6D0; padding: 24px 28px; display: flex; justify-content: space-between; align-items: center; font-size: 25px; }}
  .summary-strip strong {{ color: #0E4D64; font-family: 'JetBrains Mono', monospace; }}
  .foot {{ background: #111820; color: #F6F7F4; padding: 34px 76px; display: flex; justify-content: space-between; align-items: center; }}
  .foot-url {{ font-family: 'JetBrains Mono', monospace; font-size: 25px; color: #8BD3E6; font-weight: 700; }}
  .foot-meta {{ font-size: 24px; color: #D3DCE2; }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="band">
      <div class="brand">Yahoo Finance Ops Pack</div>
      <div class="price-box">$129 One-Time</div>
    </div>

    <div class="body-pad">
      <div>
        <h1>800-row market ops schema, ready to import.</h1>
        <p class="lead">Built for Private Capital Ops teams wiring Yahoo Finance metric syncs into Google Sheets and Notion without recurring per-seat terminal subscriptions.</p>
      </div>

      <div class="ledger">
        <div class="ledger-top">
          <span>yahoo-finance-ops-pack_sample_800.csv</span>
          <span class="accent">800 ROWS / 5 COLUMNS / USD</span>
        </div>
        <table>
          <thead>
            <tr>
              <th>Record ID</th>
              <th>Entity Name</th>
              <th class="num">Metric</th>
              <th class="center">Step</th>
              <th>Captured At (UTC)</th>
            </tr>
          </thead>
          <tbody>
            {"".join(rows_html)}
          </tbody>
        </table>
      </div>

      <div>
        <div class="summary-strip">
          <span>Benchmark range across 800 sample rows: <strong>$49.00 to $495.25 USD</strong></span>
          <span>Archive size: <strong>9.11 KB ZIP</strong></span>
        </div>

        <div class="manifest">
          <div class="mitem"><b>3-Node n8n</b><span>Daily sync JSON</span></div>
          <div class="mitem"><b>800-Row CSV</b><span>5-col schema</span></div>
          <div class="mitem"><b>Notion Kit</b><span>3 dashboard views</span></div>
          <div class="mitem"><b>ROI Sheet</b><span>$910/mo model</span></div>
          <div class="mitem"><b>Playbook</b><span>3-step setup</span></div>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/yahoo-finance-ops-pack/</div>
      <div class="foot-meta">Gumroad Merchant of Record / 60-day refund</div>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (Deep Slate-Navy Blueprint): 3-Node n8n Daily Sync + Notion 3 Views + Free MIT CLI."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1400px; height: 2100px; overflow: hidden; background: #111820; color: #F2F5F7; font-family: 'IBM Plex Sans', system-ui, sans-serif; }
  .canvas { width: 1400px; height: 2100px; padding: 72px 76px; display: flex; flex-direction: column; justify-content: space-between; background: #111820; }
  .top { display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #2D3D4E; padding-bottom: 28px; }
  .top-left { font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #8BD3E6; font-weight: 700; }
  .top-right { background: #1D3545; color: #F2F5F7; padding: 12px 24px; font-family: 'JetBrains Mono', monospace; font-size: 23px; font-weight: 700; border: 2px solid #4A8FA6; }
  h1 { margin-top: 42px; font-family: 'Newsreader', Georgia, serif; font-weight: 700; font-size: 84px; line-height: 1.03; letter-spacing: -0.025em; color: #FFFFFF; }
  .lead { margin-top: 24px; font-size: 31px; line-height: 1.4; color: #B8C7D4; max-width: 1180px; }
  .flow { margin-top: 48px; display: flex; flex-direction: column; gap: 22px; }
  .node { background: #1A2633; border: 2px solid #355166; padding: 32px 34px; display: grid; grid-template-columns: 180px 1fr; gap: 28px; align-items: center; }
  .node-tag { font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 700; color: #111820; background: #8BD3E6; padding: 14px 18px; text-align: center; }
  .node h2 { font-size: 34px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; }
  .node p { font-size: 24px; color: #C5D3DF; line-height: 1.38; }
  .node code { font-family: 'JetBrains Mono', monospace; color: #8BD3E6; font-size: 21px; }
  .connector { text-align: center; font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #6EAEC2; font-weight: 700; margin: -8px 0; }
  .split { margin-top: 44px; display: grid; grid-template-columns: 1fr 1fr; gap: 26px; }
  .panel { background: #16212C; border: 2px solid #2D3D4E; padding: 30px 32px; }
  .panel h3 { font-family: 'Newsreader', Georgia, serif; font-size: 34px; color: #FFFFFF; margin-bottom: 18px; }
  .panel ul { list-style: none; display: flex; flex-direction: column; gap: 14px; font-size: 23px; color: #D3DFE8; }
  .panel li { padding-left: 20px; border-left: 4px solid #8BD3E6; }
  .panel .cli { font-family: 'JetBrains Mono', monospace; font-size: 20px; background: #0C1218; color: #9EDBB5; padding: 20px; margin-top: 14px; line-height: 1.5; border: 1px solid #263848; }
  .foot { border-top: 2px solid #2D3D4E; padding-top: 28px; display: flex; justify-content: space-between; align-items: center; }
  .foot-url { font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #8BD3E6; font-weight: 700; }
  .foot-right { font-size: 23px; color: #B8C7D4; }
</style>
</head>
<body>
  <div class="canvas">
    <div class="top">
      <div class="top-left">yahoo-finance-ops-pack_workflow.json</div>
      <div class="top-right">PRIVATE CAPITAL OPS GUIDE</div>
    </div>

    <div>
      <h1>Wire your daily Yahoo Finance sync in 3 n8n nodes.</h1>
      <p class="lead">Import the JSON skeleton, point Fetch Data at your Yahoo Finance HTTP feed, upsert rows into Google Sheets, and track alerts in Notion.</p>
    </div>

    <div class="flow">
      <div class="node">
        <div class="node-tag">NODE 1</div>
        <div>
          <h2>Schedule Trigger</h2>
          <p><code>n8n-nodes-base.scheduleTrigger</code> runs your daily or market-close refresh cadence inside self-hosted n8n or n8n Cloud.</p>
        </div>
      </div>
      <div class="connector">v</div>
      <div class="node">
        <div class="node-tag">NODE 2</div>
        <div>
          <h2>Fetch Data (BYO HTTP Feed)</h2>
          <p><code>n8n-nodes-base.httpRequest</code> calls your chosen endpoint (for example, benthepythondev/yahoo-finance-scraper on Apify or an internal feed).</p>
        </div>
      </div>
      <div class="connector">v</div>
      <div class="node">
        <div class="node-tag">NODE 3</div>
        <div>
          <h2>Upsert Sheet (5-Column Schema)</h2>
          <p><code>n8n-nodes-base.googleSheets</code> maps id, entity_name, metric_value, currency, and captured_at cleanly with zero duplicate rows.</p>
        </div>
      </div>
    </div>

    <div class="split">
      <div class="panel">
        <h3>Notion Master Dashboard</h3>
        <ul>
          <li>Table view for full historical ledger checks</li>
          <li>Pipeline view for recurring ops review</li>
          <li>Alerts view for stale or large-move flags</li>
        </ul>
      </div>
      <div class="panel">
        <h3>Free MIT Audit Starter</h3>
        <div class="cli">python3 yf_ops.py audit \\<br>  --input sample_800.csv \\<br>  --move-threshold 15</div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/yahoo-finance-ops-pack/guide/</div>
      <div class="foot-right">Full walkthrough + $129 one-time ZIP</div>
    </div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (Split-Field Benchmark Chart): Year-1 Cost Comparison & ROI Payback Math."""
    bars = [
        ("Yahoo Finance Ops Pack", "$129 once", 129, 2508, True),
        ("FMP API (Premium Annual)", "$588 / yr", 588, 2508, False),
        ("Koyfin (Premium Annual)", "$948 / yr", 948, 2508, False),
        ("Alpha Vantage (150 req/m)", "$1,199 / yr", 1199, 2508, False),
        ("Koyfin (Advisor Core)", "$2,508 / yr", 2508, 2508, False),
    ]
    bars_html = []
    for label, cost_txt, val, vmax, is_ours in bars:
        pct = max(8, round((val / vmax) * 100))
        row_cls = "ours" if is_ours else "rival"
        bars_html.append(
            f"<div class='bar-row {row_cls}'>"
            f"<div class='bar-head'><span class='bar-name'>{html.escape(label)}</span><span class='bar-val mono'>{html.escape(cost_txt)}</span></div>"
            f"<div class='bar-track'><div class='bar-fill' style='width:{pct}%'></div></div>"
            f"</div>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #ECEFE9; color: #111820; font-family: 'IBM Plex Sans', system-ui, sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; padding: 72px 76px; display: flex; flex-direction: column; justify-content: space-between; background: #ECEFE9; }}
  .head-grid {{ display: grid; grid-template-columns: 1fr 310px; gap: 36px; align-items: end; border-bottom: 4px solid #111820; padding-bottom: 36px; }}
  h1 {{ font-family: 'Newsreader', Georgia, serif; font-weight: 700; font-size: 86px; line-height: 1.02; letter-spacing: -0.03em; color: #111820; }}
  .price-callout {{ background: #0E4D64; color: #F6F7F4; padding: 26px 28px; text-align: right; }}
  .price-callout b {{ display: block; font-family: 'JetBrains Mono', monospace; font-size: 62px; line-height: 1; }}
  .price-callout span {{ display: block; margin-top: 10px; font-size: 22px; color: #C2E5EF; }}
  .sub {{ margin-top: 30px; font-size: 31px; line-height: 1.42; color: #364552; }}
  .chart-card {{ margin-top: 44px; background: #FFFFFF; border: 3px solid #111820; padding: 40px 42px; }}
  .chart-title {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 34px; border-bottom: 2px solid #CFD6D0; padding-bottom: 18px; }}
  .chart-title h2 {{ font-family: 'Newsreader', Georgia, serif; font-size: 38px; color: #111820; }}
  .chart-title span {{ font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #42505D; }}
  .bar-row {{ margin-bottom: 28px; }}
  .bar-row:last-child {{ margin-bottom: 0; }}
  .bar-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; font-size: 26px; }}
  .bar-name {{ font-weight: 600; color: #111820; }}
  .bar-row.ours .bar-name {{ color: #0E4D64; font-weight: 700; }}
  .bar-val {{ font-weight: 700; font-size: 27px; color: #111820; }}
  .bar-row.ours .bar-val {{ color: #166534; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .bar-track {{ height: 34px; background: #E3E8E2; width: 100%; }}
  .bar-fill {{ height: 34px; background: #5B6C7A; }}
  .bar-row.ours .bar-fill {{ background: #166534; }}
  .roi-band {{ margin-top: 40px; background: #111820; color: #F6F7F4; padding: 38px 42px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px; }}
  .roi-cell b {{ display: block; font-family: 'JetBrains Mono', monospace; font-size: 54px; color: #8BD3E6; line-height: 1.05; }}
  .roi-cell span {{ display: block; margin-top: 10px; font-size: 22px; color: #D3DCE2; line-height: 1.3; }}
  .note {{ margin-top: 28px; font-size: 23px; color: #42505D; line-height: 1.4; }}
  .foot {{ border-top: 4px solid #111820; padding-top: 26px; display: flex; justify-content: space-between; align-items: center; }}
  .foot-url {{ font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #0E4D64; font-weight: 700; }}
  .foot-right {{ font-size: 23px; color: #42505D; font-weight: 600; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="head-grid">
        <h1>Own your finance ops workflow once.</h1>
        <div class="price-callout">
          <b>$129</b>
          <span>One-time ZIP</span>
        </div>
      </div>

      <p class="sub">Year-1 cost comparison against verified Dec 2026 recurring market data terminals and API plans, paired with the included analyst time-savings model.</p>
    </div>

    <div class="chart-card">
      <div class="chart-title">
        <h2>Year-1 Software Spend Comparison</h2>
        <span>Verified Dec 16, 2026</span>
      </div>
      {"".join(bars_html)}
    </div>

    <div>
      <div class="roi-band">
        <div class="roi-cell"><b>14 hrs</b><span>Default monthly analyst hours saved</span></div>
        <div class="roi-cell"><b>$910</b><span>Monthly value at $65/hr blended rate</span></div>
        <div class="roi-cell"><b>&lt; 1 wk</b><span>Payback period on $129 pack cost</span></div>
      </div>

      <p class="note">Honest scope: Koyfin, FMP, and Alpha Vantage bundle hosted market data feeds. This $129 pack gives you the self-owned n8n workflow, 800-row sample CSV, Notion blueprint, and ROI calculator; you attach your own HTTP feed.</p>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/yahoo-finance-ops-pack/#compare</div>
      <div class="foot-right">Gumroad /l/fdgec</div>
    </div>
  </div>
</body>
</html>"""


def render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical mockups via Playwright Chromium at 2x HiDPI."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_docs = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }

    with tempfile.TemporaryDirectory(prefix="yf-pins-") as td:
        td_path = Path(td)
        jobs = []
        for stem, doc in html_docs.items():
            html_file = td_path / f"{stem}.html"
            raw_png = td_path / f"{stem}-raw.png"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"stem": stem, "html": str(html_file), "raw": str(raw_png)})

        runner = td_path / "render.js"
        runner.write_text(
            f"""const {{ chromium }} = require('playwright');
const jobs = {json.dumps(jobs)};
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
  const ctx = await browser.newContext({{ viewport: {{ width: 1400, height: 2100 }}, deviceScaleFactor: 2 }});
  for (const job of jobs) {{
    const page = await ctx.newPage();
    await page.goto('file://' + job.html, {{ waitUntil: 'networkidle' }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(350);
    await page.screenshot({{ path: job.raw, type: 'png' }});
    await page.close();
  }}
  await browser.close();
}})();
""",
            encoding="utf-8",
        )
        env = os.environ.copy()
        pw_mod = str(Path.home() / ".pw" / "node_modules")
        env["NODE_PATH"] = pw_mod + (":" + env["NODE_PATH"] if env.get("NODE_PATH") else "")
        subprocess.run(["node", str(runner)], check=True, env=env)

        results: dict[str, dict[str, Any]] = {}
        for job in jobs:
            stem = job["stem"]
            raw = Path(job["raw"])
            png_out = out_dir / f"{stem}.png"
            webp_out = out_dir / f"{stem}.webp"
            with Image.open(raw) as im:
                rgb = im.convert("RGB")
                hi = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                hi.save(png_out, format="PNG", optimize=True)
                lo = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
                for q in (84, 78, 72, 66):
                    lo.save(webp_out, format="WEBP", quality=q, method=6)
                    if webp_out.stat().st_size <= MAX_WEBP_BYTES:
                        break
            results[stem] = {
                "pngPath": str(png_out),
                "webpPath": str(webp_out),
                "pngBytes": png_out.stat().st_size,
                "webpBytes": webp_out.stat().st_size,
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "sha256": sha256_file(png_out),
                "dhash": dhash(png_out),
            }
        return results


def _gtm_head_snippet() -> str:
    return (
        f"  <!-- Google Tag Manager -->\n"
        f"  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':\n"
        f"  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],\n"
        f"  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
        f"  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
        f"  }})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        f"  <!-- End Google Tag Manager -->"
    )


def _gtm_body_snippet() -> str:
    return (
        f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" '
        f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
    )


def build_product_rich_pin_html() -> str:
    """Build owned-domain Product Rich Pin landing page (https://listingrail.com/packs/yahoo-finance-ops-pack/)."""
    pin1 = PIN_SPECS[0]
    og_img = f"{CANONICAL}{pin1['stem']}.png"
    meta_desc = (
        "Private Capital Ops workflow kit for Yahoo Finance metric syncs: 3-node n8n JSON, 800-row 5-col sample CSV, "
        "Notion 3-view blueprint, ROI calculator, and playbook. $129 one-time."
    )

    jsonld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "category": "Business & Industrial > Software > Workflow Automation Templates",
                "description": meta_desc,
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "brand": {"@type": "Brand", "name": "benthepythondev"},
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "name": "benthepythondev", "url": GUMROAD_STOREFRONT},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Google Sheets, Microsoft Excel, Notion",
                "softwareVersion": "1.0",
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "TechArticle",
                "@id": f"{CANONICAL}#article",
                "headline": f"{PRODUCT_NAME}: Private Capital Ops n8n Workflow, 800-Row CSV & Notion Blueprint",
                "description": meta_desc,
                "url": CANONICAL,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": og_img,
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
            *[
                {
                    "@type": "ImageObject",
                    "name": p["title"],
                    "description": p["alt"],
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "thumbnailUrl": f"{CANONICAL}{p['stem']}.webp",
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "encodingFormat": "image/png",
                }
                for p in PIN_SPECS
            ],
        ],
    }
    jsonld_str = json.dumps(jsonld_graph, ensure_ascii=False, separators=(",", ":"))

    sample_rows_html = []
    for r in SAMPLE_CSV_ROWS:
        sample_rows_html.append(
            "<tr>"
            f"<td class=\"mono\">{html.escape(r['id'])}</td>"
            f"<td>{html.escape(r['entity_name'])}</td>"
            f"<td class=\"num mono\">${html.escape(r['metric_value'])}</td>"
            f"<td class=\"mono\">{html.escape(r['currency'])}</td>"
            f"<td class=\"mono\">{html.escape(r['captured_at'])}</td>"
            "</tr>"
        )

    calc_rows_html = []
    for sec, param, default_v, notes in CALCULATOR_CSV_ROWS:
        calc_rows_html.append(
            "<tr>"
            f"<td>{html.escape(sec)}</td>"
            f"<td class=\"mono\">{html.escape(param)}</td>"
            f"<td class=\"num mono\">{html.escape(default_v)}</td>"
            f"<td>{html.escape(notes)}</td>"
            "</tr>"
        )

    pin_cards_html = []
    for p in PIN_SPECS:
        save_url = _pin_save_button_url(p)
        pin_cards_html.append(
            f"""        <figure class="pin-card">
          <div class="pin-frame">
            <img src="{html.escape(p['stem'])}.webp" alt="{html.escape(p['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" loading="eager">
          </div>
          <figcaption class="pin-meta">
            <h3>{html.escape(p['title'])}</h3>
            <p>{html.escape(p['caption'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary pin-save" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save to Pinterest</a>
              <a class="pin-raw" href="{html.escape(p['stem'])}.png" target="_blank" rel="noopener">1400x2100 PNG</a>
            </div>
          </figcaption>
        </figure>"""
        )

    deliverables_html = []
    for title, spec, detail in DELIVERABLES:
        deliverables_html.append(
            f"""        <div class="deliverable-row">
          <div>
            <h3>{html.escape(title)}</h3>
            <p class="spec-meta">{html.escape(spec)}</p>
          </div>
          <p>{html.escape(detail)}</p>
        </div>"""
        )

    competitors_html = []
    for idx, (tool, monthly, yr1, model, best_for, tradeoff) in enumerate(COMPETITORS):
        row_cls = ' class="is-ours"' if idx == 0 else ""
        competitors_html.append(
            f"          <tr{row_cls}>"
            f"<td><strong>{html.escape(tool)}</strong></td>"
            f"<td class=\"mono\">{html.escape(monthly)}</td>"
            f"<td class=\"mono\"><strong>{html.escape(yr1)}</strong></td>"
            f"<td>{html.escape(model)}</td>"
            f"<td>{html.escape(best_for)}</td>"
            f"<td>{html.escape(tradeoff)}</td>"
            f"</tr>"
        )

    tradeoffs_html = []
    for head, body in TRADEOFFS:
        tradeoffs_html.append(
            f"""        <div class="tradeoff-item">
          <h3>{html.escape(head)}</h3>
          <p>{html.escape(body)}</p>
        </div>"""
        )

    faqs_html = []
    for q, a in FAQS:
        faqs_html.append(
            f"""        <div class="faq-item">
          <h3>{html.escape(q)}</h3>
          <p>{html.escape(a)}</p>
        </div>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{PRODUCT_NAME} ($129 One-Time) | Private Capital Ops n8n &amp; CSV Kit</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin & Visual Search Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{PRODUCT_NAME} ($129 One-Time)">
  <meta property="og:description" content="{html.escape(meta_desc)}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="benthepythondev">
  <meta property="product:retailer_item_id" content="{SLUG}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{PRODUCT_NAME} ($129 One-Time)">
  <meta name="twitter:description" content="3-node n8n daily sync JSON, 800-row 5-col sample CSV, Notion 3-view blueprint, ROI calculator, and playbook. $129 one-time.">
  <meta name="twitter:image" content="{og_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --paper: #F6F7F4;
      --surface: #FFFFFF;
      --surface-tint: #ECEFE9;
      --ink: #111820;
      --ink-muted: #42505D;
      --ink-subtle: #566573;
      --rule: #111820;
      --rule-soft: #CFD6D0;
      --accent: #0E4D64;
      --accent-hover: #0A3A4C;
      --accent-soft: #E1EFF3;
      --ok: #166534;
      --warn: #9A3412;
      --code-bg: #111820;
      --code-ink: #EEF2F5;
      --link: #0E4D64;
      --font-display: 'Newsreader', Georgia, serif;
      --font-body: 'IBM Plex Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    ::selection {{ background: #0E4D64; color: #FFFFFF; }}
    body {{ background: var(--paper); color: var(--ink); font-family: var(--font-body); }}
    h1, h2 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--paper); }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.25rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 500; font-size: 0.95rem; }}
    .top-nav a:hover {{ color: var(--accent); text-decoration: underline; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 24px; background: var(--accent); color: #FFFFFF;
      font-weight: 600; font-size: 1rem; text-decoration: none; border: 2px solid var(--accent);
      transition: background 180ms ease, transform 160ms ease;
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; text-decoration: none; }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 20px; background: var(--surface); color: var(--ink);
      font-weight: 600; font-size: 0.95rem; text-decoration: none; border: 2px solid var(--rule);
      transition: background 180ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-tint); color: var(--ink); }}

    .hero-section {{ padding: 56px 0 48px; border-bottom: 2px solid var(--rule); }}
    .hero-grid {{ display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.95fr); gap: 40px; align-items: start; }}
    .hero-copy, .ledger-panel, .calc-panel, .inspector-box, .pin-card, .deliverable-row > div {{ min-width: 0; max-width: 100%; }}
    code {{ overflow-wrap: anywhere; }}
    .hero-copy h1 {{ font-size: clamp(2.4rem, 4.4vw, 3.65rem); line-height: 1.04; margin: 0 0 20px; max-width: 18ch; }}
    .hero-lead {{ font-size: 1.12rem; line-height: 1.58; color: var(--ink-muted); max-width: 56ch; margin: 0 0 26px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-bottom: 22px; }}
    .hero-terms {{ font-size: 0.92rem; color: var(--ink-muted); max-width: 56ch; margin: 0; }}
    .answer-box {{
      margin-top: 22px; padding: 16px 20px; background: var(--surface-tint);
      max-width: 58ch; font-size: 0.95rem; line-height: 1.55;
    }}
    .answer-box p {{ margin: 0; }}

    .ledger-panel {{
      background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px;
    }}
    .ledger-panel-head {{
      display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
      border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 16px;
    }}
    .ledger-panel-head strong {{ font-family: var(--font-mono); font-size: 0.92rem; color: var(--accent); }}
    .ledger-panel-head span {{ font-family: var(--font-mono); font-size: 0.85rem; color: var(--ink-muted); }}
    .ledger-mini-table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; margin-bottom: 16px; }}
    .ledger-mini-table th {{ text-align: left; padding: 8px 8px; background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-weight: 600; }}
    .ledger-mini-table td {{ padding: 8px 8px; border-bottom: 1px solid var(--rule-soft); font-variant-numeric: tabular-nums; }}
    .ledger-mini-table .num {{ text-align: right; }}
    .ledger-stats {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }}
    .ledger-stats div {{ background: var(--surface-tint); padding: 10px 12px; }}
    .ledger-stats b {{ display: block; font-family: var(--font-mono); font-size: 1.05rem; color: var(--ink); font-variant-numeric: tabular-nums; }}
    .ledger-stats span {{ display: block; font-size: 0.8rem; color: var(--ink-muted); margin-top: 2px; }}

    .section-block {{ padding: 64px 0; border-bottom: 1px solid var(--rule-soft); }}
    .section-block.tinted {{ background: var(--surface-tint); }}
    .section-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 20px; flex-wrap: wrap; margin-bottom: 24px; }}
    .section-head h2 {{ font-size: clamp(1.8rem, 3vw, 2.45rem); line-height: 1.1; margin: 0; }}
    .section-intro {{ font-size: 1.02rem; color: var(--ink-muted); max-width: 66ch; margin: 0 0 28px; }}

    .workbench-grid {{ display: grid; grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.15fr); gap: 36px; align-items: start; }}
    .calc-panel {{ background: var(--code-bg); color: var(--code-ink); padding: 28px; border: 2px solid var(--rule); }}
    .calc-panel h3 {{ font-family: var(--font-display); font-size: 1.5rem; color: #FFFFFF; margin: 0 0 8px; }}
    .calc-panel .hint {{ color: #B8C7D4; font-size: 0.92rem; margin: 0 0 18px; }}
    .calc-inputs {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
    .calc-inputs label {{ display: block; font-size: 0.86rem; color: #D3DFE8; margin-bottom: 6px; }}
    .calc-inputs input, .calc-inputs select {{
      width: 100%; min-height: 44px; padding: 9px 12px; border: 1px solid #3C5366;
      background: #1A2633; color: #FFFFFF; font-family: var(--font-mono); font-size: 0.98rem;
      font-variant-numeric: tabular-nums;
    }}
    .calc-outputs {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
      margin-top: 20px; padding-top: 18px; border-top: 1px solid #2D3D4E;
    }}
    .calc-outputs b {{ display: block; font-family: var(--font-mono); font-size: 1.45rem; color: #8BD3E6; font-variant-numeric: tabular-nums; }}
    .calc-outputs span {{ display: block; font-size: 0.82rem; color: #B8C7D4; margin-top: 4px; }}
    .calc-verdict {{ margin: 16px 0 0; font-size: 0.94rem; color: #E2EBF2; }}

    .inspector-box {{ background: var(--surface); border: 2px solid var(--rule); }}
    .tab-bar {{ display: flex; flex-wrap: wrap; border-bottom: 2px solid var(--rule); background: var(--surface-tint); }}
    .tab-bar button {{
      appearance: none; border: 0; border-right: 1px solid var(--rule-soft); background: transparent;
      padding: 12px 16px; min-height: 44px; font-family: var(--font-body); font-size: 0.9rem; font-weight: 600;
      color: var(--ink-muted); cursor: pointer;
    }}
    .tab-bar button[aria-selected="true"] {{ background: var(--ink); color: #FFFFFF; }}
    .tab-panel {{ padding: 20px 22px; }}
    .tab-panel-head {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }}
    .tab-panel-head span {{ font-family: var(--font-mono); font-size: 0.86rem; color: var(--ink-muted); }}
    .copy-btn {{
      min-height: 40px; padding: 6px 14px; border: 2px solid var(--rule); background: var(--surface);
      color: var(--ink); font-weight: 600; font-size: 0.86rem; cursor: pointer;
    }}
    .copy-btn:hover {{ background: var(--surface-tint); }}
    .code-pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; overflow-x: auto;
      font-family: var(--font-mono); font-size: 0.84rem; line-height: 1.55; margin: 0;
    }}
    .table-scroll {{ overflow-x: auto; max-width: 100%; -webkit-overflow-scrolling: touch; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; background: var(--surface); }}
    .data-table th {{ text-align: left; padding: 11px 12px; background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-weight: 600; white-space: nowrap; }}
    .data-table td {{ padding: 11px 12px; border-bottom: 1px solid var(--rule-soft); vertical-align: top; }}
    .data-table td.mono {{ white-space: nowrap; }}
    .data-table tr.is-ours td {{ background: var(--accent-soft); }}
    .data-table .num {{ text-align: right; }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}

    .pin-gallery {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; }}
    .pin-card {{ margin: 0; background: var(--surface); border: 2px solid var(--rule); display: flex; flex-direction: column; }}
    .pin-frame {{ background: var(--surface-tint); border-bottom: 2px solid var(--rule); overflow: hidden; }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; }}
    .pin-meta {{ padding: 18px 20px; display: flex; flex-direction: column; flex: 1; }}
    .pin-meta h3 {{ font-family: var(--font-display); font-size: 1.15rem; margin: 0 0 8px; line-height: 1.24; }}
    .pin-meta p {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 16px; flex: 1; }}
    .pin-actions {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }}
    .pin-save {{ min-height: 44px; padding: 9px 14px; font-size: 0.88rem; }}
    .pin-raw {{ font-family: var(--font-mono); font-size: 0.82rem; color: var(--accent); }}
    .feed-strip {{
      margin-top: 24px; padding: 16px 20px; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: center; font-size: 0.92rem;
    }}
    .feed-strip a {{ font-family: var(--font-mono); font-size: 0.86rem; font-weight: 600; }}

    .deliverable-list {{ border-top: 2px solid var(--rule); }}
    .deliverable-row {{
      display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr); gap: 16px 32px;
      padding: 20px 0; border-bottom: 1px solid var(--rule-soft);
    }}
    .deliverable-row h3 {{ font-family: var(--font-body); font-size: 1.04rem; font-weight: 700; margin: 0 0 4px; }}
    .deliverable-row p {{ margin: 0; color: var(--ink-muted); }}
    .spec-meta {{ font-family: var(--font-mono); font-size: 0.84rem; color: var(--accent); }}

    .two-col-list {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 36px; }}
    .tradeoff-item, .faq-item {{ border-top: 2px solid var(--rule); padding-top: 16px; }}
    .tradeoff-item h3, .faq-item h3 {{ font-family: var(--font-body); font-size: 1.04rem; font-weight: 700; margin: 0 0 8px; }}
    .tradeoff-item p, .faq-item p {{ margin: 0; color: var(--ink-muted); font-size: 0.95rem; }}

    .cta-close {{ background: #111820; color: #F6F7F4; padding: 64px 0; }}
    .cta-close h2 {{ color: #FFFFFF; font-size: clamp(2rem, 3.4vw, 2.7rem); margin: 0 0 14px; max-width: 24ch; }}
    .cta-close p {{ color: #C5D3DF; max-width: 60ch; margin: 0 0 26px; font-size: 1.02rem; }}
    .cta-close .btn-primary {{ background: #8BD3E6; color: #111820; border-color: #8BD3E6; }}
    .cta-close .btn-primary:hover {{ background: #A9E1F0; border-color: #A9E1F0; color: #111820; }}
    .cta-close .btn-secondary {{ background: transparent; color: #F6F7F4; border-color: #6B8296; }}
    .cta-close .btn-secondary:hover {{ background: #1A2633; color: #FFFFFF; }}

    .site-footer {{ padding: 36px 0; background: var(--paper); color: var(--ink-muted); border-top: 2px solid var(--rule); font-size: 0.9rem; }}
    .site-footer a {{ color: var(--accent); font-weight: 500; }}
    .footer-inner {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px 28px; align-items: center; }}
    .footer-links {{ display: flex; flex-wrap: wrap; gap: 16px; }}

    @media (max-width: 960px) {{
      .hero-grid, .workbench-grid, .deliverable-row, .two-col-list, .pin-gallery {{ grid-template-columns: 1fr; }}
      .calc-inputs {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 18px; }}
      .hero-section {{ padding: 36px 0 36px; }}
      .section-block {{ padding: 44px 0; }}
      .ledger-stats, .calc-outputs {{ grid-template-columns: 1fr; }}
      .header-inner {{ flex-direction: column; align-items: flex-start; gap: 12px; }}
    }}
  </style>
  <script type="application/ld+json">{jsonld_str}</script>
{_gtm_head_snippet()}
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../">Listingrail Ops Packs</a>
      <nav class="top-nav" aria-label="Pack navigation">
        <a href="#workbench">ROI Workbench</a>
        <a href="#visual-catalog">2:3 Visual Pins</a>
        <a href="#deliverables">Inside the ZIP</a>
        <a href="#compare">Cost Benchmark</a>
        <a href="guide/">Setup Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Pack ($129)</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero-section">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <h1>Own your Yahoo Finance ops pipeline for $129 once.</h1>
          <p class="hero-lead">A compact Private Capital Ops kit pairing a 3-node n8n daily sync workflow, an 800-row 5-column schema benchmark CSV, a 3-view Notion Master Dashboard blueprint, an editable ROI calculator, and a quickstart setup playbook.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy on Gumroad ($129 one-time)</a>
            <a class="btn-secondary" href="{STARTER_REPO_URL}" target="_blank" rel="noopener">Try free MIT audit CLI</a>
          </div>
          <p class="hero-terms">Instant 9.11 KB ZIP download via Gumroad Merchant of Record (automatic EU VAT and tax invoices). Zero recurring per-seat fee. 60-day refund guarantee.</p>
          <div class="answer-box">
            <p><strong>Direct summary:</strong> Yahoo Finance Ops Pack gives finance and private capital ops teams a self-owned n8n Schedule Trigger -> HTTP Request -> Google Sheets upsert template plus an 800-row validation dataset and Notion alert blueprint. You connect your own live HTTP feed and Google Sheets credentials.</p>
          </div>
        </div>

        <aside class="ledger-panel" aria-label="Sample dataset preview">
          <div class="ledger-panel-head">
            <strong>yahoo-finance-ops-pack_sample_800.csv</strong>
            <span>5 cols / 800 rows</span>
          </div>
          <div class="table-scroll">
            <table class="ledger-mini-table">
              <thead>
                <tr>
                  <th>id</th>
                  <th>entity_name</th>
                  <th class="num">metric_value</th>
                  <th>currency</th>
                </tr>
              </thead>
              <tbody>
                <tr><td class="mono">yahoo-finance-ops-pack-0001</td><td>Private Capital Ops Record 1</td><td class="num mono">$52.75</td><td class="mono">USD</td></tr>
                <tr><td class="mono">yahoo-finance-ops-pack-0002</td><td>Private Capital Ops Record 2</td><td class="num mono">$56.50</td><td class="mono">USD</td></tr>
                <tr><td class="mono">yahoo-finance-ops-pack-0003</td><td>Private Capital Ops Record 3</td><td class="num mono">$60.25</td><td class="mono">USD</td></tr>
                <tr><td class="mono">yahoo-finance-ops-pack-0004</td><td>Private Capital Ops Record 4</td><td class="num mono">$64.00</td><td class="mono">USD</td></tr>
                <tr><td class="mono">yahoo-finance-ops-pack-0005</td><td>Private Capital Ops Record 5</td><td class="num mono">$67.75</td><td class="mono">USD</td></tr>
              </tbody>
            </table>
          </div>
          <div class="ledger-stats">
            <div><b>3 nodes</b><span>n8n daily sync JSON</span></div>
            <div><b>$910/mo</b><span>Default ROI model</span></div>
            <div><b>9.11 KB</b><span>5 verified ZIP files</span></div>
          </div>
        </aside>
      </div>
    </section>

    <section id="workbench" class="section-block">
      <div class="wrap">
        <div class="section-head">
          <h2>Interactive Payback Workbench &amp; Artifact Inspector</h2>
        </div>
        <p class="section-intro">Model your analyst hours and recurring tool spend using the exact default formula inside <code>yahoo-finance-ops-pack_calculator.csv</code>, then inspect all five files shipped in the ZIP before checkout.</p>

        <div class="workbench-grid">
          <div class="calc-panel" aria-label="Interactive Private Capital Ops ROI Calculator">
            <h3>Private Capital Ops Payback Model</h3>
            <p class="hint">Pre-loaded with the pack calculator defaults (800 monthly records, 14.0 hours saved/month, $65/hr analyst cost).</p>
            <div class="calc-inputs">
              <div>
                <label for="yf-records">Monthly records synced</label>
                <input id="yf-records" type="number" min="50" step="50" value="800">
              </div>
              <div>
                <label for="yf-hours">Analyst hours saved / month</label>
                <input id="yf-hours" type="number" min="1" step="0.5" value="14">
              </div>
              <div>
                <label for="yf-rate">Blended analyst rate ($/hr)</label>
                <input id="yf-rate" type="number" min="15" step="5" value="65">
              </div>
              <div>
                <label for="yf-rival">Replaced SaaS seat ($/mo)</label>
                <select id="yf-rival">
                  <option value="0">$0/mo (manual spreadsheets only)</option>
                  <option value="49">FMP Premium ($49/mo annual)</option>
                  <option value="79" selected>Koyfin Premium ($79/mo annual)</option>
                  <option value="99.99">Alpha Vantage 150 req/m ($99.99/mo)</option>
                  <option value="209">Koyfin Advisor Core ($209/mo annual)</option>
                </select>
              </div>
            </div>
            <div class="calc-outputs">
              <div><b id="yf-out-monthly">$989</b><span>Monthly value + avoided SaaS</span></div>
              <div><b id="yf-out-payback">0.6 wks</b><span>Payback on $129 pack</span></div>
              <div><b id="yf-out-year1">$11,739</b><span>Year-1 net impact</span></div>
            </div>
            <p id="yf-verdict" class="calc-verdict">At 14.0 hrs/month ($65/hr) plus $79/mo avoided terminal seats, the $129 one-time pack breaks even in under one week.</p>
          </div>

          <div class="inspector-box" data-inspector>
            <div class="tab-bar" role="tablist" aria-label="ZIP artifact preview tabs">
              <button id="tab-csv" type="button" role="tab" aria-selected="true" aria-controls="panel-csv">Sample CSV (800)</button>
              <button id="tab-n8n" type="button" role="tab" aria-selected="false" aria-controls="panel-n8n">n8n JSON (3 nodes)</button>
              <button id="tab-notion" type="button" role="tab" aria-selected="false" aria-controls="panel-notion">Notion Blueprint</button>
              <button id="tab-roi" type="button" role="tab" aria-selected="false" aria-controls="panel-roi">ROI Calculator</button>
              <button id="tab-play" type="button" role="tab" aria-selected="false" aria-controls="panel-play">Playbook</button>
            </div>

            <div id="panel-csv" class="tab-panel" role="tabpanel" aria-labelledby="tab-csv">
              <div class="tab-panel-head">
                <span>yahoo-finance-ops-pack_sample_800.csv (first 8 of 800 rows)</span>
              </div>
              <div class="table-scroll">
                <table class="data-table">
                  <thead>
                    <tr><th>id</th><th>entity_name</th><th class="num">metric_value</th><th>currency</th><th>captured_at</th></tr>
                  </thead>
                  <tbody>
                    {"".join(sample_rows_html)}
                  </tbody>
                </table>
              </div>
            </div>

            <div id="panel-n8n" class="tab-panel" role="tabpanel" aria-labelledby="tab-n8n" hidden>
              <div class="tab-panel-head">
                <span>yahoo-finance-ops-pack_workflow.json (verbatim 3-node skeleton)</span>
                <button class="copy-btn" type="button" data-copy-target="code-n8n">Copy JSON</button>
              </div>
              <pre id="code-n8n" class="code-pre">{html.escape(WORKFLOW_JSON_PREVIEW)}</pre>
            </div>

            <div id="panel-notion" class="tab-panel" role="tabpanel" aria-labelledby="tab-notion" hidden>
              <div class="tab-panel-head">
                <span>NOTION_TEMPLATE.md (3 Master Dashboard views)</span>
                <button class="copy-btn" type="button" data-copy-target="code-notion">Copy Markdown</button>
              </div>
              <pre id="code-notion" class="code-pre">{html.escape(NOTION_BLUEPRINT_TEXT)}</pre>
            </div>

            <div id="panel-roi" class="tab-panel" role="tabpanel" aria-labelledby="tab-roi" hidden>
              <div class="tab-panel-head">
                <span>yahoo-finance-ops-pack_calculator.csv (4-row model)</span>
              </div>
              <div class="table-scroll">
                <table class="data-table">
                  <thead>
                    <tr><th>section</th><th>parameter</th><th class="num">default_value</th><th>formula_or_notes</th></tr>
                  </thead>
                  <tbody>
                    {"".join(calc_rows_html)}
                  </tbody>
                </table>
              </div>
            </div>

            <div id="panel-play" class="tab-panel" role="tabpanel" aria-labelledby="tab-play" hidden>
              <div class="tab-panel-head">
                <span>PLAYBOOK.md (3-step setup sequence)</span>
                <button class="copy-btn" type="button" data-copy-target="code-play">Copy Playbook</button>
              </div>
              <pre id="code-play" class="code-pre">{html.escape(PLAYBOOK_TEXT)}</pre>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="visual-catalog" class="section-block tinted">
      <div class="wrap">
        <div class="section-head">
          <h2>Pinterest 2:3 Visual Search Catalog</h2>
          <a href="guide/">Read the 3-node n8n walkthrough guide</a>
        </div>
        <p class="section-intro">Three high-resolution 2:3 vertical mockups built for Pinterest Product and Article Rich Pins. Save any card directly to your operations board or ingest the structured catalog feeds below.</p>
        <div class="pin-gallery">
{chr(10).join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable catalog feeds:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="../{SLUG}.md">Markdown twin</a>
        </div>
      </div>
    </section>

    <section id="deliverables" class="section-block">
      <div class="wrap">
        <div class="section-head">
          <h2>Exact contents of the 9.11 KB ZIP archive</h2>
        </div>
        <p class="section-intro">Every filename, byte count, row total, and node count below matches the live Gumroad download archive verified directly on disk.</p>
        <div class="deliverable-list">
{chr(10).join(deliverables_html)}
        </div>
      </div>
    </section>

    <section id="compare" class="section-block tinted">
      <div class="wrap">
        <div class="section-head">
          <h2>Year-1 Cost Comparison (Verified Dec 16, 2026)</h2>
        </div>
        <p class="section-intro">Transparent benchmark against leading hosted market terminals and financial data APIs. Recurring platforms make sense when you need licensed multi-decade fundamentals out of the box; this pack wins when you already have a Yahoo Finance HTTP feed and want clean workflow ownership.</p>
        <div class="table-scroll">
          <table class="data-table">
            <thead>
              <tr>
                <th>Option</th>
                <th>Listed Price</th>
                <th>Year-1 Total</th>
                <th>Delivery Model</th>
                <th>Best Fit</th>
                <th>Key Tradeoff</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(competitors_html)}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="tradeoffs" class="section-block">
      <div class="wrap">
        <div class="section-head">
          <h2>Honest scope, prerequisites, and free alternatives</h2>
        </div>
        <p class="section-intro">Read these four boundaries before purchasing so there are zero surprises after unzipping.</p>
        <div class="two-col-list">
{chr(10).join(tradeoffs_html)}
        </div>
      </div>
    </section>

    <section id="faq" class="section-block tinted">
      <div class="wrap">
        <div class="section-head">
          <h2>Frequently Asked Questions</h2>
        </div>
        <div class="two-col-list">
{chr(10).join(faqs_html)}
        </div>
      </div>
    </section>

    <section class="cta-close">
      <div class="wrap">
        <h2>Import the 3-node sync and own your market ledger today.</h2>
        <p>Instant 9.11 KB ZIP archive via Gumroad Merchant of Record ($129 one-time). Or inspect the free open-source Python snapshot auditor and live Apify Yahoo Finance actor first.</p>
        <div class="hero-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Yahoo Finance Ops Pack ($129)</a>
          <a class="btn-secondary" href="{STARTER_REPO_URL}" target="_blank" rel="noopener">Free MIT Snapshot Audit CLI</a>
          <a class="btn-secondary" href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Live Apify Yahoo Finance Actor</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <span>Listingrail Ops Packs by benthepythondev. Sold via Gumroad Merchant of Record.</span>
      <div class="footer-links">
        <a href="../">All Ops Packs</a>
        <a href="guide/">Setup Guide</a>
        <a href="../{SLUG}.md">Markdown</a>
        <a href="../llms.txt">llms.txt</a>
        <a href="mailto:benthepythondev0@gmail.com">Support</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
    (function () {{
      var recEl = document.getElementById('yf-records');
      var hrsEl = document.getElementById('yf-hours');
      var rateEl = document.getElementById('yf-rate');
      var rivalEl = document.getElementById('yf-rival');
      var outMonthly = document.getElementById('yf-out-monthly');
      var outPayback = document.getElementById('yf-out-payback');
      var outYear1 = document.getElementById('yf-out-year1');
      var verdict = document.getElementById('yf-verdict');
      var packCost = {PRICE_USD};

      function fmtUsd(n) {{
        return '$' + Math.round(n).toLocaleString('en-US');
      }}

      function recalc() {{
        var hrs = Math.max(0.5, Number(hrsEl && hrsEl.value) || 0);
        var rate = Math.max(10, Number(rateEl && rateEl.value) || 0);
        var rival = Math.max(0, Number(rivalEl && rivalEl.value) || 0);
        var laborMonthly = hrs * rate;
        var totalMonthly = laborMonthly + rival;
        var weeklyVal = totalMonthly / 4.33;
        var paybackWeeks = packCost / Math.max(1, weeklyVal);
        var year1Net = (totalMonthly * 12) - packCost;

        if (outMonthly) outMonthly.textContent = fmtUsd(totalMonthly);
        if (outPayback) outPayback.textContent = paybackWeeks < 1 ? paybackWeeks.toFixed(1) + ' wks' : paybackWeeks.toFixed(1) + ' wks';
        if (outYear1) outYear1.textContent = fmtUsd(year1Net);
        if (verdict) {{
          verdict.textContent = 'At ' + hrs.toFixed(1) + ' hrs/month ($' + rate.toFixed(0) + '/hr) plus $' + Math.round(rival) +
            '/mo avoided subscription spend, the $' + packCost + ' one-time pack breaks even in ' +
            (paybackWeeks < 1 ? 'under one week (' + paybackWeeks.toFixed(1) + ' wks).' : paybackWeeks.toFixed(1) + ' weeks.');
        }}
      }}

      [recEl, hrsEl, rateEl, rivalEl].forEach(function (el) {{
        if (el) el.addEventListener('input', recalc);
        if (el) el.addEventListener('change', recalc);
      }});
      recalc();
    }})();
  </script>
</body>
</html>
"""


def build_article_rich_pin_html() -> str:
    """Build owned-domain Article Rich Pin walkthrough (https://listingrail.com/packs/yahoo-finance-ops-pack/guide/)."""
    pin2 = PIN_SPECS[1]
    og_img = f"{CANONICAL}{pin2['stem']}.png"
    meta_desc = (
        "Step-by-step setup guide for the Yahoo Finance Ops Pack: import the 3-node n8n daily sync JSON, "
        "wire a live HTTP ticker feed into Google Sheets, configure Notion alerts, and audit snapshots."
    )

    jsonld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "How to Wire a 3-Node n8n Yahoo Finance Daily Sync into Google Sheets & Notion",
                "description": meta_desc,
                "url": GUIDE_CANONICAL,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": og_img,
                "articleSection": "Private Capital Operations",
                "mainEntityOfPage": GUIDE_CANONICAL,
            },
            {
                "@type": "HowTo",
                "name": "Set up the Yahoo Finance Ops Pack 3-node n8n daily sync",
                "description": meta_desc,
                "step": [
                    {
                        "@type": "HowToStep",
                        "position": 1,
                        "name": "Import the 3-node n8n workflow JSON",
                        "text": "Unzip yahoo-finance-ops-pack.zip and import yahoo-finance-ops-pack_workflow.json into n8n Cloud or self-hosted n8n.",
                    },
                    {
                        "@type": "HowToStep",
                        "position": 2,
                        "name": "Bind your HTTP Yahoo Finance feed and Google Sheets credentials",
                        "text": "Configure the Schedule Trigger interval, set Fetch Data to your Yahoo Finance HTTP endpoint (such as benthepythondev/yahoo-finance-scraper on Apify), and connect Google Sheets OAuth on Upsert Sheet.",
                    },
                    {
                        "@type": "HowToStep",
                        "position": 3,
                        "name": "Verify column mapping against the 800-row CSV and Notion views",
                        "text": "Load yahoo-finance-ops-pack_sample_800.csv to validate id, entity_name, metric_value, currency, and captured_at mapping, create the Table, Pipeline, and Alerts views in Notion, and optionally run the MIT snapshot audit CLI.",
                    },
                ],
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
                "contentUrl": og_img,
                "thumbnailUrl": f"{CANONICAL}{pin2['stem']}.webp",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    jsonld_str = json.dumps(jsonld_graph, ensure_ascii=False, separators=(",", ":"))
    save_url = _pin_save_button_url(pin2)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node n8n Yahoo Finance Daily Sync &amp; Notion Setup Guide</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="3-Node n8n Yahoo Finance Daily Sync &amp; Notion Setup Guide">
  <meta property="og:description" content="{html.escape(meta_desc)}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Private Capital Operations">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node n8n Yahoo Finance Daily Sync &amp; Notion Setup Guide">
  <meta name="twitter:description" content="{html.escape(meta_desc)}">
  <meta name="twitter:image" content="{og_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --paper: #F6F7F4;
      --surface: #FFFFFF;
      --surface-tint: #ECEFE9;
      --ink: #111820;
      --ink-muted: #42505D;
      --rule: #111820;
      --rule-soft: #CFD6D0;
      --accent: #0E4D64;
      --accent-hover: #0A3A4C;
      --code-bg: #111820;
      --code-ink: #EEF2F5;
      --link: #0E4D64;
      --font-display: 'Newsreader', Georgia, serif;
      --font-body: 'IBM Plex Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    ::selection {{ background: #0E4D64; color: #FFFFFF; }}
    body {{ background: var(--paper); color: var(--ink); font-family: var(--font-body); }}
    h1, h2 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--paper); }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.2rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 500; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 46px; padding: 11px 22px; background: var(--accent); color: #FFFFFF;
      font-weight: 600; text-decoration: none; border: 2px solid var(--accent);
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: var(--accent-hover); color: #FFFFFF; text-decoration: none; }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 46px; padding: 11px 18px; background: var(--surface); color: var(--ink);
      font-weight: 600; text-decoration: none; border: 2px solid var(--rule);
    }}
    .guide-grid {{ display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.75fr); gap: 40px; padding: 48px 0 64px; align-items: start; }}
    .guide-grid > article, .guide-grid > aside {{ min-width: 0; max-width: 100%; }}
    code {{ overflow-wrap: anywhere; }}
    article h1 {{ font-size: clamp(2.1rem, 4vw, 3.1rem); line-height: 1.08; margin: 0 0 18px; }}
    .byline {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 28px; }}
    article h2 {{ font-size: 1.7rem; margin: 36px 0 12px; }}
    article p, article li {{ font-size: 1.02rem; line-height: 1.62; color: var(--ink); max-width: 68ch; overflow-wrap: break-word; }}
    article ol {{ padding-left: 22px; }}
    article li {{ margin-bottom: 10px; }}
    .code-pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 18px 20px; overflow-x: auto; max-width: 100%;
      font-family: var(--font-mono); font-size: 0.85rem; line-height: 1.55; margin: 18px 0;
    }}
    .pin-aside {{ background: var(--surface); border: 2px solid var(--rule); padding: 18px; position: sticky; top: 24px; }}
    .pin-aside img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; border: 1px solid var(--rule-soft); }}
    .pin-aside p {{ font-size: 0.9rem; color: var(--ink-muted); margin: 12px 0 14px; }}
    .aside-actions {{ display: flex; flex-direction: column; gap: 10px; }}
    .site-footer {{ border-top: 2px solid var(--rule); padding: 30px 0; background: var(--paper); font-size: 0.9rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--accent); font-weight: 500; }}
    @media (max-width: 900px) {{
      .guide-grid {{ grid-template-columns: 1fr; padding: 32px 0 48px; }}
      .pin-aside {{ position: static; }}
    }}
  </style>
  <script type="application/ld+json">{jsonld_str}</script>
{_gtm_head_snippet()}
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main">Skip to guide</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../">{PRODUCT_NAME}</a>
      <nav class="top-nav" aria-label="Guide navigation">
        <a href="../">Product Overview</a>
        <a href="../../">All Ops Packs</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Pack ($129)</a>
      </nav>
    </div>
  </header>

  <main id="main" class="wrap guide-grid">
    <article>
      <h1>Wire a 3-node n8n Yahoo Finance daily sync into Google Sheets and Notion.</h1>
      <p class="byline">By Ben (benthepythondev) / Private Capital Operations / Updated {TODAY}</p>

      <p>Private capital and portfolio operations teams often spend hours copying watchlist prices, valuation ratios, or daily mark-to-market snapshots into spreadsheets by hand. This walkthrough shows how to roll out the five plain files in the <strong>{PRODUCT_NAME}</strong> ($129 one-time on Gumroad) and pair them with our free MIT snapshot audit CLI.</p>

      <h2>1. Import the 3-node n8n workflow JSON</h2>
      <p>After downloading and unzipping <code>yahoo-finance-ops-pack.zip</code> (9.11 KB), open your self-hosted n8n or n8n Cloud workspace, choose <strong>Import from File</strong>, and select <code>yahoo-finance-ops-pack_workflow.json</code>. The workflow arrives inactive so nothing fires before credentials are verified:</p>
      <pre class="code-pre">{html.escape(WORKFLOW_JSON_PREVIEW)}</pre>

      <h2>2. Connect your HTTP market data feed and Google Sheets</h2>
      <ol>
        <li>Open <strong>Schedule Trigger</strong> (<code>n8n-nodes-base.scheduleTrigger</code>) and choose your market-close or morning cadence.</li>
        <li>Open <strong>Fetch Data</strong> (<code>n8n-nodes-base.httpRequest</code>) and paste your HTTP data endpoint URL and auth header. Teams that want live Yahoo Finance quotes, fundamentals, and OHLCV history without managing crumbling cookies can point this node at <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">benthepythondev/yahoo-finance-scraper</a> on Apify.</li>
        <li>Open <strong>Upsert Sheet</strong> (<code>n8n-nodes-base.googleSheets</code>), attach your Google Sheets OAuth credential, and select your target ledger tab.</li>
      </ol>

      <h2>3. Validate the 5-column schema and Notion 3-view dashboard</h2>
      <p>Before activating the trigger on live holdings, import <code>yahoo-finance-ops-pack_sample_800.csv</code> into a staging tab to confirm the five target columns: <code>id</code>, <code>entity_name</code>, <code>metric_value</code>, <code>currency</code>, and <code>captured_at</code>. Then recreate the three views listed in <code>NOTION_TEMPLATE.md</code> inside your workspace: <strong>Table</strong> (full ledger), <strong>Pipeline</strong> (review queue), and <strong>Alerts</strong> (threshold exceptions).</p>

      <h2>4. Run automated snapshot drift checks with the free MIT CLI</h2>
      <p>Before acting on a newly synced sheet, run the companion open-source <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">yahoo-finance-ops-pack-starter</a> CLI (zero third-party dependencies, MIT license) to catch stale feeds, duplicate timestamps, currency switches, and large single-period moves:</p>
      <pre class="code-pre">git clone {STARTER_REPO_URL}.git
cd yahoo-finance-ops-pack-starter
python3 yf_ops.py audit --input examples/sample_snapshots.csv --move-threshold 15</pre>

      <h2>5. Model team payback with the included ROI CSV</h2>
      <p>Open <code>yahoo-finance-ops-pack_calculator.csv</code> in Google Sheets or Excel and replace the three default inputs (<code>monthly_records = 800</code>, <code>hourly_analyst_rate_usd = 65.00</code>, <code>hours_saved_per_month = 14.0</code>) with your own analyst time and replaced terminal subscription fees.</p>
    </article>

    <aside class="pin-aside" aria-label="Article Rich Pin visual">
      <img src="../{html.escape(pin2['stem'])}.webp" alt="{html.escape(pin2['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" loading="eager">
      <p>Article Rich Pin 2:3 blueprint showing the 3-node n8n daily sync pipeline, Notion views, and MIT audit CLI.</p>
      <div class="aside-actions">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy on Gumroad ($129)</a>
        <a class="btn-secondary" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save Blueprint to Pinterest</a>
        <a class="btn-secondary" href="../">Back to Product Page</a>
      </div>
    </aside>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <span>Listingrail Ops Packs by benthepythondev. <a href="../">Product page</a> | <a href="../../{SLUG}.md">Markdown twin</a> | <a href="mailto:benthepythondev0@gmail.com">Support</a></span>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    """Build clean AEO Markdown twin at packs/yahoo-finance-ops-pack.md."""
    checkout_attr = f"{GUMROAD_URL}?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles"
    lines = [
        f"# {PRODUCT_NAME}",
        "",
        f"> One-time ${PRICE_USD} Private Capital Ops workflow pack ({ZIP_SIZE} instant ZIP via Gumroad Merchant of Record) with a 3-node n8n daily sync JSON, 800-row 5-column sample CSV, Notion 3-view Master Dashboard blueprint, editable ROI calculator CSV, and 3-step setup playbook.",
        "",
        f"- Owned-domain Product Rich Pin page: {CANONICAL}",
        f"- Article Rich Pin setup guide: {GUIDE_CANONICAL}",
        f"- Direct Gumroad checkout: {checkout_attr}",
        f"- Canonical Gumroad URL: {GUMROAD_URL}",
        f"- Free MIT snapshot audit CLI starter: {STARTER_REPO_URL}",
        f"- Optional live HTTP feed (Apify actor): {APIFY_ACTOR_URL}",
        f"- Pinterest Catalog CSV: {CANONICAL}pinterest-catalog.csv",
        f"- Pinterest Catalog XML (RSS 2.0): {CANONICAL}catalog.xml",
        f"- Pinterest Catalog JSON manifest: {CANONICAL}pinterest-catalog.json",
        f"- Verified: {TODAY}",
        "",
        "## Exact files inside yahoo-finance-ops-pack.zip (9.11 KB)",
        "",
    ]
    for title, spec, detail in DELIVERABLES:
        lines.append(f"- **{title}** ({spec}): {detail}")

    lines += [
        "",
        "## Sample CSV preview (yahoo-finance-ops-pack_sample_800.csv)",
        "",
        "| id | entity_name | metric_value | currency | captured_at |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for r in SAMPLE_CSV_ROWS[:5]:
        lines.append(
            f"| {r['id']} | {r['entity_name']} | ${r['metric_value']} | {r['currency']} | {r['captured_at']} |"
        )

    lines += [
        "",
        "## n8n workflow JSON (3 nodes)",
        "",
        "```json",
        WORKFLOW_JSON_PREVIEW,
        "```",
        "",
        "## Year-1 cost comparison (verified Dec 16, 2026)",
        "",
        "| Option | Listed Price | Year-1 Total | Model | Tradeoff |",
        "| --- | --- | --- | --- | --- |",
    ]
    for tool, monthly, yr1, model, _best, tradeoff in COMPETITORS:
        lines.append(f"| {tool} | {monthly} | {yr1} | {model} | {tradeoff} |")

    lines += [
        "",
        "## Tradeoffs and prerequisites",
        "",
    ]
    for head, body in TRADEOFFS:
        lines.append(f"- **{head}**: {body}")

    lines += [
        "",
        "## Frequently asked questions",
        "",
    ]
    for q, a in FAQS:
        lines.append(f"### {q}")
        lines.append("")
        lines.append(a)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_catalog_feeds(out_dir: Path, pin_metrics: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Write pinterest-catalog.csv, catalog.xml (RSS 2.0), and pinterest-catalog.json."""
    csv_path = out_dir / "pinterest-catalog.csv"
    xml_path = out_dir / "catalog.xml"
    json_path = out_dir / "pinterest-catalog.json"

    all_png_urls = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    csv_fields = [
        "id",
        "title",
        "description",
        "link",
        "image_link",
        "additional_image_link",
        "price",
        "availability",
        "condition",
        "brand",
        "google_product_category",
        "product_type",
        "custom_label_0",
        "custom_label_1",
    ]

    csv_rows_out: list[dict[str, str]] = []
    manifest_pins: list[dict[str, Any]] = []
    for idx, p in enumerate(PIN_SPECS):
        img_url = f"{CANONICAL}{p['stem']}.png"
        webp_url = f"{CANONICAL}{p['stem']}.webp"
        add_imgs = [u for u in all_png_urls if u != img_url]
        dest_link = _pin_utm_url(p["destination"], p["utm_content"])
        row = {
            "id": p["id"],
            "title": p["title"],
            "description": p["description"],
            "link": dest_link,
            "image_link": img_url,
            "additional_image_link": ",".join(add_imgs),
            "price": f"{PRICE_STR} USD",
            "availability": "in stock",
            "condition": "new",
            "brand": "benthepythondev",
            "google_product_category": "Software > Business & Productivity Software",
            "product_type": "Digital Downloads > Private Capital Ops > Yahoo Finance n8n Templates",
            "custom_label_0": p["custom_label_0"],
            "custom_label_1": p["custom_label_1"],
        }
        csv_rows_out.append(row)
        metrics = pin_metrics[p["stem"]]
        manifest_pins.append(
            {
                "index": idx,
                "id": p["id"],
                "stem": p["stem"],
                "richPinType": p["rich_pin_type"],
                "title": p["title"],
                "pinTitle": p["pin_title"],
                "description": p["description"],
                "alt": p["alt"],
                "link": dest_link,
                "imageUrl": img_url,
                "webpUrl": webp_url,
                "saveButtonUrl": _pin_save_button_url(p),
                "pngDimensions": metrics["pngDimensions"],
                "webpDimensions": metrics["webpDimensions"],
                "pngBytes": metrics["pngBytes"],
                "webpBytes": metrics["webpBytes"],
                "sha256": metrics["sha256"],
                "dhash": metrics["dhash"],
            }
        )

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields)
        writer.writeheader()
        writer.writerows(csv_rows_out)

    rss = ET.Element("rss", {"version": "2.0", "xmlns:g": "http://base.google.com/ns/1.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} ($129 one-time)."
    )

    for row in csv_rows_out:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "g:id").text = row["id"]
        ET.SubElement(item, "title").text = row["title"]
        ET.SubElement(item, "description").text = row["description"]
        ET.SubElement(item, "link").text = row["link"]
        ET.SubElement(item, "g:image_link").text = row["image_link"]
        ET.SubElement(item, "g:additional_image_link").text = row["additional_image_link"]
        ET.SubElement(item, "g:price").text = row["price"]
        ET.SubElement(item, "g:availability").text = row["availability"]
        ET.SubElement(item, "g:condition").text = row["condition"]
        ET.SubElement(item, "g:brand").text = row["brand"]
        ET.SubElement(item, "g:google_product_category").text = row["google_product_category"]
        ET.SubElement(item, "g:product_type").text = row["product_type"]

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)

    manifest = {
        "schemaVersion": "1.0",
        "generatedOn": TODAY,
        "slug": SLUG,
        "productName": PRODUCT_NAME,
        "priceUsd": PRICE_USD,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "gumroadUrl": GUMROAD_URL,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": manifest_pins,
    }
    json_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify_artifacts(out_dir: Path = OUT_DIR) -> list[str]:
    """Verify all generated HTML, 2:3 images, dHash uniqueness, and catalog feeds."""
    errors: list[str] = []
    required_files = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ]
    for p in PIN_SPECS:
        required_files.append(out_dir / f"{p['stem']}.png")
        required_files.append(out_dir / f"{p['stem']}.webp")

    for f in required_files:
        if not f.is_file():
            errors.append(f"Missing artifact: {f}")
    if errors:
        return errors

    pin_hashes: list[tuple[str, str]] = []
    for p in PIN_SPECS:
        png = out_dir / f"{p['stem']}.png"
        webp = out_dir / f"{p['stem']}.webp"
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"{png.name} size {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"{webp.name} size {im.size} != {WEBP_SIZE}")
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"{webp.name} too large: {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        h = dhash(png)
        pin_hashes.append((p["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            dist = hamming(h, sib_hash)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{p['stem']} dHash too close to {sib_name} (dist={dist})")

    for i in range(len(pin_hashes)):
        for j in range(i + 1, len(pin_hashes)):
            dist = hamming(pin_hashes[i][1], pin_hashes[j][1])
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{pin_hashes[i][0]} and {pin_hashes[j][0]} too similar (dist={dist})")

    for html_file in (out_dir / "index.html", out_dir / "guide" / "index.html"):
        text = html_file.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in text:
            errors.append(f"Forbidden github.io domain in {html_file}")
        if GTM_ID not in text:
            errors.append(f"Missing GTM {GTM_ID} in {html_file}")
        if GUMROAD_URL not in text:
            errors.append(f"Missing Gumroad URL {GUMROAD_URL} in {html_file}")
        if "AggregateRating" in text or '"@type":"Review"' in text:
            errors.append(f"Forbidden unverified review schema in {html_file}")
        if "\u2014" in text or "\u2013" in text:
            errors.append(f"Disallowed em/en dash in {html_file}")

    with (out_dir / "pinterest-catalog.csv").open(encoding="utf-8", newline="") as fh:
        csv_rows = list(csv.DictReader(fh))
    if len(csv_rows) != 3:
        errors.append(f"Expected 3 CSV rows, got {len(csv_rows)}")
    ET.parse(out_dir / "catalog.xml")
    manifest = json.loads((out_dir / "pinterest-catalog.json").read_text(encoding="utf-8"))
    if len(manifest.get("pins", [])) != 3:
        errors.append("pinterest-catalog.json must have 3 pins")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Preview outputs without writing files")
    parser.add_argument("--write", action="store_true", help="Render 2:3 pins and write HTML, MD, CSV, XML, JSON")
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts and dHash uniqueness")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} (${PRICE_USD} one-time | {GUMROAD_URL})")
        print(f"[DRY-RUN] Canonical: {CANONICAL}")
        print(f"[DRY-RUN] Guide: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Would render {len(PIN_SPECS)} 2:3 pins ({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG + {WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)")
        print(f"[DRY-RUN] Would write pinterest-catalog.csv, catalog.xml, pinterest-catalog.json, and {MD_TWIN}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        pin_metrics = render_pins(OUT_DIR)
        (OUT_DIR / "index.html").write_text(build_product_rich_pin_html(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(build_article_rich_pin_html(), encoding="utf-8")
        MD_TWIN.write_text(build_markdown_twin(), encoding="utf-8")
        manifest = write_catalog_feeds(OUT_DIR, pin_metrics)
        print(f"Wrote {OUT_DIR} + {MD_TWIN}")
        for pin in manifest["pins"]:
            print(
                f"  {pin['stem']}: PNG {pin['pngDimensions'][0]}x{pin['pngDimensions'][1]} ({pin['pngBytes']} B) | "
                f"WebP {pin['webpDimensions'][0]}x{pin['webpDimensions'][1]} ({pin['webpBytes']} B) | dHash={pin['dhash']}"
            )

    if args.verify or args.write:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: Product + Article Rich Pins, 3 distinct 2:3 PNG/WebP mockups, CSV/XML/JSON feeds, and MD twin all valid.")


if __name__ == "__main__":
    main()
