#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, and Pinterest Catalog feeds (CSV, RSS/XML, JSON)
for the Snapchat Stories Ops Pack ($59 one-time, Gumroad /l/plwkgl).

Generates under packs/snapchat-stories-ops-pack/:
  - index.html                               (Owned-domain Product Rich Pin landing page)
  - guide/index.html                         (Owned-domain Article Rich Pin setup guide)
  - pinterest-catalog.csv                    (Pinterest Visual Catalog CSV feed)
  - catalog.xml                              (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                   (Structured catalog manifest + SHA256 + dHashes)
  - pin-story-schema-change-log-2x3.png/.webp (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-n8n-change-review-flow-2x3.png/.webp
  - pin-year1-social-ops-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/snapchat-stories-ops-pack.md

Usage:
  python3 scripts/build_snapchat_stories_pinterest_assets.py --dry-run
  python3 scripts/build_snapchat_stories_pinterest_assets.py --write
  python3 scripts/build_snapchat_stories_pinterest_assets.py --verify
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
SLUG = "snapchat-stories-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
STARTER_REPO_URL = "https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter"
POSTMAN_URL = "https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/snapchat-stories-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/plwkgl"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

PRODUCT_NAME = "Snapchat Stories Ops Pack"
PRICE_USD = 59
PRICE_STR = "59.00"
ZIP_SIZE = "5.88 KB"
ZIP_BYTES = 6024
CSV_ROWS = 400
CSV_COLS = 5
CSV_SERIES = 134
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover/preview and sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "bundle-snapchat-stories-ops-pack-hero": "6d4c79691e59613c",
    "bundle-snapchat-stories-ops-pack-preview": "2135b63736d23636",
    "ecom-pin-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pin-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pin-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-pin-deal-pipeline": "92b0a4ea48888086",
    "wholesaler-pin-workflow-architecture": "6b1f4e4f4f4b2d79",
    "wholesaler-pin-roi-comparison": "696f82929898b606",
    "yahoo-pin-ledger-schema": "4659455ddcdc0d05",
    "yahoo-pin-n8n-sync-architecture": "8cb282a4a090c984",
    "yahoo-pin-year1-cost-benchmark": "59194c78796565cc",
}

# Verbatim rows from the delivered snapchat-stories-ops-pack_sample_400.csv inside snapchat-stories-ops-pack.zip
SAMPLE_CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "snapchat-stories-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "snapchat-stories-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "snapchat-stories-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "snapchat-stories-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "snapchat-stories-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "snapchat-stories-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "snapchat-stories-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "snapchat-stories-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "snapchat-stories-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
]

# Verbatim formula rows from snapchat-stories-ops-pack_calculator.csv inside the delivered ZIP
CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "400", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Inputs", "minutes_saved_per_record", "0", "Enter measured minutes saved per observation"),
    ("Inputs", "monthly_cost_usd", "0", "Include subscriptions and review time"),
    ("Model", "hours_saved_per_month", "=C2*C4/60", "Records times minutes divided by 60"),
    ("Summary", "net_monthly_savings_usd", "=C6*C3-C5", "Labor savings less ongoing cost"),
]

# Verbatim 3-node workflow structure from snapchat-stories-ops-pack_workflow.json (2,728 bytes)
WORKFLOW_JSON_PREVIEW = json.dumps(
    {
        "name": "Snapchat Stories Ops Pack - Review changes",
        "active": False,
        "nodes": [
            {
                "id": "node-1",
                "name": "Run example",
                "type": "n8n-nodes-base.manualTrigger",
                "typeVersion": 1,
                "position": [240, 300],
                "parameters": {},
            },
            {
                "id": "node-2",
                "name": "Sample observations",
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [500, 300],
                "parameters": {
                    "mode": "runOnceForAllItems",
                    "jsCode": "return [100, 110, 82].map((metric_value, i) => ({json: {id: 'demo-1', entity_name: 'Synthetic example', currency: 'USD', metric_value, captured_at: '2026-12-0' + (i+1) + 'T09:00:00Z'}}));",
                },
            },
            {
                "id": "node-3",
                "name": "Flag material changes",
                "type": "n8n-nodes-base.code",
                "typeVersion": 2,
                "position": [760, 300],
                "parameters": {
                    "mode": "runOnceForAllItems",
                    "jsCode": "const minimumPercent = 10; /* groups by [id, currency], sorts by captured_at, rejects conflicting timestamps, flags abs(change) >= minimumPercent (+10% and -25.45% on demo) */",
                },
            },
        ],
        "connections": {
            "Run example": {"main": [[{"node": "Sample observations", "type": "main", "index": 0}]]},
            "Sample observations": {"main": [[{"node": "Flag material changes", "type": "main", "index": 0}]]},
        },
    },
    indent=2,
)

NOTION_BLUEPRINT_TEXT = """# Snapchat Stories Ops Pack - Notion Workspace Blueprint

## Snapchat Stories Ops Pack - Master Dashboard
- View: Table
- View: Pipeline
- View: Alerts"""

PLAYBOOK_TEXT = """# Snapchat Stories Ops Pack - Setup Playbook

- Vertical: dev_data
- Included workflow: snapchat-stories-ops-pack_workflow.json (import directly into n8n)
- Included dataset: snapchat-stories-ops-pack_sample_400.csv (400 rows)
- Included Notion blueprint: NOTION_TEMPLATE.md
- Included spreadsheet calculator: snapchat-stories-ops-pack_calculator.csv

## Quickstart
1. Open n8n and import the JSON workflow file.
2. Run manually without credentials. The example flags +10% and -25.45%. No external request is made.
3. Replace Sample observations with a CSV reader. Use one item per row, positive metric_value, stable id, currency and an ISO timestamp in captured_at. Only compare like units. Test on the synthetic CSV first.
4. Set minimumPercent in Flag material changes. A single observation has no prior comparison. Duplicate timestamps with conflicting values stop the run. Review flags against the source.
5. Import the calculator CSV with formula evaluation enabled. Replace C2 to C5 with your own inputs. For 600 records at $65/hour and one minute saved per record, $50 monthly cost yields $600 net savings. All records are synthetic. No live feed, credentials, data license or vendor integration is included."""

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "snapchat-stories-pin-01-schema-change-log",
        "stem": "pin-story-schema-change-log-2x3",
        "rich_pin_type": "product",
        "title": "Snapchat Stories Ops Pack: 400-Row CSV, n8n Change Review & Notion Kit ($59)",
        "pin_title": "Snapchat Stories Ops Pack: 400-Row CSV, n8n JSON & Notion Kit ($59)",
        "description": (
            "Offline manual change-review kit for social and dev-data teams: 3-node n8n workflow JSON "
            "(flags +10% spikes and -25.45% drops with zero credentials), 400-row 5-column synthetic CSV, "
            "Notion 3-view Master Dashboard blueprint, formula-enabled ROI CSV, and playbook. $59 one-time ZIP."
        ),
        "alt": (
            "Vertical 2:3 editorial spec sheet for the Snapchat Stories Ops Pack showing the 5-column 400-row "
            "synthetic metric schema, flagged +10.00% and -25.45% change alerts, 5 ZIP files, and $59 one-time price."
        ),
        "caption": "Product Rich Pin mockup: 400-row 5-column schema, material change alerts (+10% / -25.45%), and 5-file manifest.",
        "destination": CANONICAL,
        "utm_content": "pin_01_story_schema_change_log",
        "custom_label_0": "story_schema_change_log",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "snapchat-stories-pin-02-n8n-change-review-flow",
        "stem": "pin-n8n-change-review-flow-2x3",
        "rich_pin_type": "article",
        "title": "3-Node n8n Story Metric Change-Review Workflow & Notion Alert Setup Guide",
        "pin_title": "3-Node n8n Story Metric Change-Review Workflow & Notion Setup Guide",
        "description": (
            "Step-by-step guide to run the offline 3-node n8n workflow (Run example -> Sample observations -> "
            "Flag material changes), swap in your own CSV reader, tune minimumPercent, set up Notion Table, "
            "Pipeline, and Alerts views, and test locally with the free MIT story_ops.py CLI."
        ),
        "alt": (
            "Vertical 2:3 dark obsidian blueprint showing the 3-node n8n workflow from Run example to "
            "Flag material changes at 10% threshold, Notion 3-view dashboard, and free MIT story_ops.py CLI."
        ),
        "caption": "Article Rich Pin mockup: 3-node offline n8n change-review architecture and Notion 3-view rollout guide.",
        "destination": GUIDE_CANONICAL,
        "utm_content": "pin_02_n8n_change_review_flow",
        "custom_label_0": "n8n_change_review_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "snapchat-stories-pin-03-year1-social-ops-benchmark",
        "stem": "pin-year1-social-ops-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "$59 One-Time Story Ops Pack vs $1,200-$4,788/Yr Social Analytics Suites",
        "pin_title": "$59 One-Time Story Ops Pack vs $1,200-$4,788/Yr Social Suites",
        "description": (
            "Verified Dec 2026 Year-1 software cost comparison comparing the one-time $59 Snapchat Stories Ops Pack "
            "against recurring social reporting plans (Buffer Team 10ch $1,200/yr, Sprout Social Standard $2,388/yr, "
            "Modash Essentials $2,388/yr, Sprout Advanced $4,788/yr) with live ROI formula math."
        ),
        "alt": (
            "Vertical 2:3 Year-1 cost comparison bar chart pitting the $59 one-time Snapchat Stories Ops Pack "
            "against Buffer Team, Sprout Social Standard, Modash Essentials, and Sprout Social Advanced annual plans."
        ),
        "caption": "Visual search benchmark pin: verified Dec 2026 Year-1 cost comparison and exact CSV ROI payback math.",
        "destination": f"{CANONICAL}#compare",
        "utm_content": "pin_03_year1_social_ops_benchmark",
        "custom_label_0": "year1_social_ops_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

DELIVERABLES: list[tuple[str, str, str]] = [
    (
        "Importable n8n Workflow (snapchat-stories-ops-pack_workflow.json)",
        "2,728 B, 3 connected nodes",
        "Runs offline with zero credentials. Connects Run example (Manual Trigger) -> Sample observations (Code) -> "
        "Flag material changes (Code). Validates positive metric_value and ISO timestamps, stops on conflicting "
        "timestamps, and flags +10.00% and -25.45% changes on the built-in example.",
    ),
    (
        "Structured Sample Dataset (snapchat-stories-ops-pack_sample_400.csv)",
        "37,361 B, 400 rows, 134 series",
        "Populated synthetic schema test file across id, entity_name, metric_value, currency (USD), and ISO-8601 "
        "captured_at timestamps (2026-12-01 onward) so you validate your CSV reader and Notion mapping before live data.",
    ),
    (
        "Notion Workspace Blueprint (NOTION_TEMPLATE.md)",
        "Master Dashboard, 3 views",
        "Outlines the core Notion Master Dashboard layout for media and dev-data ops teams: Table ledger, "
        "Pipeline review board, and Alerts view for flagged series swings.",
    ),
    (
        "Formula-Enabled ROI Calculator (snapchat-stories-ops-pack_calculator.csv)",
        "477 B, live Excel/Sheets formulas",
        "Editable 6-row workbook with formulas =C2*C4/60 (hours_saved_per_month) and =C6*C3-C5 "
        "(net_monthly_savings_usd). Example in playbook: 600 records at $65/hr and 1 min/record minus $50 cost = $600/mo net.",
    ),
    (
        "Quickstart Setup Playbook (PLAYBOOK.md)",
        "1,229 B, 5-step rollout checklist",
        "Step-by-step instructions covering offline n8n verification, swapping Sample observations for a CSV reader, "
        "setting minimumPercent, handling conflicting timestamps, and sizing ROI.",
    ),
]

# All competitor pricing verified live on Dec 17, 2026 via Playwright capture
COMPETITORS: list[tuple[str, str, str, str, str, str]] = [
    (
        "Snapchat Stories Ops Pack (Gumroad)",
        "$59 once",
        "$59",
        "3-node n8n JSON + 400-row CSV + Notion + ROI CSV",
        "Ops and dev-data teams running offline CSV change-review and Notion alerts without per-seat SaaS rent",
        "Offline template pack only; you supply your own n8n instance and CSV data source",
    ),
    (
        "Buffer Team (10 channels, annual)",
        "$10/ch/mo",
        "$1,200",
        "Hosted social scheduling & channel analytics",
        "Small teams managing publishing queues and channel insights across 10 social profiles",
        "Recurring per-channel annual subscription; built for publishing rather than custom CSV threshold triage",
    ),
    (
        "Sprout Social Standard (1 seat, annual)",
        "$199/seat/mo",
        "$2,388",
        "Enterprise social inbox, reporting & monitoring",
        "Brand teams needing consolidated social inbox, 5 profiles, and managed reporting",
        "High per-seat recurring cost ($3,588-$4,788/yr on Professional/Advanced for Spike Alerts & API)",
    ),
    (
        "Modash Essentials (annual)",
        "$199/mo",
        "$2,388",
        "Creator discovery & up to 100 creators tracked",
        "Influencer marketing teams discovering creators and tracking campaign content in hosted SaaS",
        "$2,388-$5,988/yr recurring SaaS; no self-hosted n8n JSON change-review logic",
    ),
    (
        "n8n Self-Hosted + Ops Pack",
        "$0/mo + $59",
        "$59",
        "Self-hosted n8n Community + instant workflow kit",
        "Technical teams owning their full change-review logic and audit trail on their own server",
        "Requires hosting n8n (or n8n Cloud Starter at EUR 20/mo billed annually) and connecting your own CSV export",
    ),
]

TRADEOFFS: list[tuple[str, str]] = [
    (
        "No live Snapchat connection or scraping inside the ZIP",
        "The $59 pack is strictly an offline workflow, schema, Notion, and ROI kit. All 400 CSV rows are synthetic. "
        "It does not log in to Snapchat, bypass platform controls, or bundle data licenses. Not affiliated with Snap Inc.",
    ),
    (
        "Bring your own n8n instance and CSV input",
        "The workflow executes immediately offline on its 3 built-in demo points (+10.00% and -25.45%). For live "
        "reporting, replace Sample observations with your own CSV reader, Google Sheet, or external actor export.",
    ),
    (
        "Two-point heuristic threshold, same-unit series only",
        "Flag material changes groups strictly by [id, currency] and compares consecutive timestamps. Always keep "
        "one consistent metric unit per series, and inspect flagged drops or spikes against your source ledger.",
    ),
]

FAQS: list[tuple[str, str]] = [
    (
        "What exact files are inside snapchat-stories-ops-pack.zip?",
        "The 5.88 KB ZIP contains five files: snapchat-stories-ops-pack_workflow.json (2,728 bytes, 3 connected n8n "
        "nodes with runnable JS logic), snapchat-stories-ops-pack_sample_400.csv (37,361 bytes, 400 synthetic rows "
        "across 134 series), NOTION_TEMPLATE.md (Table, Pipeline, Alerts views), snapchat-stories-ops-pack_calculator.csv "
        "(formula-enabled Excel/Sheets ROI workbook), and PLAYBOOK.md (5-step rollout guide).",
    ),
    (
        "Does the n8n workflow run without API keys or external credentials?",
        "Yes. Import snapchat-stories-ops-pack_workflow.json into n8n and click Run example. Node 2 emits three "
        "synthetic observations (100, 110, 82) and Node 3 flags +10% and -25.45% changes offline with zero credentials "
        "or external HTTP calls.",
    ),
    (
        "Is this pack affiliated with Snap Inc. or bundled with live Snapchat data?",
        "No. Snapchat is a trademark of Snap Inc., and this kit is not affiliated with or endorsed by Snap Inc. "
        "All 400 sample rows are synthetic test records for schema mapping. When you are ready for live inputs, "
        "supply your own CSV exports or connect a separate public data collector.",
    ),
    (
        "How does the free MIT starter CLI relate to the $59 paid pack?",
        "The free MIT repo (snapchat-stories-ops-pack-starter) provides story_ops.py, a zero-dependency Python 3.9+ "
        "CSV validator, change-review CLI, and local read-only JSON API with OpenAPI 3.1 and Postman collection. "
        "The $59 Gumroad pack adds the importable 3-node n8n JSON workflow, 400-row synthetic CSV, Notion Master "
        "Dashboard blueprint, formula-enabled ROI CSV, and setup playbook.",
    ),
    (
        "How does Gumroad billing, VAT, and delivery work?",
        "Checkout is a one-time $59 payment handled by Gumroad as Merchant of Record. Gumroad calculates and remits "
        "EU VAT and US sales tax automatically and delivers the instant ZIP download right after purchase.",
    ),
]


def dhash(image_path: Path) -> str:
    """Compute 64-bit difference hash (16 hex chars) for visual uniqueness checks."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.getdata())
    bits = []
    for y in range(8):
        row = y * 9
        for x in range(8):
            bits.append("1" if px[row + x] > px[row + x + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pin_utm_url(destination: str, utm_content: str) -> str:
    base, frag = (destination.split("#", 1) + [""])[:2]
    sep = "&" if "?" in base else "?"
    q = urllib.parse.urlencode(
        {
            "utm_source": "pinterest",
            "utm_medium": "rich_pin",
            "utm_campaign": SLUG,
            "utm_content": utm_content,
        }
    )
    return f"{base}{sep}{q}" + (f"#{frag}" if frag else "")


def _pin_save_button_url(pin: dict[str, Any]) -> str:
    img_url = f"{CANONICAL}{pin['stem']}.png"
    dest_url = _pin_utm_url(pin["destination"], pin["utm_content"])
    desc = f"{pin['pin_title']} | {pin['description']}"
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {"url": dest_url, "media": img_url, "description": desc}
    )


def _pin_font_head() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        "family=JetBrains+Mono:wght@500;700&"
        "family=Plus+Jakarta+Sans:wght@400;500;600;700&"
        "family=Space+Grotesk:wght@600;700&display=swap\">"
    )


def _pin_1_html() -> str:
    """Pin 1 (Product Rich Pin): Editorial Story Metric Change-Review Spec Sheet on Chalk Paper."""
    rows_html = ""
    table_items = [
        ("story-ops-0001", "100.00", "baseline", "tag-base"),
        ("story-ops-0001", "110.00", "+10.00% FLAG", "tag-up"),
        ("story-ops-0001", "82.00", "-25.45% FLAG", "tag-down"),
        ("story-ops-0002", "200.00", "baseline", "tag-base"),
        ("story-ops-0002", "220.00", "+10.00% FLAG", "tag-up"),
        ("story-ops-0002", "164.00", "-25.45% FLAG", "tag-down"),
    ]
    for sid, val, delta, cls in table_items:
        rows_html += (
            f"<tr>"
            f"<td class=\"mono\">{sid}</td>"
            f"<td class=\"num mono\">${val}</td>"
            f"<td><span class=\"delta {cls}\">{delta}</span></td>"
            f"</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FAFAF7; color: #121316;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .sheet {{
    width: 1400px; height: 2100px; padding: 76px 80px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
    border-top: 22px solid #F5C400;
  }}
  .top-bar {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 28px; border-bottom: 3px solid #121316;
  }}
  .brand {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 32px;
    letter-spacing: -0.02em; color: #121316;
  }}
  .price-stamp {{
    background: #121316; color: #FFFFFF; padding: 14px 28px;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 34px;
    letter-spacing: -0.02em;
  }}
  .price-stamp em {{
    font-style: normal; color: #F5C400; font-size: 24px; margin-left: 10px;
  }}
  .hero {{ margin-top: 42px; }}
  h1 {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 82px; line-height: 1.0; letter-spacing: -0.035em;
    color: #121316; max-width: 14ch;
  }}
  .lead {{
    margin-top: 28px; font-size: 30px; line-height: 1.42; color: #3D414C;
    max-width: 36ch; font-weight: 500;
  }}
  .ledger {{
    margin-top: 44px; background: #FFFFFF; border: 3px solid #121316;
  }}
  .ledger-head {{
    background: #121316; color: #FFFFFF; padding: 22px 30px;
    display: flex; justify-content: space-between; align-items: center;
    font-family: 'JetBrains Mono', monospace; font-size: 23px; font-weight: 700;
  }}
  .ledger-head .gold {{ color: #F5C400; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th {{
    text-align: left; padding: 20px 30px; background: #F2F1EA;
    font-size: 21px; font-weight: 700; color: #121316;
    border-bottom: 2px solid #121316;
  }}
  td {{
    padding: 20px 30px; font-size: 24px; border-bottom: 1px solid #DFDDD2;
    color: #121316;
  }}
  tr:last-child td {{ border-bottom: 0; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .num {{ text-align: right; font-weight: 700; }}
  .delta {{
    display: inline-block; padding: 6px 14px; font-family: 'JetBrains Mono', monospace;
    font-size: 20px; font-weight: 700;
  }}
  .tag-base {{ background: #ECEAE1; color: #454852; }}
  .tag-up {{ background: #DCFCE7; color: #14532D; }}
  .tag-down {{ background: #FEE2E2; color: #991B1B; }}
  .manifest {{
    margin-top: 38px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px;
  }}
  .m-item {{
    background: #F2F1EA; padding: 24px 28px; border-left: 8px solid #121316;
  }}
  .m-item.accent {{ border-left-color: #F5C400; background: #121316; color: #FFFFFF; }}
  .m-item b {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 28px;
    font-weight: 700; margin-bottom: 8px;
  }}
  .m-item span {{ font-size: 22px; line-height: 1.35; color: #3D414C; display: block; }}
  .m-item.accent span {{ color: #D4D7DF; }}
  .foot {{
    margin-top: 40px; padding-top: 26px; border-top: 3px solid #121316;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700; color: #121316;
  }}
  .foot-meta {{ font-size: 23px; font-weight: 600; color: #454852; }}
</style>
</head>
<body>
  <div class="sheet">
    <div>
      <div class="top-bar">
        <div class="brand">Listingrail Ops Packs</div>
        <div class="price-stamp">$59 <em>ONE-TIME ZIP</em></div>
      </div>

      <div class="hero">
        <h1>Snapchat Stories Ops Pack</h1>
        <p class="lead">Flag material story metric swings in n8n, validate 400 synthetic CSV observations, and run Notion alert views offline.</p>
      </div>

      <div class="ledger">
        <div class="ledger-head">
          <span>snapchat-stories-ops-pack_sample_400.csv</span>
          <span class="gold">abs(change) &gt;= 10%</span>
        </div>
        <table>
          <thead>
            <tr><th>series id</th><th class="num">metric_value</th><th>review status</th></tr>
          </thead>
          <tbody>
            {rows_html}
          </tbody>
        </table>
      </div>

      <div class="manifest">
        <div class="m-item">
          <b>3-Node n8n JSON</b>
          <span>Offline JS change review flagging +10% and -25.45% with zero keys</span>
        </div>
        <div class="m-item">
          <b>400-Row Sample CSV</b>
          <span>134 series across 5 typed columns for dry-run schema checks</span>
        </div>
        <div class="m-item">
          <b>Notion + ROI Workbook</b>
          <span>Table, Pipeline, Alerts views plus live Excel/Sheets formulas</span>
        </div>
        <div class="m-item accent">
          <b>Instant 5.88 KB ZIP</b>
          <span>One-time $59 via Gumroad MoR. No recurring seat fees.</span>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/snapchat-stories-ops-pack/</div>
      <div class="foot-meta">Gumroad /l/plwkgl</div>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (Article Rich Pin): Dark Obsidian Technical Blueprint of the 3-Node n8n Workflow."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #121316; color: #F7F7F4;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .canvas {{
    width: 1400px; height: 2100px; padding: 78px 82px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .header-row {{
    display: flex; justify-content: space-between; align-items: baseline;
    padding-bottom: 28px; border-bottom: 2px solid #2D313B;
  }}
  .brand {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 30px; color: #F5C400;
  }}
  .doc-id {{
    font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #A6ACB9;
  }}
  h1 {{
    margin-top: 38px; font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 76px; line-height: 1.03; letter-spacing: -0.03em; color: #FFFFFF;
  }}
  .sub {{
    margin-top: 24px; font-size: 29px; line-height: 1.45; color: #C7CBD6; max-width: 38ch;
  }}
  .pipeline {{
    margin-top: 44px; display: flex; flex-direction: column; gap: 0;
  }}
  .node {{
    background: #1B1D23; border: 2px solid #353946; padding: 30px 34px;
    display: grid; grid-template-columns: 112px 1fr; gap: 26px; align-items: start;
  }}
  .node.highlight {{ border-color: #F5C400; background: #22242C; }}
  .node-num {{
    background: #F5C400; color: #121316; font-family: 'Space Grotesk', sans-serif;
    font-weight: 700; font-size: 30px; padding: 14px 0; text-align: center;
  }}
  .node-body h2 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700; color: #FFFFFF;
  }}
  .node-type {{
    font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #F5C400;
    margin-top: 6px; margin-bottom: 12px;
  }}
  .node-body p {{ font-size: 24px; line-height: 1.4; color: #D4D7DF; }}
  .connector {{
    margin-left: 90px; height: 34px; border-left: 4px solid #F5C400;
  }}
  .outputs {{
    margin-top: 40px; display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
  }}
  .out-box {{
    background: #1B1D23; border-top: 6px solid #F5C400; padding: 28px 30px;
  }}
  .out-box h3 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 30px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 12px;
  }}
  .out-box ul {{ list-style: none; }}
  .out-box li {{
    font-size: 23px; color: #C7CBD6; padding: 6px 0; line-height: 1.35;
  }}
  .out-box code {{
    font-family: 'JetBrains Mono', monospace; color: #F5C400; font-size: 21px;
  }}
  .foot {{
    margin-top: 36px; padding-top: 26px; border-top: 2px solid #2D313B;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 23px; font-weight: 700; color: #F5C400;
  }}
  .foot-right {{ font-size: 23px; color: #C7CBD6; font-weight: 600; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="header-row">
        <div class="brand">Architecture Guide</div>
        <div class="doc-id">snapchat-stories-ops-pack_workflow.json</div>
      </div>

      <h1>3-node n8n change-review pipeline</h1>
      <p class="sub">Import and execute offline in under two minutes, then swap in your own CSV export for automated story metric alerts.</p>

      <div class="pipeline">
        <div class="node">
          <div class="node-num">N1</div>
          <div class="node-body">
            <h2>Run example</h2>
            <div class="node-type">n8n-nodes-base.manualTrigger</div>
            <p>Starts the dry-run manually inside n8n with zero API tokens, accounts, or outbound HTTP requests.</p>
          </div>
        </div>
        <div class="connector"></div>
        <div class="node">
          <div class="node-num">N2</div>
          <div class="node-body">
            <h2>Sample observations</h2>
            <div class="node-type">n8n-nodes-base.code (swap for CSV reader)</div>
            <p>Emits 3 dated points (100, 110, 82) with id, entity_name, currency, and ISO captured_at. Replace with your CSV reader.</p>
          </div>
        </div>
        <div class="connector"></div>
        <div class="node highlight">
          <div class="node-num">N3</div>
          <div class="node-body">
            <h2>Flag material changes</h2>
            <div class="node-type">n8n-nodes-base.code | minimumPercent = 10</div>
            <p>Groups by [id, currency], rejects conflicting timestamps, and outputs every row above threshold (+10% and -25.45%).</p>
          </div>
        </div>
      </div>

      <div class="outputs">
        <div class="out-box">
          <h3>Notion Master Dashboard</h3>
          <ul>
            <li>Table view for full 400-row log</li>
            <li>Pipeline view for analyst triage</li>
            <li>Alerts view for flagged swings</li>
          </ul>
        </div>
        <div class="out-box">
          <h3>Free MIT CLI Companion</h3>
          <ul>
            <li><code>story_ops.py validate</code> CSV checks</li>
            <li><code>story_ops.py review</code> MD + JSON</li>
            <li><code>story_ops.py serve</code> local API</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/snapchat-stories-ops-pack/guide/</div>
      <div class="foot-right">Pack $59 once | Gumroad /l/plwkgl</div>
    </div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (Visual Search Benchmark Pin): Year-1 Social Ops Spend Comparison + ROI Payback."""
    bars = [
        ("Snapchat Stories Ops Pack", "$59 once", "$59", 3.5, True),
        ("Buffer Team (10 channels)", "$10/ch/mo", "$1,200/yr", 25.1, False),
        ("Sprout Social Standard", "$199/seat/mo", "$2,388/yr", 49.9, False),
        ("Modash Essentials", "$199/mo yrly", "$2,388/yr", 49.9, False),
        ("Sprout Social Advanced", "$399/seat/mo", "$4,788/yr", 100.0, False),
    ]
    bars_html = ""
    for name, rate, yr1, pct, is_ours in bars:
        row_cls = "bar-row ours" if is_ours else "bar-row"
        fill_cls = "bar-fill ours" if is_ours else "bar-fill"
        bars_html += f"""
      <div class="{row_cls}">
        <div class="bar-top">
          <span class="bar-name">{html.escape(name)}</span>
          <span class="bar-price"><b>{html.escape(yr1)}</b> <em>({html.escape(rate)})</em></span>
        </div>
        <div class="bar-track"><div class="{fill_cls}" style="width:{pct:.1f}%"></div></div>
      </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F2F1EA; color: #121316;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .canvas {{
    width: 1400px; height: 2100px; padding: 76px 80px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .head-grid {{
    display: grid; grid-template-columns: 1fr 290px; gap: 36px; align-items: start;
  }}
  h1 {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 74px; line-height: 1.02; letter-spacing: -0.03em; color: #121316;
  }}
  .price-box {{
    background: #F5C400; color: #121316; padding: 30px 24px;
    text-align: center; border: 4px solid #121316;
  }}
  .price-box b {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 74px; line-height: 1;
  }}
  .price-box span {{
    display: block; margin-top: 10px; font-size: 22px; font-weight: 700;
  }}
  .sub {{
    margin-top: 26px; font-size: 28px; line-height: 1.42; color: #3D414C; max-width: 42ch;
  }}
  .chart-panel {{
    margin-top: 38px; background: #FFFFFF; border: 3px solid #121316; padding: 42px 44px;
  }}
  .chart-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    padding-bottom: 22px; margin-bottom: 30px; border-bottom: 2px solid #DFDDD2;
  }}
  .chart-head h2 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 34px; font-weight: 700;
  }}
  .chart-head span {{
    font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #454852;
  }}
  .bar-row {{ margin-bottom: 30px; }}
  .bar-row:last-child {{ margin-bottom: 0; }}
  .bar-top {{
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px;
  }}
  .bar-name {{ font-size: 26px; font-weight: 700; color: #121316; }}
  .bar-price {{ font-family: 'JetBrains Mono', monospace; font-size: 25px; color: #121316; }}
  .bar-price em {{ font-style: normal; font-size: 21px; color: #565B68; }}
  .bar-track {{ width: 100%; height: 34px; background: #ECEAE1; }}
  .bar-fill {{ height: 34px; background: #454852; }}
  .bar-fill.ours {{ background: #F5C400; border: 3px solid #121316; }}
  .roi-strip {{
    margin-top: 36px; background: #121316; color: #FFFFFF;
    padding: 36px 40px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px;
  }}
  .roi-col b {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 54px;
    color: #F5C400; line-height: 1.05;
  }}
  .roi-col span {{
    display: block; margin-top: 10px; font-size: 21px; color: #D4D7DF; line-height: 1.35;
  }}
  .note {{
    margin-top: 26px; font-size: 22px; line-height: 1.42; color: #454852;
  }}
  .foot {{
    margin-top: 34px; padding-top: 24px; border-top: 3px solid #121316;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 23px; font-weight: 700; color: #121316;
  }}
  .foot-right {{ font-size: 23px; font-weight: 700; color: #454852; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="head-grid">
        <h1>Own your story change-review kit once.</h1>
        <div class="price-box">
          <b>$59</b>
          <span>One-time ZIP</span>
        </div>
      </div>
      <p class="sub">Year-1 software spend compared against verified Dec 17, 2026 live social reporting plans, paired with the playbook ROI formula.</p>
    </div>

    <div class="chart-panel">
      <div class="chart-head">
        <h2>Year-1 Software Spend Comparison</h2>
        <span>Verified Dec 17, 2026</span>
      </div>
      {bars_html}
    </div>

    <div>
      <div class="roi-strip">
        <div class="roi-col"><b>600</b><span>Monthly observations in playbook example</span></div>
        <div class="roi-col"><b>$600</b><span>Net monthly savings at $65/hr less $50 cost</span></div>
        <div class="roi-col"><b>&lt; 1 wk</b><span>Payback period on $59 one-time ZIP</span></div>
      </div>
      <p class="note">Honest scope: Buffer, Sprout Social, and Modash include hosted platform integrations. This $59 pack gives you the offline 3-node n8n workflow, 400-row synthetic CSV, Notion blueprint, and formula CSV; you attach your own data export.</p>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/snapchat-stories-ops-pack/#compare</div>
      <div class="foot-right">Gumroad /l/plwkgl</div>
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

    with tempfile.TemporaryDirectory(prefix="snap-pins-") as td:
        td_path = Path(td)
        jobs = []
        for stem, doc in html_docs.items():
            html_file = td_path / f"{stem}.html"
            raw_png = td_path / f"{stem}-raw.png"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"stem": stem, "html": str(html_file), "raw": str(raw_png)})

        runner = td_path / "render.cjs"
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
    """Build owned-domain Product Rich Pin landing page (https://listingrail.com/packs/snapchat-stories-ops-pack/)."""
    pin1 = PIN_SPECS[0]
    og_img = f"{CANONICAL}{pin1['stem']}.png"
    meta_desc = (
        "Offline change-review workflow kit for Snapchat story metric CSVs: 3-node n8n JSON, 400-row 5-col "
        "synthetic CSV, Notion 3-view blueprint, formula ROI calculator, and playbook. $59 one-time."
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
                "headline": f"{PRODUCT_NAME}: Offline n8n Story Metric Change-Review Workflow, 400-Row CSV & Notion Kit",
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
    for idx, p in enumerate(PIN_SPECS):
        save_url = _pin_save_button_url(p)
        pin_dest = p["destination"]
        loading_attr = "eager" if idx == 0 else "lazy"
        fetch_attr = ' fetchpriority="high"' if idx == 0 else ""
        pin_cards_html.append(
            f"""<article class="pin-item">
          <figure class="pin-frame">
            <picture>
              <source srcset="{html.escape(p['stem'])}.webp" type="image/webp">
              <img src="{html.escape(p['stem'])}.png" alt="{html.escape(p['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" loading="{loading_attr}" decoding="async"{fetch_attr}>
            </picture>
            <figcaption>{html.escape(p['caption'])}</figcaption>
          </figure>
          <div class="pin-meta">
            <h3>{html.escape(p['pin_title'])}</h3>
            <p>{html.escape(p['description'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save to Pinterest</a>
              <a class="text-link" href="{html.escape(p['stem'])}.png" target="_blank" rel="noopener">Open 1400x2100 PNG</a>
              <a class="text-link" href="{html.escape(pin_dest)}">Pin destination</a>
            </div>
          </div>
        </article>"""
        )

    deliverables_html = []
    for title, spec, detail in DELIVERABLES:
        deliverables_html.append(
            f"""<div class="deliv-row">
          <div class="deliv-head">
            <h3>{html.escape(title)}</h3>
            <span class="mono deliv-spec">{html.escape(spec)}</span>
          </div>
          <p>{html.escape(detail)}</p>
        </div>"""
        )

    comp_rows_html = []
    for idx, (tool, listed, yr1, model, best_for, tradeoff) in enumerate(COMPETITORS):
        cls = ' class="is-ours"' if idx == 0 else ""
        comp_rows_html.append(
            f"<tr{cls}>"
            f"<td><strong>{html.escape(tool)}</strong></td>"
            f"<td class=\"mono\">{html.escape(listed)}</td>"
            f"<td class=\"mono num\">{html.escape(yr1)}</td>"
            f"<td>{html.escape(model)}</td>"
            f"<td>{html.escape(best_for)}</td>"
            f"<td>{html.escape(tradeoff)}</td>"
            "</tr>"
        )

    tradeoffs_html = []
    for head, body in TRADEOFFS:
        tradeoffs_html.append(
            f"""<div class="limit-item">
          <h3>{html.escape(head)}</h3>
          <p>{html.escape(body)}</p>
        </div>"""
        )

    faq_html = []
    for q, a in FAQS:
        faq_html.append(
            f"""<div class="snap-faq-item">
          <h3>{html.escape(q)}</h3>
          <p>{html.escape(a)}</p>
        </div>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Snapchat Stories Ops Pack ($59 Once) | n8n Change Review &amp; CSV Kit</title>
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
  <meta property="og:title" content="Snapchat Stories Ops Pack ($59 One-Time)">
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
  <meta name="twitter:title" content="Snapchat Stories Ops Pack ($59 One-Time)">
  <meta name="twitter:description" content="Offline 3-node n8n change-review JSON, 400-row 5-col CSV, Notion 3-view blueprint, formula ROI CSV, and playbook. $59 once.">
  <meta name="twitter:image" content="{og_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --paper: #FAFAF7;
      --surface: #FFFFFF;
      --surface-tint: #F2F1EA;
      --ink: #121316;
      --ink-muted: #454852;
      --ink-subtle: #5B606E;
      --rule: #121316;
      --rule-soft: #DFDDD2;
      --signal: #F5C400;
      --signal-ink: #121316;
      --link: #8A4B00;
      --ok: #15803D;
      --ok-bg: #DCFCE7;
      --danger: #B91C1C;
      --danger-bg: #FEE2E2;
      --code-bg: #121316;
      --code-ink: #F2F3F5;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    ::selection {{ background: #F5C400; color: #121316; }}
    body {{ background: var(--paper); color: var(--ink); font-family: var(--font-body); }}
    h1, h2, h3 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    code {{ overflow-wrap: anywhere; font-family: var(--font-mono); }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .num {{ text-align: right; }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--paper); }}
    .header-inner {{ padding-top: 12px; padding-bottom: 14px; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.2rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .top-nav a:hover {{ color: var(--link); text-decoration: underline; }}

    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 24px; background: var(--ink); color: #FFFFFF;
      font-weight: 700; font-size: 0.98rem; text-decoration: none; border: 2px solid var(--ink);
      transition: background 180ms ease, transform 150ms ease;
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: #2B2E36; border-color: #2B2E36; color: #FFFFFF; text-decoration: none; }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 20px; background: var(--surface); color: var(--ink);
      font-weight: 600; font-size: 0.95rem; text-decoration: none; border: 2px solid var(--ink);
      transition: background 180ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-tint); color: var(--ink); text-decoration: none; }}
    .text-link {{ color: var(--link); font-weight: 600; font-size: 0.92rem; text-decoration: underline; }}

    .hero-section {{ padding: 48px 0 44px; border-bottom: 2px solid var(--rule); }}
    .hero-grid {{ display: grid; grid-template-columns: minmax(0, 0.96fr) minmax(0, 1.14fr); gap: 36px; align-items: start; }}
    .hero-copy, .strip-panel, .calc-panel, .inspector-box, .pin-item, .deliv-row {{ min-width: 0; max-width: 100%; }}
    .hero-copy h1 {{ font-size: clamp(2.25rem, 4.1vw, 3.45rem); line-height: 1.03; margin: 0 0 18px; max-width: 16ch; }}
    .hero-lead {{ font-size: 1.1rem; line-height: 1.56; color: var(--ink-muted); max-width: 54ch; margin: 0 0 26px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-bottom: 18px; }}
    .hero-terms {{ font-size: 0.92rem; color: var(--ink-muted); max-width: 54ch; margin: 0; }}
    .answer-box {{
      margin-top: 22px; padding: 16px 20px; background: var(--surface-tint);
      max-width: 56ch; font-size: 0.95rem; line-height: 1.55;
    }}

    /* Broadcast telemetry change-review strip (signature interactive hero workbench) */
    .strip-panel {{ background: var(--surface); border: 2px solid var(--rule); }}
    .strip-head {{
      background: var(--ink); color: #FFFFFF; padding: 14px 20px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }}
    .strip-title {{ font-family: var(--font-mono); font-size: 0.86rem; font-weight: 700; color: var(--signal); }}
    .strip-controls {{
      display: flex; align-items: center; gap: 10px; font-size: 0.88rem; color: #E2E5EC;
    }}
    .strip-controls input[type="range"] {{ width: 110px; accent-color: var(--signal); cursor: pointer; }}
    .strip-controls output {{
      display: inline-block; min-width: 44px; text-align: center;
      background: var(--signal); color: var(--signal-ink); font-family: var(--font-mono);
      font-weight: 700; padding: 2px 8px;
    }}
    .strip-table-wrap {{ overflow-x: auto; }}
    .strip-table {{ width: 100%; border-collapse: collapse; font-size: 0.78rem; }}
    .strip-table th {{
      text-align: left; padding: 9px 10px; background: var(--surface-tint);
      border-bottom: 1px solid var(--rule); font-weight: 700; font-size: 0.76rem; white-space: nowrap;
    }}
    .strip-table td {{ padding: 9px 10px; border-bottom: 1px solid var(--rule-soft); white-space: nowrap; }}
    .strip-table tr:last-child td {{ border-bottom: 0; }}
    .flag-pill {{
      display: inline-block; padding: 3px 7px; font-family: var(--font-mono);
      font-size: 0.73rem; font-weight: 700;
    }}
    .flag-up {{ background: var(--ok-bg); color: var(--ok); }}
    .flag-down {{ background: var(--danger-bg); color: var(--danger); }}
    .flag-muted {{ background: var(--surface-tint); color: var(--ink-muted); }}
    .strip-foot {{
      padding: 12px 16px; background: var(--surface-tint); border-top: 1px solid var(--rule-soft);
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      font-size: 0.85rem; color: var(--ink-muted);
    }}

    .section-block {{ padding: 64px 0; border-bottom: 1px solid var(--rule-soft); }}
    .section-block.tinted {{ background: var(--surface-tint); }}
    .section-block h2 {{ font-size: clamp(1.75rem, 3vw, 2.35rem); line-height: 1.1; margin: 0 0 12px; }}
    .section-intro {{ font-size: 1.03rem; color: var(--ink-muted); max-width: 64ch; margin: 0 0 32px; }}

    /* 2:3 Visual Search Pin Catalog */
    .pin-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; align-items: start; }}
    .pin-item {{ background: var(--surface); border: 2px solid var(--rule); display: flex; flex-direction: column; }}
    .pin-frame {{ margin: 0; background: var(--surface-tint); border-bottom: 2px solid var(--rule); }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; }}
    .pin-frame figcaption {{ padding: 10px 14px; font-size: 0.84rem; color: var(--ink-muted); background: var(--surface-tint); }}
    .pin-meta {{ padding: 18px 20px 22px; display: flex; flex-direction: column; gap: 10px; }}
    .pin-meta h3 {{ font-size: 1.08rem; line-height: 1.25; margin: 0; }}
    .pin-meta p {{ font-size: 0.92rem; line-height: 1.5; color: var(--ink-muted); margin: 0; }}
    .pin-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: 6px; }}
    .feed-strip {{
      margin-top: 28px; padding: 18px 22px; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-wrap: wrap; gap: 18px; align-items: center; justify-content: space-between;
    }}
    .feed-links {{ display: flex; flex-wrap: wrap; gap: 18px; }}

    /* Deliverables list (asymmetric rows, not identical icon cards) */
    .deliv-list {{ display: flex; flex-direction: column; border-top: 2px solid var(--rule); }}
    .deliv-row {{
      display: grid; grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.3fr); gap: 28px;
      padding: 22px 0; border-bottom: 1px solid var(--rule-soft); align-items: baseline;
    }}
    .deliv-head h3 {{ font-size: 1.08rem; margin: 0 0 6px; }}
    .deliv-spec {{ font-size: 0.84rem; color: var(--link); font-weight: 700; }}
    .deliv-row p {{ margin: 0; color: var(--ink-muted); font-size: 0.96rem; line-height: 1.56; }}

    /* Interactive Sample Inspector */
    .inspector-box {{ background: var(--surface); border: 2px solid var(--rule); }}
    .tab-bar {{
      display: flex; flex-wrap: wrap; border-bottom: 2px solid var(--rule); background: var(--surface-tint);
    }}
    .tab-bar button {{
      appearance: none; border: 0; border-right: 1px solid var(--rule-soft);
      background: transparent; color: var(--ink); font-family: var(--font-body);
      font-weight: 700; font-size: 0.92rem; padding: 14px 20px; min-height: 48px; cursor: pointer;
    }}
    .tab-bar button[aria-selected="true"] {{ background: var(--ink); color: var(--signal); }}
    .tab-panel {{ padding: 24px; }}
    .tab-panel[hidden] {{ display: none; }}
    .table-scroll {{ overflow-x: auto; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    .data-table th {{
      text-align: left; padding: 10px 12px; background: var(--surface-tint);
      border-bottom: 2px solid var(--rule); font-weight: 700;
    }}
    .data-table td {{ padding: 10px 12px; border-bottom: 1px solid var(--rule-soft); }}
    .code-block {{
      margin: 0; padding: 18px 20px; background: var(--code-bg); color: var(--code-ink);
      font-family: var(--font-mono); font-size: 0.85rem; line-height: 1.55; overflow-x: auto;
    }}
    .panel-toolbar {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 12px; flex-wrap: wrap;
    }}
    .copy-btn {{
      appearance: none; background: var(--surface); color: var(--ink); border: 2px solid var(--ink);
      padding: 8px 14px; font-weight: 700; font-size: 0.85rem; min-height: 40px; cursor: pointer;
    }}
    .copy-btn:hover {{ background: var(--surface-tint); }}

    /* Live ROI Calculator matching snapchat-stories-ops-pack_calculator.csv formulas */
    .calc-grid {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 36px; align-items: start; }}
    .calc-form {{ background: var(--surface); border: 2px solid var(--rule); padding: 24px; display: grid; gap: 16px; }}
    .field-row {{ display: grid; gap: 6px; }}
    .field-row label {{ font-weight: 700; font-size: 0.92rem; color: var(--ink); }}
    .field-row input, .field-row select {{
      min-height: 46px; padding: 10px 12px; border: 2px solid var(--ink); background: var(--surface);
      font-family: var(--font-mono); font-size: 0.96rem; color: var(--ink); width: 100%;
    }}
    .calc-out {{ background: var(--ink); color: #FFFFFF; padding: 28px; display: grid; gap: 20px; }}
    .calc-metric b {{ display: block; font-family: var(--font-display); font-size: 2.35rem; color: var(--signal); line-height: 1.05; }}
    .calc-metric span {{ display: block; font-size: 0.92rem; color: #D4D7DF; margin-top: 4px; }}
    .calc-formula {{ font-family: var(--font-mono); font-size: 0.82rem; color: #B4B9C6; border-top: 1px solid #2D313B; padding-top: 14px; }}

    /* Competitor Comparison Table */
    .comp-table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; background: var(--surface); border: 2px solid var(--rule); }}
    .comp-table th {{ text-align: left; padding: 12px 14px; background: var(--ink); color: #FFFFFF; font-weight: 700; }}
    .comp-table td {{ padding: 12px 14px; border-bottom: 1px solid var(--rule-soft); vertical-align: top; }}
    .comp-table tr.is-ours td {{ background: #FEF9DC; }}

    /* Tradeoffs & FAQ */
    .two-col {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }}
    .limit-item {{ background: var(--surface); border-top: 4px solid var(--ink); padding: 20px 22px; }}
    .limit-item h3 {{ font-size: 1.05rem; margin: 0 0 8px; }}
    .limit-item p {{ margin: 0; font-size: 0.94rem; color: var(--ink-muted); line-height: 1.55; }}
    .snap-faq-list {{ display: flex; flex-direction: column; gap: 0; max-width: 74ch; border-top: 2px solid var(--rule); }}
    .snap-faq-item {{ padding: 20px 0; border-bottom: 1px solid var(--rule-soft); }}
    .snap-faq-item h3 {{ font-size: 1.08rem; margin: 0 0 8px; }}
    .snap-faq-item p {{ margin: 0; font-size: 0.96rem; color: var(--ink-muted); line-height: 1.58; }}

    .cta-close {{ background: var(--ink); color: #FFFFFF; padding: 52px 0; }}
    .cta-close h2 {{ color: #FFFFFF; margin: 0 0 12px; }}
    .cta-close p {{ color: #D4D7DF; max-width: 60ch; margin: 0 0 24px; }}
    .cta-close .btn-primary {{ background: var(--signal); color: var(--signal-ink); border-color: var(--signal); }}
    .cta-close .btn-primary:hover {{ background: #FFD22E; border-color: #FFD22E; color: var(--signal-ink); }}
    .cta-close .btn-secondary {{ background: transparent; color: #FFFFFF; border-color: #FFFFFF; }}
    .cta-close .btn-secondary:hover {{ background: #23262E; color: #FFFFFF; }}

    .site-footer {{ padding: 28px 0; background: var(--paper); font-size: 0.9rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 960px) {{
      .hero-grid, .pin-grid, .deliv-row, .calc-grid, .two-col {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .hero-section {{ padding: 34px 0 36px; }}
      .section-block {{ padding: 44px 0; }}
      .hero-actions {{ flex-direction: column; align-items: stretch; }}
      .hero-actions a {{ width: 100%; }}
    }}
  </style>
{_gtm_head_snippet()}
  <script type="application/ld+json">{jsonld_str}</script>
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../">Listingrail Ops Packs</a>
      <nav class="top-nav" aria-label="Pack navigation">
        <a href="#visual-catalog">Visual pins</a>
        <a href="#inspector">Sample files</a>
        <a href="#roi-calculator">ROI math</a>
        <a href="#compare">Cost comparison</a>
        <a href="guide/">Setup guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy on Gumroad ($59)</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <section class="hero-section">
      <div class="wrap hero-grid">
        <div class="hero-copy">
          <h1>Flag story swings without SaaS rent</h1>
          <p class="hero-lead">Import a 3-node offline n8n change-review workflow, test against 400 synthetic observations, and run a 3-view Notion alerts board for a one-time $59 payment.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Snapchat Stories Ops Pack ($59)</a>
            <a class="btn-secondary" href="guide/">Read 3-Node Setup Guide</a>
          </div>
          <p class="hero-terms">Instant 5.88 KB ZIP via Gumroad Merchant of Record (VAT and sales tax handled automatically). Free MIT CLI starter on <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">GitHub</a> and <a href="{POSTMAN_URL}" target="_blank" rel="noopener">Postman</a>.</p>
          <div class="answer-box">
            <strong>Direct summary:</strong> Snapchat Stories Ops Pack is a $59 one-time offline workflow bundle containing <code>snapchat-stories-ops-pack_workflow.json</code> (3 nodes), <code>snapchat-stories-ops-pack_sample_400.csv</code> (400 synthetic rows, 134 series), <code>NOTION_TEMPLATE.md</code> (Table, Pipeline, Alerts), <code>snapchat-stories-ops-pack_calculator.csv</code> (live formulas), and <code>PLAYBOOK.md</code>. Not affiliated with Snap Inc.
          </div>
        </div>

        <aside class="strip-panel" aria-label="Interactive n8n change-review simulator">
          <div class="strip-head">
            <span class="strip-title">Flag material changes (live JS mirror)</span>
            <div class="strip-controls">
              <label for="snap-threshold">minimumPercent</label>
              <input id="snap-threshold" type="range" min="5" max="30" step="1" value="10" aria-label="Material change threshold percent">
              <output id="snap-threshold-out" for="snap-threshold">10%</output>
            </div>
          </div>
          <div class="strip-table-wrap">
            <table class="strip-table">
              <thead>
                <tr>
                  <th>id</th>
                  <th class="num">metric_value</th>
                  <th class="num">change %</th>
                  <th>status</th>
                </tr>
              </thead>
              <tbody id="snap-sim-body">
                <tr><td class="mono">snapchat-stories-ops-pack-0001</td><td class="num mono">$100.00</td><td class="num mono">baseline</td><td><span class="flag-pill flag-muted">baseline</span></td></tr>
                <tr><td class="mono">snapchat-stories-ops-pack-0001</td><td class="num mono">$110.00</td><td class="num mono">+10.00%</td><td><span class="flag-pill flag-up">material_change</span></td></tr>
                <tr><td class="mono">snapchat-stories-ops-pack-0001</td><td class="num mono">$82.00</td><td class="num mono">-25.45%</td><td><span class="flag-pill flag-down">material_change</span></td></tr>
                <tr><td class="mono">snapchat-stories-ops-pack-0002</td><td class="num mono">$200.00</td><td class="num mono">baseline</td><td><span class="flag-pill flag-muted">baseline</span></td></tr>
                <tr><td class="mono">snapchat-stories-ops-pack-0002</td><td class="num mono">$220.00</td><td class="num mono">+10.00%</td><td><span class="flag-pill flag-up">material_change</span></td></tr>
                <tr><td class="mono">snapchat-stories-ops-pack-0002</td><td class="num mono">$164.00</td><td class="num mono">-25.45%</td><td><span class="flag-pill flag-down">material_change</span></td></tr>
              </tbody>
            </table>
          </div>
          <div class="strip-foot">
            <span id="snap-sim-summary">4 of 4 consecutive comparisons flagged at abs(change) &gt;= 10%</span>
            <a class="text-link" href="#inspector">Inspect raw n8n JSON</a>
          </div>
        </aside>
      </div>
    </section>

    <section class="section-block tinted" id="visual-catalog">
      <div class="wrap">
        <h2>Pinterest Rich Pins and 2:3 visual search catalog</h2>
        <p class="section-intro">Three bespoke 1400x2100 (2:3) vertical reference mockups built from the real ZIP contents, backed by Open Graph Product and Article Rich Pin metadata plus machine-readable CSV, RSS/XML, and JSON catalog feeds.</p>
        <div class="pin-grid">
          {"".join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Catalog and agent feeds:</strong>
          <div class="feed-links">
            <a class="text-link" href="pinterest-catalog.csv">pinterest-catalog.csv</a>
            <a class="text-link" href="catalog.xml">catalog.xml (RSS 2.0)</a>
            <a class="text-link" href="pinterest-catalog.json">pinterest-catalog.json</a>
            <a class="text-link" href="../{SLUG}.md">Markdown twin</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block" id="deliverables">
      <div class="wrap">
        <h2>Exact files inside snapchat-stories-ops-pack.zip</h2>
        <p class="section-intro">Every filename, byte size, and behavior below was verified directly against the delivered 6,024-byte Gumroad archive on {TODAY}.</p>
        <div class="deliv-list">
          {"".join(deliverables_html)}
        </div>
      </div>
    </section>

    <section class="section-block tinted" id="inspector">
      <div class="wrap">
        <h2>Free sample preview of every file before checkout</h2>
        <p class="section-intro">Inspect verbatim rows from the 400-row sample CSV, the 3-node n8n JSON structure, the Notion workspace views, the live formula rows from the ROI CSV, and the setup playbook.</p>
        <div class="inspector-box" data-inspector>
          <div class="tab-bar" role="tablist" aria-label="Pack file previews">
            <button type="button" role="tab" id="tab-csv" aria-controls="panel-csv" aria-selected="true">Sample CSV (9 of 400)</button>
            <button type="button" role="tab" id="tab-n8n" aria-controls="panel-n8n" aria-selected="false">n8n Workflow JSON</button>
            <button type="button" role="tab" id="tab-notion" aria-controls="panel-notion" aria-selected="false">Notion Blueprint</button>
            <button type="button" role="tab" id="tab-roi" aria-controls="panel-roi" aria-selected="false">ROI Formula CSV</button>
            <button type="button" role="tab" id="tab-play" aria-controls="panel-play" aria-selected="false">Setup Playbook</button>
          </div>

          <div id="panel-csv" class="tab-panel" role="tabpanel" aria-labelledby="tab-csv">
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
            <div class="panel-toolbar">
              <span class="mono">snapchat-stories-ops-pack_workflow.json (3 nodes, 2,728 bytes)</span>
              <button type="button" class="copy-btn" data-copy-target="code-n8n">Copy JSON preview</button>
            </div>
            <pre class="code-block" id="code-n8n">{html.escape(WORKFLOW_JSON_PREVIEW)}</pre>
          </div>

          <div id="panel-notion" class="tab-panel" role="tabpanel" aria-labelledby="tab-notion" hidden>
            <div class="panel-toolbar">
              <span class="mono">NOTION_TEMPLATE.md (156 bytes)</span>
              <button type="button" class="copy-btn" data-copy-target="code-notion">Copy blueprint</button>
            </div>
            <pre class="code-block" id="code-notion">{html.escape(NOTION_BLUEPRINT_TEXT)}</pre>
          </div>

          <div id="panel-roi" class="tab-panel" role="tabpanel" aria-labelledby="tab-roi" hidden>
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
            <div class="panel-toolbar">
              <span class="mono">PLAYBOOK.md (1,229 bytes)</span>
              <button type="button" class="copy-btn" data-copy-target="code-play">Copy playbook</button>
            </div>
            <pre class="code-block" id="code-play">{html.escape(PLAYBOOK_TEXT)}</pre>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block" id="roi-calculator">
      <div class="wrap">
        <h2>Interactive ROI payback model</h2>
        <p class="section-intro">Mirrors the exact formulas inside <code>snapchat-stories-ops-pack_calculator.csv</code>: <code>hours_saved = records * minutes / 60</code> and <code>net_monthly_savings = hours_saved * rate - monthly_cost</code>.</p>
        <div class="calc-grid">
          <div class="calc-form">
            <div class="field-row">
              <label for="snap-records">Monthly observations reviewed (C2)</label>
              <input id="snap-records" type="number" min="10" max="50000" step="50" value="600">
            </div>
            <div class="field-row">
              <label for="snap-rate">Hourly analyst rate in USD (C3)</label>
              <input id="snap-rate" type="number" min="15" max="400" step="5" value="65">
            </div>
            <div class="field-row">
              <label for="snap-mins">Minutes saved per observation (C4)</label>
              <input id="snap-mins" type="number" min="0.1" max="30" step="0.1" value="1.0">
            </div>
            <div class="field-row">
              <label for="snap-cost">Monthly hosting or review cost in USD (C5)</label>
              <input id="snap-cost" type="number" min="0" max="5000" step="10" value="50">
            </div>
          </div>

          <div class="calc-out" aria-live="polite">
            <div class="calc-metric">
              <b id="snap-out-hours">10.0 hrs</b>
              <span>Analyst hours saved per month (=C2*C4/60)</span>
            </div>
            <div class="calc-metric">
              <b id="snap-out-monthly">$600</b>
              <span>Net monthly savings (=C6*C3-C5)</span>
            </div>
            <div class="calc-metric">
              <b id="snap-out-year1">$7,141</b>
              <span>Year-1 net impact after $59 pack cost</span>
            </div>
            <div class="calc-metric">
              <b id="snap-out-payback">&lt; 1 week</b>
              <span>Estimated payback on $59 one-time ZIP</span>
            </div>
            <div class="calc-formula">Default inputs match PLAYBOOK.md Step 5: 600 records * 1.0 min / 60 * $65/hr - $50 = $600/mo net.</div>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block tinted" id="compare">
      <div class="wrap">
        <h2>Year-1 cost comparison (verified Dec 17, 2026)</h2>
        <p class="section-intro">Live pricing captured on {TODAY} from public pricing pages of category-leading social reporting and workflow platforms. Hosted suites include managed connectors; this pack owns the offline change-review logic.</p>
        <div class="table-scroll">
          <table class="comp-table">
            <thead>
              <tr>
                <th>Option</th>
                <th>Listed Price</th>
                <th class="num">Year-1 Total</th>
                <th>Delivery Model</th>
                <th>Best Fit</th>
                <th>Tradeoff</th>
              </tr>
            </thead>
            <tbody>
              {"".join(comp_rows_html)}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="section-block" id="limits">
      <div class="wrap">
        <h2>Scope boundaries and prerequisites</h2>
        <p class="section-intro">Plain boundaries before you buy, plus links to the free MIT starter CLI and optional public data collector.</p>
        <div class="two-col">
          {"".join(tradeoffs_html)}
          <div class="limit-item">
            <h3>Open-source starter and optional collector</h3>
            <p>Test the change-review math for free first using the MIT <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">story_ops.py CLI and local JSON API</a> (also documented in the <a href="{POSTMAN_URL}" target="_blank" rel="noopener">public Postman workspace</a>). Need a separate public collector later? See the standalone <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Snapchat Stories Scraper actor</a>.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block tinted" id="faq">
      <div class="wrap">
        <h2>Frequently asked questions</h2>
        <div class="snap-faq-list">
          {"".join(faq_html)}
        </div>
      </div>
    </section>

    <section class="cta-close">
      <div class="wrap">
        <h2>Run the offline 3-node workflow today</h2>
        <p>Download the 5.88 KB ZIP once on Gumroad for $59, verify +10% and -25.45% flags in n8n without credentials, and plug in your own story metrics CSV when ready.</p>
        <div class="hero-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Snapchat Stories Ops Pack ($59)</a>
          <a class="btn-secondary" href="guide/">Open 3-Node Setup Guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <span>Listingrail Ops Packs by benthepythondev. <a href="../">All packs</a> | <a href="guide/">Setup guide</a> | <a href="../{SLUG}.md">Markdown twin</a> | <a href="pinterest-catalog.csv">Catalog CSV</a> | <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">MIT CLI</a> | <a href="https://getfeedrail.com/store/packs/snapchat-stories-mcp-pack" target="_blank" rel="noopener">MCP Starter Pack</a> | <a href="mailto:benthepythondev0@gmail.com">Support</a>. Not affiliated with Snap Inc.</span>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
  (function () {{
    'use strict';
    var SIM_ROWS = [
      {{ id: 'snapchat-stories-ops-pack-0001', val: 100.00, prev: null }},
      {{ id: 'snapchat-stories-ops-pack-0001', val: 110.00, prev: 100.00 }},
      {{ id: 'snapchat-stories-ops-pack-0001', val: 82.00, prev: 110.00 }},
      {{ id: 'snapchat-stories-ops-pack-0002', val: 200.00, prev: null }},
      {{ id: 'snapchat-stories-ops-pack-0002', val: 220.00, prev: 200.00 }},
      {{ id: 'snapchat-stories-ops-pack-0002', val: 164.00, prev: 220.00 }}
    ];
    var slider = document.getElementById('snap-threshold');
    var sliderOut = document.getElementById('snap-threshold-out');
    var simBody = document.getElementById('snap-sim-body');
    var simSummary = document.getElementById('snap-sim-summary');

    function renderSim() {{
      if (!slider || !simBody) return;
      var minPct = Number(slider.value) || 10;
      if (sliderOut) sliderOut.textContent = minPct + '%';
      var flagged = 0;
      var compared = 0;
      var htmlOut = '';
      SIM_ROWS.forEach(function (r) {{
        var deltaTxt = 'baseline';
        var pillCls = 'flag-muted';
        var pillTxt = 'baseline';
        if (r.prev !== null) {{
          compared += 1;
          var pct = (100 * (r.val - r.prev)) / r.prev;
          var rounded = pct.toFixed(2);
          deltaTxt = (pct >= 0 ? '+' : '') + rounded + '%';
          if (Math.abs(pct) >= minPct) {{
            flagged += 1;
            pillCls = pct >= 0 ? 'flag-up' : 'flag-down';
            pillTxt = 'material_change';
          }} else {{
            pillCls = 'flag-muted';
            pillTxt = 'within_threshold';
          }}
        }}
        htmlOut += '<tr>' +
          '<td class="mono">' + r.id + '</td>' +
          '<td class="num mono">$' + r.val.toFixed(2) + '</td>' +
          '<td class="num mono">' + deltaTxt + '</td>' +
          '<td><span class="flag-pill ' + pillCls + '">' + pillTxt + '</span></td>' +
          '</tr>';
      }});
      simBody.innerHTML = htmlOut;
      if (simSummary) {{
        simSummary.textContent = flagged + ' of ' + compared + ' consecutive comparisons flagged at abs(change) >= ' + minPct + '%';
      }}
    }}
    if (slider) {{
      slider.addEventListener('input', renderSim);
      renderSim();
    }}

    var recEl = document.getElementById('snap-records');
    var rateEl = document.getElementById('snap-rate');
    var minEl = document.getElementById('snap-mins');
    var costEl = document.getElementById('snap-cost');
    var outHrs = document.getElementById('snap-out-hours');
    var outMo = document.getElementById('snap-out-monthly');
    var outYr = document.getElementById('snap-out-year1');
    var outPb = document.getElementById('snap-out-payback');

    function recalcRoi() {{
      if (!recEl || !rateEl || !minEl || !costEl) return;
      var records = Math.max(0, Number(recEl.value) || 0);
      var rate = Math.max(0, Number(rateEl.value) || 0);
      var mins = Math.max(0, Number(minEl.value) || 0);
      var cost = Math.max(0, Number(costEl.value) || 0);
      var hours = (records * mins) / 60;
      var netMonthly = (hours * rate) - cost;
      var year1 = (netMonthly * 12) - {PRICE_USD};
      outHrs.textContent = hours.toFixed(1) + ' hrs';
      outMo.textContent = (netMonthly < 0 ? '-$' : '$') + Math.round(Math.abs(netMonthly)).toLocaleString('en-US');
      outYr.textContent = (year1 < 0 ? '-$' : '$') + Math.round(Math.abs(year1)).toLocaleString('en-US');
      if (netMonthly <= 0) {{
        outPb.textContent = 'No payback';
      }} else {{
        var weeks = ({PRICE_USD} / netMonthly) * 4.33;
        outPb.textContent = weeks < 1 ? '< 1 week' : weeks.toFixed(1) + ' wks';
      }}
    }}
    [recEl, rateEl, minEl, costEl].forEach(function (el) {{
      if (el) el.addEventListener('input', recalcRoi);
    }});
    recalcRoi();
  }})();
  </script>
</body>
</html>
"""


def build_article_rich_pin_html() -> str:
    """Build owned-domain Article Rich Pin setup guide (https://listingrail.com/packs/snapchat-stories-ops-pack/guide/)."""
    pin2 = PIN_SPECS[1]
    og_img = f"{CANONICAL}{pin2['stem']}.png"
    save_url = _pin_save_button_url(pin2)
    meta_desc = (
        "Step-by-step rollout guide for the Snapchat Stories Ops Pack: run the 3-node offline n8n change-review "
        "workflow, attach your CSV reader, configure Notion alerts, and verify with story_ops.py."
    )

    jsonld_graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "Run a 3-node offline n8n story metric change-review workflow and Notion alerts board",
                "description": meta_desc,
                "url": GUIDE_CANONICAL,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "articleSection": "Social Media & Dev-Data Ops",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "image": og_img,
                "mainEntityOfPage": GUIDE_CANONICAL,
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech",
                "headline": "Snapchat Stories Ops Pack n8n Setup & CSV Schema Walkthrough",
                "description": meta_desc,
                "url": GUIDE_CANONICAL,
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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node n8n Story Metric Change-Review Guide | Snapchat Stories Ops Pack</title>
  <meta name="description" content="{html.escape(meta_desc)}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="Run a 3-node offline n8n story metric change-review workflow">
  <meta property="og:description" content="{html.escape(meta_desc)}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Social Media &amp; Dev-Data Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node n8n Story Metric Change-Review Guide">
  <meta name="twitter:description" content="{html.escape(meta_desc)}">
  <meta name="twitter:image" content="{og_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --paper: #FAFAF7;
      --surface: #FFFFFF;
      --surface-tint: #F2F1EA;
      --ink: #121316;
      --ink-muted: #454852;
      --rule: #121316;
      --rule-soft: #DFDDD2;
      --signal: #F5C400;
      --link: #8A4B00;
      --code-bg: #121316;
      --code-ink: #F2F3F5;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    body {{ background: var(--paper); color: var(--ink); font-family: var(--font-body); }}
    h1, h2 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    code {{ overflow-wrap: anywhere; font-family: var(--font-mono); }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--paper); }}
    .header-inner {{ padding-top: 12px; padding-bottom: 14px; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.2rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 22px; background: var(--ink); color: #FFFFFF;
      font-weight: 700; text-decoration: none; border: 2px solid var(--ink);
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{ background: #2B2E36; color: #FFFFFF; text-decoration: none; }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 18px; background: var(--surface); color: var(--ink);
      font-weight: 600; text-decoration: none; border: 2px solid var(--ink);
    }}
    .btn-secondary:hover {{ background: var(--surface-tint); color: var(--ink); text-decoration: none; }}

    .guide-layout {{
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.75fr);
      gap: 44px; padding: 48px 0 64px; align-items: start;
    }}
    .guide-article, .pin-aside {{ min-width: 0; max-width: 100%; }}
    .guide-article h1 {{ font-size: clamp(2rem, 3.8vw, 3.1rem); line-height: 1.05; margin: 0 0 18px; }}
    .guide-meta {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 28px; }}
    .guide-article h2 {{ font-size: 1.55rem; margin: 36px 0 12px; }}
    .guide-article p, .guide-article li {{ font-size: 1.02rem; line-height: 1.62; color: var(--ink-muted); max-width: 65ch; }}
    .guide-article pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 14px 16px;
      font-family: var(--font-mono); font-size: 0.77rem; line-height: 1.55; overflow-x: auto; margin: 16px 0;
    }}
    .pin-aside {{ background: var(--surface); border: 2px solid var(--rule); padding: 20px; }}
    .pin-aside img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; border: 1px solid var(--rule-soft); }}
    .pin-aside p {{ font-size: 0.92rem; color: var(--ink-muted); line-height: 1.5; margin: 14px 0 18px; }}
    .aside-actions {{ display: flex; flex-direction: column; gap: 10px; }}
    .site-footer {{ padding: 26px 0; border-top: 1px solid var(--rule-soft); font-size: 0.9rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 900px) {{
      .guide-layout {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .guide-layout {{ padding: 32px 0 48px; }}
    }}
  </style>
{_gtm_head_snippet()}
  <script type="application/ld+json">{jsonld_str}</script>
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../../">Listingrail Ops Packs</a>
      <nav class="top-nav" aria-label="Guide navigation">
        <a href="../">Product page</a>
        <a href="../#visual-catalog">Visual pins</a>
        <a href="../#compare">Cost comparison</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Pack ($59)</a>
      </nav>
    </div>
  </header>

  <main id="main-content" class="wrap guide-layout">
    <article class="guide-article">
      <h1>Run the 3-node n8n story change-review workflow</h1>
      <p class="guide-meta">Updated {TODAY} by Ben (benthepythondev). Offline setup walkthrough for the $59 Snapchat Stories Ops Pack (not affiliated with Snap Inc.).</p>

      <h2>1. Import snapchat-stories-ops-pack_workflow.json into n8n</h2>
      <p>Unzip <code>snapchat-stories-ops-pack.zip</code> (5.88 KB) and import <code>snapchat-stories-ops-pack_workflow.json</code> into any self-hosted or cloud n8n workspace. Click Execute on <code>Run example</code> right away: no credentials, cookies, or outbound HTTP requests are required.</p>
      <p>Node 2 (<code>Sample observations</code>) emits three dated synthetic points (<code>100</code>, <code>110</code>, <code>82</code>) and Node 3 (<code>Flag material changes</code>) evaluates consecutive deltas per <code>[id, currency]</code> series, flagging <code>+10%</code> and <code>-25.45%</code>.</p>

      <h2>2. Swap in your own CSV reader and validate on the 400-row schema</h2>
      <p>Replace <code>Sample observations</code> with a Read Binary File + Spreadsheet File (CSV) node pointing first at <code>snapchat-stories-ops-pack_sample_400.csv</code>. Every row requires five typed columns:</p>
      <pre>id,entity_name,metric_value,currency,captured_at
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,100.00,USD,2026-12-01T09:15:00Z
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,110.00,USD,2026-12-01T09:30:00Z
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,82.00,USD,2026-12-01T09:45:00Z</pre>

      <h2>3. Tune minimumPercent and guard against conflicting timestamps</h2>
      <p>Open <code>Flag material changes</code> and set <code>const minimumPercent = 10;</code> to your reporting threshold (for example <code>15</code> or <code>20</code>). A single observation has no prior comparison, and duplicate timestamps with conflicting values throw an explicit error so corrupt snapshots never reach your alerts view.</p>

      <h2>4. Stand up the Notion Master Dashboard and free MIT CLI checks</h2>
      <p>Use <code>NOTION_TEMPLATE.md</code> to create three views over one database: Table (full log), Pipeline (analyst review state), and Alerts (filtered to flagged rows). For CI or local CSV pre-checks, run the free MIT starter CLI (<a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">snapchat-stories-ops-pack-starter</a>):</p>
      <pre>python3 story_ops.py review examples/story_metrics.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md</pre>

      <h2>5. Model analyst payback with snapchat-stories-ops-pack_calculator.csv</h2>
      <p>Open <code>snapchat-stories-ops-pack_calculator.csv</code> with formula evaluation enabled in Excel or Google Sheets. Replace cells <code>C2</code> through <code>C5</code> with your monthly record count, hourly analyst rate, measured minutes saved per record, and ongoing monthly tool cost. At 600 records, $65/hr, 1 minute saved per record, and $50 monthly cost, the model yields $600 net monthly savings.</p>
    </article>

    <aside class="pin-aside" aria-label="Article Rich Pin visual">
      <picture>
        <source srcset="../{html.escape(pin2['stem'])}.webp" type="image/webp">
        <img src="../{html.escape(pin2['stem'])}.png" alt="{html.escape(pin2['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" loading="eager" fetchpriority="high">
      </picture>
      <p>Article Rich Pin 2:3 blueprint showing the 3-node offline n8n change-review pipeline, Notion views, and MIT CLI companion.</p>
      <div class="aside-actions">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy on Gumroad ($59)</a>
        <a class="btn-secondary" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save Blueprint to Pinterest</a>
        <a class="btn-secondary" href="../">Back to Product Page</a>
      </div>
    </aside>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <span>Listingrail Ops Packs by benthepythondev. <a href="../">Product page</a> | <a href="../../{SLUG}.md">Markdown twin</a> | <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">MIT CLI</a> | <a href="mailto:benthepythondev0@gmail.com">Support</a>. Not affiliated with Snap Inc.</span>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    """Build clean AEO Markdown twin at packs/snapchat-stories-ops-pack.md."""
    checkout_attr = f"{GUMROAD_URL}?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles"
    lines = [
        f"# {PRODUCT_NAME}",
        "",
        f"> One-time ${PRICE_USD} offline change-review workflow kit ({ZIP_SIZE} instant ZIP via Gumroad Merchant of Record) with a 3-node runnable n8n JSON, 400-row 5-column synthetic CSV (134 series), Notion 3-view Master Dashboard blueprint, formula-enabled ROI CSV, and 5-step setup playbook. Not affiliated with Snap Inc.",
        "",
        f"- Owned-domain Product Rich Pin page: {CANONICAL}",
        f"- Article Rich Pin setup guide: {GUIDE_CANONICAL}",
        f"- Direct Gumroad checkout: {checkout_attr}",
        f"- Canonical Gumroad URL: {GUMROAD_URL}",
        f"- Free MIT CLI & local API starter: {STARTER_REPO_URL}",
        f"- Public Postman workspace: {POSTMAN_URL}",
        f"- Optional standalone collector (Apify actor): {APIFY_ACTOR_URL}",
        f"- Pinterest Catalog CSV: {CANONICAL}pinterest-catalog.csv",
        f"- Pinterest Catalog XML (RSS 2.0): {CANONICAL}catalog.xml",
        f"- Pinterest Catalog JSON manifest: {CANONICAL}pinterest-catalog.json",
        f"- Verified: {TODAY}",
        "",
        f"## Exact files inside snapchat-stories-ops-pack.zip ({ZIP_SIZE}, {ZIP_BYTES} bytes)",
        "",
    ]
    for title, spec, detail in DELIVERABLES:
        lines.append(f"- **{title}** ({spec}): {detail}")

    lines += [
        "",
        "## Sample CSV preview (snapchat-stories-ops-pack_sample_400.csv)",
        "",
        "| id | entity_name | metric_value | currency | captured_at |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for r in SAMPLE_CSV_ROWS[:6]:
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
        f"## Year-1 cost comparison (verified {TODAY})",
        "",
        "| Option | Listed Price | Year-1 Total | Model | Tradeoff |",
        "| --- | --- | --- | --- | --- |",
    ]
    for tool, listed, yr1, model, _best, tradeoff in COMPETITORS:
        lines.append(f"| {tool} | {listed} | {yr1} | {model} | {tradeoff} |")

    lines += [
        "",
        "## Scope boundaries and prerequisites",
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
            "product_type": "Digital Downloads > Social Media & Dev-Data Ops > n8n Templates",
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
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} (${PRICE_USD} one-time)."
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
        print(
            f"[DRY-RUN] Would render {len(PIN_SPECS)} 2:3 pins "
            f"({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG + {WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)"
        )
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
