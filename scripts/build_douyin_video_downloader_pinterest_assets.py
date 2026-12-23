#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Douyin Video & Downloader Ops Pack
($59 one-time, Gumroad /l/uandnc).

Generates under packs/douyin-video-downloader-ops-pack/:
  - index.html                                    (Owned-domain Product Rich Pin landing page)
  - guide/index.html                              (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                       (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                         (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                   (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                        (Structured catalog manifest + SHA256 + dHashes)
  - pin-douyin-change-ledger-2x3.png/.webp        (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-douyin-n8n-pipeline-2x3.png/.webp
  - pin-douyin-year1-cost-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/douyin-video-downloader-ops-pack.md

Usage:
  python3 scripts/build_douyin_video_downloader_pinterest_assets.py --dry-run
  python3 scripts/build_douyin_video_downloader_pinterest_assets.py --write
  python3 scripts/build_douyin_video_downloader_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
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
SLUG = "douyin-video-downloader-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
STARTER_REPO_URL = "https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/douyin-video-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
PACK = json.loads((ROOT / "config" / f"{SLUG}.json").read_text(encoding="utf-8"))
GUMROAD_URL = PACK["checkoutUrl"]
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = PACK["name"]
PRICE_USD = PACK["priceUsd"]
PRICE_STR = f"{PRICE_USD:.2f}"
V2 = PACK["refreshArchive"]
CLIP_SAMPLE = "sample_clips.csv"
V2_DESCRIPTION = (
    "Preview the offline n8n checklist for Douyin clips. Compare recorded permission, format, duration "
    "and export status on three synthetic clips. No downloader or live data is included."
)
ZIP_BYTES = PACK["originalArchive"]["bytes"]
ZIP_SIZE = "5.98 KB"
WORKFLOW_BYTES = 2744
SAMPLE_CSV_BYTES = 40161
CSV_ROWS = 400
CSV_COLS = 5
CSV_SERIES = 134
CSV_COMPLETE_SERIES = 133
CSV_FLAGS_AT_10 = 266
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover/preview and sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "gumroad-douyin-preview": "0d556c6d65191ec0",
    "cellwork-trade-pin-01-ledger": "737a925fd9aeae8a",
    "cellwork-trade-pin-02-workflow": "333b4b3b661b4b47",
    "cellwork-trade-pin-03-cost": "86808684a25b5939",
    "cellwork-all-three-pin-01": "8684b2989a9a8a88",
    "cellwork-all-three-pin-02": "6b7f1d0d3d3e0e61",
    "cellwork-all-three-pin-03": "8880a783c29a5ac5",
    "cellwork-debt-pin-01": "9aa0b427a38c8ca2",
    "cellwork-debt-pin-02": "373f5f5d4f3f7761",
    "cellwork-debt-pin-03": "a6e08390d8da198a",
    "chrome-mv3-pin-01-stripe-architecture": "8cc4a6c0c8d8889a",
    "chrome-mv3-pin-02-cws-v2-ci-pipeline": "736f1f0f1f1d5961",
    "chrome-mv3-pin-03-zero-cut-cost-benchmark": "5d5e028282989884",
    "ecom-pricing-pin-01-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pricing-pin-02-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pricing-pin-03-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-ops-pin-01-spec": "92b0a4ea48888086",
    "wholesaler-ops-pin-02-workflow": "6b1f4e4f4f4b2d79",
    "wholesaler-ops-pin-03-roi": "696f82929898b606",
    "snapchat-stories-pin-01-schema-change-log": "8682b89d919a1a83",
    "snapchat-stories-pin-02-n8n-change-review-flow": "616d715977638c29",
    "snapchat-stories-pin-03-year1-social-ops-benchmark": "86a28784849a9a03",
    "yahoo-finance-pin-01-ledger-schema": "4659455ddcdc0d05",
    "yahoo-finance-pin-02-n8n-sync-architecture": "8cb282a4a090c984",
    "yahoo-finance-pin-03-year1-cost-benchmark": "59194c78796565cc",
}

SAMPLE_CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]

# Verbatim first 12 data rows from douyin-video-downloader-ops-pack_sample_400.csv inside the delivered ZIP
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "douyin-video-downloader-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0001", "entity_name": "Synthetic Dev Data Record 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0002", "entity_name": "Synthetic Dev Data Record 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0003", "entity_name": "Synthetic Dev Data Record 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0004", "entity_name": "Synthetic Dev Data Record 4", "metric_value": "400.00", "currency": "USD", "captured_at": "2026-12-01T11:30:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0004", "entity_name": "Synthetic Dev Data Record 4", "metric_value": "440.00", "currency": "USD", "captured_at": "2026-12-01T11:45:00Z"},
    {"id": "douyin-video-downloader-ops-pack-0004", "entity_name": "Synthetic Dev Data Record 4", "metric_value": "328.00", "currency": "USD", "captured_at": "2026-12-01T12:00:00Z"},
]

# Verbatim formula rows from douyin-video-downloader-ops-pack_calculator.csv inside the delivered ZIP
CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "400", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Inputs", "minutes_saved_per_record", "0", "Enter measured minutes saved per observation"),
    ("Inputs", "monthly_cost_usd", "0", "Include subscriptions and review time"),
    ("Model", "hours_saved_per_month", "=C2*C4/60", "Records times minutes divided by 60"),
    ("Summary", "net_monthly_savings_usd", "=C6*C3-C5", "Labor savings less ongoing cost"),
]

# Verbatim 3-node workflow JSON from douyin-video-downloader-ops-pack_workflow.json (2,744 bytes)
WORKFLOW_JSON_TEXT = json.dumps(
    {
        "name": "Douyin Video & Downloader Ops Pack - Review changes",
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
        "meta": {"instanceId": "factory-core-douyin-video-downloader-ops-pack"},
    },
    indent=2,
)

NOTION_BLUEPRINT_TEXT = """# Douyin Video & Downloader Ops Pack - Notion Workspace Blueprint

## Douyin Video & Downloader Ops Pack - Master Dashboard
- View: Table
- View: Pipeline
- View: Alerts"""

PLAYBOOK_TEXT = """# Douyin Video & Downloader Ops Pack - Setup Playbook

- Vertical: dev_data
- Included workflow: douyin-video-downloader-ops-pack_workflow.json (import directly into n8n)
- Included dataset: douyin-video-downloader-ops-pack_sample_400.csv (400 rows)
- Included Notion blueprint: NOTION_TEMPLATE.md
- Included spreadsheet calculator: douyin-video-downloader-ops-pack_calculator.csv

## Quickstart
1. Open n8n and import the JSON workflow file.
2. Run manually without credentials. The example flags +10% and -25.45%. No external request is made.
3. Replace Sample observations with a CSV reader. Use one item per row, positive metric_value, stable id, currency and an ISO timestamp in captured_at. Only compare like units. Test on the synthetic CSV first.
4. Set minimumPercent in Flag material changes. A single observation has no prior comparison. Duplicate timestamps with conflicting values stop the run. Review flags against the source.
5. Import the calculator CSV with formula evaluation enabled. Replace C2 to C5 with your own inputs. For 600 records at $65/hour and one minute saved per record, $50 monthly cost yields $600 net savings. All records are synthetic. No live feed, credentials, data license or vendor integration is included."""

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "douyin-video-ops-pin-01-change-ledger",
        "stem": "pin-douyin-change-ledger-2x3",
        "rich_pin_type": "product",
        "title": "Douyin Video & Downloader Ops Pack ($59 Once): n8n Change Ledger & 400-Row CSV",
        "pinTitle": "Douyin Video & Downloader Ops Pack ($59): n8n JSON & 400-Row CSV",
        "description": (
            "Offline manual change-review kit for short-video and dev-data teams: 3-node importable n8n "
            "JSON workflow (flags +10% and -25.45% with zero credentials), 400-row 5-column synthetic CSV "
            "across 134 series, Notion 3-view Master Dashboard outline, formula ROI workbook, and setup playbook. "
            "$59 one-time ZIP on Gumroad."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_douyin_change_ledger",
        "alt": (
            "Vertical 2:3 broadcast ingest spec sheet for the Douyin Video & Downloader Ops Pack showing "
            "the 400-row 5-column metric ledger, +10.00% and -25.45% change flags, 5 ZIP files, and $59 price"
        ),
        "caption": "Product Rich Pin blueprint: 400-row synthetic schema, material change flags (+10% / -25.45%), and 5-file ZIP manifest.",
        "custom_label_0": "douyin_video_ops",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "douyin-video-ops-pin-02-n8n-pipeline",
        "stem": "pin-douyin-n8n-pipeline-2x3",
        "rich_pin_type": "article",
        "title": "3-Node Offline n8n Video Metric Change-Review Pipeline & douyin_ops.py CLI Guide",
        "pinTitle": "3-Node Offline n8n Change-Review Pipeline & douyin_ops CLI Guide",
        "description": (
            "Step-by-step setup guide: import the 3-node n8n JSON workflow, verify +10% and -25.45% flags "
            "offline with zero API keys, enforce strict same-timestamp conflict guards, map flagged rows to "
            "Notion Table/Pipeline/Alerts views, and pair with the free MIT douyin_ops.py CLI."
        ),
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_douyin_n8n_pipeline",
        "alt": (
            "Vertical 2:3 dark technical architecture schematic showing the 3-node n8n pipeline from "
            "Run example through Sample observations to Flag material changes plus Notion and MIT CLI tools"
        ),
        "caption": "Article Rich Pin schematic: 3-node offline n8n routing, conflict guard logic, and free MIT CLI integration.",
        "custom_label_0": "n8n_setup_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "douyin-video-ops-pin-03-cost-benchmark",
        "stem": "pin-douyin-year1-cost-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "Short-Video Ops Spend: $59 One-Time Pack vs $2,388-$4,788/Yr Monitoring Suites",
        "pinTitle": "Short-Video Ops Cost: $59 Once vs $2,388-$4,788/Yr SaaS Plans",
        "description": (
            "Verified Dec 2026 Year-1 software cost benchmark comparing the one-time $59 Douyin Video & "
            "Downloader Ops Pack against recurring social monitoring plans (Brand24 Individual $2,388/yr, "
            "Sprout Social Standard $2,388/yr, Brand24 Pro $4,788/yr, Sprout Social Advanced $4,788/yr) "
            "with live C6/C7 ROI formula math."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_douyin_cost_benchmark#compare",
        "alt": (
            "Vertical 2:3 Year-1 cost benchmark chart comparing the $59 one-time Douyin Video & Downloader Ops Pack "
            "against Brand24 Individual, Sprout Social Standard, Brand24 Pro, and Sprout Social Advanced annual plans"
        ),
        "caption": "Visual search benchmark pin: verified Dec 2026 Year-1 software spend comparison and spreadsheet ROI payback math.",
        "custom_label_0": "year1_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

# Verified live Dec 17, 2026 via Playwright capture
COMPETITORS: list[tuple[str, str, str, str, str, str]] = [
    (
        "Douyin Video & Downloader Ops Pack (Gumroad)",
        "$59 once",
        "$59",
        "3-node n8n JSON + 400-row CSV + Notion + ROI CSV",
        "Media teams reviewing their own records offline",
        "Offline template pack only; bring your own n8n instance and CSV data source",
    ),
    (
        "n8n Cloud Pro (10k runs/mo, annual)",
        "EUR 50/mo",
        "EUR 600",
        "Managed n8n execution runtime (unlimited users)",
        "Teams who prefer managed workflow hosting without maintaining a Docker server",
        "Hosts workflows only; does not bundle a Douyin ops CSV schema, Notion blueprint, or ROI model",
    ),
    (
        "Brand24 Individual (annual)",
        "$199/mo",
        "$2,388",
        "Hosted social mention monitoring (3 keywords, 2K mentions/mo)",
        "Small marketing teams tracking public brand mentions with 12-hour updates and sentiment scoring",
        "Recurring annual SaaS ($3,588-$4,788/yr on Team/Pro for real-time event detection); no self-hosted n8n JSON",
    ),
    (
        "Sprout Social Standard (1 seat, annual)",
        "$199/seat/mo",
        "$2,388",
        "Hosted social inbox, publishing, and reporting (5 profiles)",
        "Brand teams managing multi-channel social calendars and customer care across seats",
        "Per-seat annual billing; Message Spike Alerts and API require Advanced at $399/seat/mo ($4,788/yr)",
    ),
    (
        "Self-Hosted n8n + Ops Pack + MIT douyin_ops.py",
        "$0/mo + $59",
        "$59",
        "Local Python CLI normalizer/planner + n8n review kit",
        "Technical teams owning their full export normalization, download manifest, and alert thresholds locally",
        "Requires self-hosting n8n Community and supplying your own CSV or Apify actor JSON exports",
    ),
]

FAQS = [
    ("Which ZIP should I open?",
     "Check the Gumroad file count before buying. One ZIP is the original V1 metric tracker alone. "
     "For clip checks, look for two ZIPs and open the one starting with V2. It contains an n8n workflow, "
     "400 synthetic clips in CSV, expected output JSON, a Notion outline, a calculator and a setup guide."),
    ("Does the pack download videos?",
     "No. It works with records you supply. It cannot grant permission, inspect video files, scrape Douyin "
     "or connect to a live account."),
    ("What passes the V2 checks?",
     "Each clip needs an ID, recorded authorization, MP4 or MOV format, a duration above zero and at most "
     "3,600 seconds, and a status of ready or completed. Missing permission excludes the clip."),
    ("What does checkout cost?",
     f"Gumroad lists the pack at ${PRICE_USD} USD once, plus applicable tax. Check the total before paying. "
     "You supply your own n8n installation."),
]


def clip_sample_csv() -> str:
    """The built-in example only. The 400-row inventory stays in the archive."""
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=PACK["datasetColumns"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(PACK["sampleRows"])
    return stream.getvalue()


def clip_review() -> str:
    """Use the verified fixture for both the readable result and the duration scale."""
    labels = {
        "authorized_and_valid": ("Export ready", "The permission and file details pass all checks."),
        "unsupported_format": ("Format issue", "Supply an MP4 or MOV file and check it again."),
        "unknown_usage_rights": ("Excluded", "Confirm the owner's permission before using this clip."),
    }
    tracks = []
    for row, output in zip(PACK["sampleRows"], PACK["sampleExpectedOutput"], strict=True):
        title, reason = labels[output["reason"]]
        seconds = row["duration_sec"]
        tracks.append(f"""
          <details class="track" data-result="{output['checklist_status']}">
            <summary>
              <span>{row['clip_id']}</span>
              <span class="timeline" style="--length:{seconds / 60:.4%}">{row['format'].upper()} / {seconds}s</span>
              <strong>{title}</strong>
            </summary>
            <p>Permission is {row['owner_permission']}. Export status is {row['export_status']}. {reason}</p>
          </details>""")
    return f"""
        <div class="sim-panel clip-review" id="sample" data-ui="clip-review">
          <h2>V2 sample results</h2>
          <p>Open a clip to see why it passed or failed.</p>
{''.join(tracks)}
          <a href="{CLIP_SAMPLE}" download>Download three sample records (CSV)</a>
        </div>"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash(path: Path) -> str:
    """Compute 64-bit difference hash (16 hex chars) for visual uniqueness verification."""
    with Image.open(path) as im:
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata())
        bits = 0
        for row in range(8):
            for col in range(8):
                bits = (bits << 1) | (1 if px[row * 9 + col] > px[row * 9 + col + 1] else 0)
        return f"{bits:016x}"


def hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def compute_sample_flags(minimum_percent: float = 10.0) -> list[dict[str, Any]]:
    """Mirror the exact Flag material changes algorithm from node 3 of the ZIP."""
    series: dict[tuple[str, str], dict[str, tuple[float, dict[str, str]]]] = {}
    for row in SAMPLE_CSV_ROWS:
        val = float(row["metric_value"])
        if not row["id"].strip() or not row["currency"].strip() or val <= 0:
            raise ValueError("Check id, currency, captured_at and positive metric_value")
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
            prev = ordered[i - 1][1][0]
            val, row = ordered[i][1]
            pct = 100.0 * (val - prev) / prev
            if abs(pct) >= minimum_percent:
                results.append(
                    {
                        **row,
                        "previous": prev,
                        "change_percent": round(pct, 2),
                    }
                )
    return results


def compute_playbook_roi(
    monthly_records: float = 600.0,
    hourly_rate: float = 65.0,
    minutes_saved_per_record: float = 1.0,
    monthly_cost: float = 50.0,
) -> dict[str, float]:
    """Mirror C6 = C2*C4/60 and C7 = C6*C3-C5 from douyin-video-downloader-ops-pack_calculator.csv."""
    hours_saved = round(monthly_records * minutes_saved_per_record / 60.0, 2)
    net_monthly = round(hours_saved * hourly_rate - monthly_cost, 2)
    year1_net = round(net_monthly * 12.0 - PRICE_USD, 2)
    return {
        "hours_saved_per_month": hours_saved,
        "net_monthly_savings_usd": net_monthly,
        "year1_net_after_pack_usd": year1_net,
    }


def _pin_save_button_url(pin: dict[str, Any]) -> str:
    img_url = f"{CANONICAL}{pin['stem']}.png"
    desc = f"{pin['pinTitle']} | {pin['description']}"
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {"url": pin["link"], "media": img_url, "description": desc}
    )


def _font_head() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        "family=Bricolage+Grotesque:wght@600;700;800&"
        "family=JetBrains+Mono:wght@500;700&"
        'family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Pin 1 (Product Rich Pin): Broadcast Ingest Spec Sheet with Crimson Signal Rail."""
    rows_html = ""
    table_items = [
        ("douyin-ops-0001", "100.00", "baseline", "tag-base"),
        ("douyin-ops-0001", "110.00", "+10.00% FLAG", "tag-up"),
        ("douyin-ops-0001", "82.00", "-25.45% FLAG", "tag-down"),
        ("douyin-ops-0002", "200.00", "baseline", "tag-base"),
        ("douyin-ops-0002", "220.00", "+10.00% FLAG", "tag-up"),
        ("douyin-ops-0002", "164.00", "-25.45% FLAG", "tag-down"),
        ("douyin-ops-0134", "200.00", "1-pt (0 flags)", "tag-base"),
    ]
    for sid, val, delta, cls in table_items:
        rows_html += (
            f'<tr>'
            f'<td class="mono">{sid}</td>'
            f'<td class="num mono">${val}</td>'
            f'<td><span class="delta {cls}">{delta}</span></td>'
            f'</tr>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F7F8FA; color: #10141C;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .frame {{
    width: 1400px; height: 2100px;
    display: grid; grid-template-columns: 36px 1fr;
  }}
  .rail {{
    background: #D92D4B;
    display: flex; flex-direction: column; justify-content: space-between; align-items: center;
    padding: 56px 0;
  }}
  .rec-dot {{ width: 14px; height: 14px; border-radius: 50%; background: #FFFFFF; }}
  .rail-code {{
    writing-mode: vertical-rl; transform: rotate(180deg);
    font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 700;
    color: #FFFFFF; letter-spacing: 0.14em;
  }}
  .sheet {{
    padding: 72px 76px 64px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
    background-image: radial-gradient(#D7DCE5 1.5px, transparent 1.5px);
    background-size: 28px 28px;
  }}
  .topbar {{
    display: flex; justify-content: space-between; align-items: center;
    background: #FFFFFF; padding: 22px 30px; border: 2px solid #10141C;
  }}
  .brand {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 30px;
    letter-spacing: -0.02em; color: #10141C;
  }}
  .price-block {{
    display: flex; align-items: baseline; gap: 12px;
    background: #D92D4B; color: #FFFFFF; padding: 12px 26px;
  }}
  .price-block strong {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 38px;
  }}
  .price-block span {{
    font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700;
  }}
  .hero {{ margin-top: 40px; background: #F7F8FA; padding: 12px 0; }}
  h1 {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800;
    font-size: 74px; line-height: 1.0; letter-spacing: -0.035em;
    color: #10141C; max-width: 19ch;
  }}
  .lead {{
    margin-top: 24px; font-size: 29px; line-height: 1.4; color: #363F4F;
    max-width: 36ch; font-weight: 500;
  }}
  .ledger {{
    margin-top: 38px; background: #FFFFFF; border: 3px solid #10141C;
  }}
  .ledger-head {{
    background: #10141C; color: #FFFFFF; padding: 20px 28px;
    display: flex; justify-content: space-between; align-items: center;
    font-family: 'JetBrains Mono', monospace; font-size: 21px; font-weight: 700;
  }}
  .ledger-head .sig {{ color: #FF758F; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th {{
    text-align: left; padding: 18px 28px; background: #ECEFF4;
    font-size: 20px; font-weight: 700; color: #10141C;
    border-bottom: 2px solid #10141C;
  }}
  td {{
    padding: 18px 28px; font-size: 23px; border-bottom: 1px solid #DDE2EB;
    color: #10141C;
  }}
  tr:last-child td {{ border-bottom: 0; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .num {{ text-align: right; font-weight: 700; }}
  .delta {{
    display: inline-block; padding: 6px 14px; font-family: 'JetBrains Mono', monospace;
    font-size: 19px; font-weight: 700;
  }}
  .tag-base {{ background: #ECEFF4; color: #363F4F; }}
  .tag-up {{ background: #E3F6EC; color: #116B45; }}
  .tag-down {{ background: #FDE8EC; color: #A61D35; }}
  .manifest {{
    margin-top: 34px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;
  }}
  .m-tile {{
    background: #FFFFFF; padding: 24px 26px; border: 2px solid #10141C;
  }}
  .m-tile.dark {{ background: #10141C; color: #FFFFFF; border-color: #10141C; }}
  .m-tile b {{
    display: block; font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 28px; font-weight: 700; margin-bottom: 8px;
  }}
  .m-tile span {{ font-size: 21px; line-height: 1.35; color: #363F4F; display: block; }}
  .m-tile.dark span {{ color: #D4DAE6; }}
  .foot {{
    margin-top: 36px; padding: 22px 28px; background: #10141C; color: #FFFFFF;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 21px; font-weight: 700; color: #FFFFFF;
  }}
  .foot-meta {{ font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #FF758F; font-weight: 700; }}
</style>
</head>
<body>
  <div class="frame">
    <div class="rail">
      <div class="rec-dot"></div>
      <div class="rail-code">DOUYIN-OPS-PACK / 5.98 KB ZIP</div>
      <div class="rec-dot"></div>
    </div>
    <div class="sheet">
      <div>
        <div class="topbar">
          <div class="brand">Listingrail Ops Packs</div>
          <div class="price-block"><strong>$59</strong><span>ONE-TIME ZIP</span></div>
        </div>

        <div class="hero">
          <h1>Douyin Video &amp; Downloader Ops Pack</h1>
          <p class="lead">Flag material metric swings in n8n offline, test 400 synthetic CSV rows across 134 series, and map alerts into Notion.</p>
        </div>

        <div class="ledger">
          <div class="ledger-head">
            <span>douyin-video-downloader-ops-pack_sample_400.csv</span>
            <span class="sig">266 flags @ 10%</span>
          </div>
          <table>
            <thead>
              <tr><th>series id</th><th class="num">metric_value</th><th>node 3 output</th></tr>
            </thead>
            <tbody>
              {rows_html}
            </tbody>
          </table>
        </div>

        <div class="manifest">
          <div class="m-tile">
            <b>3-Node n8n JSON</b>
            <span>Offline JS review flagging +10% and -25.45% with zero API keys</span>
          </div>
          <div class="m-tile">
            <b>400-Row Sample CSV</b>
            <span>134 series across 5 typed columns + timestamp conflict guard</span>
          </div>
          <div class="m-tile">
            <b>Notion + ROI Sheet</b>
            <span>Table, Pipeline, Alerts outline plus C6/C7 live Excel formulas</span>
          </div>
          <div class="m-tile dark">
            <b>Instant 5.98 KB ZIP</b>
            <span>One-time $59 via Gumroad MoR. Paired with free MIT CLI.</span>
          </div>
        </div>
      </div>

      <div class="foot">
        <div class="foot-url">listingrail.com/packs/douyin-video-downloader-ops-pack/</div>
        <div class="foot-meta">Gumroad /l/uandnc</div>
      </div>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (Article Rich Pin): Dark Broadcast Routing Schematic for 3-Node n8n + MIT CLI."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #10141C; color: #F5F7FA;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .canvas {{
    width: 1400px; height: 2100px; padding: 76px 80px 64px;
    display: flex; flex-direction: column; justify-content: space-between;
    background-image: linear-gradient(to right, rgba(255,255,255,0.04) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.04) 1px, transparent 1px);
    background-size: 56px 56px;
  }}
  .top {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 26px; border-bottom: 2px solid #2A3242;
  }}
  .tag {{
    display: inline-flex; align-items: center; gap: 14px;
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 700; font-size: 30px; color: #FFFFFF;
  }}
  .dot {{ width: 16px; height: 16px; border-radius: 50%; background: #D92D4B; }}
  .file-id {{
    font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #9AA5B8;
  }}
  h1 {{
    margin-top: 38px; font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800;
    font-size: 68px; line-height: 1.03; letter-spacing: -0.035em; color: #FFFFFF;
    max-width: 21ch;
  }}
  .sub {{
    margin-top: 22px; font-size: 28px; line-height: 1.42; color: #C7D0DF; max-width: 39ch;
  }}
  .stage-grid {{
    margin-top: 42px; display: flex; flex-direction: column; gap: 0;
  }}
  .stage {{
    background: #181E2A; border: 2px solid #303A4D; padding: 28px 34px;
    display: grid; grid-template-columns: 120px 1fr; gap: 26px; align-items: start;
  }}
  .stage.hot {{ border-color: #D92D4B; background: #1E2433; }}
  .badge {{
    background: #D92D4B; color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 26px;
    padding: 16px 0; text-align: center;
  }}
  .stage h2 {{
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 35px; font-weight: 700; color: #FFFFFF;
  }}
  .ntype {{
    font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #FF758F;
    margin: 6px 0 12px;
  }}
  .stage p {{ font-size: 23px; line-height: 1.42; color: #D4DCE8; }}
  .wire {{
    margin-left: 92px; height: 32px; border-left: 4px solid #D92D4B;
  }}
  .dual {{
    margin-top: 38px; display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
  }}
  .pane {{
    background: #181E2A; border-top: 6px solid #D92D4B; padding: 28px 30px;
  }}
  .pane h3 {{
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 14px;
  }}
  .pane ul {{ list-style: none; }}
  .pane li {{
    font-size: 22px; color: #C7D0DF; padding: 7px 0; line-height: 1.35;
  }}
  .pane code {{
    font-family: 'JetBrains Mono', monospace; color: #FF758F; font-size: 20px;
  }}
  .foot {{
    margin-top: 34px; padding-top: 24px; border-top: 2px solid #2A3242;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 700; color: #FFFFFF;
  }}
  .foot-right {{ font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #FF758F; font-weight: 700; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="top">
        <div class="tag"><span class="dot"></span>Setup Architecture Guide</div>
        <div class="file-id">workflow.json (2,744 B)</div>
      </div>

      <h1>3-node offline n8n change-review pipeline</h1>
      <p class="sub">Import with zero credentials, verify +10% and -25.45% flags locally, then connect CSV exports or the free MIT douyin_ops.py CLI.</p>

      <div class="stage-grid">
        <div class="stage">
          <div class="badge">NODE 1</div>
          <div>
            <h2>Run example</h2>
            <div class="ntype">n8n-nodes-base.manualTrigger</div>
            <p>Starts a manual dry-run inside n8n with zero API tokens, accounts, or outbound HTTP calls.</p>
          </div>
        </div>
        <div class="wire"></div>
        <div class="stage">
          <div class="badge">NODE 2</div>
          <div>
            <h2>Sample observations</h2>
            <div class="ntype">n8n-nodes-base.code (swap with CSV reader)</div>
            <p>Emits 3 dated points (100, 110, 82) across id, entity_name, currency, and ISO captured_at. Swap for your own CSV.</p>
          </div>
        </div>
        <div class="wire"></div>
        <div class="stage hot">
          <div class="badge">NODE 3</div>
          <div>
            <h2>Flag material changes</h2>
            <div class="ntype">n8n-nodes-base.code | minimumPercent = 10</div>
            <p>Groups by [id, currency], throws on same-timestamp value conflicts, and flags every swing >= 10% (+10% and -25.45%).</p>
          </div>
        </div>
      </div>

      <div class="dual">
        <div class="pane">
          <h3>Free MIT douyin_ops.py CLI</h3>
          <ul>
            <li><code>normalize</code> Apify JSON / CSV</li>
            <li><code>monitor</code> state-file diffing</li>
            <li><code>plan</code> curl media manifest</li>
          </ul>
        </div>
        <div class="pane">
          <h3>Notion Master Dashboard</h3>
          <ul>
            <li>Table view for full 400-row log</li>
            <li>Pipeline view for ops triage</li>
            <li>Alerts view for flagged swings</li>
          </ul>
        </div>
      </div>

      <div style="margin-top:34px;background:#181E2A;border:2px solid #303A4D;padding:26px 32px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:22px;">
        <div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:19px;color:#FF758F;font-weight:700;margin-bottom:6px;">GUARD 01</div>
          <div style="font-size:21px;color:#EEF2F8;font-weight:600;line-height:1.35;">Halts if metric_value &lt;= 0 or timestamp is invalid</div>
        </div>
        <div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:19px;color:#FF758F;font-weight:700;margin-bottom:6px;">GUARD 02</div>
          <div style="font-size:21px;color:#EEF2F8;font-weight:600;line-height:1.35;">Throws on conflicting values at identical timestamp</div>
        </div>
        <div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:19px;color:#FF758F;font-weight:700;margin-bottom:6px;">GUARD 03</div>
          <div style="font-size:21px;color:#EEF2F8;font-weight:600;line-height:1.35;">Groups strictly by [id, currency] so units never mix</div>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/douyin-video-downloader-ops-pack/guide/</div>
      <div class="foot-right">$59 Once | /l/uandnc</div>
    </div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (Visual Search Cost Benchmark): Year-1 Software Spend + Live ROI Math."""
    bars = [
        ("Douyin Video & Downloader Ops Pack", "$59 one-time ZIP", "$59", 3.5, True),
        ("n8n Cloud Pro (10k runs/mo)", "EUR 50/mo yrly", "EUR 600/yr", 14.5, False),
        ("Brand24 Individual (3 keywords)", "$199/mo yrly", "$2,388/yr", 49.9, False),
        ("Sprout Social Standard (1 seat)", "$199/seat/mo yrly", "$2,388/yr", 49.9, False),
        ("Brand24 Pro / Sprout Advanced", "$399/mo yrly", "$4,788/yr", 100.0, False),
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
{_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #ECEFF4; color: #10141C;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .canvas {{
    width: 1400px; height: 2100px; padding: 74px 78px 64px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .head-wrap {{
    display: grid; grid-template-columns: 1fr 310px; gap: 34px; align-items: start;
    padding-bottom: 32px; border-bottom: 3px solid #10141C;
  }}
  h1 {{
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800;
    font-size: 74px; line-height: 0.99; letter-spacing: -0.035em; color: #10141C;
  }}
  .k-box {{
    background: #D92D4B; color: #FFFFFF; padding: 26px 28px;
  }}
  .k-box strong {{
    display: block; font-family: 'Bricolage Grotesque', sans-serif;
    font-size: 64px; font-weight: 800; line-height: 1;
  }}
  .k-box span {{
    display: block; margin-top: 10px; font-size: 21px; line-height: 1.35; color: #FFE5EA; font-weight: 600;
  }}
  .sub {{
    margin-top: 26px; font-size: 28px; line-height: 1.42; color: #363F4F; max-width: 40ch;
  }}
  .chart-card {{
    margin-top: 34px; background: #FFFFFF; border: 3px solid #10141C; padding: 36px 40px;
  }}
  .chart-title {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 28px; padding-bottom: 16px; border-bottom: 2px solid #DDE2EB;
  }}
  .chart-title b {{
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; font-weight: 700;
  }}
  .chart-title span {{
    font-family: 'JetBrains Mono', monospace; font-size: 19px; color: #424B5B;
  }}
  .bar-row {{ margin-bottom: 26px; }}
  .bar-row:last-child {{ margin-bottom: 0; }}
  .bar-top {{
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px;
  }}
  .bar-name {{ font-size: 24px; font-weight: 700; color: #10141C; }}
  .bar-row.ours .bar-name {{ color: #A61D35; }}
  .bar-price {{ font-family: 'JetBrains Mono', monospace; font-size: 23px; color: #10141C; }}
  .bar-price em {{ font-style: normal; font-size: 19px; color: #424B5B; }}
  .bar-track {{
    width: 100%; height: 34px; background: #ECEFF4;
  }}
  .bar-fill {{ height: 100%; background: #2D3648; }}
  .bar-fill.ours {{ background: #D92D4B; }}
  .roi-band {{
    margin-top: 34px; background: #10141C; color: #FFFFFF; padding: 34px 40px;
    display: grid; grid-template-columns: 1.25fr 1fr; gap: 32px; align-items: center;
  }}
  .roi-band h2 {{
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 32px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 12px;
  }}
  .roi-band p {{ font-size: 22px; line-height: 1.45; color: #D4DAE6; }}
  .roi-formulas {{
    background: #1A2130; padding: 22px 26px; border: 1px solid #333E54;
    font-family: 'JetBrains Mono', monospace; font-size: 21px; line-height: 1.6;
  }}
  .roi-formulas b {{ color: #FF758F; }}
  .foot {{
    margin-top: 32px; padding-top: 24px; border-top: 3px solid #10141C;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-url {{
    font-family: 'JetBrains Mono', monospace; font-size: 21px; font-weight: 700; color: #10141C;
  }}
  .foot-meta {{ font-family: 'JetBrains Mono', monospace; font-size: 21px; font-weight: 700; color: #A61D35; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="head-wrap">
        <h1>$59 once vs $2,388 to $4,788/yr social suites</h1>
        <div class="k-box">
          <strong>$59</strong>
          <span>One-time ZIP on Gumroad. No per-seat renewal.</span>
        </div>
      </div>

      <p class="sub">Verified December 2026 Year-1 software cost comparison for short-video ops change detection, plus the exact Excel/Sheets ROI formulas inside the ZIP.</p>

      <div class="chart-card">
        <div class="chart-title">
          <b>Year-1 Software Spend (Verified Dec 17, 2026)</b>
          <span>Annual billing basis</span>
        </div>
        {bars_html}
      </div>

      <div class="roi-band">
        <div>
          <h2>Built-in CSV ROI Model</h2>
          <p>Playbook example: 600 records/mo at $65/hr and 1 min saved/record minus $50 monthly cost yields 10 hrs saved and $600 net monthly savings.</p>
        </div>
        <div class="roi-formulas">
          <div><b>C6</b> = C2*C4/60 <span style="color:#9AA5B8">(10.0 hrs)</span></div>
          <div><b>C7</b> = C6*C3-C5 <span style="color:#9AA5B8">($600/mo)</span></div>
          <div><b>Yr1</b> = C7*12-59 <span style="color:#7CE3B0">($7,141)</span></div>
        </div>
      </div>

      <div style="margin-top:34px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:22px;">
        <div style="background:#FFFFFF;border:2px solid #10141C;padding:24px 26px;">
          <b style="display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:26px;margin-bottom:8px;">5 Verified Files</b>
          <span style="font-size:20px;line-height:1.38;color:#363F4F;display:block;">n8n JSON, 400-row CSV, Notion outline, ROI CSV, Playbook (5.98 KB ZIP).</span>
        </div>
        <div style="background:#FFFFFF;border:2px solid #10141C;padding:24px 26px;">
          <b style="display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:26px;margin-bottom:8px;">Zero Seat Rent</b>
          <span style="font-size:20px;line-height:1.38;color:#363F4F;display:block;">Pay $59 once via Gumroad MoR. Run locally on n8n Community.</span>
        </div>
        <div style="background:#FFFFFF;border:2px solid #10141C;padding:24px 26px;">
          <b style="display:block;font-family:'Bricolage Grotesque',sans-serif;font-size:26px;margin-bottom:8px;">Honest Scope</b>
          <span style="font-size:20px;line-height:1.38;color:#363F4F;display:block;">Offline kit with synthetic data. Pair with free MIT douyin_ops.py CLI.</span>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-url">listingrail.com/packs/douyin-video-downloader-ops-pack/#compare</div>
      <div class="foot-meta">Gumroad /l/uandnc</div>
    </div>
  </div>
</body>
</html>"""


def _render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all 3 2:3 pins at 1400x2100 PNG via headless Chromium and export 1000x1500 WebP."""
    pin_htmls = [
        (PIN_SPECS[0]["stem"], _pin_1_html()),
        (PIN_SPECS[1]["stem"], _pin_2_html()),
        (PIN_SPECS[2]["stem"], _pin_3_html()),
    ]
    out_dir.mkdir(parents=True, exist_ok=True)
    pw_node_path = str(Path.home() / ".pw" / "node_modules")
    env = dict(os.environ)
    env["NODE_PATH"] = pw_node_path

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        jobs: list[dict[str, str]] = []
        for stem, doc in pin_htmls:
            html_file = td_path / f"{stem}.html"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"html": str(html_file), "png": str(out_dir / f"{stem}.png")})
        jobs_file = td_path / "jobs.json"
        jobs_file.write_text(json.dumps(jobs), encoding="utf-8")

        runner = r"""
const fs = require('fs');
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1400, height: 2100 }, deviceScaleFactor: 1 });
  for (const job of jobs) {
    await page.goto('file://' + job.html, { waitUntil: 'networkidle', timeout: 30000 });
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(250);
    await page.screenshot({ path: job.png, fullPage: false });
  }
  await browser.close();
})();
"""
        runner_file = td_path / "render.js"
        runner_file.write_text(runner, encoding="utf-8")
        subprocess.run(["node", str(runner_file), str(jobs_file)], env=env, check=True)

    meta: dict[str, dict[str, Any]] = {}
    for spec in PIN_SPECS:
        stem = spec["stem"]
        png_path = out_dir / f"{stem}.png"
        webp_path = out_dir / f"{stem}.webp"
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            if rgb.size != PNG_SIZE:
                rgb = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                rgb.save(png_path, "PNG", optimize=True)
            small = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
            quality = 86
            while quality >= 64:
                small.save(webp_path, "WEBP", quality=quality, method=6)
                if webp_path.stat().st_size <= MAX_WEBP_BYTES:
                    break
                quality -= 4
        meta[stem] = {
            "pngBytes": png_path.stat().st_size,
            "webpBytes": webp_path.stat().st_size,
            "pngSha256": sha256_file(png_path),
            "webpSha256": sha256_file(webp_path),
            "dhash": dhash(png_path),
        }
    return meta


def build_sample_csv_text() -> str:
    buf: list[str] = [",".join(SAMPLE_CSV_HEADERS)]
    for row in SAMPLE_CSV_ROWS:
        buf.append(",".join(row[h] for h in SAMPLE_CSV_HEADERS))
    return "\n".join(buf) + "\n"


def _build_product_jsonld() -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE_ORIGIN}/#organization",
                "name": "Listingrail",
                "url": f"{SITE_ORIGIN}/",
                "sameAs": [GUMROAD_STOREFRONT, STARTER_REPO_URL],
            },
            {
                "@type": "Person",
                "@id": f"{SITE_ORIGIN}/#author",
                "name": "Ben (benthepythondev)",
                "url": GUMROAD_STOREFRONT,
                "sameAs": [GUMROAD_STOREFRONT, "https://github.com/benthepythondev00"],
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{CANONICAL}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{CANONICAL}#primary-image",
                "url": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
                "contentUrl": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "caption": PIN_SPECS[0]["caption"],
                "creditText": "Listingrail Ops Packs",
            },
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "category": "Software > Business & Productivity Software > Workflow Automation Templates",
                "description": V2_DESCRIPTION,
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "brand": {"@type": "Brand", "name": BRAND},
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "name": "Gumroad (Merchant of Record)"},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": f"{PRODUCT_NAME} (n8n JSON + MIT douyin_ops.py Companion)",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Cross-platform (n8n, Excel, Google Sheets, Notion, Python 3.11+)",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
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
                "@id": f"{CANONICAL}#article",
                "headline": f"{PRODUCT_NAME} V2 clip export checklist",
                "description": V2_DESCRIPTION,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@id": f"{SITE_ORIGIN}/#author"},
                "publisher": {"@id": f"{SITE_ORIGIN}/#organization"},
                "mainEntityOfPage": CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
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
    return json.dumps(graph, indent=2)


def _build_article_jsonld() -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE_ORIGIN}/#organization",
                "name": "Listingrail",
                "url": f"{SITE_ORIGIN}/",
            },
            {
                "@type": "Person",
                "@id": f"{SITE_ORIGIN}/#author",
                "name": "Ben (benthepythondev)",
                "url": GUMROAD_STOREFRONT,
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{GUIDE_CANONICAL}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#primary-image",
                "url": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
                "contentUrl": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "caption": PIN_SPECS[1]["caption"],
            },
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "V2 clip export guide for Douyin Video & Downloader Ops Pack",
                "description": V2_DESCRIPTION,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@id": f"{SITE_ORIGIN}/#author"},
                "publisher": {"@id": f"{SITE_ORIGIN}/#organization"},
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech-article",
                "headline": "V2 clip export guide for Douyin Video & Downloader Ops Pack",
                "proficiencyLevel": "Beginner",
                "dependencies": "n8n Community or Cloud, optional Python 3.11+ for free MIT douyin_ops.py CLI",
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@id": f"{SITE_ORIGIN}/#author"},
                "publisher": {"@id": f"{SITE_ORIGIN}/#organization"},
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
            },
        ],
    }
    return json.dumps(graph, indent=2)


def _shared_css(prefix: str = "") -> str:
    return f"""
  @font-face {{
    font-family: 'Bricolage Grotesque'; font-weight: 200 800; font-display: swap;
    src: url('{prefix}bricolage-grotesque.woff2') format('woff2');
  }}
  @font-face {{
    font-family: 'Plus Jakarta Sans'; font-weight: 200 800; font-display: swap;
    src: url('{prefix}plus-jakarta-sans.woff2') format('woff2');
  }}
""" + """
  :root {
    --ground: #F7F8FA;
    --surface: #FFFFFF;
    --surface-tint: #ECEFF4;
    --ink: #10141C;
    --ink-muted: #424B5B;
    --accent: #D92D4B;
    --accent-dark: #B01F3A;
    --accent-soft: #FDE8EC;
    --ok-ink: #116B45;
    --ok-bg: #E3F6EC;
    --line: #D4DAE4;
    --line-strong: #10141C;
    --dark-bg: #10141C;
    --dark-surface: #181E2A;
    --dark-ink: #F5F7FA;
    --dark-muted: #C2CBD9;
    --font-display: 'Bricolage Grotesque', system-ui, -apple-system, sans-serif;
    --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0;
    background: var(--ground);
    color: var(--ink);
    font-family: var(--font-body);
    font-size: 16px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }
  ::selection { background: var(--accent); color: #FFFFFF; }
  a { color: var(--accent-dark); text-underline-offset: 3px; }
  a:hover { color: var(--ink); }
  a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {
    outline: 3px solid var(--accent);
    outline-offset: 2px;
  }
  .skip-link {
    position: absolute; left: -9999px; top: 0;
    background: var(--ink); color: #FFFFFF; padding: 10px 16px; z-index: 50;
  }
  .skip-link:focus { left: 16px; top: 16px; }
  .wrap { width: min(1240px, 100% - 32px); margin: 0 auto; }

  /* Header */
  header.site-nav {
    background: var(--surface);
    border-bottom: 2px solid var(--line-strong);
    position: sticky; top: 0; z-index: 30;
  }
  .nav-inner {
    display: flex; align-items: center; justify-content: space-between;
    gap: 16px; min-height: 68px; flex-wrap: wrap; padding: 10px 0;
  }
  .wordmark {
    display: inline-flex; align-items: center; gap: 10px;
    font-family: var(--font-display); font-weight: 800; font-size: 1.15rem;
    letter-spacing: -0.02em; color: var(--ink); text-decoration: none;
  }
  .rec-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent); display: inline-block; }
  .nav-links { display: flex; align-items: center; gap: 22px; flex-wrap: wrap; }
  .nav-links a {
    color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem;
  }
  .nav-links a:hover { color: var(--accent-dark); }
  .nav-links a[aria-current="page"] { color: var(--accent-dark); text-decoration: underline; text-underline-offset: 6px; }

  /* Buttons */
  .btn {
    display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    min-height: 46px; padding: 0 22px; font-family: var(--font-body);
    font-weight: 700; font-size: 0.96rem; text-decoration: none; cursor: pointer;
    border: 2px solid var(--ink); border-radius: 2px;
    transition: background-color 180ms ease, color 180ms ease, transform 120ms ease;
  }
  .btn:active { transform: translateY(1px); }
  .btn-primary { background: var(--accent); border-color: var(--accent); color: #FFFFFF; }
  .btn-primary:hover { background: var(--accent-dark); border-color: var(--accent-dark); color: #FFFFFF; }
  .btn-secondary { background: var(--surface); color: var(--ink); }
  .btn-secondary:hover { background: var(--ink); color: #FFFFFF; }
  .btn-dark { background: var(--ink); color: #FFFFFF; border-color: var(--ink); }
  .btn-dark:hover { background: var(--accent); border-color: var(--accent); color: #FFFFFF; }

  /* Breadcrumb */
  .crumbs {
    padding: 18px 0 0; font-size: 0.88rem; color: var(--ink-muted);
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
  }
  .crumbs a { color: var(--ink-muted); text-decoration: none; }
  .crumbs a:hover { color: var(--ink); text-decoration: underline; }

  /* Hero */
  .hero-band {
    padding: 40px 0 64px;
    background: var(--ground);
    border-bottom: 2px solid var(--line-strong);
  }
  .hero-grid {
    display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
    gap: 36px; align-items: start;
  }
  h1 {
    font-family: var(--font-display); font-weight: 800;
    font-size: clamp(2.15rem, 4.1vw, 3.35rem);
    line-height: 1.04; letter-spacing: -0.035em;
    margin: 0 0 18px; color: var(--ink); text-wrap: balance;
  }
  h2 {
    font-family: var(--font-display); font-weight: 700;
    font-size: clamp(1.55rem, 2.6vw, 2.15rem);
    line-height: 1.12; letter-spacing: -0.025em;
    margin: 0 0 14px; color: var(--ink); text-wrap: balance;
  }
  h3 {
    font-family: var(--font-display); font-weight: 700;
    font-size: 1.18rem; line-height: 1.25; margin: 0 0 10px; color: var(--ink);
  }
  .lead {
    font-size: 1.08rem; line-height: 1.58; color: var(--ink-muted);
    max-width: 60ch; margin: 0 0 24px;
  }
  .hero-actions { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 26px; }
  /* Each sample track uses the same one-minute scale. */
  .clip-review { padding: clamp(16px, 2vw, 32px); }
  .clip-review h2 { margin: 0; }
  .clip-review > p { margin: 6px 0 20px; color: var(--ink-muted); }
  .clip-review > a { display: inline-flex; align-items: center; min-height: 44px; margin-top: 12px; }
  .track { font-variant-numeric: tabular-nums; }
  @media (prefers-reduced-motion: no-preference) {
    @keyframes reveal-track {
      from { transform: translateX(-6px); opacity: .7; }
      to { transform: translateX(0); opacity: 1; }
    }
    .track summary > * { animation: reveal-track 220ms ease-out backwards; }
    .track .timeline { animation-delay: 50ms; }
    .track strong { animation-delay: 100ms; }
  }
  .track summary {
    display: grid; grid-template-columns: auto 1fr auto 16px; gap: 12px;
    align-items: center; padding: 18px 0; cursor: pointer; font-weight: 600;
  }
  .track summary::after { content: "+"; font-size: 1.3rem; text-align: center; }
  .track[open] summary::after { content: "−"; }
  .track summary:hover, .track[open] summary { color: var(--accent-dark); }
  .track summary:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }
  .track summary::-webkit-details-marker { display: none; }
  .track p { margin: 0 0 16px; }
  .timeline { background: var(--surface-tint); padding: 6px 8px; position: relative; color: var(--ink); }
  .timeline::after { content: ""; position: absolute; inset: auto auto 0 0; width: var(--length); height: 4px; background: var(--ink-muted); }
  [data-result="export_ready"] .timeline::after { background: var(--ok-ink); }
  [data-result="format_issue"] .timeline::after { background: var(--accent); }
  .track strong { width: 7em; }
  .delivery { max-width: 62ch; }
  .nav-links a.btn-primary, .nav-links a.btn-primary:hover { color: white; }
  [id] { scroll-margin-top: 100px; }
  .guide-step, .panel-head, .foot-links, .feed-bar { overflow-wrap: anywhere; }
  .guide-step code { white-space: normal; }
  .guide-step pre code { white-space: pre; }
  .guide-step a, .guide-aside > a, .section-intro a { display: inline-block; min-height: 24px; }
  .guide-step a[download], .guide-aside > a, .section-intro a[download] {
    display: inline-flex; align-items: center; min-height: 44px;
  }
  .sample-reasons { margin: 20px 0 12px; }
  .sample-reasons div { display: grid; grid-template-columns: 5em 1fr; gap: 12px; padding: 8px 0; }
  .sample-reasons dt { font-weight: 700; font-variant-numeric: tabular-nums; }
  .sample-reasons dd { margin: 0; }
  .band .sim-panel { margin-bottom: 32px; }
  @media (max-width: 600px) {
    .track summary { grid-template-columns: auto 1fr 16px; gap: 8px; }
    .track strong { width: auto; text-align: right; }
    .track .timeline { grid-area: 2 / 1 / 3 / -1; }
    .nav-links a { min-height: 44px; display: inline-flex; align-items: center; }
  }

  /* Live Simulator Panel (data-ui) */
  .sim-panel {
    background: var(--surface); border: 2px solid var(--line-strong);
  }
  .sim-bar {
    background: var(--dark-bg); color: var(--dark-ink);
    padding: 13px 18px; display: flex; justify-content: space-between; align-items: center; gap: 12px;
    font-size: 0.82rem; font-weight: 700;
  }
  .sim-bar .sig { color: #FF758F; }
  .sim-controls {
    padding: 16px 18px; background: var(--surface-tint);
    border-bottom: 1px solid var(--line);
    display: grid; grid-template-columns: 1.25fr 0.75fr; gap: 12px;
  }
  .field label {
    display: block; font-size: 0.82rem; font-weight: 700; color: var(--ink); margin-bottom: 5px;
  }
  .field input, .field select {
    width: 100%; min-height: 40px; padding: 6px 10px;
    background: var(--surface); border: 1.5px solid var(--ink); border-radius: 2px;
    font-family: var(--font-body); font-size: 0.92rem; color: var(--ink);
  }
  .sim-status {
    padding: 12px 18px; font-size: 0.85rem;
    font-weight: 700; border-bottom: 1px solid var(--line);
    display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  }
  .sim-error {
    margin: 14px 18px; padding: 12px 14px;
    background: var(--accent-soft); color: var(--accent-dark);
    font-size: 0.84rem; font-weight: 700;
    border: 1.5px solid var(--accent);
  }
  .table-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
  table.data-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
  table.data-table th {
    text-align: left; padding: 10px 14px; background: var(--surface-tint);
    border-bottom: 1.5px solid var(--line-strong); font-weight: 700; white-space: nowrap;
  }
  table.data-table td {
    padding: 10px 14px; border-bottom: 1px solid var(--line); vertical-align: top;
  }
  table.data-table tr:last-child td { border-bottom: 0; }
  .mono { font-variant-numeric: tabular-nums; }
  .num { text-align: right; white-space: nowrap; }
  .flag-pill {
    display: inline-block; padding: 2px 8px; font-family: var(--font-mono);
    font-size: 0.875rem; font-weight: 700; border-radius: 2px;
  }
  .flag-up { background: var(--ok-bg); color: var(--ok-ink); }
  .flag-down { background: var(--accent-soft); color: var(--accent-dark); }

  /* Sections */
  section.band { padding: 72px 0; }
  #v2 { background: var(--surface); }
  #v2 .wrap { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, .95fr); gap: 36px; }
  #v2 caption { font-weight: 700; text-align: left; padding-bottom: 12px; }
  #v2 th { white-space: normal; }
  #v2 td { text-align: right; font-variant-numeric: tabular-nums; }
  @media (max-width: 960px) {
    #v2 .wrap { grid-template-columns: 1fr; gap: 8px; }
  }
  section.band.tinted { background: var(--surface-tint); }
  section.band.dark { background: var(--dark-bg); color: var(--dark-ink); border-bottom-color: #263042; }
  section.band.dark h2, section.band.dark h3 { color: var(--dark-ink); }
  section.band.dark p { color: var(--dark-muted); }
  section.band.dark a { color: #FF8DA2; }
  .section-intro { max-width: 60ch; color: var(--ink-muted); margin: 0 0 32px; }

  /* Visual Catalog Gallery */
  .pin-grid {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 26px;
    align-items: start;
  }
  .pin-item {
    background: var(--surface); border: 2px solid var(--line-strong);
    display: flex; flex-direction: column;
  }
  .pin-media {
    display: block; background: var(--surface-tint); border-bottom: 2px solid var(--line-strong);
    overflow: hidden;
  }
  .pin-media img {
    display: block; width: 100%; height: auto; aspect-ratio: 2 / 3;
  }
  .pin-meta { padding: 18px; display: flex; flex-direction: column; gap: 10px; }
  .pin-meta h3 { margin: 0; font-size: 1.04rem; }
  .pin-meta p { margin: 0; font-size: 0.9rem; color: var(--ink-muted); line-height: 1.48; }
  .pin-links { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 4px; }
  .pin-links a { font-size: 0.86rem; font-weight: 700; }
  .feed-bar {
    margin-top: 26px; padding: 16px 20px; background: var(--surface);
    display: flex; flex-wrap: wrap; gap: 16px; align-items: center; justify-content: space-between;
  }
  .feed-bar code { font-size: 0.86rem; }

  /* ZIP Artifact Inspector */
  .inspector-box { background: var(--surface); border: 2px solid var(--line-strong); }
  .tab-bar {
    display: flex; flex-wrap: wrap; border-bottom: 2px solid var(--line-strong);
    background: var(--surface-tint);
  }
  .tab-bar button {
    appearance: none; border: 0; border-right: 1px solid var(--line);
    background: transparent; color: var(--ink); font-family: var(--font-body);
    font-weight: 700; font-size: 0.9rem; padding: 14px 18px; cursor: pointer;
    min-height: 46px;
  }
  .tab-bar button[aria-selected="true"] {
    background: var(--ink); color: #FFFFFF;
  }
  .tab-panel { padding: 20px; }
  .tab-panel[hidden] { display: none; }
  p code, li code {
    font-size: 0.88em;
    background: var(--surface-tint);
    padding: 1px 5px;
    border-radius: 2px;
    overflow-wrap: anywhere;
  }
  .guide-grid > * { min-width: 0; }
  .code-block {
    margin: 0; padding: 16px; background: #10141C; color: #EEF2F8;
    font-size: 0.83rem; line-height: 1.55;
    overflow-x: auto; max-width: 100%; max-height: 380px;
  }
  .panel-head {
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
    flex-wrap: wrap; margin-bottom: 12px;
  }

  /* ROI Workbench */
  .roi-grid {
    display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 28px;
    align-items: start;
  }
  .roi-inputs {
    background: var(--surface); border: 2px solid var(--line-strong); padding: 24px;
    display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
  }
  .roi-results {
    background: var(--dark-bg); color: var(--dark-ink);
    border: 2px solid var(--line-strong); padding: 26px;
  }
  .roi-kpi-row {
    display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
    margin-bottom: 18px;
  }
  .roi-kpi { background: var(--dark-surface); padding: 16px; }
  .roi-kpi span { display: block; font-size: 0.875rem; color: var(--dark-muted); }
  .roi-kpi strong {
    display: block; margin-top: 6px; font-family: var(--font-display);
    font-size: 1.55rem; font-weight: 800; color: #FFFFFF; font-variant-numeric: tabular-nums;
  }
  .roi-kpi.highlight strong { color: #7CE3B0; }
  .formula-note {
    font-size: 0.83rem; color: var(--dark-muted);
    margin: 0; line-height: 1.55;
  }

  /* Limits & Ecosystem Two-Column */
  .split-2 {
    display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 28px;
  }
  .plain-panel {
    background: var(--surface); border: 2px solid var(--line-strong); padding: 24px;
  }
  .plain-panel ul { margin: 12px 0 0; padding-left: 20px; }
  .plain-panel li { margin-bottom: 10px; color: var(--ink-muted); }
  .plain-panel li strong { color: var(--ink); }

  /* FAQ list (side-by-side non-accordion layout) */
  .faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
  .faq-entry {
    background: var(--surface); border-top: 3px solid var(--ink); padding: 20px 22px;
  }
  .faq-entry h3 { font-size: 1.05rem; margin-bottom: 8px; }
  .faq-entry p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); line-height: 1.58; }

  /* Footer */
  footer.site-foot {
    background: var(--dark-bg); color: var(--dark-muted); padding: 48px 0;
  }
  .foot-grid {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 28px; flex-wrap: wrap;
  }
  .foot-brand {
    font-family: var(--font-display); font-weight: 800; font-size: 1.25rem;
    color: #FFFFFF; margin-bottom: 8px;
  }
  .foot-links { display: flex; flex-wrap: wrap; gap: 18px; }
  .foot-links a { color: var(--dark-ink); text-decoration: none; font-size: 0.9rem; font-weight: 600; }
  .foot-links a:hover { color: #FF758F; text-decoration: underline; }
  .foot-note { margin: 18px 0 0; font-size: 0.84rem; max-width: 76ch; color: #9EA8B9; }

  /* Guide prose */
  .guide-shell { padding: 36px 0 72px; }
  .guide-grid {
    display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.65fr);
    gap: 36px; align-items: start;
  }
  .guide-step {
    background: var(--surface); border: 2px solid var(--line-strong);
    padding: 24px 26px; margin-bottom: 22px;
  }
  .guide-shell .lead a {
    display: flex; width: fit-content; align-items: center; min-height: 44px; margin-top: 8px;
  }
  .guide-step p { color: var(--ink-muted); margin: 0 0 12px; }
  .guide-aside {
    background: var(--surface); border: 2px solid var(--line-strong); padding: 22px;
    position: sticky; top: 88px;
  }
  .reference-heading { margin-top: 24px; }
  .guide-aside img { width: 100%; height: auto; aspect-ratio: 2 / 3; display: block; border: 1px solid var(--line); }

  @media (max-width: 960px) {
    .hero-grid, .pin-grid, .roi-grid, .split-2, .faq-list, .guide-grid {
      grid-template-columns: minmax(0, 1fr);
    }
    .guide-aside { position: static; }
  }
  @media (max-width: 600px) {
    header.site-nav { position: static; }
    .hero-band { padding: 28px 0 44px; }
    section.band { padding: 48px 0; }
    .sim-controls, .roi-inputs, .roi-kpi-row { grid-template-columns: minmax(0, 1fr); }
    .nav-links { gap: 4px 10px; justify-content: space-between; width: 100%; }
    .nav-links a { flex: none; }
    .nav-inner { gap: 0; padding-bottom: 0; }
    .nav-links .btn-primary { display: none; }
    .nav-links a[href="#visual-catalog"] { display: none; }
    .guide-shell { padding-top: 0; }
    .hero-actions .btn { flex: 1 1 auto; padding: 0 12px; }
    .crumbs { padding-top: 4px; }
    .crumbs .pack-suffix { display: none; }
    .crumbs a { display: inline-flex; align-items: center; min-height: 44px; min-width: 44px; }
    .hero-grid { gap: 12px; }
  }
  @media (prefers-reduced-motion: reduce) {
    html { scroll-behavior: auto; }
    .btn { transition: none; }
  }
"""


def build_product_html() -> str:
    """Build owned-domain Product Rich Pin landing page for Douyin Video & Downloader Ops Pack."""
    jsonld = _build_product_jsonld()
    sample_csv_preview = build_sample_csv_text().strip()
    calc_csv_preview = "\n".join(
        ["section,parameter,default_value,formula_or_notes"]
        + [f"{s},{p},{d},{n}" for s, p, d, n in CALCULATOR_CSV_ROWS]
    )

    pins_html = ""
    for pin in PIN_SPECS:
        save_url = _pin_save_button_url(pin)
        pins_html += f"""
        <article class="pin-item">
          <a class="pin-media" href="{html.escape(pin['link'])}">
            <picture>
              <source srcset="{pin['stem']}.webp" type="image/webp">
              <img src="{pin['stem']}.png" alt="{html.escape(pin['alt'])}" width="1000" height="1500" loading="lazy" decoding="async">
            </picture>
          </a>
          <div class="pin-meta">
            <h3>{html.escape(pin['pinTitle'])}</h3>
            <p>{html.escape(pin['caption'])}</p>
            <div class="pin-links">
              <a href="{html.escape(save_url)}" target="_blank" rel="noopener noreferrer">Save on Pinterest</a>
              <a href="{pin['stem']}.png" target="_blank" rel="noopener noreferrer">Full 1400x2100 PNG</a>
            </div>
          </div>
        </article>"""

    comp_rows = ""
    for name, rate, yr1, includes, fit, tradeoff in COMPETITORS:
        comp_rows += f"""
            <tr>
              <td><strong>{html.escape(name)}</strong></td>
              <td class="mono">{html.escape(rate)}</td>
              <td class="mono num"><strong>{html.escape(yr1)}</strong></td>
              <td>{html.escape(includes)}</td>
              <td>{html.escape(fit)}</td>
              <td>{html.escape(tradeoff)}</td>
            </tr>"""

    faq_html = ""
    for q, a in FAQS:
        faq_html += f"""
        <article class="faq-entry">
          <h3>{html.escape(q)}</h3>
          <p>{html.escape(a)}</p>
        </article>"""

    sample_json = json.dumps(SAMPLE_CSV_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(PRODUCT_NAME)} (${PRICE_USD}) | V2 clip checklist</title>
  <meta name="description" content="{V2_DESCRIPTION}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="author" content="Ben (benthepythondev)">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="Douyin Video &amp; Downloader Ops Pack: 3-Node n8n Workflow, 400-Row CSV &amp; Notion Kit (${PRICE_USD})">
  <meta property="og:description" content="{V2_DESCRIPTION}">
  <meta property="og:image" content="{CANONICAL}{PIN_SPECS[0]['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{PIN_SPECS[0]['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(PIN_SPECS[0]['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Douyin Video &amp; Downloader Ops Pack (${PRICE_USD} Once)">
  <meta name="twitter:description" content="{V2_DESCRIPTION}">
  <meta name="twitter:image" content="{CANONICAL}{PIN_SPECS[0]['stem']}.png">

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>

  <script type="application/ld+json">
{jsonld}
  </script>

  <style>{_shared_css()}</style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-nav">
    <div class="wrap nav-inner">
      <a class="wordmark" href="{SITE_ORIGIN}/packs/"><span class="rec-dot" aria-hidden="true"></span>Listingrail Ops Packs</a>
      <nav class="nav-links" aria-label="Primary">
        <a href="guide/">Setup guide</a>
        <a href="#inspector">V1 files</a>
        <a href="#roi">Calculator</a>
        <a href="#compare">Costs</a>
        <a href="#visual-catalog">V1 examples</a>
        <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">View on Gumroad</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb">
        <a href="{SITE_ORIGIN}/">Home</a>
        <span aria-hidden="true">/</span>
        <a href="{SITE_ORIGIN}/packs/">Ops Packs</a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">Douyin<span class="pack-suffix"> Video &amp; Downloader Ops Pack</span></span>
      </nav>
    </div>

    <section class="hero-band">
      <div class="wrap hero-grid">
        <div>
          <h1>Check Douyin clips before export</h1>
          <p class="lead">
            Preview the V2 n8n workflow. It checks recorded permission, file format, duration and export status
            offline. It never downloads video or grants usage rights.
          </p>
          <p class="delivery"><strong>${PRICE_USD} USD once, plus applicable tax.</strong>
            Check the file count on Gumroad. One ZIP means V1 only. For the clip checklist, look for two ZIPs
            and open V2 first.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Check files on Gumroad</a>
            <a class="btn btn-secondary" href="guide/">Read the V2 guide</a>
          </div>
        </div>
{clip_review()}
      </div>
    </section>

    <section class="band" id="v2">
      <div class="wrap">
        <div>
          <h2>Check the full V2 sample</h2>
          <p class="section-intro">The {V2['bytes']:,}-byte V2 ZIP contains six files. Run the three-node workflow
            manually and compare the results with the expected JSON. The setup guide explains how to load the
            separate CSV, build the Notion views and use the calculator.</p>
          <p class="section-intro">The workflow checks the values you supply. Review the underlying rights yourself.</p>
        </div>
        <table class="data-table">
          <caption>Results for all {PACK['datasetRows']} synthetic records</caption>
          <tbody>
            <tr><th scope="row">Export ready</th><td>265</td></tr>
            <tr><th scope="row">Format issue</th><td>68</td></tr>
            <tr><th scope="row">Excluded for unknown rights</th><td>67</td></tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="band" id="visual-catalog">
      <div class="wrap">
        <h2>V1 reference sheets</h2>
        <p class="section-intro">These original examples cover metric changes and costs. Use the V2 guide for clip checks.</p>
        <div class="pin-grid">
          {pins_html}
        </div>
        <div class="feed-bar">
          <div><strong>Catalog Feeds:</strong> ready for Pinterest Merchant Catalog ingestion and verification</div>
          <div class="pin-links">
            <a href="pinterest-catalog.csv"><code>pinterest-catalog.csv</code></a>
            <a href="catalog.xml"><code>catalog.xml</code></a>
            <a href="pinterest-catalog.json"><code>pinterest-catalog.json</code></a>
            <a href="{MD_URL}"><code>{SLUG}.md</code></a>
          </div>
        </div>
      </div>
    </section>

    <section class="band tinted" id="inspector">
      <div class="wrap">
        <h2>Original V1 files</h2>
        <p class="section-intro">The original {ZIP_BYTES:,}-byte ZIP tracks changes in metrics.
          The V1 columns and thresholds do not apply to V2 clips.
          <a href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download the 12-row V1 sample CSV</a>.</p>
        <div class="sim-panel" data-ui="change-review-simulator" aria-label="Live 3-node n8n Change-Review Simulator">
          <div class="sim-bar">
            <span>V1 metric simulator</span>
            <span class="sig">Local example</span>
          </div>
          <div class="sim-controls">
            <div class="field">
              <label for="sim-preset">Dataset preset</label>
              <select id="sim-preset">
                <option value="sample12">12-row ZIP CSV excerpt (4 series)</option>
                <option value="demo3">Built-in Node 2 demo (100, 110, 82)</option>
                <option value="single">Single observation (series 0134, 0 flags)</option>
                <option value="conflict">Timestamp conflict test (throws error)</option>
                <option value="invalid">Invalid metric_value <= 0 (throws error)</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-threshold">minimumPercent (%)</label>
              <input id="sim-threshold" type="number" min="1" max="100" step="1" value="10">
            </div>
          </div>
          <div class="sim-status">
            <span id="sim-summary">8 material changes across 4 series at 10%</span>
            <span class="mono">Zero network calls</span>
          </div>
          <div id="sim-error" class="sim-error" hidden role="alert"></div>
          <div class="table-scroll">
            <table class="data-table">
              <thead>
                <tr>
                  <th>series id</th>
                  <th class="num">previous</th>
                  <th class="num">current</th>
                  <th class="num">change</th>
                </tr>
              </thead>
              <tbody id="sim-rows"></tbody>
            </table>
          </div>
        </div>

        <div class="inspector-box" data-inspector>
          <div class="tab-bar" role="tablist" aria-label="ZIP artifact tabs">
            <button type="button" role="tab" id="tab-workflow" aria-controls="panel-workflow" aria-selected="true">n8n Workflow JSON (2,744 B)</button>
            <button type="button" role="tab" id="tab-csv" aria-controls="panel-csv" aria-selected="false">400-Row Sample CSV (40.1 KB)</button>
            <button type="button" role="tab" id="tab-notion" aria-controls="panel-notion" aria-selected="false">Notion Blueprint (174 B)</button>
            <button type="button" role="tab" id="tab-roi" aria-controls="panel-roi" aria-selected="false">ROI Calculator CSV (477 B)</button>
            <button type="button" role="tab" id="tab-playbook" aria-controls="panel-playbook" aria-selected="false">Playbook (1,259 B)</button>
          </div>

          <div class="tab-panel" id="panel-workflow" role="tabpanel" aria-labelledby="tab-workflow">
            <div class="panel-head">
              <strong>douyin-video-downloader-ops-pack_workflow.json (3 connected nodes)</strong>
              <button type="button" class="btn btn-secondary" data-copy-target="code-workflow">Copy JSON</button>
            </div>
            <pre class="code-block"><code id="code-workflow">{html.escape(WORKFLOW_JSON_TEXT)}</code></pre>
          </div>

          <div class="tab-panel" id="panel-csv" role="tabpanel" aria-labelledby="tab-csv" hidden>
            <div class="panel-head">
              <strong>douyin-video-downloader-ops-pack_sample_400.csv (first 12 of 400 rows, 134 series)</strong>
              <a class="btn btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download 12-row CSV</a>
            </div>
            <pre class="code-block"><code id="code-csv">{html.escape(sample_csv_preview)}</code></pre>
          </div>

          <div class="tab-panel" id="panel-notion" role="tabpanel" aria-labelledby="tab-notion" hidden>
            <div class="panel-head">
              <strong>NOTION_TEMPLATE.md (Master Dashboard 3-view outline)</strong>
              <button type="button" class="btn btn-secondary" data-copy-target="code-notion">Copy Markdown</button>
            </div>
            <pre class="code-block"><code id="code-notion">{html.escape(NOTION_BLUEPRINT_TEXT)}</code></pre>
          </div>

          <div class="tab-panel" id="panel-roi" role="tabpanel" aria-labelledby="tab-roi" hidden>
            <div class="panel-head">
              <strong>douyin-video-downloader-ops-pack_calculator.csv (raw Excel/Sheets formulas)</strong>
              <button type="button" class="btn btn-secondary" data-copy-target="code-roi">Copy CSV</button>
            </div>
            <pre class="code-block"><code id="code-roi">{html.escape(calc_csv_preview)}</code></pre>
          </div>

          <div class="tab-panel" id="panel-playbook" role="tabpanel" aria-labelledby="tab-playbook" hidden>
            <div class="panel-head">
              <strong>PLAYBOOK.md (5-step offline test &amp; rollout checklist)</strong>
              <button type="button" class="btn btn-secondary" data-copy-target="code-playbook">Copy Playbook</button>
            </div>
            <pre class="code-block"><code id="code-playbook">{html.escape(PLAYBOOK_TEXT)}</code></pre>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="roi">
      <div class="wrap">
        <h2>Estimate time savings</h2>
        <p class="section-intro">
          Mirrors the exact formulas inside <code>douyin-video-downloader-ops-pack_calculator.csv</code>: cell
          <code>C6 = C2*C4/60</code> and cell <code>C7 = C6*C3-C5</code>. Defaults are loaded with the playbook's
          600-record V1 example. Enter your own measurements below.
        </p>

        <div class="roi-grid">
          <div class="roi-inputs">
            <div class="field">
              <label for="roi-c2">C2: monthly_records</label>
              <input id="roi-c2" type="number" min="1" step="50" value="600">
            </div>
            <div class="field">
              <label for="roi-c3">C3: hourly_analyst_rate_usd ($)</label>
              <input id="roi-c3" type="number" min="1" step="5" value="65">
            </div>
            <div class="field">
              <label for="roi-c4">C4: minutes_saved_per_record</label>
              <input id="roi-c4" type="number" min="0" step="0.5" value="1">
            </div>
            <div class="field">
              <label for="roi-c5">C5: monthly_cost_usd ($)</label>
              <input id="roi-c5" type="number" min="0" step="10" value="50">
            </div>
          </div>

          <div class="roi-results">
            <div class="roi-kpi-row">
              <div class="roi-kpi">
                <span>C6: hours saved / mo</span>
                <strong id="roi-out-hours">10.0</strong>
              </div>
              <div class="roi-kpi">
                <span>C7: net monthly savings</span>
                <strong id="roi-out-net">$600</strong>
              </div>
              <div class="roi-kpi highlight">
                <span>Year-1 net (after ${PRICE_USD})</span>
                <strong id="roi-out-yr1">$7,141</strong>
              </div>
            </div>
            <p class="formula-note">
              Formulas verified from ZIP: C6 = C2 * C4 / 60 | C7 = C6 * C3 - C5 | Year-1 net = (C7 * 12) - 59.
              Model outputs reflect only the numbers you enter, never a guarantee of financial savings.
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="band tinted" id="compare">
      <div class="wrap">
        <h2>First-year costs</h2>
        <p class="section-intro">
          Pricing below was checked live on December 17, 2026 across n8n, Brand24, and Sprout Social. Pick hosted SaaS
          if you want a managed social inbox or multi-platform crawler; pick this ${PRICE_USD} kit when you own your CSV exports
          and want to run checks locally.
        </p>
        <div class="table-scroll" style="background:#FFFFFF;border:2px solid #10141C;">
          <table class="data-table">
            <thead>
              <tr>
                <th>Option</th>
                <th>Billing</th>
                <th class="num">Year-1 Spend</th>
                <th>What you get</th>
                <th>Best fit</th>
                <th>Tradeoff / limit</th>
              </tr>
            </thead>
            <tbody>
              {comp_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="band" id="limits">
      <div class="wrap">
        <h2>What you need to supply</h2>
        <p class="section-intro">
          Clear boundaries save buyer time. Here is exactly what the ${PRICE_USD} pack does not include, plus our free MIT CLI
          and optional public collector if you want end-to-end Douyin ingest.
        </p>
        <div class="split-2">
          <div class="plain-panel">
            <h3>Explicit limits of the ${PRICE_USD} ZIP</h3>
            <ul>
              <li><strong>No live Douyin scraping or downloads inside the ZIP:</strong> All 400 CSV rows are synthetic schema test records. The n8n workflow makes zero external HTTP calls until you connect your own CSV reader or feed.</li>
              <li><strong>Independent third-party kit:</strong> Douyin is a trademark of ByteDance Ltd. This workflow kit is not affiliated with, endorsed by, or connected to ByteDance or Douyin.</li>
              <li><strong>V1 metrics only.</strong> Node 3 compares consecutive timestamps inside each <code>[id, currency]</code> pair and halts on conflicting values at identical timestamps.</li>
            </ul>
          </div>
          <div class="plain-panel">
            <h3>Free MIT CLI and live collector pairing</h3>
            <ul>
              <li><strong>Free MIT starter CLI (<a href="{STARTER_REPO_URL}" target="_blank" rel="noopener noreferrer">oss-douyin-video-downloader-ops-pack</a>):</strong> Zero-dependency Python 3.11+ tool (<code>douyin_ops.py</code>) that normalizes Apify JSON or flat CSV exports, deduplicates post IDs, tracks content fingerprints with <code>monitor</code>, generates POSIX <code>curl</code> download scripts with <code>plan</code>, and serves a local read-only JSON API.</li>
              <li><strong>Optional live Apify collector (<a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener noreferrer">douyin-video-scraper</a>):</strong> If you need fresh public Douyin post metadata to feed into <code>douyin_ops.py</code> and this n8n pack, run the separate Apify actor and export JSON or CSV.</li>
              <li><strong>Ready to roll out?</strong> Follow the <a href="{GUIDE_CANONICAL}">3-node offline n8n setup guide</a> or get the complete ZIP on <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Gumroad (${PRICE_USD} one-time)</a>.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="band tinted" id="faq">
      <div class="wrap">
        <h2>Technical questions and answers</h2>
        <p class="section-intro">
          Check which archive you have before choosing a sample.
        </p>
        <div class="faq-list">
          {faq_html}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-foot">
    <div class="wrap">
      <div class="foot-grid">
        <div>
          <div class="foot-brand">Listingrail Ops Packs</div>
          <div>Owned-domain documentation and Pinterest visual catalog for B2B workflow kits.</div>
        </div>
        <div class="foot-links">
          <a href="{SITE_ORIGIN}/packs/">All Ops Packs</a>
          <a href="guide/">Setup guide</a>
          <a href="{MD_URL}">Markdown Twin</a>
          <a href="{STARTER_REPO_URL}" target="_blank" rel="noopener noreferrer">MIT CLI Repo</a>
          <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Gumroad Checkout (${PRICE_USD})</a>
          <a href="{SITE_ORIGIN}/privacy/">Privacy</a>
          <a href="{SITE_ORIGIN}/terms/">Terms</a>
        </div>
      </div>
      <p class="foot-note">
        Published {TODAY} by Ben (benthepythondev). Checkout and EU VAT/sales tax invoicing are handled by Gumroad as
        Merchant of Record. Douyin is a trademark of ByteDance Ltd.; this kit is an independent offline workflow package.
      </p>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
    if (location.hostname === 'listingrail.com') {{
      const widget = document.createElement('script');
      widget.src = '/api/public/capture/widget.js';
      document.head.appendChild(widget);
    }}
  </script>
  <script>
  (function () {{
    'use strict';
    var SAMPLE_12 = {sample_json};
    var DEMO_3 = [
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '110.00', currency: 'USD', captured_at: '2026-12-02T09:00:00Z' }},
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '82.00', currency: 'USD', captured_at: '2026-12-03T09:00:00Z' }}
    ];
    var SINGLE_1 = [
      {{ id: 'douyin-video-downloader-ops-pack-0134', entity_name: 'Synthetic Dev Data Record 134', metric_value: '200.00', currency: 'USD', captured_at: '2026-12-05T13:00:00Z' }}
    ];
    var CONFLICT_2 = [
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '125.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
    ];
    var INVALID_1 = [
      {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '0', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
    ];

    function runNode3(rows, minPct) {{
      var series = new Map();
      for (var i = 0; i < rows.length; i++) {{
        var row = rows[i];
        var value = Number(row.metric_value);
        var time = Date.parse(row.captured_at);
        if (!String(row.id || '').trim() || !row.currency || !Number.isFinite(time) || !Number.isFinite(value) || value <= 0) {{
          throw new Error('Check id, currency, captured_at and positive metric_value');
        }}
        var key = JSON.stringify([row.id, row.currency]);
        if (!series.has(key)) series.set(key, new Map());
        var points = series.get(key);
        if (points.has(time) && points.get(time).value !== value) {{
          throw new Error('Conflicting observations at one time');
        }}
        points.set(time, {{ value: value, row: row }});
      }}
      var out = [];
      series.forEach(function (points) {{
        var sorted = Array.from(points.entries()).sort(function (a, b) {{ return a[0] - b[0]; }});
        for (var j = 1; j < sorted.length; j++) {{
          var previous = sorted[j - 1][1].value;
          var cur = sorted[j][1];
          var change = 100 * (cur.value - previous) / previous;
          if (Math.abs(change) >= minPct) {{
            out.push({{
              id: cur.row.id,
              previous: previous,
              current: cur.value,
              change_percent: Number(change.toFixed(2))
            }});
          }}
        }}
      }});
      return {{ flags: out, seriesCount: series.size }};
    }}

    var presetEl = document.getElementById('sim-preset');
    var threshEl = document.getElementById('sim-threshold');
    var summaryEl = document.getElementById('sim-summary');
    var errorEl = document.getElementById('sim-error');
    var tbodyEl = document.getElementById('sim-rows');

    function renderSim() {{
      var preset = presetEl.value;
      var minPct = Math.max(0.1, Number(threshEl.value) || 10);
      var rows = preset === 'demo3' ? DEMO_3
        : preset === 'single' ? SINGLE_1
        : preset === 'conflict' ? CONFLICT_2
        : preset === 'invalid' ? INVALID_1
        : SAMPLE_12;
      tbodyEl.innerHTML = '';
      try {{
        var res = runNode3(rows, minPct);
        errorEl.hidden = true;
        errorEl.textContent = '';
        var sWord = res.seriesCount === 1 ? 'series' : 'series';
        summaryEl.textContent = res.flags.length + ' material changes across ' + res.seriesCount + ' ' + sWord + ' at ' + minPct + '%';
        if (!res.flags.length) {{
          var trEmpty = document.createElement('tr');
          trEmpty.innerHTML = '<td colspan="4" class="mono">0 rows flagged (no consecutive swing >= ' + minPct + '%)</td>';
          tbodyEl.appendChild(trEmpty);
          return;
        }}
        res.flags.forEach(function (f) {{
          var tr = document.createElement('tr');
          var shortId = f.id.replace('douyin-video-downloader-ops-pack-', 'douyin-ops-');
          var cls = f.change_percent >= 0 ? 'flag-up' : 'flag-down';
          var sign = f.change_percent >= 0 ? '+' : '';
          tr.innerHTML =
            '<td class="mono">' + shortId + '</td>' +
            '<td class="mono num">$' + f.previous.toFixed(2) + '</td>' +
            '<td class="mono num">$' + f.current.toFixed(2) + '</td>' +
            '<td class="num"><span class="flag-pill ' + cls + '">' + sign + f.change_percent.toFixed(2) + '%</span></td>';
          tbodyEl.appendChild(tr);
        }});
      }} catch (err) {{
        summaryEl.textContent = 'Run halted by Node 3 validation guard';
        errorEl.hidden = false;
        errorEl.textContent = 'Error: ' + err.message;
      }}
    }}

    presetEl.addEventListener('change', renderSim);
    threshEl.addEventListener('input', renderSim);
    renderSim();

    // Raw-grid ROI formula workbench
    var c2 = document.getElementById('roi-c2');
    var c3 = document.getElementById('roi-c3');
    var c4 = document.getElementById('roi-c4');
    var c5 = document.getElementById('roi-c5');
    var outHrs = document.getElementById('roi-out-hours');
    var outNet = document.getElementById('roi-out-net');
    var outYr1 = document.getElementById('roi-out-yr1');

    function renderRoi() {{
      var recs = Math.max(0, Number(c2.value) || 0);
      var rate = Math.max(0, Number(c3.value) || 0);
      var mins = Math.max(0, Number(c4.value) || 0);
      var cost = Math.max(0, Number(c5.value) || 0);
      var hrs = (recs * mins) / 60;
      var net = (hrs * rate) - cost;
      var yr1 = (net * 12) - {PRICE_USD};
      outHrs.textContent = hrs.toFixed(1);
      outNet.textContent = (net < 0 ? '-$' : '$') + Math.round(Math.abs(net)).toLocaleString('en-US');
      outYr1.textContent = (yr1 < 0 ? '-$' : '$') + Math.round(Math.abs(yr1)).toLocaleString('en-US');
    }}

    [c2, c3, c4, c5].forEach(function (inp) {{ inp.addEventListener('input', renderRoi); }});
    renderRoi();
  }})();
  </script>
</body>
</html>
"""


def build_guide_html() -> str:
    """Build owned-domain Article Rich Pin setup guide."""
    jsonld = _build_article_jsonld()
    pin2 = PIN_SPECS[1]
    save_url = _pin_save_button_url(pin2)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>V2 n8n clip export guide | Douyin Ops Pack</title>
  <meta name="description" content="{V2_DESCRIPTION}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="author" content="Ben (benthepythondev)">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="V2 n8n clip export guide for Douyin Video &amp; Downloader Ops Pack">
  <meta property="og:description" content="{V2_DESCRIPTION}">
  <meta property="og:image" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Short-Video &amp; Dev-Data Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta property="article:tag" content="n8n workflow">
  <meta property="article:tag" content="Douyin video ops">
  <meta property="article:tag" content="Clip export checklist">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="V2 n8n clip export guide | Douyin Ops Pack">
  <meta name="twitter:description" content="{V2_DESCRIPTION}">
  <meta name="twitter:image" content="{CANONICAL}{pin2['stem']}.png">

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>

  <script type="application/ld+json">
{jsonld}
  </script>

  <style>{_shared_css("../")}</style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="site-nav">
    <div class="wrap nav-inner">
      <a class="wordmark" href="{SITE_ORIGIN}/packs/"><span class="rec-dot" aria-hidden="true"></span>Listingrail Ops Packs</a>
      <nav class="nav-links" aria-label="Primary">
        <a href="../">Overview</a>
        <a href="./" aria-current="page">Setup guide</a>
        <a href="../#inspector">V1 files</a>
        <a href="../#compare">Costs</a>
        <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">View on Gumroad</a>
      </nav>
    </div>
  </header>

  <main id="main" class="guide-shell">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb">
        <a href="{SITE_ORIGIN}/">Home</a>
        <span aria-hidden="true">/</span>
        <a href="{SITE_ORIGIN}/packs/">Ops Packs</a>
        <span aria-hidden="true">/</span>
        <a href="{CANONICAL}" aria-label="Douyin Video &amp; Downloader Ops Pack">Douyin<span class="pack-suffix"> Video &amp; Downloader Ops Pack</span></a>
        <span aria-hidden="true">/</span>
        <span aria-current="page">Setup guide</span>
      </nav>

      <div style="margin-top:24px;margin-bottom:32px;">
        <h1>Douyin clip export guide</h1>
        <p class="lead">Use the V2 ZIP for clip checks. If Gumroad lists only one ZIP, you have the original tracker.
          <a href="#v1">Go to the V1 instructions</a></p>
      </div>

      <div class="guide-grid">
        <div>
          <article class="guide-step">
            <h2>Run the three-clip example</h2>
            <p>Open <code>{V2['name']}</code>. In n8n, choose <strong>Import from File</strong> and select
              <code>{PACK['workflowFilename']}</code>. Leave it inactive and choose <strong>Execute Workflow</strong>.
              No credentials are needed.</p>
            <p><strong>{PACK['sampleNodeName']}</strong> sends three synthetic records to
              <strong>{html.escape(PACK['processNodeName'])}</strong>. Compare the results with the expected output JSON.</p>
            <dl class="sample-reasons">
              <div><dt>CLIP-01</dt><dd>The authorized 45-second MP4 passes.</dd></div>
              <div><dt>CLIP-02</dt><dd>FLV fails the format check. Use MP4 or MOV.</dd></div>
              <div><dt>CLIP-03</dt><dd>Permission is unknown. The workflow excludes this MP4.</dd></div>
            </dl>
            <a href="../{CLIP_SAMPLE}" download>Download the V2 example CSV</a>
          </article>
          <article class="guide-step">
            <h2>Check the full inventory</h2>
            <p>Replace the sample node with a CSV reader. Send one item per row from the 400-row V2 CSV.
              Keep the column names <code>{', '.join(PACK['datasetColumns'])}</code>.</p>
            <p>A missing clip ID stops the run. Only <code>authorized</code> clips qualify. Use MP4 or MOV,
              a duration above zero and at most 3,600 seconds, and an export status of <code>ready</code> or
              <code>completed</code>. The workflow checks metadata only. It cannot verify a license or fetch video.</p>
            <p>Check for 265 export-ready clips, 68 format issues and 67 exclusions. Create the Notion views
              {', '.join(PACK['notionViews'])} from the outline. In the calculator, replace C2 through C5
              with your measured inputs.</p>
          </article>

          <h2 id="v1">Original V1 tracker</h2>
          <p>Use this separate workflow only for dated metrics. Its CSV has different columns.</p>
          <article class="guide-step">
            <h2>1. Import and execute the offline dry-run</h2>
            <p>
              In n8n, open <strong>Workflows &gt; Import from File</strong> and select
              <code>douyin-video-downloader-ops-pack_workflow.json</code> (2,744 bytes). Leave the workflow inactive
              and click <strong>Execute Workflow</strong> on Node 1 (<code>Run example</code>).
            </p>
            <p>
              Node 2 emits three dated observations (<code>100</code>, <code>110</code>, <code>82</code>) for
              <code>demo-1</code> in USD. Node 3 (<code>Flag material changes</code>) evaluates
              <code>minimumPercent = 10</code> and outputs two flagged items: <code>+10.00%</code> and
              <code>-25.45%</code>. Zero credentials or network calls are required.
            </p>
          </article>

          <article class="guide-step">
            <h2>2. Validate against the 400-row synthetic CSV</h2>
            <p>
              Replace Node 2 (<code>Sample observations</code>) with an n8n <strong>Read/Write Files from Disk</strong>
              plus <strong>Extract from File (CSV)</strong> pair pointed at
              <code>douyin-video-downloader-ops-pack_sample_400.csv</code> (or test first with the ungated
              <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">12-row sample CSV</a>).
            </p>
            <p>
              Every row must supply a non-empty <code>id</code>, a positive numeric <code>metric_value</code>, a
              <code>currency</code> code, and a valid ISO-8601 <code>captured_at</code> timestamp. Running all 400 rows
              across 134 series emits 266 flagged changes (133 complete 3-point series times 2 swings; series
              <code>0134</code> has one point and emits 0 false flags).
            </p>
          </article>

          <article class="guide-step">
            <h2>3. Keep the timestamp conflict guard active</h2>
            <p>
              Node 3 groups records strictly by <code>[id, currency]</code> so you never mix incompatible units. If two
              rows carry the exact same <code>captured_at</code> timestamp with different values, Node 3 throws
              <code>Conflicting observations at one time</code> and stops execution so you can clean duplicate exports
              before alerting your team.
            </p>
          </article>

          <article class="guide-step">
            <h2>4. Pair with the free MIT douyin_ops.py CLI</h2>
            <p>
              If your upstream inputs come from Apify <code>douyin-video-scraper</code> dataset JSON or inconsistent CSV
              headers, preprocess them locally with our free MIT CLI
              (<a href="{STARTER_REPO_URL}" target="_blank" rel="noopener noreferrer">oss-douyin-video-downloader-ops-pack</a>):
            </p>
            <pre class="code-block"><code>python3 douyin_ops.py normalize examples/sample_posts.json --out out
python3 douyin_ops.py monitor examples/sample_posts.json --state state/douyin.json --out monitor-out --monitor-id douyin-ops
python3 douyin_ops.py plan examples/sample_posts.json --out plan-out --kind video</code></pre>
          </article>

          <article class="guide-step">
            <h2>5. Map flagged outputs into Notion and size ROI</h2>
            <p>
              Create the three Master Dashboard views listed in <code>NOTION_TEMPLATE.md</code>:
              <strong>Table</strong> (full log), <strong>Pipeline</strong> (analyst review status), and
              <strong>Alerts</strong> (filtered to flagged rows from Node 3). Open
              <code>douyin-video-downloader-ops-pack_calculator.csv</code> with formula evaluation enabled and enter
              your team's own values in cells <code>C2</code> to <code>C5</code>.
            </p>
            <div class="hero-actions" style="margin-bottom:0;margin-top:16px;">
              <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get the ${PRICE_USD} Ops Pack on Gumroad</a>
              <a class="btn btn-secondary" href="{CANONICAL}">Back to interactive simulator</a>
            </div>
          </article>
        </div>

        <aside class="guide-aside">
          <h3>V2 sample results</h3>
          <p>Compare the three clip decisions before you switch to your own data.</p>
          <a href="../#sample">See the checklist preview</a>
          <h3 class="reference-heading">V1 workflow reference</h3>
          <picture>
            <source srcset="../{pin2['stem']}.webp" type="image/webp">
            <img src="../{pin2['stem']}.png" alt="{html.escape(pin2['alt'])}" width="1000" height="1500">
          </picture>
          <p style="font-size:0.9rem;color:var(--ink-muted);margin:12px 0;">
            Save this 2:3 architecture reference to your workflow automation board on Pinterest.
          </p>
          <div class="pin-links">
            <a class="btn btn-secondary" style="width:100%;" href="{html.escape(save_url)}" target="_blank" rel="noopener noreferrer">Save Guide Pin on Pinterest</a>
          </div>
        </aside>
      </div>
    </div>
  </main>

  <footer class="site-foot">
    <div class="wrap">
      <div class="foot-grid">
        <div>
          <div class="foot-brand">Listingrail Ops Packs</div>
          <div>Setup documentation for the Douyin Video &amp; Downloader Ops Pack (${PRICE_USD} one-time).</div>
        </div>
        <div class="foot-links">
          <a href="{CANONICAL}">Pack Overview</a>
          <a href="{SITE_ORIGIN}/packs/">All Ops Packs</a>
          <a href="{MD_URL}">Markdown Twin</a>
          <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Gumroad (${PRICE_USD})</a>
        </div>
      </div>
      <p class="foot-note">
        Published {TODAY} by Ben (benthepythondev). All sample records are synthetic; no live Douyin scraping or
        credentials are bundled. Not affiliated with ByteDance Ltd.
      </p>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    return f"""# {PRODUCT_NAME} (${PRICE_USD} One-Time)

> Preview the V2 offline n8n checklist. One Gumroad ZIP means V1 only. Look for two ZIPs for V2.

## V2 clip export checklist

The {V2['bytes']:,}-byte V2 archive contains a manual n8n workflow, 400 synthetic clip records, the expected
output JSON, a Notion outline, calculator and playbook. It does not download media or grant rights.
[Three example records]({CANONICAL}{CLIP_SAMPLE}) produce one authorized MP4 ready for export, one FLV
format issue and one exclusion for unknown permission. The full CSV gives 265 ready, 68 format issues and 67 exclusions.

- Canonical Product Rich Pin URL: {CANONICAL}
- Canonical Setup Guide (Article Rich Pin): {GUIDE_CANONICAL}
- Ungated 12-row Sample CSV: {SAMPLE_URL}
- Gumroad Checkout (${PRICE_USD} one-time, EU VAT handled by Gumroad MoR): {GUMROAD_URL}
- Free MIT CLI Companion: {STARTER_REPO_URL}
- Related Live Apify Collector (separate product): {APIFY_ACTOR_URL}
- Pinterest Catalog Feeds:
  - CSV: {CANONICAL}pinterest-catalog.csv
  - RSS/XML: {CANONICAL}catalog.xml
  - JSON Manifest: {CANONICAL}pinterest-catalog.json

## Original V1 metric tracker ({ZIP_BYTES:,} bytes)

1. `douyin-video-downloader-ops-pack_workflow.json` (2,744 bytes): 3 connected n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, and same-timestamp conflict error guard.
2. `douyin-video-downloader-ops-pack_sample_400.csv` (40,161 bytes): 400 synthetic observations across 134 series (`id, entity_name, metric_value, currency, captured_at`), producing 266 material change flags at 10%.
3. `NOTION_TEMPLATE.md` (174 bytes): Master Dashboard outline with `Table`, `Pipeline`, and `Alerts` views.
4. `douyin-video-downloader-ops-pack_calculator.csv` (477 bytes): Formula-enabled Excel/Google Sheets ROI workbook (`C6 = C2*C4/60`, `C7 = C6*C3-C5`).
5. `PLAYBOOK.md` (1,259 bytes): 5-step offline test and rollout instructions.

## Explicit Limits

- All 400 sample rows are synthetic schema test records.
- No live Douyin scraping, login, credentials, media downloads, or data licenses are included in the ZIP.
- Independent third-party workflow pack; not affiliated with ByteDance Ltd. or Douyin.

## Verified Dec 17, 2026 Year-1 Cost Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
| {PRODUCT_NAME} | ${PRICE_USD} one-time ZIP | ${PRICE_USD} |
| n8n Cloud Pro (10k runs/mo) | EUR 50/mo billed annually | EUR 600 |
| Brand24 Individual (3 keywords) | $199/mo billed annually | $2,388 |
| Sprout Social Standard (1 seat) | $199/seat/mo billed annually | $2,388 |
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
                    "product_type": "Digital Workflow Kits > Short-Video & Dev-Data Ops",
                    "custom_label_0": pin["custom_label_0"],
                    "custom_label_1": pin["custom_label_1"],
                }
            )

    # RSS 2.0 / Merchant XML feed
    g_ns = "http://base.google.com/ns/1.0"
    ET.register_namespace("g", g_ns)
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        "Owned-domain Pinterest Product and Article Rich Pin catalog for Douyin Video & Downloader Ops Pack ($59 once)."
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
        "apifyActorUrl": APIFY_ACTOR_URL,
        "generatedDate": TODAY,
        "zipBytes": ZIP_BYTES,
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
        out_dir / CLIP_SAMPLE,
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
        (OUT_DIR / CLIP_SAMPLE).write_text(clip_sample_csv(), encoding="utf-8")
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
