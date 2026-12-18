#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Threads User Posts Ops Pack
($59 one-time, Gumroad /l/fcdxen).

Generates under packs/threads-user-posts-ops-pack/:
  - index.html                                    (Owned-domain Product Rich Pin landing page)
  - guide/index.html                              (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                       (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                         (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                   (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                        (Structured catalog manifest + SHA256 + dHashes)
  - pin-threads-change-spine-2x3.png/.webp        (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-threads-n8n-flow-2x3.png/.webp
  - pin-threads-year1-cost-2x3.png/.webp
And Markdown twin:
  - packs/threads-user-posts-ops-pack.md

Usage:
  python3 scripts/build_threads_user_posts_pinterest_assets.py --dry-run
  python3 scripts/build_threads_user_posts_pinterest_assets.py --write
  python3 scripts/build_threads_user_posts_pinterest_assets.py --verify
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
SLUG = "threads-user-posts-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
STARTER_REPO_URL = "https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter"
POSTMAN_WORKSPACE_URL = "https://www.postman.com/benthepythondev0/threads-user-posts-ops-pack-starter/overview"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/threads-user-posts-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/fcdxen"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-18"
PUBLISHED_ISO = "2026-12-18T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = "Threads User Posts Ops Pack"
PRICE_USD = 59
PRICE_STR = "59.00"
ZIP_SIZE = "5.91 KB"
CSV_ROWS = 400
CSV_COLS = 5
CSV_SERIES = 134
CSV_FLAGS_AT_10 = 266
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing Gumroad cover and all 30 sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "gumroad-threads-cover": "417915337a7a7a19",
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
    "ecom-pricing-pin-01": "991e65acaaa0a6ba",
    "ecom-pricing-pin-02": "52900923094c3543",
    "ecom-pricing-pin-03": "948474724fda66e2",
    "wholesaler-ops-pin-01": "92b0a4ea48888086",
    "wholesaler-ops-pin-02": "6b1f4e4f4f4b2d79",
    "wholesaler-ops-pin-03": "696f82929898b606",
    "snapchat-stories-pin-01": "8682b89d919a1a83",
    "snapchat-stories-pin-02": "616d715977638c29",
    "snapchat-stories-pin-03": "86a28784849a9a03",
    "tech-stack-pin-01": "5567f2964b96b459",
    "tech-stack-pin-02": "737f1d0d1f4b4b24",
    "tech-stack-pin-03": "998a8282305b6766",
    "yahoo-finance-pin-01": "4659455ddcdc0d05",
    "yahoo-finance-pin-02": "8cb282a4a090c984",
    "yahoo-finance-pin-03": "59194c78796565cc",
}

SAMPLE_CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]

# 12-row synthetic 4-series schema mirror matching threads-user-posts-ops-pack_sample_400.csv
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "threads-user-posts-ops-pack-0001", "entity_name": "Synthetic Threads Post Series 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "threads-user-posts-ops-pack-0001", "entity_name": "Synthetic Threads Post Series 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "threads-user-posts-ops-pack-0001", "entity_name": "Synthetic Threads Post Series 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "threads-user-posts-ops-pack-0002", "entity_name": "Synthetic Threads Post Series 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "threads-user-posts-ops-pack-0002", "entity_name": "Synthetic Threads Post Series 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "threads-user-posts-ops-pack-0002", "entity_name": "Synthetic Threads Post Series 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "threads-user-posts-ops-pack-0003", "entity_name": "Synthetic Threads Post Series 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "threads-user-posts-ops-pack-0003", "entity_name": "Synthetic Threads Post Series 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "threads-user-posts-ops-pack-0003", "entity_name": "Synthetic Threads Post Series 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
    {"id": "threads-user-posts-ops-pack-0004", "entity_name": "Synthetic Threads Post Series 4", "metric_value": "400.00", "currency": "USD", "captured_at": "2026-12-01T11:30:00Z"},
    {"id": "threads-user-posts-ops-pack-0004", "entity_name": "Synthetic Threads Post Series 4", "metric_value": "440.00", "currency": "USD", "captured_at": "2026-12-01T11:45:00Z"},
    {"id": "threads-user-posts-ops-pack-0004", "entity_name": "Synthetic Threads Post Series 4", "metric_value": "328.00", "currency": "USD", "captured_at": "2026-12-01T12:00:00Z"},
]

# Formula rows matching threads-user-posts-ops-pack_calculator.csv
CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "600", "Expected post metric rows reviewed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended Dev & Data ops hourly cost"),
    ("Inputs", "minutes_saved_per_record", "1", "Measured minutes saved per reviewed observation"),
    ("Inputs", "monthly_cost_usd", "50", "Ongoing hosting, runner, or review tool spend"),
    ("Model", "hours_saved_per_month", "=C2*C4/60", "Records times minutes divided by 60"),
    ("Summary", "net_monthly_savings_usd", "=C6*C3-C5", "Labor savings less ongoing monthly cost"),
]

# 3-node offline n8n workflow JSON structure matching threads-user-posts-ops-pack_workflow.json
WORKFLOW_JSON_TEXT = json.dumps(
    {
        "name": "Threads User Posts Ops Pack - Review changes",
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
                    "jsCode": (
                        "return [100, 110, 82].map((metric_value, i) => ({json: {"
                        "id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', "
                        "currency: 'USD', metric_value, "
                        "captured_at: '2026-12-0' + (i+1) + 'T09:00:00Z'}}));"
                    ),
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
                    "jsCode": (
                        "const minimumPercent = 10;\n"
                        "const series = new Map();\n"
                        "for (const {json: row} of $input.all()) {\n"
                        "  const value = Number(row.metric_value);\n"
                        "  const time = Date.parse(row.captured_at);\n"
                        "  if (!String(row.id || '').trim() || !row.currency || !Number.isFinite(time) ||\n"
                        "      !Number.isFinite(value) || value <= 0) throw new Error('Check id, currency, captured_at and positive metric_value');\n"
                        "  const key = JSON.stringify([row.id, row.currency]);\n"
                        "  if (!series.has(key)) series.set(key, new Map());\n"
                        "  const points = series.get(key);\n"
                        "  if (points.has(time) && points.get(time).value !== value) throw new Error('Conflicting observations at one time');\n"
                        "  points.set(time, {value, row});\n"
                        "}\n"
                        "const results = [];\n"
                        "for (const points of series.values()) {\n"
                        "  const sorted = [...points].sort((a,b) => a[0] - b[0]);\n"
                        "  for (let i=1; i<sorted.length; i++) {\n"
                        "    const previous = sorted[i-1][1].value;\n"
                        "    const {value, row} = sorted[i][1];\n"
                        "    const change = 100 * (value - previous) / previous;\n"
                        "    if (Math.abs(change) >= minimumPercent) results.push({json: {...row, previous, change_percent: +change.toFixed(2)}});\n"
                        "  }\n"
                        "}\n"
                        "return results;"
                    ),
                },
            },
        ],
        "connections": {
            "Run example": {"main": [[{"node": "Sample observations", "type": "main", "index": 0}]]},
            "Sample observations": {"main": [[{"node": "Flag material changes", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
        "meta": {"instanceId": "factory-core-threads-user-posts-ops-pack"},
    },
    indent=2,
)

NOTION_BLUEPRINT_TEXT = """# Threads User Posts Ops Pack - Notion Workspace Blueprint

## Threads User Posts Ops Pack - Master Dashboard
- View: Table (all imported 5-column observations sorted by captured_at)
- View: Pipeline (triage status: New -> Reviewing -> Confirmed -> Archived)
- View: Alerts (filtered where abs(change_percent) >= 10%)"""

PLAYBOOK_TEXT = """# Threads User Posts Ops Pack - Setup Playbook

1. Unzip the 5.91 KB Gumroad archive locally.
2. Open your n8n workspace and import threads-user-posts-ops-pack_workflow.json.
3. Click Test workflow on Run example (no API keys or Meta credentials required).
   Confirm Node 3 outputs two material flags: +10.00% (100 -> 110) and -25.45% (110 -> 82).
4. Load threads-user-posts-ops-pack_sample_400.csv (400 synthetic observations) to validate
   CSV parsing, chronological sorting, and same-timestamp conflict guards.
5. Open threads-user-posts-ops-pack_calculator.csv in Excel or Google Sheets and replace
   monthly_records, hourly_analyst_rate_usd, minutes_saved_per_record, and monthly_cost_usd
   with your own team figures.
6. Swap Node 2 for your own Threads CSV export or scheduled feed when moving to production."""

# Verified Dec 18, 2026 live pricing from sproutsocial.com/pricing/ and brand24.com/pricing/
COMPETITORS: list[dict[str, str]] = [
    {
        "tool": "Threads User Posts Ops Pack",
        "billing": "$59 one-time ZIP",
        "year1": "$59",
        "limits": "Offline 3-node n8n JSON, 400-row 5-col CSV, Notion views, ROI sheet; bring your own export or collector",
    },
    {
        "tool": "Brand24 Individual",
        "billing": "$199/mo billed annually",
        "year1": "$2,388",
        "limits": "3 keywords, 2K mentions/mo, 1 user, 12h update cadence (verified Dec 18, 2026 at brand24.com/pricing/)",
    },
    {
        "tool": "Sprout Social Standard",
        "billing": "$199/seat/mo billed annually",
        "year1": "$2,388",
        "limits": "5 social profiles, 1 seat; no API or spike alerts (verified Dec 18, 2026 at sproutsocial.com/pricing/)",
    },
    {
        "tool": "Sprout Social Professional",
        "billing": "$299/seat/mo billed annually",
        "year1": "$3,588",
        "limits": "Unlimited profiles, competitor insights; still per-seat annual contract",
    },
    {
        "tool": "Brand24 Pro / Sprout Advanced",
        "billing": "$399/mo billed annually",
        "year1": "$4,788",
        "limits": "Brand24 Pro (12 keywords, 40K mentions) or Sprout Advanced ($399/seat with Sprout API + Spike Alerts)",
    },
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "threads-posts-ops-pin-01-change-spine",
        "stem": "pin-threads-change-spine-2x3",
        "rich_pin_type": "product",
        "title": "Threads User Posts Ops Pack ($59 Once): n8n Change Spine & 400-Row CSV",
        "pinTitle": "Threads User Posts Ops Pack ($59): n8n JSON & 400-Row CSV",
        "description": (
            "Offline manual change-review kit for Dev and Data teams tracking Threads post metrics: "
            "importable 3-node n8n JSON workflow (flags +10% and -25.45% with zero credentials), "
            "400-row 5-column synthetic CSV, Notion 3-view blueprint, ROI calculator CSV, and setup playbook. "
            "$59 one-time ZIP on Gumroad."
        ),
        "alt": (
            "Vertical 2:3 editorial spec poster for the Threads User Posts Ops Pack displaying the "
            "vertical post metric change spine (+10.00% and -25.45% flags), 5 ZIP files, and $59 price"
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_change_spine",
        "custom_label_0": "threads_posts_ops",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "threads-posts-ops-pin-02-n8n-flow",
        "stem": "pin-threads-n8n-flow-2x3",
        "rich_pin_type": "article",
        "title": "3-Node Offline n8n Threads Post Metric Pipeline & threads_ops.py CLI Guide",
        "pinTitle": "3-Node Offline n8n Threads Pipeline & threads_ops.py CLI Guide",
        "description": (
            "Step-by-step setup guide: import the 3-node n8n workflow, verify +10.00% and -25.45% "
            "change flags offline with zero API keys, enforce same-timestamp conflict guards, wire Notion "
            "Table/Pipeline/Alerts views, and pair with the free MIT threads_ops.py CLI and Postman collection."
        ),
        "alt": (
            "Vertical 2:3 dark architectural schematic of the 3-node offline n8n pipeline from Run example "
            "through Sample observations to Flag material changes with conflict guard and MIT CLI tools"
        ),
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_n8n_flow",
        "custom_label_0": "n8n_setup_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "threads-posts-ops-pin-03-year1-cost",
        "stem": "pin-threads-year1-cost-2x3",
        "rich_pin_type": "product",
        "title": "Threads Monitoring Spend: $59 One-Time Kit vs $2,388-$4,788/Yr SaaS",
        "pinTitle": "Threads Ops Cost: $59 Once vs $2,388-$4,788/Yr Social Suites",
        "description": (
            "Verified Dec 18, 2026 Year-1 software spend comparison: $59 one-time Threads User Posts Ops Pack "
            "versus annual social monitoring suites (Brand24 Individual $2,388/yr, Sprout Social Standard $2,388/yr, "
            "Sprout Professional $3,588/yr, Brand24 Pro / Sprout Advanced $4,788/yr) with 2.95-day payback math."
        ),
        "alt": (
            "Vertical 2:3 Year-1 cost benchmark chart comparing the $59 one-time Threads User Posts Ops Pack "
            "against Brand24 and Sprout Social annual subscription plans with ROI formula breakdown"
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_threads_year1_cost#compare",
        "custom_label_0": "year1_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]


def dhash(image_path: Path) -> str:
    """Compute 64-bit horizontal gradient dHash as 16-char lowercase hex."""
    with Image.open(image_path) as im:
        g = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = []
    for y in range(8):
        for x in range(8):
            bits.append("1" if px[y * 9 + x] > px[y * 9 + x + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_sample_csv_text() -> str:
    lines = [",".join(SAMPLE_CSV_HEADERS)]
    for row in SAMPLE_CSV_ROWS:
        lines.append(",".join(row[h] for h in SAMPLE_CSV_HEADERS))
    return "\n".join(lines) + "\n"


def compute_sample_flags(minimum_percent: float = 10.0) -> list[dict[str, Any]]:
    """Mirror Node 3 (Flag material changes) deterministic math on SAMPLE_CSV_ROWS."""
    series: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for row in SAMPLE_CSV_ROWS:
        val = float(row["metric_value"])
        if not row["id"].strip() or not row["currency"].strip() or val <= 0:
            raise ValueError("Check id, currency, captured_at and positive metric_value")
        key = (row["id"], row["currency"])
        pts = series.setdefault(key, {})
        ts = row["captured_at"]
        if ts in pts and pts[ts]["value"] != val:
            raise ValueError("Conflicting observations at one time")
        pts[ts] = {"value": val, "row": row}

    out: list[dict[str, Any]] = []
    for pts in series.values():
        ordered = sorted(pts.items(), key=lambda kv: kv[0])
        for i in range(1, len(ordered)):
            prev_val = ordered[i - 1][1]["value"]
            cur = ordered[i][1]
            pct = 100.0 * (cur["value"] - prev_val) / prev_val
            if abs(pct) >= minimum_percent:
                out.append(
                    {
                        **cur["row"],
                        "previous": prev_val,
                        "change_percent": round(pct, 2),
                    }
                )
    return out


def compute_playbook_roi(
    monthly_records: float = 600.0,
    hourly_rate: float = 65.0,
    minutes_saved: float = 1.0,
    monthly_cost: float = 50.0,
    pack_price: float = float(PRICE_USD),
) -> dict[str, float]:
    """Mirror threads-user-posts-ops-pack_calculator.csv and threads_ops.py payback."""
    hours_saved = round((monthly_records * minutes_saved) / 60.0, 2)
    labor_savings = round(hours_saved * hourly_rate, 2)
    net_monthly = round(labor_savings - monthly_cost, 2)
    payback_days = round((pack_price / net_monthly) * 30.0, 2) if net_monthly > 0 else 0.0
    year1_net = round((net_monthly * 12.0) - pack_price, 2)
    return {
        "hours_saved_per_month": hours_saved,
        "labor_savings_per_month_usd": labor_savings,
        "net_monthly_savings_usd": net_monthly,
        "payback_days": payback_days,
        "year1_net_after_pack_usd": year1_net,
    }


def _pinterest_save_url(pin: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _font_links() -> str:
    return (
        '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Archivo:wght@600;700;800&family=IBM+Plex+Mono:wght@400;500;600;700&'
        'family=Source+Sans+3:wght@400;500;600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Crisp white newsprint + deep cobalt vertical Thread-Spine Spec Sheet."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #FFFFFF; color: #11161F;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
    }}
    .top-bar {{
      background: #174BE6; color: #FFFFFF;
      padding: 40px 76px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    .brand {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 32px;
      letter-spacing: -0.02em;
    }}
    .price-pill {{
      background: #FFFFFF; color: #11161F;
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 36px;
      padding: 12px 28px;
    }}
    .canvas {{
      flex: 1; padding: 62px 76px 52px;
      display: flex; flex-direction: column; justify-content: space-between;
    }}
    h1 {{
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 86px; line-height: 0.98; letter-spacing: -0.035em;
      color: #11161F; max-width: 17ch;
    }}
    .lead {{
      margin-top: 24px; font-size: 32px; line-height: 1.38; color: #3E4858;
      max-width: 38ch; font-weight: 500;
    }}
    .thread-log {{
      margin-top: 44px; background: #F3F5F8; padding: 40px 44px;
    }}
    .log-title {{
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 27px;
      color: #11161F; margin-bottom: 28px;
      display: flex; justify-content: space-between; align-items: baseline;
    }}
    .log-title span {{
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #174BE6;
    }}
    .spine-rows {{
      position: relative; padding-left: 64px;
      display: flex; flex-direction: column; gap: 22px;
    }}
    .spine-rows::before {{
      content: ""; position: absolute; left: 20px; top: 34px; bottom: 34px;
      width: 5px; background: #11161F;
    }}
    .event-row {{
      position: relative; background: #FFFFFF;
      display: grid; grid-template-columns: 230px 1fr 180px 180px;
      align-items: center; gap: 18px;
      padding: 26px 28px;
      font-size: 24px;
    }}
    .event-row::before {{
      content: ""; position: absolute; left: -60px; top: 50%; transform: translateY(-50%);
      width: 34px; height: 34px; border-radius: 50%;
      background: #FFFFFF; border: 5px solid #11161F; z-index: 2;
    }}
    .event-row.is-up::before {{ background: #0B6E4F; border-color: #0B6E4F; }}
    .event-row.is-down::before {{ background: #B42318; border-color: #B42318; }}
    .mono {{ font-family: 'IBM Plex Mono', monospace; font-variant-numeric: tabular-nums; }}
    .ts {{ color: #3E4858; font-size: 20px; }}
    .val {{ font-weight: 700; font-size: 32px; text-align: right; color: #11161F; }}
    .delta {{
      text-align: center; font-weight: 700; font-size: 23px;
      padding: 10px 14px; color: #FFFFFF;
    }}
    .delta.base {{ background: #3E4858; }}
    .delta.up {{ background: #0B6E4F; }}
    .delta.down {{ background: #B42318; }}
    .manifest {{
      margin-top: 40px;
      display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
    }}
    .file-block {{
      background: #0E131B; color: #FFFFFF; padding: 32px 34px;
    }}
    .file-block.light {{
      background: #F3F5F8; color: #11161F;
    }}
    .file-name {{
      font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 600;
      margin-bottom: 10px;
    }}
    .file-block.light .file-name {{ color: #174BE6; }}
    .file-desc {{ font-size: 24px; line-height: 1.38; opacity: 0.92; }}
    .trust-strip {{
      margin-top: 34px; padding: 26px 32px;
      background: #EDF3FF; color: #11161F;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 24px;
    }}
    .trust-strip span {{ color: #174BE6; font-family: 'IBM Plex Mono', monospace; font-size: 21px; }}
    .footer {{
      background: #0E131B; color: #FFFFFF;
      padding: 36px 76px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    .foot-url {{
      font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 600;
    }}
    .foot-note {{ font-size: 23px; color: #9DB8FF; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="top-bar">
    <div class="brand">Listingrail Packs / Threads User Posts Ops Pack</div>
    <div class="price-pill">$59 ONCE</div>
  </div>
  <div class="canvas">
    <div>
      <h1>Threads post metric swings, reviewed offline.</h1>
      <p class="lead">
        Import one 3-node n8n workflow, test 400 synthetic observations with zero API credentials,
        and map material changes into Notion for a one-time $59 ZIP download.
      </p>

      <div class="thread-log">
        <div class="log-title">
          Verified Threads metric spine (threads-demo-1)
          <span>minimumPercent &gt;= 10%</span>
        </div>
        <div class="spine-rows">
          <div class="event-row">
            <div class="mono ts">2026-12-01 09:00Z</div>
            <div>Baseline observation captured</div>
            <div class="mono val">100.00</div>
            <div class="mono delta base">BASELINE</div>
          </div>
          <div class="event-row is-up">
            <div class="mono ts">2026-12-02 09:00Z</div>
            <div>Material upward swing flagged</div>
            <div class="mono val">110.00</div>
            <div class="mono delta up">+10.00%</div>
          </div>
          <div class="event-row is-down">
            <div class="mono ts">2026-12-03 09:00Z</div>
            <div>Material drop flagged to Alerts</div>
            <div class="mono val">82.00</div>
            <div class="mono delta down">-25.45%</div>
          </div>
        </div>
      </div>

      <div class="manifest">
        <div class="file-block">
          <div class="file-name">_workflow.json (3 nodes)</div>
          <div class="file-desc">Offline n8n change detector with strict timestamp conflict guard.</div>
        </div>
        <div class="file-block light">
          <div class="file-name">_sample_400.csv (5 cols)</div>
          <div class="file-desc">400 synthetic rows across id, entity_name, metric_value, currency, captured_at.</div>
        </div>
        <div class="file-block light">
          <div class="file-name">NOTION_TEMPLATE.md</div>
          <div class="file-desc">Table, Pipeline, and Alerts views ready for manual triage.</div>
        </div>
        <div class="file-block">
          <div class="file-name">_calculator.csv + PLAYBOOK</div>
          <div class="file-desc">Live C6/C7 savings sheet (5.91 KB ZIP, 60-day guarantee).</div>
        </div>
      </div>
    </div>

    <div class="trust-strip">
      <div>Zero Meta API credentials required | Instant Gumroad ZIP</div>
      <span>60-DAY GUARANTEE</span>
    </div>
  </div>
  <div class="footer">
    <div class="foot-url">listingrail.com/packs/threads-user-posts-ops-pack/</div>
    <div class="foot-note">Free 12-row CSV + MIT CLI included</div>
  </div>
</body>
</html>
"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): Deep carbon-slate technical 3-node n8n + MIT CLI architecture poster."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #0E131B; color: #F5F7FA;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
      padding: 72px 80px;
    }}
    .head-row {{
      display: flex; justify-content: space-between; align-items: baseline;
      padding-bottom: 32px; border-bottom: 3px solid #243044;
    }}
    .head-title {{
      font-family: 'Archivo', sans-serif; font-weight: 700; font-size: 28px; color: #9DB8FF;
    }}
    .head-right {{
      font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: #C5D0E0;
    }}
    h1 {{
      margin-top: 42px;
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 74px; line-height: 1.02; letter-spacing: -0.03em;
      color: #FFFFFF; max-width: 22ch;
    }}
    .sub {{
      margin-top: 20px; font-size: 29px; line-height: 1.4; color: #C5D0E0;
      max-width: 42ch;
    }}
    .pipeline {{
      margin-top: 46px; display: flex; flex-direction: column; gap: 22px;
    }}
    .node {{
      background: #172030; padding: 34px 40px;
      display: grid; grid-template-columns: 110px 1fr; gap: 28px; align-items: start;
    }}
    .node.focus {{
      background: #174BE6; color: #FFFFFF;
    }}
    .node-num {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 56px;
      line-height: 1; color: #7EA5FF;
    }}
    .node.focus .node-num {{ color: #FFFFFF; }}
    .node h2 {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 34px;
      margin-bottom: 10px; color: #FFFFFF;
    }}
    .node p {{ font-size: 24px; line-height: 1.4; color: #D7E0EE; }}
    .node.focus p {{ color: #FFFFFF; }}
    .code-strip {{
      margin-top: 16px; background: #0A0E14; padding: 16px 22px;
      font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #9DB8FF;
    }}
    .connector {{
      margin-left: 52px; width: 4px; height: 24px; background: #4C7AF7;
    }}
    .bottom-grid {{
      margin-top: 42px; display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
    }}
    .comp-box {{
      background: #151C28; padding: 34px 36px;
    }}
    .comp-box h3 {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 28px;
      color: #FFFFFF; margin-bottom: 12px;
    }}
    .comp-box p {{
      font-size: 23px; line-height: 1.42; color: #C5D0E0;
    }}
    .comp-box code {{
      display: block; margin-top: 16px;
      font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #7EA5FF;
    }}
    .verify-bar {{
      margin-top: 32px; background: #1B2538; padding: 26px 34px;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 21px; color: #FFFFFF;
    }}
    .verify-bar span {{ color: #7EA5FF; }}
    .foot {{
      margin-top: auto; padding-top: 32px; border-top: 3px solid #243044;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9DB8FF;
    }}
  </style>
</head>
<body>
  <div class="head-row">
    <div class="head-title">Offline n8n Setup Blueprint</div>
    <div class="head-right">Zero API Keys Needed</div>
  </div>

  <h1>3-node Threads post change-review pipeline.</h1>
  <p class="sub">
    Deterministic JavaScript change detection inside n8n plus the free MIT Python CLI companion.
  </p>

  <div class="pipeline">
    <div class="node">
      <div class="node-num">N1</div>
      <div>
        <h2>Run example (Manual Trigger)</h2>
        <p>Triggers the local test run on demand before swapping to a Schedule Trigger for daily or weekly exports.</p>
      </div>
    </div>
    <div class="connector"></div>
    <div class="node">
      <div class="node-num">N2</div>
      <div>
        <h2>Sample observations (5-Col Schema)</h2>
        <p>Emits id, entity_name, metric_value, currency, and ISO-8601 captured_at rows (100, 110, 82) offline.</p>
        <div class="code-strip">threads-demo-1 | USD | 100.00 -&gt; 110.00 -&gt; 82.00</div>
      </div>
    </div>
    <div class="connector"></div>
    <div class="node focus">
      <div class="node-num">N3</div>
      <div>
        <h2>Flag material changes (&gt;= 10% + Conflict Guard)</h2>
        <p>Groups by [id, currency], sorts by timestamp, throws on conflicting values at one timestamp, and outputs +10.00% and -25.45% flags.</p>
      </div>
    </div>
  </div>

  <div class="bottom-grid">
    <div class="comp-box">
      <h3>Notion 3-View Triage</h3>
      <p>Map flagged rows straight into Table, Pipeline, and Alerts views defined in NOTION_TEMPLATE.md.</p>
      <code>Table / Pipeline / Alerts</code>
    </div>
    <div class="comp-box">
      <h3>Free MIT CLI Companion</h3>
      <p>Audit raw post exports, compute engagement rate, and serve a local read-only JSON API.</p>
      <code>python3 threads_ops.py audit</code>
    </div>
  </div>

  <div class="verify-bar">
    <div>Import JSON -&gt; Click Test workflow -&gt; Verify +10.00% &amp; -25.45%</div>
    <span>OFFLINE DRY RUN</span>
  </div>

  <div class="foot">
    <span>listingrail.com/packs/threads-user-posts-ops-pack/guide/</span>
    <span>$59 one-time ZIP</span>
  </div>
</body>
</html>
"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): Split High-Contrast Year-1 Software Cost Benchmark Poster."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
{_font_links()}
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      width: 1400px; height: 2100px; overflow: hidden;
      background: #F3F5F8; color: #11161F;
      font-family: 'Source Sans 3', system-ui, sans-serif;
      display: flex; flex-direction: column;
    }}
    .hero-slab {{
      background: #11161F; color: #FFFFFF;
      padding: 68px 80px 64px;
    }}
    .slab-meta {{
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9DB8FF;
      margin-bottom: 24px;
    }}
    h1 {{
      font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 76px; line-height: 1.0; letter-spacing: -0.035em;
      max-width: 22ch;
    }}
    .big-compare {{
      margin-top: 34px; display: flex; gap: 48px; align-items: baseline;
    }}
    .ours-num {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 108px;
      color: #7EA5FF; line-height: 1;
    }}
    .vs-text {{
      font-size: 32px; color: #D7E0EE; max-width: 24ch; line-height: 1.3;
    }}
    .chart-wrap {{
      padding: 64px 80px 44px; flex: 1;
      display: flex; flex-direction: column; justify-content: space-between;
    }}
    .chart-title {{
      font-family: 'Archivo', sans-serif; font-weight: 800; font-size: 34px;
      margin-bottom: 34px; color: #11161F;
    }}
    .bar-list {{ display: flex; flex-direction: column; gap: 30px; }}
    .bar-item {{ display: flex; flex-direction: column; gap: 10px; }}
    .bar-top {{
      display: flex; justify-content: space-between; align-items: baseline;
      font-size: 27px; font-weight: 700;
    }}
    .bar-sub {{ font-size: 21px; color: #3E4858; font-weight: 500; }}
    .bar-price {{
      font-family: 'IBM Plex Mono', monospace; font-weight: 700; font-size: 30px;
      font-variant-numeric: tabular-nums;
    }}
    .track {{
      width: 100%; height: 42px; background: #DCE3EE; position: relative;
    }}
    .fill {{ height: 100%; background: #3E4858; }}
    .fill.ours {{ background: #174BE6; min-width: 28px; }}
    .fill.high {{ background: #11161F; }}
    .roi-band {{
      margin-top: 44px; background: #FFFFFF; padding: 40px 44px;
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px;
    }}
    .roi-metric strong {{
      display: block; font-family: 'Archivo', sans-serif; font-weight: 800;
      font-size: 54px; color: #174BE6; line-height: 1.05;
    }}
    .roi-metric span {{
      display: block; margin-top: 10px; font-size: 22px; color: #3E4858; line-height: 1.3;
    }}
    .foot {{
      background: #174BE6; color: #FFFFFF;
      padding: 36px 80px;
      display: flex; justify-content: space-between; align-items: center;
      font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600;
    }}
  </style>
</head>
<body>
  <div class="hero-slab">
    <div class="slab-meta">Verified Dec 18, 2026 Annual Software Spend Benchmark</div>
    <h1>$59 once vs $2,388 to $4,788/yr social suites.</h1>
    <div class="big-compare">
      <div class="ours-num">$59</div>
      <div class="vs-text">One-time Threads User Posts Ops Pack ZIP on Gumroad. No per-seat renewal.</div>
    </div>
  </div>

  <div class="chart-wrap">
    <div>
      <div class="chart-title">Year-1 cash spend comparison (USD)</div>
      <div class="bar-list">
        <div class="bar-item">
          <div class="bar-top">
            <span>Threads User Posts Ops Pack <span class="bar-sub">(one-time ZIP, self-owned n8n + CSV)</span></span>
            <span class="bar-price" style="color:#174BE6;">$59</span>
          </div>
          <div class="track"><div class="fill ours" style="width: 2.4%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Brand24 Individual <span class="bar-sub">($199/mo billed annually, 3 keywords)</span></span>
            <span class="bar-price">$2,388/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 50%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Sprout Social Standard <span class="bar-sub">($199/seat/mo billed annually, 5 profiles)</span></span>
            <span class="bar-price">$2,388/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 50%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Sprout Social Professional <span class="bar-sub">($299/seat/mo billed annually)</span></span>
            <span class="bar-price">$3,588/yr</span>
          </div>
          <div class="track"><div class="fill" style="width: 75%;"></div></div>
        </div>

        <div class="bar-item">
          <div class="bar-top">
            <span>Brand24 Pro / Sprout Advanced <span class="bar-sub">($399/mo billed annually)</span></span>
            <span class="bar-price">$4,788/yr</span>
          </div>
          <div class="track"><div class="fill high" style="width: 100%;"></div></div>
        </div>
      </div>
    </div>

    <div class="roi-band">
      <div class="roi-metric">
        <strong>10.0 hrs</strong>
        <span>Monthly hours saved at 600 rows x 1 min/row (C6 = C2*C4/60)</span>
      </div>
      <div class="roi-metric">
        <strong>2.95 days</strong>
        <span>Model payback period at $65/hr rate and $50/mo tool spend</span>
      </div>
      <div class="roi-metric">
        <strong>$7,141</strong>
        <span>Modeled Year-1 net savings after the $59 one-time ZIP</span>
      </div>
    </div>
  </div>

  <div class="foot">
    <span>listingrail.com/packs/threads-user-posts-ops-pack/#compare</span>
    <span>60-day money-back guarantee</span>
  </div>
</body>
</html>
"""


def _render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 1400x2100 PNGs via headless Chromium and encode 1000x1500 WebPs."""
    posters = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }
    render_script = """
const fs = require('fs');
const path = require('path');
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
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "description": (
                    "Offline manual change-review kit for Dev and Data teams tracking Threads user post metrics: "
                    "importable 3-node n8n workflow JSON, 400-row 5-column synthetic CSV dataset, Notion 3-view "
                    "Master Dashboard blueprint, editable ROI spreadsheet calculator, and setup playbook."
                ),
                "brand": {"@type": "Brand", "name": BRAND},
                "category": "Software > Business & Productivity Software",
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": f"{PRODUCT_NAME} (n8n JSON + MIT threads_ops.py CLI)",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Cross-platform (n8n, Python 3.9+, Excel, Google Sheets, Notion)",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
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
                "headline": "Threads User Posts Ops Pack: Offline 3-Node n8n Change-Review Kit and 400-Row CSV Schema",
                "description": (
                    "Technical reference, live 3-node n8n change simulator, ungated 12-row CSV mirror, and "
                    "verified Year-1 cost comparison for the $59 Threads User Posts Ops Pack."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "FAQPage",
                "@id": f"{CANONICAL}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "Does the Threads User Posts Ops Pack scrape live Threads accounts or require Meta credentials?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "No. The $59 ZIP is an offline manual change-review kit for Dev and Data teams. "
                                "Its 3-node n8n workflow and 400-row synthetic CSV run offline with zero API keys or "
                                "Meta logins. Bring your own Threads export CSV or pair it separately with the free "
                                "MIT threads_ops.py CLI or the standalone Apify threads-user-posts-scraper actor."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "How does Node 3 detect material changes and prevent duplicate timestamp errors?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "Node 3 (Flag material changes) validates non-empty id, currency, parseable ISO-8601 "
                                "captured_at, and strictly positive metric_value. It groups observations by [id, currency], "
                                "sorts chronologically, throws 'Conflicting observations at one time' if two rows share "
                                "a timestamp with different values, and flags consecutive swings at or above minimumPercent "
                                "(default 10%, catching +10.00% and -25.45% on the built-in example)."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "What is free versus what is inside the $59 one-time Gumroad ZIP?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "The 12-row sample_observations.csv mirror, interactive n8n simulator on this page, "
                                "and the MIT threads_ops.py Python CLI (with local JSON API, OpenAPI 3.1, and public "
                                "Postman collection) are completely free. The $59 one-time Gumroad ZIP (5.91 KB) delivers "
                                "the importable 3-node n8n workflow JSON, 400-row structured sample CSV, Notion 3-view "
                                "workspace blueprint, editable ROI spreadsheet CSV, and setup playbook with a 60-day guarantee."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "How are EU VAT, sales tax invoices, and refunds handled?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "Gumroad acts as Merchant of Record, calculates EU VAT and sales tax automatically at "
                                "checkout, and issues compliant receipts immediately. Every purchase includes instant ZIP "
                                "delivery and a 60-day money-back guarantee via benthepythondev0@gmail.com."
                            ),
                        },
                    },
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "@id": f"{CANONICAL}#{p['id']}",
                    "name": p["title"],
                    "description": p["alt"],
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "url": p["link"],
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "encodingFormat": "image/png",
                    "creator": {"@type": "Person", "name": "Ben (benthepythondev)"},
                }
                for p in PIN_SPECS
            ],
        ],
    }
    return json.dumps(graph, indent=2)


def _guide_jsonld() -> str:
    pin2 = PIN_SPECS[1]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "3-Node Offline n8n Setup Guide for Threads User Posts Ops Pack",
                "description": (
                    "Step-by-step rollout manual for importing threads-user-posts-ops-pack_workflow.json into n8n, "
                    "verifying +10.00% and -25.45% flags offline, handling conflict errors, configuring Notion views, "
                    "and pairing the free MIT threads_ops.py CLI."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{pin2['stem']}.png",
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech",
                "headline": "Threads User Posts Ops Pack n8n JSON Import, Conflict Guard & CLI Integration",
                "proficiencyLevel": "Intermediate",
                "dependencies": "n8n (self-hosted or cloud), optional Python 3.9+ for threads_ops.py CLI",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": GUIDE_CANONICAL,
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{GUIDE_CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "n8n Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#pin",
                "name": pin2["title"],
                "description": pin2["alt"],
                "contentUrl": f"{CANONICAL}{pin2['stem']}.png",
                "url": pin2["link"],
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, indent=2)


def build_product_html() -> str:
    """Build owned-domain Product Rich Pin landing page with Thread-Spine editorial design."""
    pin1 = PIN_SPECS[0]
    sample_csv_escaped = html.escape(build_sample_csv_text())
    workflow_escaped = html.escape(WORKFLOW_JSON_TEXT)
    notion_escaped = html.escape(NOTION_BLUEPRINT_TEXT)
    playbook_escaped = html.escape(PLAYBOOK_TEXT)

    calc_csv_lines = ["section,metric,value,notes"] + [
        f"{sec},{key},{val},{note}" for sec, key, val, note in CALCULATOR_CSV_ROWS
    ]
    calc_csv_escaped = html.escape("\n".join(calc_csv_lines))

    pin_cards_html: list[str] = []
    for idx, pin in enumerate(PIN_SPECS):
        save_url = html.escape(_pinterest_save_url(pin))
        link_esc = html.escape(pin["link"])
        alt_esc = html.escape(pin["alt"])
        title_esc = html.escape(pin["title"])
        desc_esc = html.escape(pin["description"])
        loading_attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        kind_label = "Product Rich Pin (2:3)" if pin["rich_pin_type"] == "product" else "Article Rich Pin (2:3)"
        pin_cards_html.append(
            f"""        <article class="pin-item">
          <a class="pin-frame" href="{link_esc}">
            <picture>
              <source srcset="{pin['stem']}.webp" type="image/webp">
              <img src="{pin['stem']}.png" alt="{alt_esc}" width="1000" height="1500" {loading_attr}>
            </picture>
          </a>
          <div class="pin-body">
            <div class="pin-kind">{kind_label}</div>
            <h3>{title_esc}</h3>
            <p>{desc_esc}</p>
            <div class="pin-actions">
              <a class="btn-outline" href="{save_url}" target="_blank" rel="noopener">Save on Pinterest</a>
              <a class="text-link" href="{pin['stem']}.png">1400x2100 PNG</a>
              <a class="text-link" href="{pin['stem']}.webp">WebP</a>
            </div>
          </div>
        </article>"""
        )

    comp_rows_html = []
    for i, c in enumerate(COMPETITORS):
        cls = ' class="is-ours"' if i == 0 else ""
        comp_rows_html.append(
            f"            <tr{cls}><td><strong>{html.escape(c['tool'])}</strong></td>"
            f"<td>{html.escape(c['billing'])}</td>"
            f"<td class=\"num\">{html.escape(c['year1'])}</td>"
            f"<td>{html.escape(c['limits'])}</td></tr>"
        )

    sample_json = json.dumps(SAMPLE_CSV_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Threads User Posts Ops Pack ($59): n8n Flow &amp; 400-Row CSV</title>
  <meta name="description" content="Review Threads post metric swings offline in n8n with zero API keys. Includes 3-node workflow JSON, 400-row 5-col CSV, Notion blueprint, and ROI workbook.">
  <link rel="canonical" href="{CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="Threads User Posts Ops Pack ($59 Once): 3-Node n8n Workflow &amp; 400-Row CSV">
  <meta property="og:description" content="Offline change-review kit for Dev and Data teams: importable 3-node n8n JSON, 400-row synthetic CSV, Notion 3-view blueprint, ROI calculator, and playbook for $59 once.">
  <meta property="og:image" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Threads User Posts Ops Pack ($59 Once): n8n Workflow &amp; 400-Row CSV">
  <meta name="twitter:description" content="Run offline change detection in n8n with zero credentials, test 400 synthetic CSV rows, and map alerts to Notion for $59 one-time.">
  <meta name="twitter:image" content="{CANONICAL}{pin1['stem']}.png">

  <link rel="icon" href="/favicon.ico">
{_font_links()}
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_product_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #FFFFFF;
      --surface: #F3F5F8;
      --deep: #0E131B;
      --deep-panel: #161E2C;
      --ink: #11161F;
      --ink-muted: #3E4858;
      --accent: #174BE6;
      --accent-hover: #1039B8;
      --pos: #0B6E4F;
      --neg: #B42318;
      --line: #D6DEE9;
      --font-display: 'Archivo', system-ui, sans-serif;
      --font-body: 'Source Sans 3', system-ui, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, monospace;
      --max: 1240px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 17px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    ::selection {{ background: var(--accent); color: #FFFFFF; }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {{
      outline: 3px solid var(--accent);
      outline-offset: 2px;
    }}
    .skip-link {{
      position: absolute; left: -9999px; top: 0;
      background: var(--deep); color: #FFFFFF; padding: 12px 18px; z-index: 100;
    }}
    .skip-link:focus {{ left: 16px; top: 16px; }}

    .wrap {{
      max-width: var(--max);
      margin: 0 auto;
      padding: 0 28px;
    }}

    /* Top navigation bar: flat, unblurred, zero pills */
    .site-nav {{
      border-bottom: 1px solid var(--line);
      background: var(--ground);
    }}
    .nav-inner {{
      max-width: var(--max);
      margin: 0 auto;
      padding: 18px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      flex-wrap: wrap;
    }}
    .wordmark {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 19px;
      letter-spacing: -0.02em;
      color: var(--ink);
      text-decoration: none;
    }}
    .nav-links {{
      display: flex;
      align-items: center;
      gap: 24px;
      flex-wrap: wrap;
    }}
    .nav-links a {{
      color: var(--ink-muted);
      text-decoration: none;
      font-weight: 600;
      font-size: 15px;
    }}
    .nav-links a:hover {{ color: var(--ink); }}
    .nav-links a.btn-primary,
    .nav-links a.btn-primary:hover {{
      color: #FFFFFF;
    }}

    .btn-primary {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 46px;
      padding: 0 24px;
      background: var(--accent);
      color: #FFFFFF;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 16px;
      text-decoration: none;
      border: 0;
      cursor: pointer;
      transition: background-color 160ms ease, transform 120ms ease;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); }}
    .btn-primary:active {{ transform: translateY(1px); }}

    .btn-secondary {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 46px;
      padding: 0 22px;
      background: var(--surface);
      color: var(--ink);
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 15px;
      text-decoration: none;
      border: 1px solid var(--line);
      cursor: pointer;
      transition: background-color 160ms ease;
    }}
    .btn-secondary:hover {{ background: #E5EBF3; }}

    .btn-outline {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 42px;
      padding: 0 16px;
      background: var(--ground);
      color: var(--ink);
      font-weight: 600;
      font-size: 14px;
      text-decoration: none;
      border: 1px solid var(--ink);
    }}
    .btn-outline:hover {{ background: var(--ink); color: #FFFFFF; }}

    /* Hero: Asymmetric editorial thesis + interactive Thread-Spine fragment */
    .hero {{
      padding: 64px 0 76px;
    }}
    .hero-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
      gap: 56px;
      align-items: start;
    }}
    h1 {{
      margin: 0;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(34px, 4.1vw, 52px);
      line-height: 1.04;
      letter-spacing: -0.032em;
      color: var(--ink);
      text-wrap: balance;
      max-width: 22ch;
    }}
    .hero-lead {{
      margin: 22px 0 0;
      font-size: 19px;
      line-height: 1.5;
      color: var(--ink-muted);
      max-width: 54ch;
    }}
    .hero-actions {{
      margin-top: 28px;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }}
    .hero-specs {{
      margin-top: 32px;
      padding-top: 22px;
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 18px;
    }}
    .spec-val {{
      display: block;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 22px;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
    }}
    .spec-label {{
      display: block;
      font-size: 14px;
      color: var(--ink-muted);
      margin-top: 2px;
    }}

    /* Bespoke visual motif: Interactive Vertical Thread Metric Spine */
    .spine-box {{
      background: var(--surface);
      padding: 28px 30px;
    }}
    .spine-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 22px;
    }}
    .spine-title {{
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 16px;
      color: var(--ink);
    }}
    .spine-toggles {{
      display: inline-flex;
      gap: 6px;
    }}
    .spine-btn {{
      min-height: 36px;
      padding: 0 12px;
      border: 1px solid var(--line);
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
    }}
    .spine-btn[aria-pressed="true"] {{
      background: var(--ink);
      color: #FFFFFF;
      border-color: var(--ink);
    }}
    .spine-track {{
      position: relative;
      padding-left: 34px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .spine-track::before {{
      content: "";
      position: absolute;
      left: 10px;
      top: 12px;
      bottom: 12px;
      width: 2px;
      background: var(--ink);
    }}
    .spine-node {{
      position: relative;
      background: var(--ground);
      padding: 16px 18px;
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 8px 14px;
      align-items: center;
    }}
    .spine-node::before {{
      content: "";
      position: absolute;
      left: -30px;
      top: 22px;
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: var(--ground);
      border: 3px solid var(--ink);
    }}
    .spine-node[data-state="flagged-up"]::before {{
      background: var(--pos);
      border-color: var(--pos);
    }}
    .spine-node[data-state="flagged-down"]::before {{
      background: var(--neg);
      border-color: var(--neg);
    }}
    .spine-node-ts {{
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }}
    .spine-node-val {{
      font-family: var(--font-mono);
      font-weight: 700;
      font-size: 20px;
      font-variant-numeric: tabular-nums;
      text-align: right;
    }}
    .spine-node-note {{
      font-size: 14px;
      color: var(--ink-muted);
    }}
    .spine-status {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 700;
      padding: 4px 8px;
      text-align: right;
    }}
    .spine-status.up {{ background: #E3F5EE; color: var(--pos); }}
    .spine-status.down {{ background: #FCE8E6; color: var(--neg); }}
    .spine-status.quiet {{ background: #EAEFF6; color: var(--ink-muted); }}
    .spine-foot {{
      margin-top: 18px;
      font-size: 14px;
      color: var(--ink-muted);
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}

    /* Sections: strong rhythm, alternating tonal bands */
    section {{ padding: 80px 0; }}
    .band-surface {{ background: var(--surface); }}
    .band-deep {{ background: var(--deep); color: #F2F5FA; }}
    .band-deep h2, .band-deep h3 {{ color: #FFFFFF; }}
    .band-deep p, .band-deep li {{ color: #C5D0E0; }}
    .band-deep a {{ color: #9DB8FF; }}

    h2 {{
      margin: 0 0 14px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(26px, 3vw, 38px);
      line-height: 1.1;
      letter-spacing: -0.025em;
      max-width: 26ch;
      text-wrap: balance;
    }}
    .section-intro {{
      margin: 0 0 36px;
      max-width: 66ch;
      color: var(--ink-muted);
      font-size: 18px;
    }}
    .band-deep .section-intro {{ color: #C5D0E0; }}

    /* Simulator workbench */
    .sim-layout {{
      display: grid;
      grid-template-columns: 330px minmax(0, 1fr);
      gap: 32px;
      align-items: start;
    }}
    .sim-controls {{
      background: var(--ground);
      padding: 24px;
    }}
    .field {{ margin-bottom: 18px; }}
    .field:last-child {{ margin-bottom: 0; }}
    .field label {{
      display: block;
      font-weight: 600;
      font-size: 14px;
      margin-bottom: 6px;
      color: var(--ink);
    }}
    .field select, .field input {{
      width: 100%;
      min-height: 44px;
      padding: 8px 12px;
      font-family: var(--font-mono);
      font-size: 14px;
      color: var(--ink);
      background: var(--ground);
      border: 1px solid var(--line);
    }}
    .sim-output {{
      background: var(--ground);
      padding: 24px;
      overflow-x: auto;
    }}
    .sim-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }}
    .sim-summary {{
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
    }}
    .sim-error {{
      background: #FCE8E6;
      color: var(--neg);
      padding: 14px 16px;
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 12px;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 15px;
    }}
    th, td {{
      text-align: left;
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 13px;
      color: var(--ink-muted);
    }}
    .num {{
      text-align: right;
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }}
    .mono-cell {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
    }}
    .delta-pos {{ color: var(--pos); font-weight: 700; }}
    .delta-neg {{ color: var(--neg); font-weight: 700; }}

    /* Visual Pin Catalog */
    .pin-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 28px;
      align-items: start;
    }}
    .pin-item {{
      background: var(--surface);
      display: flex;
      flex-direction: column;
    }}
    .pin-frame {{
      display: block;
      background: #E6ECF4;
      overflow: hidden;
    }}
    .pin-frame img {{
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 2 / 3;
    }}
    .pin-body {{
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .pin-kind {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--accent);
    }}
    .pin-body h3 {{
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 19px;
      line-height: 1.25;
      color: var(--ink);
    }}
    .pin-body p {{
      margin: 0;
      font-size: 15px;
      color: var(--ink-muted);
      line-height: 1.5;
    }}
    .pin-actions {{
      margin-top: 8px;
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
    }}
    .text-link {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
    }}
    .feed-strip {{
      margin-top: 28px;
      padding: 18px 22px;
      background: var(--surface);
      display: flex;
      flex-wrap: wrap;
      gap: 18px;
      align-items: center;
      font-size: 15px;
    }}
    .feed-strip strong {{ font-family: var(--font-display); }}

    /* ZIP Artifact Inspector */
    .inspector-tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }}
    .inspector-tabs [role="tab"] {{
      min-height: 44px;
      padding: 0 18px;
      background: var(--deep-panel);
      color: #C5D0E0;
      border: 1px solid #2A3548;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
    }}
    .inspector-tabs [role="tab"][aria-selected="true"] {{
      background: var(--accent);
      color: #FFFFFF;
      border-color: var(--accent);
    }}
    .inspector-panel {{
      background: var(--deep-panel);
      padding: 24px;
    }}
    .panel-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 14px;
      font-family: var(--font-mono);
      font-size: 13px;
      color: #9DB8FF;
    }}
    .copy-btn {{
      min-height: 36px;
      padding: 0 14px;
      background: #243044;
      color: #FFFFFF;
      border: 0;
      font-family: var(--font-mono);
      font-size: 13px;
      cursor: pointer;
    }}
    .copy-btn:hover {{ background: var(--accent); }}
    pre {{
      margin: 0;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.55;
      color: #E7EEF8;
      max-height: 420px;
    }}

    /* ROI & Cost Comparison */
    .compare-grid {{
      display: grid;
      grid-template-columns: 380px minmax(0, 1fr);
      gap: 36px;
      align-items: start;
    }}
    .roi-box {{
      background: var(--surface);
      padding: 26px;
    }}
    .roi-inputs {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
    }}
    .roi-results {{
      margin-top: 22px;
      padding-top: 18px;
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }}
    .roi-kpi strong {{
      display: block;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 26px;
      color: var(--accent);
      font-variant-numeric: tabular-nums;
    }}
    .roi-kpi span {{
      display: block;
      font-size: 13px;
      color: var(--ink-muted);
    }}
    .table-wrap {{ overflow-x: auto; }}
    tr.is-ours {{ background: #EDF3FF; }}

    /* Scope & FAQ */
    .two-col {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 44px;
      align-items: start;
    }}
    .scope-list {{
      margin: 0;
      padding-left: 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .faq-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 32px 44px;
    }}
    .faq-item h3 {{
      margin: 0 0 8px;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 19px;
      line-height: 1.3;
    }}
    .faq-item p {{
      margin: 0;
      color: var(--ink-muted);
      font-size: 16px;
    }}

    /* Footer */
    footer {{
      background: var(--deep);
      color: #C5D0E0;
      padding: 56px 0 48px;
    }}
    .foot-grid {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 32px;
      flex-wrap: wrap;
    }}
    .foot-brand {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 24px;
      color: #FFFFFF;
      margin-bottom: 10px;
    }}
    .foot-links {{
      display: flex;
      gap: 20px;
      flex-wrap: wrap;
      font-size: 15px;
    }}
    .foot-links a {{ color: #9DB8FF; text-decoration: none; }}
    .foot-links a:hover {{ text-decoration: underline; }}

    @media (max-width: 980px) {{
      .hero-grid, .sim-layout, .compare-grid, .two-col, .faq-grid {{
        grid-template-columns: 1fr;
      }}
      .pin-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap, .nav-inner {{ padding-left: 18px; padding-right: 18px; }}
      section {{ padding: 52px 0; }}
      .hero {{ padding: 38px 0 48px; }}
      .hero-specs {{ grid-template-columns: 1fr; gap: 12px; }}
      .roi-inputs {{ grid-template-columns: 1fr; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      html {{ scroll-behavior: auto; }}
      * {{ transition: none !important; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-nav">
    <div class="nav-inner">
      <a class="wordmark" href="/packs/">Listingrail Packs</a>
      <nav class="nav-links" aria-label="Primary">
        <a href="#simulator">Simulator</a>
        <a href="#visual-catalog">Visual pins</a>
        <a href="#compare">Cost compare</a>
        <a href="guide/">Setup guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get pack $59</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Review Threads post metric swings offline in n8n.</h1>
          <p class="hero-lead">
            The Threads User Posts Ops Pack is a $59 one-time ZIP ({ZIP_SIZE}, 5 files) for Dev and Data teams:
            an importable 3-node n8n workflow, a 400-row 5-column synthetic CSV, a 3-view Notion blueprint,
            a formula ROI calculator, and a quickstart playbook. No Meta credentials or SaaS subscriptions required.
          </p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads Ops Pack ($59 once)</a>
            <a class="btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download free 12-row CSV</a>
            <a class="text-link" href="guide/">Read 3-node n8n guide</a>
          </div>
          <div class="hero-specs">
            <div>
              <span class="spec-val">$59 once</span>
              <span class="spec-label">60-day money-back guarantee</span>
            </div>
            <div>
              <span class="spec-val">400 rows / 5 cols</span>
              <span class="spec-label">Synthetic schema verification CSV</span>
            </div>
            <div>
              <span class="spec-val">3 n8n nodes</span>
              <span class="spec-label">Runs offline, strict conflict guard</span>
            </div>
          </div>
        </div>

        <aside class="spine-box" data-ui aria-label="Live Threads metric change spine preview">
          <div class="spine-head">
            <div class="spine-title">Thread metric spine (threads-demo-1)</div>
            <div class="spine-toggles" role="group" aria-label="Material change threshold">
              <button type="button" class="spine-btn" data-hero-thresh="10" aria-pressed="true">10%</button>
              <button type="button" class="spine-btn" data-hero-thresh="15" aria-pressed="false">15%</button>
              <button type="button" class="spine-btn" data-hero-thresh="25" aria-pressed="false">25%</button>
            </div>
          </div>
          <div class="spine-track" id="hero-spine">
            <div class="spine-node" data-state="base">
              <div>
                <div class="spine-node-ts">2026-12-01T09:00:00Z</div>
                <div class="spine-node-note">Initial snapshot recorded</div>
              </div>
              <div>
                <div class="spine-node-val">100.00</div>
                <div class="spine-status quiet">BASELINE</div>
              </div>
            </div>
            <div class="spine-node" id="hero-node-2" data-state="flagged-up">
              <div>
                <div class="spine-node-ts">2026-12-02T09:00:00Z</div>
                <div class="spine-node-note" id="hero-note-2">Flagged to Notion Alerts</div>
              </div>
              <div>
                <div class="spine-node-val">110.00</div>
                <div class="spine-status up" id="hero-badge-2">+10.00% FLAG</div>
              </div>
            </div>
            <div class="spine-node" id="hero-node-3" data-state="flagged-down">
              <div>
                <div class="spine-node-ts">2026-12-03T09:00:00Z</div>
                <div class="spine-node-note" id="hero-note-3">Flagged to Notion Alerts</div>
              </div>
              <div>
                <div class="spine-node-val">82.00</div>
                <div class="spine-status down" id="hero-badge-3">-25.45% FLAG</div>
              </div>
            </div>
          </div>
          <div class="spine-foot">
            <span id="hero-spine-summary">2 of 2 moves flagged at 10% threshold</span>
            <a href="#simulator">Open full simulator</a>
          </div>
        </aside>
      </div>
    </section>

    <section id="simulator" class="band-surface">
      <div class="wrap">
        <h2>Test the exact 3-node n8n change logic in your browser</h2>
        <p class="section-intro">
          Switch between the 12-row 4-series sample mirror, the 3-row playbook demo, and edge-case error payloads.
          This runs the exact JavaScript validation and conflict guard shipped in <code>threads-user-posts-ops-pack_workflow.json</code>.
        </p>
        <div class="sim-layout">
          <div class="sim-controls">
            <div class="field">
              <label for="sim-preset">Input observation preset</label>
              <select id="sim-preset">
                <option value="sample12" selected>12-row 4-series mirror (sample_observations.csv)</option>
                <option value="demo3">3-row built-in n8n example (100 -&gt; 110 -&gt; 82)</option>
                <option value="single">Single observation (0 consecutive comparisons)</option>
                <option value="conflict">Same-timestamp conflict (halt guard test)</option>
                <option value="invalid">Zero metric_value (validation guard test)</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-threshold">minimumPercent threshold (%)</label>
              <input id="sim-threshold" type="number" min="0" max="100" step="1" value="10">
            </div>
            <p style="font-size:14px; color:var(--ink-muted); margin:16px 0 0;">
              Grouping key: <code>[id, currency]</code> sorted by ISO-8601 <code>captured_at</code>.
              Zero silent overwrites on duplicate timestamps.
            </p>
          </div>

          <div class="sim-output">
            <div class="sim-bar">
              <div class="sim-summary" id="sim-summary">8 material changes across 4 series at 10%</div>
              <a class="text-link" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download sample_observations.csv</a>
            </div>
            <div class="sim-error" id="sim-error" hidden></div>
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Series ID</th>
                    <th>Captured At (UTC)</th>
                    <th class="num">Previous</th>
                    <th class="num">Current</th>
                    <th class="num">Change %</th>
                  </tr>
                </thead>
                <tbody id="sim-rows"></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="visual-catalog">
      <div class="wrap">
        <h2>Pinterest Rich Pin 2:3 visual catalog</h2>
        <p class="section-intro">
          Three bespoke 2:3 vertical reference posters (1400x2100 HiDPI PNG plus fast 1000x1500 WebP) backed by
          Product and Article Rich Pin metadata and machine-readable catalog feeds.
        </p>
        <div class="pin-grid">
{chr(10).join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable feeds:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="../{SLUG}.md">Markdown twin (.md)</a>
        </div>
      </div>
    </section>

    <section id="artifacts" class="band-deep">
      <div class="wrap">
        <h2>Inspect every file inside the 5.91 KB ZIP</h2>
        <p class="section-intro">
          Verify the exact workflow JSON, 5-column CSV schema, Notion 3-view blueprint, formula ROI grid, and setup steps
          before buying. Instant digital ZIP delivery via Gumroad Merchant of Record.
        </p>
        <div data-inspector>
          <div class="inspector-tabs" role="tablist" aria-label="ZIP artifacts">
            <button id="tab-workflow" role="tab" aria-selected="true" aria-controls="panel-workflow">3-Node n8n JSON</button>
            <button id="tab-csv" role="tab" aria-selected="false" aria-controls="panel-csv">5-Col Sample CSV</button>
            <button id="tab-notion" role="tab" aria-selected="false" aria-controls="panel-notion">Notion Blueprint</button>
            <button id="tab-roi" role="tab" aria-selected="false" aria-controls="panel-roi">ROI CSV Formulas</button>
            <button id="tab-playbook" role="tab" aria-selected="false" aria-controls="panel-playbook">Setup Playbook</button>
          </div>

          <div id="panel-workflow" role="tabpanel" class="inspector-panel">
            <div class="panel-bar">
              <span>threads-user-posts-ops-pack_workflow.json (3 nodes, runs offline)</span>
              <button type="button" class="copy-btn" data-copy-target="code-workflow">Copy JSON</button>
            </div>
            <pre id="code-workflow">{workflow_escaped}</pre>
          </div>

          <div id="panel-csv" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>sample_observations.csv (12-row mirror of the 400-row 5-column schema)</span>
              <button type="button" class="copy-btn" data-copy-target="code-csv">Copy CSV</button>
            </div>
            <pre id="code-csv">{sample_csv_escaped}</pre>
          </div>

          <div id="panel-notion" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>NOTION_TEMPLATE.md (Master Dashboard: Table, Pipeline, Alerts)</span>
              <button type="button" class="copy-btn" data-copy-target="code-notion">Copy Markdown</button>
            </div>
            <pre id="code-notion">{notion_escaped}</pre>
          </div>

          <div id="panel-roi" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>threads-user-posts-ops-pack_calculator.csv (C6 = C2*C4/60, C7 = C6*C3-C5)</span>
              <button type="button" class="copy-btn" data-copy-target="code-roi">Copy CSV</button>
            </div>
            <pre id="code-roi">{calc_csv_escaped}</pre>
          </div>

          <div id="panel-playbook" role="tabpanel" class="inspector-panel" hidden>
            <div class="panel-bar">
              <span>PLAYBOOK.md (6-step offline dry run and rollout)</span>
              <button type="button" class="copy-btn" data-copy-target="code-playbook">Copy Playbook</button>
            </div>
            <pre id="code-playbook">{playbook_escaped}</pre>
          </div>
        </div>
      </div>
    </section>

    <section id="compare">
      <div class="wrap">
        <h2>Raw-grid ROI model and verified Year-1 cost comparison</h2>
        <p class="section-intro">
          Model your team's monthly review savings using the same C6 and C7 formulas as the paid spreadsheet and the free
          <code>threads_ops.py payback</code> command, then compare Year-1 software spend against live Dec 18, 2026 annual plans.
        </p>
        <div class="compare-grid">
          <div class="roi-box">
            <h3 style="margin:0 0 16px; font-family:var(--font-display); font-size:20px;">Spreadsheet formula workbench</h3>
            <div class="roi-inputs">
              <div class="field">
                <label for="roi-c2">C2: monthly_records</label>
                <input id="roi-c2" type="number" min="1" step="50" value="600">
              </div>
              <div class="field">
                <label for="roi-c3">C3: hourly_rate ($)</label>
                <input id="roi-c3" type="number" min="10" step="5" value="65">
              </div>
              <div class="field">
                <label for="roi-c4">C4: min_saved/row</label>
                <input id="roi-c4" type="number" min="0.1" step="0.5" value="1">
              </div>
              <div class="field">
                <label for="roi-c5">C5: monthly_cost ($)</label>
                <input id="roi-c5" type="number" min="0" step="10" value="50">
              </div>
            </div>
            <div class="roi-results">
              <div class="roi-kpi">
                <strong id="roi-out-hours">10.0</strong>
                <span>Hours saved / month (C6)</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-net">$600</strong>
                <span>Net monthly savings (C7)</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-payback">2.95 days</strong>
                <span>Payback on $59 ZIP</span>
              </div>
              <div class="roi-kpi">
                <strong id="roi-out-yr1">$7,141</strong>
                <span>Modeled Year-1 net</span>
              </div>
            </div>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Option</th>
                  <th>Billing structure</th>
                  <th class="num">Year-1 Spend</th>
                  <th>Verified scope and limits</th>
                </tr>
              </thead>
              <tbody>
{chr(10).join(comp_rows_html)}
              </tbody>
            </table>
            <p style="margin-top:16px; font-size:14px; color:var(--ink-muted);">
              Competitor prices verified directly on December 18, 2026 from live pricing pages (brand24.com/pricing/ and sproutsocial.com/pricing/).
              Hosted SaaS plans include live social data collection and web UIs; this $59 ZIP is a self-owned offline workflow kit where you supply your own CSV exports or collector.
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="band-surface">
      <div class="wrap two-col">
        <div>
          <h2>Free MIT companion CLI and API kit</h2>
          <p>
            Need to score raw Threads post exports (likes, replies, reposts, quotes, shares, views) before feeding the
            5-column n8n change-review pipeline? Pair the paid pack with our free, zero-dependency Python 3.9+ starter CLI.
          </p>
          <ul class="scope-list">
            <li>Source repo: <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener">threads-user-posts-ops-pack-starter (MIT)</a></li>
            <li>Public Postman Collection v2.1: <a href="{POSTMAN_WORKSPACE_URL}" target="_blank" rel="noopener">benthepythondev0 Postman workspace</a></li>
            <li>Optional live collector (separate product): <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Threads User Posts Scraper</a></li>
          </ul>
        </div>
        <div>
          <h2>Honest scope and limits</h2>
          <ul class="scope-list">
            <li>All 400 rows in <code>threads-user-posts-ops-pack_sample_400.csv</code> are synthetic schema test records, not real Threads posts.</li>
            <li>No live Threads scraping, Meta API tokens, cookies, or third-party data licenses are included in the ZIP.</li>
            <li>Independent third-party ops kit created with AI tools and verified in code; not affiliated with Meta Platforms, Inc. or Threads.</li>
            <li>Instant digital ZIP download. Gumroad acts as Merchant of Record for EU VAT and sales tax invoices. 60-day money-back guarantee.</li>
          </ul>
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="wrap">
        <h2>Buyer questions answered plainly</h2>
        <div class="faq-grid">
          <div class="faq-item">
            <h3>Does this pack scrape live Threads accounts?</h3>
            <p>
              No. The $59 ZIP runs 100% offline inside your n8n workspace on synthetic sample data so you can verify change
              thresholds and conflict guards before plugging in your own CSV export or separate collector.
            </p>
          </div>
          <div class="faq-item">
            <h3>What happens if two rows share the same timestamp?</h3>
            <p>
              If the values match, the workflow keeps a single clean point. If the values conflict at the exact same
              <code>captured_at</code> timestamp for the same <code>[id, currency]</code> series, Node 3 stops with
              <code>Conflicting observations at one time</code> instead of emitting corrupted percentages.
            </p>
          </div>
          <div class="faq-item">
            <h3>Can I test the exact schema before paying $59?</h3>
            <p>
              Yes. Download the ungated <a href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">12-row sample CSV</a>,
              run the interactive simulator above, or clone the free MIT <code>threads_ops.py</code> CLI from GitHub.
            </p>
          </div>
          <div class="faq-item">
            <h3>How do VAT invoices and the 60-day guarantee work?</h3>
            <p>
              Gumroad handles checkout as Merchant of Record, calculates EU VAT and sales tax automatically, and emails
              an invoice with instant ZIP access. Need a refund within 60 days? Email <code>benthepythondev0@gmail.com</code>.
            </p>
          </div>
        </div>
        <div style="margin-top:40px; display:flex; gap:16px; flex-wrap:wrap; align-items:center;">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads User Posts Ops Pack ($59 once)</a>
          <a class="btn-secondary" href="guide/">Open 3-node n8n setup guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap foot-grid">
      <div>
        <div class="foot-brand">Listingrail Ops Packs</div>
        <p style="margin:0; max-width:52ch; font-size:15px;">
          Built and maintained by Ben (benthepythondev). Verified {TODAY}. Support: benthepythondev0@gmail.com.
        </p>
      </div>
      <div class="foot-links">
        <a href="/packs/">All ops packs</a>
        <a href="guide/">Setup guide</a>
        <a href="../{SLUG}.md">Markdown twin</a>
        <a href="pinterest-catalog.csv">Catalog CSV</a>
        <a href="catalog.xml">Catalog XML</a>
        <a href="{GUMROAD_STOREFRONT}" target="_blank" rel="noopener">Gumroad store</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script src="/api/public/capture/widget.js" defer></script>
  <script>
    (function () {{
      'use strict';
      var SAMPLE_12 = {sample_json};
      var PRESETS = {{
        sample12: SAMPLE_12,
        demo3: [
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '110.00', currency: 'USD', captured_at: '2026-12-02T09:00:00Z' }},
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '82.00', currency: 'USD', captured_at: '2026-12-03T09:00:00Z' }}
        ],
        single: [
          {{ id: 'threads-user-posts-ops-pack-0134', entity_name: 'Synthetic Threads Post Series 134', metric_value: '200.00', currency: 'USD', captured_at: '2026-12-05T13:00:00Z' }}
        ],
        conflict: [
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '125.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
        ],
        invalid: [
          {{ id: 'threads-demo-1', entity_name: 'Synthetic Threads post 1', metric_value: '0', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
        ]
      }};

      // Hero Thread-Spine interactive threshold switcher
      var heroBtns = document.querySelectorAll('[data-hero-thresh]');
      function updateHeroSpine(thresh) {{
        var n2 = document.getElementById('hero-node-2');
        var n3 = document.getElementById('hero-node-3');
        var b2 = document.getElementById('hero-badge-2');
        var b3 = document.getElementById('hero-badge-3');
        var note2 = document.getElementById('hero-note-2');
        var note3 = document.getElementById('hero-note-3');
        var sum = document.getElementById('hero-spine-summary');
        var f2 = 10.0 >= thresh;
        var f3 = 25.45 >= thresh;
        n2.setAttribute('data-state', f2 ? 'flagged-up' : 'quiet');
        b2.className = 'spine-status ' + (f2 ? 'up' : 'quiet');
        b2.textContent = f2 ? '+10.00% FLAG' : '+10.00% SKIP';
        note2.textContent = f2 ? 'Flagged to Notion Alerts' : 'Below ' + thresh + '% threshold';
        n3.setAttribute('data-state', f3 ? 'flagged-down' : 'quiet');
        b3.className = 'spine-status ' + (f3 ? 'down' : 'quiet');
        b3.textContent = f3 ? '-25.45% FLAG' : '-25.45% SKIP';
        note3.textContent = f3 ? 'Flagged to Notion Alerts' : 'Below ' + thresh + '% threshold';
        var count = (f2 ? 1 : 0) + (f3 ? 1 : 0);
        sum.textContent = count + ' of 2 moves flagged at ' + thresh + '% threshold';
      }}
      heroBtns.forEach(function (btn) {{
        btn.addEventListener('click', function () {{
          var t = Number(btn.getAttribute('data-hero-thresh'));
          heroBtns.forEach(function (b) {{ b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); }});
          updateHeroSpine(t);
        }});
      }});

      // Full 3-node n8n simulator
      var presetEl = document.getElementById('sim-preset');
      var threshEl = document.getElementById('sim-threshold');
      var summaryEl = document.getElementById('sim-summary');
      var errEl = document.getElementById('sim-error');
      var rowsEl = document.getElementById('sim-rows');

      function runSim() {{
        var rows = PRESETS[presetEl.value] || PRESETS.sample12;
        var minPct = Math.max(0, Number(threshEl.value) || 0);
        errEl.hidden = true;
        errEl.textContent = '';
        rowsEl.innerHTML = '';
        try {{
          var series = new Map();
          for (var i = 0; i < rows.length; i++) {{
            var r = rows[i];
            var value = Number(r.metric_value);
            var time = Date.parse(r.captured_at);
            if (!String(r.id || '').trim() || !r.currency || !Number.isFinite(time) || !Number.isFinite(value) || value <= 0) {{
              throw new Error('Check id, currency, captured_at and positive metric_value');
            }}
            var key = JSON.stringify([r.id, r.currency]);
            if (!series.has(key)) series.set(key, new Map());
            var pts = series.get(key);
            if (pts.has(time) && pts.get(time).value !== value) {{
              throw new Error('Conflicting observations at one time');
            }}
            pts.set(time, {{ value: value, row: r }});
          }}
          var results = [];
          series.forEach(function (pts) {{
            var sorted = Array.from(pts.entries()).sort(function (a, b) {{ return a[0] - b[0]; }});
            for (var j = 1; j < sorted.length; j++) {{
              var prev = sorted[j - 1][1].value;
              var cur = sorted[j][1];
              var change = 100 * (cur.value - prev) / prev;
              if (Math.abs(change) >= minPct) {{
                results.push({{
                  id: cur.row.id,
                  captured_at: cur.row.captured_at,
                  previous: prev,
                  current: cur.value,
                  change_percent: Number(change.toFixed(2))
                }});
              }}
            }}
          }});
          summaryEl.textContent = results.length + ' material changes across ' + series.size + ' series at ' + minPct + '%';
          results.forEach(function (item) {{
            var tr = document.createElement('tr');
            var sign = item.change_percent >= 0 ? '+' : '';
            var cls = item.change_percent >= 0 ? 'delta-pos' : 'delta-neg';
            tr.innerHTML =
              '<td class="mono-cell">' + item.id + '</td>' +
              '<td class="mono-cell">' + item.captured_at + '</td>' +
              '<td class="num">' + item.previous.toFixed(2) + '</td>' +
              '<td class="num">' + item.current.toFixed(2) + '</td>' +
              '<td class="num ' + cls + '">' + sign + item.change_percent.toFixed(2) + '%</td>';
            rowsEl.appendChild(tr);
          }});
        }} catch (e) {{
          summaryEl.textContent = 'Workflow halted by Node 3 guard';
          errEl.textContent = 'Node 3 Error: ' + e.message;
          errEl.hidden = false;
        }}
      }}
      presetEl.addEventListener('change', runSim);
      threshEl.addEventListener('input', runSim);
      runSim();

      // Raw-grid ROI formula workbench (C6 = C2*C4/60, C7 = C6*C3-C5)
      var c2 = document.getElementById('roi-c2');
      var c3 = document.getElementById('roi-c3');
      var c4 = document.getElementById('roi-c4');
      var c5 = document.getElementById('roi-c5');
      var outHrs = document.getElementById('roi-out-hours');
      var outNet = document.getElementById('roi-out-net');
      var outPay = document.getElementById('roi-out-payback');
      var outYr1 = document.getElementById('roi-out-yr1');

      function runRoi() {{
        var rec = Math.max(0, Number(c2.value) || 0);
        var rate = Math.max(0, Number(c3.value) || 0);
        var mins = Math.max(0, Number(c4.value) || 0);
        var cost = Math.max(0, Number(c5.value) || 0);
        var hours = (rec * mins) / 60;
        var net = (hours * rate) - cost;
        var yr1 = (net * 12) - {PRICE_USD};
        outHrs.textContent = hours.toFixed(1);
        outNet.textContent = (net < 0 ? '-$' : '$') + Math.round(Math.abs(net)).toLocaleString('en-US');
        outPay.textContent = net > 0 ? (({PRICE_USD} / net) * 30).toFixed(2) + ' days' : 'N/A';
        outYr1.textContent = (yr1 < 0 ? '-$' : '$') + Math.round(Math.abs(yr1)).toLocaleString('en-US');
      }}
      [c2, c3, c4, c5].forEach(function (inp) {{ inp.addEventListener('input', runRoi); }});
      runRoi();
    }})();
  </script>
</body>
</html>
"""


def build_guide_html() -> str:
    """Build owned-domain Article Rich Pin setup guide (/guide/)."""
    pin2 = PIN_SPECS[1]
    save_url = html.escape(_pinterest_save_url(pin2))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node Offline n8n Setup Guide: Threads User Posts Ops Pack</title>
  <meta name="description" content="Import threads-user-posts-ops-pack_workflow.json into n8n, verify +10.00% and -25.45% flags offline, configure Notion views, and pair threads_ops.py CLI.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="3-Node Offline n8n Setup Guide for Threads User Posts Ops Pack">
  <meta property="og:description" content="Step-by-step rollout guide covering offline n8n dry-run validation, CSV reader swap, timestamp conflict guards, Notion views, and the free MIT threads_ops.py CLI.">
  <meta property="og:image" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Social &amp; Dev-Data Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta property="article:tag" content="n8n workflow">
  <meta property="article:tag" content="Threads post analytics">
  <meta property="article:tag" content="CSV change detection">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node Offline n8n Setup Guide for Threads User Posts Ops Pack">
  <meta name="twitter:description" content="Run offline change detection in n8n, enforce timestamp conflict guards, and map flagged Threads post metrics into Notion.">
  <meta name="twitter:image" content="{CANONICAL}{pin2['stem']}.png">

  <link rel="icon" href="/favicon.ico">
{_font_links()}
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_guide_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #FFFFFF;
      --surface: #F3F5F8;
      --deep: #0E131B;
      --ink: #11161F;
      --ink-muted: #3E4858;
      --accent: #174BE6;
      --accent-hover: #1039B8;
      --line: #D6DEE9;
      --font-display: 'Archivo', system-ui, sans-serif;
      --font-body: 'Source Sans 3', system-ui, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-body);
      font-size: 17px;
      line-height: 1.62;
    }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 24px; }}
    .top-nav {{
      border-bottom: 1px solid var(--line);
      padding: 18px 0;
    }}
    .top-nav-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .brand {{
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 18px;
      color: var(--ink);
      text-decoration: none;
    }}
    .nav-right {{
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }}
    .nav-right a {{ font-weight: 600; font-size: 15px; text-decoration: none; }}
    .btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 44px; padding: 0 20px;
      background: var(--accent); color: #FFFFFF;
      font-family: var(--font-display); font-weight: 700; font-size: 15px;
      text-decoration: none;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); }}

    .article-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 320px;
      gap: 48px;
      padding: 52px 0 72px;
      align-items: start;
    }}
    .article-grid > * {{ min-width: 0; }}
    h1 {{
      margin: 0 0 16px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: clamp(30px, 4vw, 48px);
      line-height: 1.06;
      letter-spacing: -0.03em;
      max-width: 22ch;
    }}
    .meta-line {{
      font-family: var(--font-mono);
      font-size: 13px;
      color: var(--ink-muted);
      margin-bottom: 24px;
      overflow-wrap: anywhere;
    }}
    h2 {{
      margin: 40px 0 12px;
      font-family: var(--font-display);
      font-weight: 800;
      font-size: 26px;
      line-height: 1.18;
    }}
    p {{ max-width: 66ch; margin: 0 0 16px; overflow-wrap: break-word; }}
    ol, ul {{ max-width: 66ch; padding-left: 22px; overflow-wrap: break-word; }}
    li {{ margin-bottom: 10px; }}
    pre {{
      background: var(--deep);
      color: #E7EEF8;
      padding: 20px;
      overflow-x: auto;
      max-width: 100%;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.55;
      margin: 18px 0 24px;
    }}
    code {{
      font-family: var(--font-mono);
      font-size: 0.9em;
      overflow-wrap: anywhere;
    }}
    .aside-card {{
      background: var(--surface);
      padding: 20px;
      position: sticky;
      top: 24px;
    }}
    .aside-card img {{
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 2 / 3;
      margin-bottom: 16px;
    }}
    .aside-actions {{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .btn-outline {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 42px; padding: 0 16px;
      border: 1px solid var(--ink); color: var(--ink);
      font-weight: 700; font-size: 14px; text-decoration: none;
    }}
    .btn-outline:hover {{ background: var(--ink); color: #FFFFFF; }}
    footer {{
      background: var(--deep);
      color: #C5D0E0;
      padding: 40px 0;
      font-size: 15px;
    }}
    footer a {{ color: #9DB8FF; }}
    @media (max-width: 860px) {{
      .article-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .aside-card {{ position: static; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>

  <header class="top-nav">
    <div class="wrap top-nav-inner">
      <a class="brand" href="../">Threads User Posts Ops Pack</a>
      <div class="nav-right">
        <a href="../#simulator">Simulator</a>
        <a href="../#visual-catalog">Visual pins</a>
        <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Free CSV</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get pack $59</a>
      </div>
    </div>
  </header>

  <main class="wrap article-grid">
    <article>
      <h1>3-node offline n8n setup guide for Threads post metrics</h1>
      <div class="meta-line">By Ben (benthepythondev) | Updated {TODAY} | Offline n8n + MIT Python CLI</div>

      <p>
        This guide walks through importing <code>threads-user-posts-ops-pack_workflow.json</code> into your n8n
        workspace, running the built-in offline verification without API credentials, connecting your own Threads
        CSV exports, and wiring flagged rows into Notion and the free MIT <code>threads_ops.py</code> CLI.
      </p>

      <h2>1. Import and verify the 3-node workflow offline</h2>
      <ol>
        <li>Download and unzip the 5.91 KB Gumroad archive (<code>threads-user-posts-ops-pack.zip</code>).</li>
        <li>In n8n, open <strong>Workflows -&gt; Import from File</strong> and select <code>threads-user-posts-ops-pack_workflow.json</code>.</li>
        <li>Click <strong>Test workflow</strong> on <strong>Run example</strong>. Zero credentials or external network calls are used.</li>
        <li>Inspect Node 3 (<strong>Flag material changes</strong>): confirm exactly two output items appear for <code>threads-demo-1</code>, showing <code>+10.00%</code> (100 to 110) and <code>-25.45%</code> (110 to 82).</li>
      </ol>

      <h2>2. Understand the 5-column schema and conflict guard</h2>
      <p>
        Every incoming row must provide <code>id</code>, <code>entity_name</code>, <code>metric_value</code> (strictly greater than zero),
        <code>currency</code>, and an ISO-8601 UTC <code>captured_at</code> timestamp. Node 3 groups records by
        <code>[id, currency]</code> and sorts chronologically before computing consecutive percent changes.
      </p>
      <p>
        If an upstream export sends two different values for the same <code>[id, currency]</code> at the exact same
        timestamp, Node 3 halts with <code>Conflicting observations at one time</code>. That prevents silent overwrites
        from corrupting downstream Notion alert ratios.
      </p>

      <h2>3. Pair with the free MIT threads_ops.py starter CLI</h2>
      <p>
        When starting from raw post exports (<code>likes</code>, <code>replies</code>, <code>reposts</code>,
        <code>quotes</code>, <code>shares</code>, <code>views</code>), run the free MIT companion CLI first to audit
        post engagement rates and check payback numbers:
      </p>
      <pre>git clone {STARTER_REPO_URL}.git
cd threads-user-posts-ops-pack-starter
python3 threads_ops.py audit examples/threads_posts.csv --as-of 2026-12-15 --csv reports/audit.csv --md reports/summary.md
python3 threads_ops.py changes examples/pack_schema_sample.csv --threshold 10 --json reports/changes.json
python3 threads_ops.py payback</pre>

      <h2>4. Wire Notion views and production inputs</h2>
      <ul>
        <li>Create the Master Dashboard database from <code>NOTION_TEMPLATE.md</code> with three views: <strong>Table</strong>, <strong>Pipeline</strong>, and <strong>Alerts</strong>.</li>
        <li>Replace Node 1 (Manual Trigger) with a Schedule Trigger and replace Node 2 (Sample observations) with your own CSV Read Binary File node, Google Sheets node, or local <code>threads_ops.py serve</code> HTTP endpoint.</li>
        <li>Keep <code>minimumPercent = 10</code> during week one, then tune to 15% or 25% if high-velocity accounts create too many routine alerts.</li>
      </ul>

      <h2>Explicit boundaries</h2>
      <p>
        Neither the $59 ZIP nor the MIT CLI scrapes Threads or stores Meta cookies. For optional live public post collection,
        pair your workflow separately with your own approved export or the standalone
        <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Threads User Posts Scraper</a>.
      </p>
    </article>

    <aside class="aside-card">
      <picture>
        <source srcset="../{pin2['stem']}.webp" type="image/webp">
        <img src="../{pin2['stem']}.png" alt="{html.escape(pin2['alt'])}" width="1000" height="1500" fetchpriority="high">
      </picture>
      <div class="aside-actions">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Threads Ops Pack ($59)</a>
        <a class="btn-outline" href="{save_url}" target="_blank" rel="noopener">Save blueprint on Pinterest</a>
        <a class="btn-outline" href="../">Back to Product Rich Pin</a>
      </div>
    </aside>
  </main>

  <footer>
    <div class="wrap" style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:16px;">
      <span>Threads User Posts Ops Pack Setup Guide | Listingrail ({TODAY})</span>
      <span><a href="../">Product page</a> | <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Sample CSV</a> | <a href="/packs/">All packs</a></span>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    return f"""# {PRODUCT_NAME} ($59 One-Time)

> Owned-domain Pinterest Product & Article Rich Pin landing page, 2:3 visual search catalog, ungated 12-row sample CSV, and live 3-node n8n change-review simulator for the **{PRODUCT_NAME}** ($59 one-time ZIP on Gumroad).

- Canonical Product Rich Pin URL: {CANONICAL}
- Canonical Setup Guide (Article Rich Pin): {GUIDE_CANONICAL}
- Ungated 12-row Sample CSV: {SAMPLE_URL}
- Gumroad Checkout ($59 one-time, EU VAT handled by Gumroad MoR): {GUMROAD_URL}
- Free MIT CLI Companion: {STARTER_REPO_URL}
- Public Postman Collection v2.1: {POSTMAN_WORKSPACE_URL}
- Related Live Apify Collector (separate product): {APIFY_ACTOR_URL}
- Pinterest Catalog Feeds:
  - CSV: {CANONICAL}pinterest-catalog.csv
  - RSS/XML: {CANONICAL}catalog.xml
  - JSON Manifest: {CANONICAL}pinterest-catalog.json

## Verified ZIP Contents ({ZIP_SIZE}, 5 Files)

1. `threads-user-posts-ops-pack_workflow.json`: 3 connected n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, and same-timestamp conflict error guard.
2. `threads-user-posts-ops-pack_sample_400.csv`: 400 synthetic observations across 5 columns (`id, entity_name, metric_value, currency, captured_at`) for immediate schema checks.
3. `NOTION_TEMPLATE.md`: Pre-structured Master Dashboard outline with `Table`, `Pipeline`, and `Alerts` views.
4. `threads-user-posts-ops-pack_calculator.csv`: Editable capacity and monthly savings spreadsheet (`C6 = C2*C4/60`, `C7 = C6*C3-C5`; 600 records/mo, $65/hr, 1 min/row, $50/mo cost -> 10.0 hrs/mo, $600 net/mo, 2.95-day payback, $7,141 Year-1 net).
5. `PLAYBOOK.md`: Manual test steps with expected +10.00% and -25.45% sample output and rollout instructions for your own data.

## Explicit Limits

- All 400 sample rows are synthetic schema test records, not real Threads posts.
- No live Threads scraping, Meta API tokens, cookies, or third-party data licenses are included in the ZIP.
- Independent third-party workflow pack created with AI tools and verified in code; not affiliated with Meta Platforms, Inc. or Threads.

## Verified Dec 18, 2026 Year-1 Cost Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
| {PRODUCT_NAME} | $59 one-time ZIP | $59 |
| Brand24 Individual (3 keywords) | $199/mo billed annually | $2,388 |
| Sprout Social Standard (1 seat, 5 profiles) | $199/seat/mo billed annually | $2,388 |
| Sprout Social Professional (1 seat) | $299/seat/mo billed annually | $3,588 |
| Brand24 Pro / Sprout Social Advanced | $399/mo billed annually | $4,788 |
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
                    "product_type": "Digital Workflow Kits > Social & Dev-Data Ops",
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
        f"Owned-domain Pinterest Product and Article Rich Pin catalog for {PRODUCT_NAME} ($59 once)."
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
        "starterRepoUrl": STARTER_REPO_URL,
        "postmanWorkspaceUrl": POSTMAN_WORKSPACE_URL,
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
        print(f"[DRY-RUN] Sample 12-row flags at 10%: {len(flags10)} (400-row ZIP total: {CSV_FLAGS_AT_10} across {CSV_SERIES} series)")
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
