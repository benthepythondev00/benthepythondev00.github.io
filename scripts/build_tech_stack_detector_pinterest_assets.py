#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Tech Stack Detector Ops Pack
($99 one-time, Gumroad /l/ntqopa).

Generates under packs/tech-stack-detector-ops-pack/:
  - index.html                                (Owned-domain Product Rich Pin landing page)
  - guide/index.html                          (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                   (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                     (Pinterest Visual Catalog CSV feed)
  - catalog.xml                               (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                    (Structured catalog manifest + SHA256 + dHashes)
  - pin-metric-diff-ledger-2x3.png/.webp      (1400x2100 HiDPI PNG + 1000x1500 WebP)
  - pin-n8n-3node-blueprint-2x3.png/.webp
  - pin-year1-ops-cost-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/tech-stack-detector-ops-pack.md

Usage:
  python3 scripts/build_tech_stack_detector_pinterest_assets.py --dry-run
  python3 scripts/build_tech_stack_detector_pinterest_assets.py --write
  python3 scripts/build_tech_stack_detector_pinterest_assets.py --verify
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
SLUG = "tech-stack-detector-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

PRODUCT_DIR = ROOT / "products" / SLUG
WORKFLOW_SRC = PRODUCT_DIR / "tech-stack-detector-ops-pack_workflow.json"
CALC_SRC = PRODUCT_DIR / "tech-stack-detector-ops-pack_calculator.csv"
NOTION_SRC = PRODUCT_DIR / "NOTION_TEMPLATE.md"
SAMPLE_SRC = ROOT / SLUG / "sample_observations.csv"
ZIP_SRC = PRODUCT_DIR / "files" / "tech-stack-detector-ops-pack.zip"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/tech-stack-detector"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/ntqopa"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = "Tech Stack Detector Ops Pack"
PRICE_USD = 99
PRICE_STR = "99.00"
ZIP_BYTES = 7538
ZIP_SIZE = "7.36 KB"
ZIP_SHA256 = "ab071cb3bcc0db1d0f711dfb2ae35f1bb4932500949ee76421076c514829111d"
CSV_ROWS = 600
CSV_COLS = 5
CSV_SERIES = 200
CSV_FLAGS_AT_10 = 400
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover/OG and sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "tech-stack-og": "02618e9a9a9a4010",
    "cellwork-trade-pin-01-ledger": "737a925fd9aeae8a",
    "cellwork-trade-pin-02-workflow": "333b4b3b661b4b47",
    "cellwork-trade-pin-03-cost": "86808684a25b5939",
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

# Verified 12-row sample excerpt from tech-stack-detector-ops-pack_sample_600.csv
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "tech-stack-detector-ops-pack-0001", "entity_name": "Synthetic B2B Saas Ops Record 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "tech-stack-detector-ops-pack-0001", "entity_name": "Synthetic B2B Saas Ops Record 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "tech-stack-detector-ops-pack-0001", "entity_name": "Synthetic B2B Saas Ops Record 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "tech-stack-detector-ops-pack-0002", "entity_name": "Synthetic B2B Saas Ops Record 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "tech-stack-detector-ops-pack-0002", "entity_name": "Synthetic B2B Saas Ops Record 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "tech-stack-detector-ops-pack-0002", "entity_name": "Synthetic B2B Saas Ops Record 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "tech-stack-detector-ops-pack-0003", "entity_name": "Synthetic B2B Saas Ops Record 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "tech-stack-detector-ops-pack-0003", "entity_name": "Synthetic B2B Saas Ops Record 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "tech-stack-detector-ops-pack-0003", "entity_name": "Synthetic B2B Saas Ops Record 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
    {"id": "tech-stack-detector-ops-pack-0004", "entity_name": "Synthetic B2B Saas Ops Record 4", "metric_value": "400.00", "currency": "USD", "captured_at": "2026-12-01T11:30:00Z"},
    {"id": "tech-stack-detector-ops-pack-0004", "entity_name": "Synthetic B2B Saas Ops Record 4", "metric_value": "440.00", "currency": "USD", "captured_at": "2026-12-01T11:45:00Z"},
    {"id": "tech-stack-detector-ops-pack-0004", "entity_name": "Synthetic B2B Saas Ops Record 4", "metric_value": "328.00", "currency": "USD", "captured_at": "2026-12-01T12:00:00Z"},
]

# Verbatim formula rows from tech-stack-detector-ops-pack_calculator.csv inside the delivered ZIP
CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "600", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Inputs", "minutes_saved_per_record", "0", "Enter measured minutes saved per observation"),
    ("Inputs", "monthly_cost_usd", "0", "Include subscriptions and review time"),
    ("Model", "hours_saved_per_month", "=C2*C4/60", "Records times minutes divided by 60"),
    ("Summary", "net_monthly_savings_usd", "=C6*C3-C5", "Labor savings less ongoing cost"),
]

NOTION_OUTLINE_LINES = [
    "# Tech Stack Detector Ops Pack - Notion Workspace Blueprint",
    "",
    "## Tech Stack Detector Ops Pack - Master Dashboard",
    "- View: Table",
    "- View: Pipeline",
    "- View: Alerts",
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "tech-stack-ops-pin-01-ledger",
        "stem": "pin-metric-diff-ledger-2x3",
        "title": "Tech Stack Detector Ops Pack ($99 Once): n8n Change Ledger & 600-Row CSV",
        "pinTitle": "Tech Stack Detector Ops Pack ($99 Once): Offline n8n Change Ledger",
        "description": (
            "Review recurring B2B SaaS Ops metric exports with a tested 3-node n8n workflow, "
            "600-row synthetic CSV (200 series, 400 flags at 10% threshold), Notion 3-view "
            "Master Dashboard outline, and formula ROI spreadsheet. $99 once on Gumroad, "
            "zero credentials required to test offline."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_metric_diff_ledger",
        "alt": (
            "2:3 visual blueprint of the Tech Stack Detector Ops Pack metric diff ledger "
            "showing 100 to 110 (+10%) and 110 to 82 (-25.45%) flags across 600 rows"
        ),
        "custom_label_0": "b2b_saas_ops",
        "custom_label_1": "metric_diff_ledger",
    },
    {
        "id": "tech-stack-ops-pin-02-workflow",
        "stem": "pin-n8n-3node-blueprint-2x3",
        "title": "3-Node Offline n8n Change-Review Blueprint: Validation & Conflict Guards",
        "pinTitle": "3-Node Offline n8n Change-Review Blueprint + Setup Guide",
        "description": (
            "Step-by-step n8n change-review guide: import the 3-node JSON workflow, verify "
            "+10% and -25.45% flags offline with zero API keys, enforce strict positive "
            "metric_value and same-timestamp conflict guards, and map flagged rows into "
            "Notion Table, Pipeline, and Alerts views."
        ),
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_n8n_3node_blueprint",
        "alt": (
            "2:3 dark architectural blueprint of the 3-node n8n workflow from Run example "
            "through Sample observations to Flag material changes with conflict guard"
        ),
        "custom_label_0": "n8n_setup_guide",
        "custom_label_1": "3node_blueprint",
    },
    {
        "id": "tech-stack-ops-pin-03-benchmark",
        "stem": "pin-year1-ops-cost-benchmark-2x3",
        "title": "B2B Ops Change Review Cost: $99 Once vs $2,400-$5,940/Yr SaaS Plans",
        "pinTitle": "B2B Ops Change Review: $99 Once vs $2,400-$5,940/Yr SaaS",
        "description": (
            "Honest Year-1 cost and ROI formula breakdown for B2B SaaS Ops teams: Tech Stack "
            "Detector Ops Pack ($99 one-time offline n8n CSV review kit) vs Wappalyzer Pro "
            "($2,400/yr annual) and BuiltWith Basic ($3,540/yr). Includes C6=C2*C4/60 and "
            "C7=C6*C3-C5 raw-grid ROI formulas."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_year1_ops_cost_benchmark",
        "alt": (
            "2:3 benchmark chart comparing $99 one-time Tech Stack Detector Ops Pack "
            "against $2,400/yr Wappalyzer Pro and $3,540/yr BuiltWith Basic plus ROI formulas"
        ),
        "custom_label_0": "roi_benchmark",
        "custom_label_1": "zero_subscription",
    },
]

FAQS: list[tuple[str, str]] = [
    (
        "What is inside the Tech Stack Detector Ops Pack ZIP?",
        "The verified 7,538-byte ZIP contains five files: tech-stack-detector-ops-pack_workflow.json "
        "(3-node importable n8n workflow), tech-stack-detector-ops-pack_sample_600.csv (600 synthetic rows "
        "across 200 record IDs), NOTION_TEMPLATE.md (Master Dashboard outline for Table, Pipeline, and Alerts), "
        "tech-stack-detector-ops-pack_calculator.csv (raw-grid ROI formulas), and PLAYBOOK.md. It is $99 once "
        "with instant digital delivery on Gumroad.",
    ),
    (
        "Does this Ops Pack scan live websites or read DNS records?",
        "No. The workflow reviews numeric metric_value observations you supply in a CSV and runs completely "
        "offline without making HTTP requests or reading DNS. For live website technology detection across "
        "headers, HTML, scripts, and DNS, pair it with the separate Tech Stack Detector actor on Apify "
        "(from $2.30 per 1,000 results on the Free plan).",
    ),
    (
        "Which columns are required by the 3-node n8n workflow?",
        "Every row needs a non-empty id, a strictly positive number in metric_value, a currency code, and a "
        "valid ISO timestamp in captured_at. entity_name is optional and is carried through to flagged output rows. "
        "Missing fields or non-positive values stop the run immediately.",
    ),
    (
        "How does Flag material changes handle thresholds and timestamp conflicts?",
        "Node 3 groups rows by [id, currency], sorts each series chronologically by captured_at, and compares "
        "each observation with the preceding point. Any row where Math.abs(change) >= minimumPercent (default 10) "
        "is emitted with previous and change_percent rounded to two decimals. Two different values at the exact "
        "same timestamp throw Conflicting observations at one time and halt the run.",
    ),
    (
        "How do the spreadsheet ROI calculator formulas work?",
        "Cell C6 computes =C2*C4/60 (monthly records multiplied by minutes saved per record divided by 60) and "
        "cell C7 computes =C6*C3-C5 (hours saved multiplied by hourly analyst rate minus monthly cost). With the "
        "playbook example of 600 records, 1 minute saved per record, $65/hour, and $50 monthly cost, the sheet "
        "returns 10 hours saved and $600 net monthly savings.",
    ),
    (
        "Can I test the CSV schema and change logic before buying?",
        "Yes. Download the ungated 12-row sample_observations.csv directly from this page or run the live "
        "browser Change-Review Simulator above. It executes the exact grouping, sorting, threshold, and "
        "conflict-guard rules shipped inside tech-stack-detector-ops-pack_workflow.json.",
    ),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash(path: Path) -> str:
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
    minutes_saved: float = 1.0,
    monthly_cost: float = 50.0,
) -> dict[str, float]:
    """Mirror exact raw-grid formulas C6 = C2*C4/60 and C7 = C6*C3-C5."""
    hours = (monthly_records * minutes_saved) / 60.0
    net = (hours * hourly_rate) - monthly_cost
    return {
        "hours_saved_per_month": round(hours, 2),
        "net_monthly_savings_usd": round(net, 2),
        "year1_net_after_pack_usd": round((net * 12.0) - PRICE_USD, 2),
    }


def _load_workflow_pretty() -> str:
    raw = json.loads(WORKFLOW_SRC.read_text(encoding="utf-8"))
    # Avoid unicode bullet/dash inside displayed snippet while keeping exact structure
    raw["name"] = "Tech Stack Detector Ops Pack - Review changes"
    return json.dumps(raw, indent=2)


def _pin_intent_url(pin: dict[str, Any]) -> str:
    q = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{q}"


def _pin1_html() -> str:
    """Pin 1 (1400x2100): Architectural Paper Ledger + Petrol-Teal Band."""
    rows_html = ""
    ledger_items = [
        ("...0001", "Record 1", "100.00", "110.00", "+10.00%", "up"),
        ("...0001", "Record 1", "110.00", "82.00", "-25.45%", "down"),
        ("...0002", "Record 2", "200.00", "220.00", "+10.00%", "up"),
        ("...0002", "Record 2", "220.00", "164.00", "-25.45%", "down"),
        ("...0003", "Record 3", "300.00", "330.00", "+10.00%", "up"),
        ("...0003", "Record 3", "330.00", "246.00", "-25.45%", "down"),
        ("...0004", "Record 4", "400.00", "440.00", "+10.00%", "up"),
        ("...0004", "Record 4", "440.00", "328.00", "-25.45%", "down"),
    ]
    for rid, ent, prev, curr, pct, cls in ledger_items:
        rows_html += (
            f"<tr>"
            f"<td class='mono'>{rid}</td>"
            f"<td>{ent}</td>"
            f"<td class='mono num'>{prev}</td>"
            f"<td class='mono num'>{curr}</td>"
            f"<td class='mono num {cls}'>{pct}</td>"
            f"</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{width:1400px;height:2100px;background:#F4F7F8;color:#0C1921;font-family:'IBM Plex Sans',system-ui,-apple-system,sans-serif;overflow:hidden;display:flex;flex-direction:column}}
  .top-band{{background:#0E636B;color:#FFFFFF;padding:74px 76px 68px;position:relative}}
  .brand-row{{display:flex;justify-content:space-between;align-items:center;font-size:26px;font-weight:600;color:#CFEAE8;margin-bottom:34px;letter-spacing:0.01em}}
  .price-tag{{background:#FFFFFF;color:#0C1921;padding:12px 26px;font-weight:800;font-size:28px;border-radius:4px}}
  h1{{font-family:'Space Grotesk','IBM Plex Sans',system-ui,sans-serif;font-size:84px;line-height:1.02;letter-spacing:-0.03em;font-weight:800;max-width:1180px}}
  .sub{{margin-top:26px;font-size:32px;line-height:1.38;color:#E2F2F1;max-width:1160px}}
  .main{{flex:1;padding:58px 76px 56px;display:flex;flex-direction:column;gap:40px;background-image:radial-gradient(#C7D6DC 1.4px,transparent 1.4px);background-size:28px 28px}}
  .schema-bar{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}
  .col-chip{{background:#FFFFFF;border:2px solid #C6D5DC;padding:20px 18px;border-radius:4px}}
  .col-name{{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:24px;font-weight:700;color:#0E636B}}
  .col-type{{font-size:20px;color:#455A66;margin-top:6px}}
  .ledger-wrap{{background:#FFFFFF;border:2px solid #0C1921;border-radius:6px;overflow:hidden}}
  .ledger-head{{background:#0C1921;color:#FFFFFF;padding:22px 28px;display:flex;justify-content:space-between;align-items:center;gap:16px;font-size:23px;font-weight:600}}
  .ledger-head span{{white-space:nowrap}}
  .ledger-head .mono{{font-family:'IBM Plex Mono',ui-monospace,monospace;color:#7CE3DC;font-size:21px;white-space:nowrap}}
  table{{width:100%;border-collapse:collapse;font-size:25px}}
  th{{text-align:left;padding:18px 26px;background:#E8EFF2;color:#0C1921;font-weight:700;border-bottom:2px solid #C6D5DC;font-size:22px}}
  td{{padding:20px 26px;border-bottom:1px solid #DCE6EA}}
  tr:last-child td{{border-bottom:none}}
  .mono{{font-family:'IBM Plex Mono',ui-monospace,monospace;font-variant-numeric:tabular-nums}}
  .num{{text-align:right}}
  .up{{color:#146C43;font-weight:700;background:#E7F6EE}}
  .down{{color:#B42318;font-weight:700;background:#FCECEB}}
  .metrics-strip{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
  .stat{{background:#FFFFFF;border:2px solid #C6D5DC;padding:28px 30px;border-radius:6px}}
  .stat-val{{font-family:'Space Grotesk',system-ui,sans-serif;font-size:52px;font-weight:800;color:#0C1921;line-height:1.05;font-variant-numeric:tabular-nums}}
  .stat-lbl{{font-size:23px;color:#455A66;margin-top:10px;line-height:1.3}}
  .footer{{background:#0C1921;color:#E7F0F3;padding:34px 68px;display:flex;justify-content:space-between;align-items:center;gap:18px;font-size:22px;font-weight:600}}
  .footer span{{white-space:nowrap}}
  .footer .url{{font-family:'IBM Plex Mono',ui-monospace,monospace;color:#7CE3DC;font-size:21px;white-space:nowrap}}
</style></head>
<body>
  <div class="top-band">
    <div class="brand-row">
      <span>Listingrail Ops Packs | Tech Stack Detector Ops Pack</span>
      <span class="price-tag">$99 ONE-TIME</span>
    </div>
    <h1>Flag material metric changes in n8n offline</h1>
    <p class="sub">3-node importable n8n JSON, 600-row synthetic CSV (200 series), Notion 3-view outline, and raw-grid ROI calculator. Zero credentials to test.</p>
  </div>
  <div class="main">
    <div class="schema-bar">
      <div class="col-chip"><div class="col-name">id</div><div class="col-type">Series key</div></div>
      <div class="col-chip"><div class="col-name">entity_name</div><div class="col-type">Optional label</div></div>
      <div class="col-chip"><div class="col-name">metric_value</div><div class="col-type">Positive float</div></div>
      <div class="col-chip"><div class="col-name">currency</div><div class="col-type">ISO unit code</div></div>
      <div class="col-chip"><div class="col-name">captured_at</div><div class="col-type">ISO-8601 UTC</div></div>
    </div>
    <div class="ledger-wrap">
      <div class="ledger-head">
        <span>Verified Change-Review Ledger</span>
        <span class="mono">minimumPercent = 10 | 8 flags on 12 rows</span>
      </div>
      <table>
        <thead>
          <tr><th>Record ID</th><th>Entity</th><th class="num">Previous</th><th class="num">Current</th><th class="num">Delta</th></tr>
        </thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
    <div class="metrics-strip">
      <div class="stat"><div class="stat-val">600 rows</div><div class="stat-lbl">200 synthetic IDs x 3 time points (400 flags at 10%)</div></div>
      <div class="stat"><div class="stat-val">3 nodes</div><div class="stat-lbl">Imports clean into n8n; stops on timestamp conflicts</div></div>
      <div class="stat"><div class="stat-val">7,538 B</div><div class="stat-lbl">5-file ZIP instant Gumroad download, no subscription</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Free 12-row CSV + browser threshold simulator</span>
    <span class="url">listingrail.com/packs/tech-stack-detector-ops-pack/</span>
  </div>
</body></html>"""


def _pin2_html() -> str:
    """Pin 2 (1400x2100): Deep Slate Engineering Blueprint for 3-Node n8n Flow."""
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{width:1400px;height:2100px;background:#09141C;color:#EDF5F7;font-family:'IBM Plex Sans',system-ui,-apple-system,sans-serif;overflow:hidden;display:flex;flex-direction:column;background-image:linear-gradient(rgba(116,198,204,0.06) 1px,transparent 1px),linear-gradient(90deg,rgba(116,198,204,0.06) 1px,transparent 1px);background-size:40px 40px}
  .header{padding:76px 76px 46px;border-bottom:2px solid #1C3847}
  .meta{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:24px;color:#6CD8D2;margin-bottom:24px}
  h1{font-family:'Space Grotesk',system-ui,sans-serif;font-size:80px;line-height:1.03;letter-spacing:-0.03em;font-weight:800;color:#FFFFFF}
  .lead{margin-top:22px;font-size:30px;line-height:1.42;color:#B3CCD4;max-width:1180px}
  .canvas{flex:1;padding:54px 76px;display:flex;flex-direction:column;gap:34px}
  .node-row{display:flex;flex-direction:column;gap:18px}
  .node{background:#102330;border:2px solid #2A5669;border-radius:8px;padding:30px 36px;display:grid;grid-template-columns:240px 1fr;gap:32px;align-items:center}
  .node.active{border-color:#6CD8D2;background:#122E3B}
  .node-tag{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:22px;font-weight:700;color:#6CD8D2;background:#0A1B24;border:1px solid #2A5669;padding:12px 16px;text-align:center;border-radius:4px}
  .node h2{font-size:34px;font-weight:700;color:#FFFFFF;margin-bottom:8px}
  .node p{font-size:24px;line-height:1.4;color:#BDD4DC}
  .arrow{text-align:center;font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:26px;color:#6CD8D2;letter-spacing:0.1em}
  .code-panel{background:#060E14;border:2px solid #244757;border-radius:8px;padding:32px 36px}
  .code-title{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:22px;color:#F5B971;margin-bottom:18px;font-weight:700}
  pre{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:22px;line-height:1.5;color:#DCECF0;white-space:pre-wrap}
  .kw{color:#6CD8D2}
  .str{color:#F5B971}
  .err{color:#FF9185}
  .notion-row{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
  .view-box{background:#102330;border:2px solid #264B5C;padding:24px 26px;border-radius:6px}
  .view-box strong{display:block;font-size:28px;color:#FFFFFF;margin-bottom:8px}
  .view-box span{font-size:22px;color:#A9C4CE;line-height:1.35}
  .foot{background:#0E636B;color:#FFFFFF;padding:34px 68px;display:flex;justify-content:space-between;align-items:center;gap:18px;font-size:22px;font-weight:700}
  .foot span{white-space:nowrap}
  .foot code{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:20px;color:#DDF7F5;white-space:nowrap}
</style></head>
<body>
  <div class="header">
    <div class="meta">Setup architecture | Tech Stack Detector Ops Pack ($99 once)</div>
    <h1>3-node offline n8n change review</h1>
    <p class="lead">Import one JSON file into n8n. Validate positive metrics, catch conflicting timestamps, and route material diffs into Notion views.</p>
  </div>
  <div class="canvas">
    <div class="node-row">
      <div class="node">
        <div class="node-tag">manualTrigger</div>
        <div><h2>Run example</h2><p>Manual trigger on import. Runs offline with zero API keys, zero webhooks, and zero external HTTP requests.</p></div>
      </div>
      <div class="arrow">|  passes observations  |</div>
      <div class="node">
        <div class="node-tag">n8n Code v2</div>
        <div><h2>Sample observations</h2><p>Emits demo-1 baseline [100, 110, 82] USD. Swap this node for your own CSV reader or Apify export table.</p></div>
      </div>
      <div class="arrow">|  groups by [id, currency]  |</div>
      <div class="node active">
        <div class="node-tag">n8n Code v2</div>
        <div><h2>Flag material changes</h2><p>Sorts by captured_at, computes percent delta, emits +10% and -25.45% flags, and stops on conflicting timestamps.</p></div>
      </div>
    </div>
    <div class="code-panel">
      <div class="code-title">VERBATIM GUARD IN NODE 3 (tech-stack-detector-ops-pack_workflow.json)</div>
      <pre><span class="kw">const</span> minimumPercent = 10;
<span class="kw">if</span> (!String(row.id || <span class="str">''</span>).trim() || !row.currency || !Number.isFinite(time) ||
    !Number.isFinite(value) || value &lt;= 0)
  <span class="kw">throw new</span> Error(<span class="err">'Check id, currency, captured_at and positive metric_value'</span>);
<span class="kw">if</span> (points.has(time) &amp;&amp; points.get(time).value !== value)
  <span class="kw">throw new</span> Error(<span class="err">'Conflicting observations at one time'</span>);</pre>
    </div>
    <div class="notion-row">
      <div class="view-box"><strong>Table View</strong><span>Full observation log grouped by record id and currency</span></div>
      <div class="view-box"><strong>Pipeline View</strong><span>Triage queue for flagged +10% and -25.45% deltas</span></div>
      <div class="view-box"><strong>Alerts View</strong><span>Exception view for threshold breaches and source review</span></div>
    </div>
  </div>
  <div class="foot">
    <span>5-step setup guide + conflict checks</span>
    <code>listingrail.com/packs/tech-stack-detector-ops-pack/guide/</code>
  </div>
</body></html>"""


def _pin3_html() -> str:
    """Pin 3 (1400x2100): Split Alabaster Cost Chart + Deep Teal ROI Formula Block."""
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{width:1400px;height:2100px;background:#F3F5F2;color:#0F1E24;font-family:'IBM Plex Sans',system-ui,-apple-system,sans-serif;overflow:hidden;display:flex;flex-direction:column}
  .upper{padding:76px 76px 56px;flex:1;display:flex;flex-direction:column;justify-content:space-between}
  .kicker{font-size:24px;font-weight:600;color:#0E636B;margin-bottom:18px}
  h1{font-family:'Space Grotesk',system-ui,sans-serif;font-size:84px;line-height:1.03;letter-spacing:-0.03em;font-weight:800;color:#0C1921}
  .sub{margin-top:22px;font-size:30px;line-height:1.42;color:#425661;max-width:1180px}
  .chart{margin-top:52px;display:flex;flex-direction:column;gap:38px}
  .bar-item{display:flex;flex-direction:column;gap:14px}
  .bar-meta{display:flex;justify-content:space-between;align-items:baseline;font-size:29px;font-weight:700;color:#0C1921}
  .bar-meta small{font-size:22px;font-weight:500;color:#4A606B}
  .bar-meta .price{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:33px;font-variant-numeric:tabular-nums}
  .track{width:100%;height:62px;background:#DFE7E5;border-radius:4px;overflow:hidden}
  .fill{height:100%;border-radius:4px}
  .fill.bw-pro{width:100%;background:#7A8E96}
  .fill.bw-basic{width:59.6%;background:#56707A}
  .fill.wap-pro{width:40.4%;background:#355561}
  .fill.pack{width:4.5%;min-width:52px;background:#0E636B}
  .scope-note{margin-top:40px;padding:28px 32px;background:#FFFFFF;border:2px solid #C6D5DC;border-radius:6px;font-size:24px;line-height:1.48;color:#2D424D}
  .lower{background:#0B363A;color:#EEF7F7;padding:66px 76px 70px;display:flex;flex-direction:column;gap:36px}
  .lower h2{font-family:'Space Grotesk',system-ui,sans-serif;font-size:48px;font-weight:800;letter-spacing:-0.02em}
  .formula-grid{display:grid;grid-template-columns:1fr 1fr;gap:28px}
  .fbox{background:#072629;border:2px solid #24676D;border-radius:6px;padding:30px 32px}
  .fcell{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:26px;color:#7AE3DC;font-weight:700;margin-bottom:12px}
  .fval{font-family:'Space Grotesk',system-ui,sans-serif;font-size:60px;font-weight:800;color:#FFFFFF;line-height:1.05;font-variant-numeric:tabular-nums}
  .fdesc{font-size:23px;color:#BDD8D9;margin-top:12px;line-height:1.38}
  .inputs-bar{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
  .in-cell{background:#11464B;padding:18px 20px;border-radius:4px}
  .in-cell span{display:block;font-size:19px;color:#B2D6D8}
  .in-cell strong{display:block;font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:28px;color:#FFFFFF;margin-top:6px}
  .bottom-url{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #24676D;padding-top:26px;font-size:24px;color:#CFEAE9}
  .bottom-url code{font-family:'IBM Plex Mono',ui-monospace,monospace;color:#7AE3DC}
</style></head>
<body>
  <div class="upper">
    <div>
      <div class="kicker">Year-1 cost &amp; formula benchmark | Verified 2026 pricing</div>
      <h1>$99 once vs $2,400 to $5,940/yr</h1>
      <p class="sub">Own the offline n8n change-review kit outright instead of paying recurring watchlist seats for CSV diffing.</p>
      <div class="chart">
        <div class="bar-item">
          <div class="bar-meta"><span>BuiltWith Pro <small>($495/mo live database)</small></span><span class="price">$5,940 / yr</span></div>
          <div class="track"><div class="fill bw-pro"></div></div>
        </div>
        <div class="bar-item">
          <div class="bar-meta"><span>BuiltWith Basic <small>($295/mo, 2 technologies)</small></span><span class="price">$3,540 / yr</span></div>
          <div class="track"><div class="fill bw-basic"></div></div>
        </div>
        <div class="bar-item">
          <div class="bar-meta"><span>Wappalyzer Pro <small>($200/mo annual, 100 watchlist sites)</small></span><span class="price">$2,400 / yr</span></div>
          <div class="track"><div class="fill wap-pro"></div></div>
        </div>
        <div class="bar-item">
          <div class="bar-meta"><span>Tech Stack Detector Ops Pack <small>(5-file ZIP, Gumroad)</small></span><span class="price">$99 once</span></div>
          <div class="track"><div class="fill pack"></div></div>
        </div>
      </div>
      <div class="scope-note">
        <strong>Honest scope check:</strong> BuiltWith and Wappalyzer run hosted live web scans. This $99 Ops Pack reviews exported CSV observations offline in n8n; live site scans are available separately via our Apify Tech Stack Detector actor (from $2.30 per 1,000 results).
      </div>
    </div>
  </div>
  <div class="lower">
    <h2>Included raw-grid ROI calculator formulas</h2>
    <div class="inputs-bar">
      <div class="in-cell"><span>C2 Records/mo</span><strong>600</strong></div>
      <div class="in-cell"><span>C3 Rate/hr</span><strong>$65.00</strong></div>
      <div class="in-cell"><span>C4 Min saved</span><strong>1.0</strong></div>
      <div class="in-cell"><span>C5 Monthly cost</span><strong>$50</strong></div>
    </div>
    <div class="formula-grid">
      <div class="fbox">
        <div class="fcell">C6 = C2*C4/60</div>
        <div class="fval">10.0 hrs/mo</div>
        <div class="fdesc">Analyst review hours saved per month across 600 recurring observations.</div>
      </div>
      <div class="fbox">
        <div class="fcell">C7 = C6*C3-C5</div>
        <div class="fval">$600 / mo</div>
        <div class="fdesc">Modeled net monthly savings after $50 ongoing cost (playbook example).</div>
      </div>
    </div>
    <div class="bottom-url">
      <span>Test live calculator + 12-row CSV free</span>
      <code>listingrail.com/packs/tech-stack-detector-ops-pack/</code>
    </div>
  </div>
</body></html>"""


def render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical Pinterest pins via headless Chromium + Pillow."""
    html_docs = {
        PIN_SPECS[0]["stem"]: _pin1_html(),
        PIN_SPECS[1]["stem"]: _pin2_html(),
        PIN_SPECS[2]["stem"]: _pin3_html(),
    }
    tmp_root = Path(os.environ.get("TMPDIR", tempfile.gettempdir()))
    tmp_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(tmp_root)) as td:
        td_path = Path(td)
        jobs = []
        for stem, doc in html_docs.items():
            html_file = td_path / f"{stem}.html"
            raw_png = td_path / f"{stem}-raw.png"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"stem": stem, "html": str(html_file), "raw": str(raw_png)})

        runner = td_path / "render.cjs"
        runner.write_text(
            f"""const fs = require('fs');
const {{ chromium }} = require('playwright');
const jobs = {json.dumps(jobs)};
(async () => {{
  const launchOpts = {{ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] }};
  if (fs.existsSync('/usr/bin/chromium')) launchOpts.executablePath = '/usr/bin/chromium';
  const browser = await chromium.launch(launchOpts);
  const ctx = await browser.newContext({{ viewport: {{ width: 1400, height: 2100 }}, deviceScaleFactor: 2 }});
  for (const job of jobs) {{
    const page = await ctx.newPage();
    await page.goto('file://' + job.html, {{ waitUntil: 'domcontentloaded' }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(300);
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
                for q in (84, 78, 72, 66, 60):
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


def _gtm_head() -> str:
    return (
        f"  <!-- Google Tag Manager -->\n"
        f"  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':\n"
        f"  new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;\n"
        f"  var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';\n"
        f"  j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;\n"
        f"  f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        f"  <!-- End Google Tag Manager -->"
    )


def _gtm_noscript() -> str:
    return (
        f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" '
        f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
    )


def build_product_html() -> str:
    primary_pin = PIN_SPECS[0]
    primary_img = f"{CANONICAL}{primary_pin['stem']}.png"

    graph = [
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "B2B Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
            ],
        },
        {
            "@type": "Product",
            "name": PRODUCT_NAME,
            "sku": SLUG,
            "brand": {"@type": "Brand", "name": BRAND},
            "category": "Business & Productivity Software",
            "description": (
                "One-time $99 operational kit for B2B SaaS Ops teams: an importable 3-node offline n8n "
                "workflow JSON, 600-row synthetic sample CSV across 200 record IDs, Notion 3-view Master "
                "Dashboard blueprint, raw-grid ROI spreadsheet calculator, and setup playbook."
            ),
            "url": CANONICAL,
            "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
            "offers": {
                "@type": "Offer",
                "price": PRICE_STR,
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "itemCondition": "https://schema.org/NewCondition",
                "url": GUMROAD_URL,
                "seller": {"@type": "Organization", "name": BRAND, "url": GUMROAD_STOREFRONT},
            },
        },
        {
            "@type": "SoftwareApplication",
            "name": PRODUCT_NAME,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "n8n, Notion, Excel, Google Sheets",
            "url": CANONICAL,
            "downloadUrl": GUMROAD_URL,
            "softwareVersion": "1.0",
            "fileSize": ZIP_SIZE,
            "offers": {
                "@type": "Offer",
                "price": PRICE_STR,
                "priceCurrency": "USD",
                "availability": "https://schema.org/InStock",
                "url": GUMROAD_URL,
            },
            "featureList": [
                "Importable 3-node offline n8n workflow JSON with 10% default material-change threshold",
                "600-row synthetic sample CSV covering 200 record IDs and 400 verified flags",
                "Same-timestamp conflict guard and positive metric_value input validation",
                "Notion Master Dashboard outline with Table, Pipeline, and Alerts views",
                "Raw-grid ROI spreadsheet calculator with C6=C2*C4/60 and C7=C6*C3-C5 formulas",
            ],
        },
        {
            "@type": "TechArticle",
            "headline": f"{PRODUCT_NAME}: Offline n8n Metric Change-Review Kit ($99)",
            "description": (
                "Technical specification, live threshold simulator, raw-grid ROI workbook, and 2:3 visual "
                "catalog for the Tech Stack Detector Ops Pack."
            ),
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
            "mainEntityOfPage": CANONICAL,
            "image": primary_img,
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in FAQS
            ],
        },
    ]
    for p in PIN_SPECS:
        graph.append(
            {
                "@type": "ImageObject",
                "name": p["pinTitle"],
                "description": p["alt"],
                "contentUrl": f"{CANONICAL}{p['stem']}.png",
                "url": p["link"],
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            }
        )

    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2)

    workflow_pretty = html.escape(_load_workflow_pretty())
    sample_csv_text = html.escape(SAMPLE_SRC.read_text(encoding="utf-8").strip())
    notion_text = html.escape("\n".join(NOTION_OUTLINE_LINES))
    calc_csv_text = html.escape(CALC_SRC.read_text(encoding="utf-8").strip())

    pin_cards = []
    for idx, p in enumerate(PIN_SPECS, start=1):
        pin_cards.append(
            f"""        <figure class="pin-item">
          <a class="pin-frame" href="{p['stem']}.png" target="_blank" rel="noopener">
            <img src="{p['stem']}.webp" width="1000" height="1500" decoding="async" alt="{html.escape(p['alt'])}">
          </a>
          <figcaption>
            <h3>{html.escape(p['pinTitle'])}</h3>
            <p>{html.escape(p['description'])}</p>
            <div class="pin-actions">
              <a class="btn-outline" href="{html.escape(_pin_intent_url(p))}" target="_blank" rel="noopener">Save Pin {idx} on Pinterest</a>
              <a class="text-link" href="{p['stem']}.png" target="_blank" rel="noopener">1400x2100 PNG</a>
            </div>
          </figcaption>
        </figure>"""
        )
    pins_html = "\n".join(pin_cards)

    faq_html = "\n".join(
        f"""        <details>
          <summary>{html.escape(q)}</summary>
          <p>{html.escape(a)}</p>
        </details>"""
        for q, a in FAQS
    )

    sample_rows_js = json.dumps(SAMPLE_CSV_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tech Stack Detector Ops Pack ($99 Once) | Offline n8n Change Kit</title>
  <meta name="description" content="Tech Stack Detector Ops Pack ($99 once): importable 3-node offline n8n change-review workflow, 600-row synthetic CSV, Notion outline, and ROI formulas.">
  <link rel="canonical" href="{CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown twin">
  <link rel="alternate" type="application/rss+xml" href="{CANONICAL}catalog.xml" title="Pinterest Visual Catalog RSS">
  <link rel="icon" href="/favicon.ico">

  <!-- Open Graph / Pinterest Product Rich Pin -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:title" content="{PRODUCT_NAME} ($99 One-Time n8n Change-Review Kit)">
  <meta property="og:description" content="Importable 3-node offline n8n workflow, 600-row synthetic CSV (200 series, 400 flags), Notion 3-view blueprint, and raw-grid ROI calculator. $99 once.">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:image" content="{primary_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(primary_pin['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{PRODUCT_NAME} ($99 Once)">
  <meta name="twitter:description" content="3-node offline n8n change-review JSON, 600-row synthetic CSV, Notion outline, and ROI formulas. Test the live simulator and 12-row CSV free.">
  <meta name="twitter:image" content="{primary_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
{_gtm_head()}
  <script type="application/ld+json">
{jsonld}
  </script>
  <style>
    :root {{
      --ground: #F5F7F8;
      --surface: #FFFFFF;
      --rail: #E8EFF2;
      --ink: #0C1921;
      --muted: #455A66;
      --border: #C7D6DD;
      --accent: #0E636B;
      --accent-hover: #094A50;
      --accent-ink: #FFFFFF;
      --accent-soft: #E0F0F1;
      --up: #146C43;
      --up-bg: #E7F6EE;
      --down: #B42318;
      --down-bg: #FCECEB;
      --warn: #9A4D06;
      --warn-bg: #FEF3E6;
      --display: "Space Grotesk", system-ui, sans-serif;
      --body: "IBM Plex Sans", system-ui, -apple-system, sans-serif;
      --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
      --max: 1180px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: var(--body);
      font-size: 16px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    ::selection {{ background: var(--accent-soft); color: var(--ink); }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible {{
      outline: 3px solid var(--accent);
      outline-offset: 2px;
    }}
    .skip-link {{
      position: absolute; left: -9999px; top: 8px;
      background: var(--ink); color: #fff; padding: 10px 16px; z-index: 50;
    }}
    .skip-link:focus {{ left: 16px; }}
    .wrap {{ max-width: var(--max); margin: 0 auto; padding: 0 clamp(16px, 3vw, 32px); }}

    /* Top bar: plain utility bar, zero glass/blur */
    header.topbar {{
      background: var(--surface);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      display: flex; align-items: center; justify-content: space-between; gap: 16px;
      min-height: 68px; flex-wrap: wrap; padding: 10px 0;
    }}
    .brand {{
      font-family: var(--display); font-weight: 700; font-size: 18px;
      color: var(--ink); text-decoration: none; letter-spacing: -0.02em;
    }}
    nav.topnav {{ display: flex; align-items: center; gap: 20px; flex-wrap: wrap; }}
    nav.topnav a {{ color: var(--muted); text-decoration: none; font-size: 15px; font-weight: 500; }}
    nav.topnav a:hover {{ color: var(--ink); }}

    .btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      background: var(--accent); color: var(--accent-ink); text-decoration: none;
      font-weight: 600; font-size: 15px; padding: 12px 22px; border-radius: 4px;
      border: 1px solid var(--accent); cursor: pointer; min-height: 46px;
      transition: background-color 180ms ease, transform 120ms ease;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-outline {{
      display: inline-flex; align-items: center; justify-content: center;
      background: var(--surface); color: var(--ink); text-decoration: none;
      font-weight: 600; font-size: 15px; padding: 11px 20px; border-radius: 4px;
      border: 1px solid var(--ink); cursor: pointer; min-height: 46px;
      transition: background-color 180ms ease;
    }}
    .btn-outline:hover {{ background: var(--rail); }}

    /* Hero: asymmetric split with subtle n8n dot-grid canvas */
    section.hero {{
      padding: clamp(36px, 5vw, 68px) 0 clamp(40px, 5vw, 68px);
      background-color: var(--ground);
      background-image: radial-gradient(#C7D6DD 1.1px, transparent 1.1px);
      background-size: 24px 24px;
      border-bottom: 1px solid var(--border);
    }}
    .hero-grid {{
      display: grid; grid-template-columns: minmax(0, 1.12fr) minmax(0, 0.88fr);
      gap: clamp(28px, 4vw, 52px); align-items: start;
    }}
    .hero-grid > *, .sim-grid > *, .roi-grid > * {{ min-width: 0; }}
    .hero h1 {{
      font-family: var(--display); font-size: clamp(32px, 4.1vw, 52px);
      line-height: 1.05; letter-spacing: -0.03em; margin: 0 0 18px;
      color: var(--ink); max-width: 18ch; text-wrap: balance;
    }}
    .hero-lede {{
      font-size: 18px; line-height: 1.55; color: var(--muted);
      margin: 0 0 26px; max-width: 56ch;
    }}
    .hero-cta-row {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 22px; }}
    .hero-facts {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px; padding-top: 20px; border-top: 1px solid var(--border);
    }}
    .hero-facts dt {{ font-size: 13px; color: var(--muted); margin-bottom: 4px; }}
    .hero-facts dd {{
      margin: 0; font-family: var(--mono); font-size: 15px; font-weight: 600;
      color: var(--ink); font-variant-numeric: tabular-nums;
    }}

    /* Proof Ledger in Hero right column */
    .ledger-panel {{
      background: var(--surface); border: 1px solid var(--ink); border-radius: 4px; overflow: hidden;
    }}
    .ledger-bar {{
      background: var(--ink); color: #FFFFFF; padding: 12px 16px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      font-size: 14px; font-weight: 600;
    }}
    .ledger-bar code {{ font-family: var(--mono); color: #7CE3DC; font-size: 13px; }}
    .ledger-table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    .ledger-table th {{
      text-align: left; padding: 10px 12px; background: var(--rail);
      font-size: 13px; font-weight: 600; border-bottom: 1px solid var(--border);
    }}
    .ledger-table td {{ padding: 10px 12px; border-bottom: 1px solid #E5ECEF; }}
    .ledger-table tr:last-child td {{ border-bottom: none; }}
    .mono {{ font-family: var(--mono); font-variant-numeric: tabular-nums; }}
    .num {{ text-align: right; }}
    .delta-up {{ color: var(--up); background: var(--up-bg); font-weight: 600; }}
    .delta-down {{ color: var(--down); background: var(--down-bg); font-weight: 600; }}
    .ledger-foot {{
      padding: 12px 16px; background: var(--ground); border-top: 1px solid var(--border);
      font-size: 13px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}

    /* Band spacing & section headers */
    section.band {{ padding: clamp(48px, 6vw, 84px) 0; border-bottom: 1px solid var(--border); }}
    section.band.alt {{ background: var(--surface); }}
    section.band.deep {{ background: #0C212B; color: #EAF3F5; border-bottom: none; }}
    section.band.deep h2, section.band.deep h3 {{ color: #FFFFFF; }}
    section.band.deep p {{ color: #B4CCD4; }}
    section.band.deep a {{ color: #7CE3DC; }}
    h2 {{
      font-family: var(--display); font-size: clamp(26px, 3vw, 38px);
      line-height: 1.1; letter-spacing: -0.025em; margin: 0 0 14px;
      text-wrap: balance;
    }}
    .section-intro {{ font-size: 17px; color: var(--muted); max-width: 66ch; margin: 0 0 32px; }}

    /* Interactive Change-Review Simulator */
    .sim-grid {{
      display: grid; grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
      gap: 28px; align-items: start;
    }}
    .control-box {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 4px; padding: 22px;
    }}
    .field {{ margin-bottom: 18px; }}
    .field:last-child {{ margin-bottom: 0; }}
    .field label {{ display: block; font-size: 14px; font-weight: 600; margin-bottom: 6px; }}
    .field input, .field select, .field textarea {{
      width: 100%; font-family: var(--body); font-size: 15px;
      padding: 10px 12px; border: 1px solid #9EB3BD; border-radius: 4px;
      background: var(--surface); color: var(--ink);
    }}
    .field textarea {{ font-family: var(--mono); font-size: 13px; line-height: 1.45; min-height: 170px; resize: vertical; }}
    .sim-status {{
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;
      padding: 12px 16px; background: var(--rail); border: 1px solid var(--border);
      border-bottom: none; border-radius: 4px 4px 0 0; font-weight: 600; font-size: 14px;
    }}
    .sim-err {{
      padding: 14px 16px; background: var(--down-bg); color: var(--down);
      border: 1px solid #E8B4B0; border-radius: 4px; font-weight: 600; font-size: 14px; margin-bottom: 14px;
    }}
    .table-scroll {{ overflow-x: auto; border: 1px solid var(--border); border-radius: 0 0 4px 4px; background: var(--surface); }}

    /* ROI & Competitor Cost Workbench */
    .roi-grid {{
      display: grid; grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.05fr);
      gap: 32px; align-items: start;
    }}
    .roi-inputs {{
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px;
      background: var(--ground); padding: 22px; border: 1px solid var(--border); border-radius: 4px;
    }}
    .roi-outputs {{
      margin-top: 18px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
    }}
    .roi-stat {{
      background: var(--surface); border: 1px solid var(--border); border-radius: 4px; padding: 16px;
    }}
    .roi-stat span {{ display: block; font-size: 13px; color: var(--muted); }}
    .roi-stat strong {{
      display: block; margin-top: 6px; font-family: var(--display);
      font-size: 26px; font-variant-numeric: tabular-nums; color: var(--ink);
    }}
    .comp-table {{ width: 100%; border-collapse: collapse; font-size: 15px; background: var(--surface); border: 1px solid var(--border); }}
    .comp-table th, .comp-table td {{ padding: 12px 14px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
    .comp-table th {{ background: var(--rail); font-size: 14px; }}
    .comp-table tr.ours td {{ background: var(--accent-soft); font-weight: 600; }}
    .scope-callout {{
      margin-top: 16px; padding: 16px 18px; background: var(--warn-bg);
      border: 1px solid #E5C199; border-radius: 4px; font-size: 14px; color: #522A04;
    }}

    /* Tabbed ZIP Artifact Inspector (uses packs.js [data-inspector]) */
    .tab-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}
    .tab-bar button {{
      background: var(--surface); color: var(--ink); border: 1px solid var(--border);
      padding: 10px 16px; font-size: 14px; font-weight: 600; border-radius: 4px;
      cursor: pointer; min-height: 44px;
    }}
    .tab-bar button[aria-selected="true"] {{
      background: var(--ink); color: #FFFFFF; border-color: var(--ink);
    }}
    .code-shell {{
      background: #0B1922; color: #E2F1F5; border-radius: 4px; overflow: hidden;
      border: 1px solid #1E3B4A;
    }}
    .code-head {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      padding: 10px 16px; background: #122734; font-family: var(--mono); font-size: 13px; color: #9ED6DB;
    }}
    .copy-btn {{
      background: transparent; color: #FFFFFF; border: 1px solid #5B8996;
      padding: 6px 12px; border-radius: 4px; font-size: 13px; cursor: pointer;
    }}
    .copy-btn:hover {{ background: #1D3D4E; }}
    .code-shell pre {{
      margin: 0; padding: 18px; overflow-x: auto; font-family: var(--mono);
      font-size: 13px; line-height: 1.5; max-height: 360px; white-space: pre-wrap;
    }}

    /* 2:3 Pinterest Visual Search Catalog Gallery */
    .pin-gallery {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px;
    }}
    .pin-item {{ margin: 0; display: flex; flex-direction: column; gap: 14px; }}
    .pin-frame {{
      display: block; background: var(--rail); border: 1px solid var(--border);
      border-radius: 4px; overflow: hidden; aspect-ratio: 2 / 3;
    }}
    .pin-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
    .pin-item h3 {{ font-family: var(--display); font-size: 20px; line-height: 1.25; margin: 0 0 8px; }}
    .pin-item p {{ margin: 0 0 14px; font-size: 14px; color: var(--muted); }}
    .pin-actions {{ display: flex; flex-wrap: wrap; align-items: center; gap: 14px; }}
    .text-link {{ font-size: 14px; font-weight: 600; }}
    .feed-links {{
      margin-top: 28px; padding: 18px 20px; background: var(--rail);
      border: 1px solid var(--border); border-radius: 4px;
      display: flex; flex-wrap: wrap; gap: 18px; align-items: center; font-size: 14px;
    }}

    /* FAQ & Footer */
    .faq-list {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
    .faq-list details {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 4px; padding: 16px 18px;
    }}
    .faq-list summary {{ font-weight: 600; cursor: pointer; font-size: 16px; list-style: none; }}
    .faq-list summary::-webkit-details-marker {{ display: none; }}
    .faq-list details p {{ margin: 12px 0 0; font-size: 15px; color: var(--muted); }}

    .close-cta {{
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 24px;
    }}
    footer.sitefoot {{
      background: #07141C; color: #A6C0CA; padding: 28px 0; font-size: 14px;
    }}
    .foot-row {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 14px; }}
    footer.sitefoot a {{ color: #D4EAEF; text-decoration: none; }}
    footer.sitefoot a:hover {{ text-decoration: underline; }}

    @media (max-width: 960px) {{
      .hero-grid, .sim-grid, .roi-grid, .pin-gallery, .faq-list {{ grid-template-columns: minmax(0, 1fr); }}
    }}
    @media (max-width: 600px) {{
      .hero-facts, .roi-inputs, .roi-outputs {{ grid-template-columns: minmax(0, 1fr); }}
      .topbar-inner {{ gap: 10px; }}
      nav.topnav {{ gap: 12px; }}
      .ledger-table th, .ledger-table td {{ padding: 8px 8px; font-size: 13px; }}
      .comp-table th, .comp-table td {{ padding: 10px 10px; font-size: 13px; }}
    }}
  </style>
</head>
<body>
{_gtm_noscript()}
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="/packs/">Listingrail Packs</a>
      <nav class="topnav" aria-label="Pack navigation">
        <a href="#simulator">Change Simulator</a>
        <a href="#roi-workbench">ROI &amp; Cost</a>
        <a href="#zip-inspector">ZIP Contents</a>
        <a href="#visual-catalog">2:3 Pins</a>
        <a href="guide/">Setup Guide</a>
      </nav>
      <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Pack ($99 Once)</a>
    </div>
  </header>

  <main id="main-content">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Flag metric changes in n8n offline</h1>
          <p class="hero-lede">Tech Stack Detector Ops Pack is a $99 one-time kit for B2B SaaS Ops teams: a 3-node importable n8n workflow JSON, a 600-row synthetic CSV across 200 series, a Notion 3-view Master Dashboard outline, and a raw-grid ROI calculator. Test the logic on real rows before paying.</p>
          <div class="hero-cta-row">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Tech Stack Ops Pack ($99)</a>
            <a class="btn-outline" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download 12-Row Sample CSV</a>
          </div>
          <dl class="hero-facts">
            <div><dt>Verified ZIP</dt><dd>7,538 B / 5 files</dd></div>
            <div><dt>Test fixture</dt><dd>600 rows / 400 flags</dd></div>
            <div><dt>Merchant of Record</dt><dd>Gumroad ($99 once)</dd></div>
          </dl>
        </div>

        <aside class="ledger-panel" aria-label="Verified default workflow output">
          <div class="ledger-bar">
            <span>Node 3 verified output</span>
            <code>minimumPercent = 10</code>
          </div>
          <table class="ledger-table">
            <thead>
              <tr><th>Series</th><th class="num">Prev</th><th class="num">Curr</th><th class="num">Delta</th></tr>
            </thead>
            <tbody>
              <tr><td class="mono">demo-1 (USD)</td><td class="mono num">100.00</td><td class="mono num">110.00</td><td class="mono num delta-up">+10%</td></tr>
              <tr><td class="mono">demo-1 (USD)</td><td class="mono num">110.00</td><td class="mono num">82.00</td><td class="mono num delta-down">-25.45%</td></tr>
              <tr><td class="mono">...0001 (USD)</td><td class="mono num">100.00</td><td class="mono num">110.00</td><td class="mono num delta-up">+10%</td></tr>
              <tr><td class="mono">...0001 (USD)</td><td class="mono num">110.00</td><td class="mono num">82.00</td><td class="mono num delta-down">-25.45%</td></tr>
              <tr><td class="mono">...0002 (USD)</td><td class="mono num">200.00</td><td class="mono num">220.00</td><td class="mono num delta-up">+10%</td></tr>
              <tr><td class="mono">...0002 (USD)</td><td class="mono num">220.00</td><td class="mono num">164.00</td><td class="mono num delta-down">-25.45%</td></tr>
            </tbody>
          </table>
          <div class="ledger-foot">
            <span>Offline CSV review kit (no live web scraping)</span>
            <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Live Apify detector</a>
          </div>
        </aside>
      </div>
    </section>

    <section class="band" id="simulator">
      <div class="wrap">
        <h2>Test the exact 3-node change-review logic</h2>
        <p class="section-intro">This browser workbench executes the exact grouping, sorting, threshold, and conflict-stop rules from node 3 of tech-stack-detector-ops-pack_workflow.json. Adjust minimumPercent or load a conflict test case to see how bad rows fail loud.</p>
        <div class="sim-grid">
          <div class="control-box">
            <div class="field">
              <label for="sim-preset">Dataset preset</label>
              <select id="sim-preset">
                <option value="sample12">12-Row Synthetic Sample (4 series, 8 flags at 10%)</option>
                <option value="demo3">Default 3-Row Demo (demo-1: 100, 110, 82)</option>
                <option value="conflict">Same-Timestamp Conflict Test (halts run)</option>
                <option value="invalid">Non-Positive metric_value Test (halts run)</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-threshold">minimumPercent threshold (%)</label>
              <input id="sim-threshold" type="number" value="10" min="0" max="100" step="1">
            </div>
            <div class="field">
              <label for="sim-csv">CSV observations (id, entity_name, metric_value, currency, captured_at)</label>
              <textarea id="sim-csv" spellcheck="false"></textarea>
            </div>
          </div>

          <div>
            <div id="sim-error" class="sim-err" hidden></div>
            <div class="sim-status">
              <span id="sim-summary">8 material changes across 4 series at 10%</span>
              <span class="mono" id="sim-meta">0 conflicts</span>
            </div>
            <div class="table-scroll">
              <table class="ledger-table">
                <thead>
                  <tr><th>Record ID</th><th>Currency</th><th class="num">Previous</th><th class="num">Current</th><th class="num">Change</th></tr>
                </thead>
                <tbody id="sim-rows"></tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band alt" id="roi-workbench">
      <div class="wrap">
        <h2>Raw-grid ROI formulas and Year-1 cost benchmark</h2>
        <p class="section-intro">Verify the exact spreadsheet formulas shipped in tech-stack-detector-ops-pack_calculator.csv (C6 = C2*C4/60 and C7 = C6*C3-C5) alongside live 2026 subscription pricing for hosted tech-stack platforms.</p>
        <div class="roi-grid">
          <div>
            <div class="roi-inputs">
              <div class="field">
                <label for="roi-c2">C2 Monthly records</label>
                <input id="roi-c2" type="number" value="600" min="0" step="50">
              </div>
              <div class="field">
                <label for="roi-c3">C3 Hourly analyst rate ($)</label>
                <input id="roi-c3" type="number" value="65" min="0" step="5">
              </div>
              <div class="field">
                <label for="roi-c4">C4 Minutes saved / record</label>
                <input id="roi-c4" type="number" value="1" min="0" step="0.25">
              </div>
              <div class="field">
                <label for="roi-c5">C5 Monthly ops cost ($)</label>
                <input id="roi-c5" type="number" value="50" min="0" step="10">
              </div>
            </div>
            <div class="roi-outputs">
              <div class="roi-stat"><span>C6 Hours saved / mo</span><strong id="roi-out-hours">10.0</strong></div>
              <div class="roi-stat"><span>C7 Net monthly savings</span><strong id="roi-out-net">$600</strong></div>
              <div class="roi-stat"><span>Year-1 net after $99</span><strong id="roi-out-yr1">$7,101</strong></div>
            </div>
            <p id="roi-note" class="section-intro" style="margin-top:14px;margin-bottom:0;font-size:14px;">Playbook baseline: 600 records x 1 min / 60 = 10.0 hours; 10.0 x $65 minus $50 = $600 net monthly savings.</p>
          </div>

          <div>
            <div class="table-scroll" style="border-radius:4px;">
              <table class="comp-table" style="border:none;">
                <thead>
                  <tr><th>Option</th><th>Pricing (Verified 2026)</th><th>Scope</th></tr>
                </thead>
                <tbody>
                  <tr class="ours">
                    <td>Tech Stack Detector Ops Pack</td>
                    <td class="mono">$99 once</td>
                    <td>Offline n8n CSV diff workflow, 600-row fixture, Notion outline, ROI CSV</td>
                  </tr>
                  <tr>
                    <td>Wappalyzer Pro</td>
                    <td class="mono">$2,400/yr ($200/mo annual)</td>
                    <td>Hosted live lookup, 100 watchlist sites, lead lists</td>
                  </tr>
                  <tr>
                    <td>BuiltWith Basic</td>
                    <td class="mono">$3,540/yr ($295/mo)</td>
                    <td>Hosted live database, 2 technologies, 1 login</td>
                  </tr>
                  <tr>
                    <td>BuiltWith Pro</td>
                    <td class="mono">$5,940/yr ($495/mo)</td>
                    <td>Unlimited hosted technology reports, 1 login</td>
                  </tr>
                </tbody>
              </table>
            </div>
            <div class="scope-callout">
              <strong>Explicit scope boundary:</strong> This $99 pack does not crawl websites, inspect HTTP headers, or resolve DNS. Use it to audit exported numeric metric series offline in n8n. If you need live website stack detection, pair it with the separate <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Tech Stack Detector actor</a> (from $2.30 per 1,000 results).
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="zip-inspector">
      <div class="wrap">
        <h2>Inspect every artifact in the 7,538-byte ZIP</h2>
        <p class="section-intro">Exact schemas, workflow JSON, Notion workspace outline, and raw-grid CSV formulas packaged inside tech-stack-detector-ops-pack.zip (SHA-256 prefix ab071cb3).</p>
        <div data-inspector>
          <div class="tab-bar" role="tablist" aria-label="ZIP artifact tabs">
            <button type="button" role="tab" id="tab-workflow" aria-controls="panel-workflow" aria-selected="true">3-Node n8n JSON</button>
            <button type="button" role="tab" id="tab-csv" aria-controls="panel-csv" aria-selected="false">Sample CSV (12 rows)</button>
            <button type="button" role="tab" id="tab-notion" aria-controls="panel-notion" aria-selected="false">Notion Outline</button>
            <button type="button" role="tab" id="tab-roi" aria-controls="panel-roi" aria-selected="false">ROI Calculator CSV</button>
          </div>

          <div role="tabpanel" id="panel-workflow" aria-labelledby="tab-workflow">
            <div class="code-shell">
              <div class="code-head">
                <span>tech-stack-detector-ops-pack_workflow.json (2,734 bytes)</span>
                <button type="button" class="copy-btn" data-copy-target="code-workflow">Copy JSON</button>
              </div>
              <pre id="code-workflow">{workflow_pretty}</pre>
            </div>
          </div>

          <div role="tabpanel" id="panel-csv" aria-labelledby="tab-csv" hidden>
            <div class="code-shell">
              <div class="code-head">
                <span>sample_observations.csv (12-row excerpt of 600-row synthetic fixture)</span>
                <button type="button" class="copy-btn" data-copy-target="code-csv">Copy CSV</button>
              </div>
              <pre id="code-csv">{sample_csv_text}</pre>
            </div>
          </div>

          <div role="tabpanel" id="panel-notion" aria-labelledby="tab-notion" hidden>
            <div class="code-shell">
              <div class="code-head">
                <span>NOTION_TEMPLATE.md (162 bytes)</span>
                <button type="button" class="copy-btn" data-copy-target="code-notion">Copy Outline</button>
              </div>
              <pre id="code-notion">{notion_text}</pre>
            </div>
          </div>

          <div role="tabpanel" id="panel-roi" aria-labelledby="tab-roi" hidden>
            <div class="code-shell">
              <div class="code-head">
                <span>tech-stack-detector-ops-pack_calculator.csv (477 bytes)</span>
                <button type="button" class="copy-btn" data-copy-target="code-roi">Copy Formulas</button>
              </div>
              <pre id="code-roi">{calc_csv_text}</pre>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band alt" id="visual-catalog">
      <div class="wrap">
        <h2>2:3 Pinterest visual search catalog</h2>
        <p class="section-intro">Three bespoke 2:3 vertical visual blueprints (1400x2100 HiDPI PNG and 1000x1500 WebP) backed by Product and Article Rich Pin metadata plus machine-readable Merchant Catalog feeds.</p>
        <div class="pin-gallery">
{pins_html}
        </div>
        <div class="feed-links">
          <strong>Catalog feeds &amp; machine-readable specs:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="guide/">Article Rich Pin Setup Guide</a>
          <a href="../{SLUG}.md">Markdown Twin (.md)</a>
        </div>
      </div>
    </section>

    <section class="band" id="faq">
      <div class="wrap">
        <h2>Frequently asked questions</h2>
        <p class="section-intro">Direct answers on scope, required columns, conflict handling, formulas, and delivery.</p>
        <div class="faq-list">
{faq_html}
        </div>
      </div>
    </section>

    <section class="band deep">
      <div class="wrap close-cta">
        <div>
          <h2>Own the offline n8n change-review kit for $99 once</h2>
          <p style="margin:0;max-width:60ch;">Instant 5-file ZIP download via Gumroad Merchant of Record. Built with the help of AI tools and verified in code against the exact 600-row fixture.</p>
        </div>
        <div class="hero-cta-row" style="margin:0;">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy on Gumroad ($99 Once)</a>
          <a class="btn-outline" style="background:#FFFFFF;color:#0C1921;" href="guide/">Read 5-Step Setup Guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="sitefoot">
    <div class="wrap foot-row">
      <span>Tech Stack Detector Ops Pack by {BRAND} | Support: benthepythondev0@gmail.com</span>
      <span>
        <a href="/packs/">All Ops Packs</a> &middot;
        <a href="/packs/llms.txt">llms.txt</a> &middot;
        <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Gumroad Storefront</a>
      </span>
    </div>
  </footer>

  <script src="../packs.js"></script>
  <script>
  (function () {{
    'use strict';
    var SAMPLE_ROWS = {sample_rows_js};
    var PRESETS = {{
      sample12: 'id,entity_name,metric_value,currency,captured_at\\n' + SAMPLE_ROWS.map(function (r) {{
        return [r.id, r.entity_name, r.metric_value, r.currency, r.captured_at].join(',');
      }}).join('\\n'),
      demo3: [
        'id,entity_name,metric_value,currency,captured_at',
        'demo-1,Synthetic example,100,USD,2026-12-01T09:00:00Z',
        'demo-1,Synthetic example,110,USD,2026-12-02T09:00:00Z',
        'demo-1,Synthetic example,82,USD,2026-12-03T09:00:00Z'
      ].join('\\n'),
      conflict: [
        'id,entity_name,metric_value,currency,captured_at',
        'acct-conflict,Duplicate Timestamp Check,100,USD,2026-12-01T09:00:00Z',
        'acct-conflict,Duplicate Timestamp Check,145,USD,2026-12-01T09:00:00Z'
      ].join('\\n'),
      invalid: [
        'id,entity_name,metric_value,currency,captured_at',
        'acct-zero,Zero Metric Validation Check,0,USD,2026-12-01T09:00:00Z'
      ].join('\\n')
    }};

    var presetEl = document.getElementById('sim-preset');
    var threshEl = document.getElementById('sim-threshold');
    var csvEl = document.getElementById('sim-csv');
    var errEl = document.getElementById('sim-error');
    var sumEl = document.getElementById('sim-summary');
    var metaEl = document.getElementById('sim-meta');
    var tbodyEl = document.getElementById('sim-rows');

    function parseCsv(text) {{
      var lines = String(text || '').trim().split(/\\r?\\n/).filter(Boolean);
      if (lines.length < 2) return [];
      var headers = lines[0].split(',').map(function (s) {{ return s.trim(); }});
      return lines.slice(1).map(function (line) {{
        var cols = line.split(',');
        var obj = {{}};
        headers.forEach(function (h, i) {{ obj[h] = (cols[i] || '').trim(); }});
        return obj;
      }});
    }}

    function esc(s) {{
      return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }}

    function runSim() {{
      var minPct = Number(threshEl.value);
      if (!Number.isFinite(minPct) || minPct < 0) minPct = 10;
      errEl.hidden = true;
      errEl.textContent = '';
      try {{
        var rows = parseCsv(csvEl.value);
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
          var pts = series.get(key);
          if (pts.has(time) && pts.get(time).value !== value) {{
            throw new Error('Conflicting observations at one time');
          }}
          pts.set(time, {{ value: value, row: row }});
        }}
        var results = [];
        series.forEach(function (pts) {{
          var sorted = Array.from(pts.entries()).sort(function (a, b) {{ return a[0] - b[0]; }});
          for (var j = 1; j < sorted.length; j++) {{
            var prev = sorted[j - 1][1].value;
            var curr = sorted[j][1].value;
            var change = 100 * (curr - prev) / prev;
            if (Math.abs(change) >= minPct) {{
              results.push({{
                id: sorted[j][1].row.id,
                currency: sorted[j][1].row.currency,
                previous: prev,
                current: curr,
                change_percent: +change.toFixed(2)
              }});
            }}
          }}
        }});
        sumEl.textContent = results.length + ' material changes across ' + series.size + ' series at ' + minPct + '%';
        metaEl.textContent = rows.length + ' rows checked | 0 conflicts';
        if (!results.length) {{
          tbodyEl.innerHTML = '<tr><td colspan="5">No observations met or exceeded ' + esc(minPct) + '% threshold.</td></tr>';
        }} else {{
          tbodyEl.innerHTML = results.map(function (r) {{
            var cls = r.change_percent >= 0 ? 'delta-up' : 'delta-down';
            var sign = r.change_percent >= 0 ? '+' : '';
            var shortId = r.id.length > 18 ? '...' + r.id.slice(-8) : r.id;
            return '<tr>' +
              '<td class="mono" title="' + esc(r.id) + '">' + esc(shortId) + '</td>' +
              '<td class="mono">' + esc(r.currency) + '</td>' +
              '<td class="mono num">' + r.previous.toFixed(2) + '</td>' +
              '<td class="mono num">' + r.current.toFixed(2) + '</td>' +
              '<td class="mono num ' + cls + '">' + sign + r.change_percent + '%</td>' +
              '</tr>';
          }}).join('');
        }}
      }} catch (err) {{
        errEl.textContent = err.message || String(err);
        errEl.hidden = false;
        sumEl.textContent = 'Run halted by validation guard';
        metaEl.textContent = 'Fix input CSV';
        tbodyEl.innerHTML = '<tr><td colspan="5">Execution stopped before emitting flags.</td></tr>';
      }}
    }}

    csvEl.value = PRESETS.sample12;
    presetEl.addEventListener('change', function () {{
      csvEl.value = PRESETS[presetEl.value] || PRESETS.sample12;
      runSim();
    }});
    threshEl.addEventListener('input', runSim);
    csvEl.addEventListener('input', runSim);
    runSim();

    var c2El = document.getElementById('roi-c2');
    var c3El = document.getElementById('roi-c3');
    var c4El = document.getElementById('roi-c4');
    var c5El = document.getElementById('roi-c5');
    var outH = document.getElementById('roi-out-hours');
    var outN = document.getElementById('roi-out-net');
    var outY = document.getElementById('roi-out-yr1');
    var noteEl = document.getElementById('roi-note');

    function fmtUsd(n) {{
      var abs = Math.abs(Math.round(n)).toLocaleString('en-US');
      return n < 0 ? '-$' + abs : '$' + abs;
    }}
    function runRoi() {{
      var c2 = Math.max(0, Number(c2El.value) || 0);
      var c3 = Math.max(0, Number(c3El.value) || 0);
      var c4 = Math.max(0, Number(c4El.value) || 0);
      var c5 = Math.max(0, Number(c5El.value) || 0);
      var c6 = (c2 * c4) / 60;
      var c7 = (c6 * c3) - c5;
      var yr1 = (c7 * 12) - {PRICE_USD};
      outH.textContent = c6.toFixed(1);
      outN.textContent = fmtUsd(c7);
      outY.textContent = fmtUsd(yr1);
      noteEl.textContent = 'C6 = ' + c2 + ' x ' + c4 + ' / 60 = ' + c6.toFixed(1) + ' hrs/mo; C7 = ' + c6.toFixed(1) + ' x $' + c3 + ' minus $' + c5 + ' = ' + fmtUsd(c7) + ' net monthly savings.';
    }}
    [c2El, c3El, c4El, c5El].forEach(function (el) {{ el.addEventListener('input', runRoi); }});
    runRoi();
  }})();
  </script>
</body>
</html>
"""


def build_guide_html() -> str:
    pin2 = PIN_SPECS[1]
    pin2_img = f"{CANONICAL}{pin2['stem']}.png"

    graph = [
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "B2B Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
            ],
        },
        {
            "@type": "Article",
            "headline": "Set up a 3-node offline n8n tech-stack metric change-review workflow",
            "description": (
                "Step-by-step guide to importing the Tech Stack Detector Ops Pack n8n workflow, "
                "verifying +10% and -25.45% flags offline, handling timestamp conflicts, and mapping Notion views."
            ),
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "mainEntityOfPage": GUIDE_CANONICAL,
            "image": pin2_img,
        },
        {
            "@type": "TechArticle",
            "headline": "Tech Stack Detector Ops Pack n8n & Notion Implementation Guide",
            "author": {"@type": "Person", "name": "Ben (benthepythondev)"},
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "mainEntityOfPage": GUIDE_CANONICAL,
            "image": pin2_img,
        },
        {
            "@type": "HowTo",
            "name": "Run offline material-change detection in n8n",
            "step": [
                {"@type": "HowToStep", "position": 1, "name": "Import workflow JSON", "text": "Open n8n and import tech-stack-detector-ops-pack_workflow.json."},
                {"@type": "HowToStep", "position": 2, "name": "Run offline demo", "text": "Execute Run example manually with zero credentials and verify +10% and -25.45% output flags."},
                {"@type": "HowToStep", "position": 3, "name": "Swap in your CSV reader", "text": "Replace Sample observations with a CSV reader supplying id, positive metric_value, currency, and ISO captured_at."},
                {"@type": "HowToStep", "position": 4, "name": "Tune threshold and conflict guard", "text": "Adjust minimumPercent in Flag material changes and resolve duplicate-timestamp conflicts upstream."},
                {"@type": "HowToStep", "position": 5, "name": "Connect Notion and ROI tracker", "text": "Create Table, Pipeline, and Alerts views from NOTION_TEMPLATE.md and enter your C2-C5 inputs in the ROI CSV."},
            ],
        },
        {
            "@type": "ImageObject",
            "name": pin2["pinTitle"],
            "description": pin2["alt"],
            "contentUrl": pin2_img,
            "url": pin2["link"],
            "width": PNG_SIZE[0],
            "height": PNG_SIZE[1],
            "encodingFormat": "image/png",
        },
    ]
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node Offline n8n Change-Review Setup Guide | Tech Stack Ops Pack</title>
  <meta name="description" content="Step-by-step guide to importing the 3-node n8n change-review workflow, validating 600-row CSV schemas, catching timestamp conflicts, and wiring Notion views.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">
  <link rel="icon" href="/favicon.ico">

  <!-- Open Graph / Pinterest Article Rich Pin -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:title" content="Set up a 3-node offline n8n tech-stack metric change-review workflow">
  <meta property="og:description" content="Import tech-stack-detector-ops-pack_workflow.json into n8n, verify +10% and -25.45% flags offline, guard against conflicting timestamps, and map Notion views.">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:image" content="{pin2_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="B2B SaaS Ops &amp; Workflow Automation">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node Offline n8n Change-Review Setup Guide">
  <meta name="twitter:description" content="Verify +10% and -25.45% flags offline in n8n, catch timestamp conflicts, and configure Notion Table, Pipeline, and Alerts views.">
  <meta name="twitter:image" content="{pin2_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
{_gtm_head()}
  <script type="application/ld+json">
{jsonld}
  </script>
  <style>
    :root {{
      --ground: #F5F7F8; --surface: #FFFFFF; --rail: #E8EFF2;
      --ink: #0C1921; --muted: #455A66; --border: #C7D6DD;
      --accent: #0E636B; --accent-hover: #094A50;
      --display: "Space Grotesk", system-ui, sans-serif;
      --body: "IBM Plex Sans", system-ui, -apple-system, sans-serif;
      --mono: "IBM Plex Mono", ui-monospace, monospace;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--ground); color: var(--ink); font-family: var(--body); font-size: 16px; line-height: 1.62; }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    .wrap {{ max-width: 840px; margin: 0 auto; padding: 0 clamp(16px, 4vw, 32px); }}
    header.topbar {{ background: var(--surface); border-bottom: 1px solid var(--border); }}
    .top-inner {{ display: flex; justify-content: space-between; align-items: center; min-height: 64px; gap: 14px; flex-wrap: wrap; padding: 10px 0; }}
    .brand {{ font-family: var(--display); font-weight: 700; color: var(--ink); text-decoration: none; }}
    .btn {{ display: inline-flex; align-items: center; background: var(--accent); color: #fff; text-decoration: none; font-weight: 600; padding: 10px 18px; border-radius: 4px; font-size: 14px; min-height: 44px; }}
    .btn:hover {{ background: var(--accent-hover); }}
    main {{ padding: 44px 0 64px; }}
    article {{ background: var(--surface); border: 1px solid var(--border); border-radius: 4px; padding: clamp(24px, 4vw, 44px); }}
    h1 {{ font-family: var(--display); font-size: clamp(28px, 4vw, 42px); line-height: 1.08; letter-spacing: -0.025em; margin: 0 0 16px; }}
    h2 {{ font-family: var(--display); font-size: 24px; margin: 34px 0 12px; letter-spacing: -0.02em; }}
    p {{ margin: 0 0 16px; color: #263944; }}
    ol, ul {{ padding-left: 22px; margin: 0 0 18px; }}
    li {{ margin-bottom: 8px; }}
    .meta-line {{ font-size: 14px; color: var(--muted); margin-bottom: 24px; }}
    .blueprint-fig {{ margin: 28px 0; border: 1px solid var(--border); border-radius: 4px; overflow: hidden; background: #09141C; }}
    .blueprint-fig img {{ width: 100%; height: auto; display: block; max-width: 480px; margin: 0 auto; }}
    .blueprint-fig figcaption {{ background: var(--rail); color: var(--muted); padding: 12px 16px; font-size: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
    pre {{ background: #0B1922; color: #E2F1F5; padding: 16px; border-radius: 4px; overflow-x: auto; font-family: var(--mono); font-size: 13px; line-height: 1.5; }}
    code {{ font-family: var(--mono); font-size: 14px; }}
    .cta-box {{ margin-top: 32px; padding: 22px; background: var(--rail); border: 1px solid var(--border); border-radius: 4px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px; }}
  </style>
</head>
<body>
{_gtm_noscript()}
  <header class="topbar">
    <div class="wrap top-inner">
      <a class="brand" href="../">Tech Stack Detector Ops Pack</a>
      <a class="btn" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Full Pack ($99 Once)</a>
    </div>
  </header>

  <main>
    <div class="wrap">
      <article>
        <h1>3-node offline n8n setup guide</h1>
        <p class="meta-line">By Ben (benthepythondev) | Updated {TODAY} | <a href="../">Back to Product Overview</a> | <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download 12-Row Sample CSV</a></p>

        <p>When B2B SaaS Ops teams monitor recurring account exports, silently overwritten spreadsheets and noisy 1% fluctuations waste analyst hours. This guide walks through deploying the 3-node offline n8n change-review workflow from the Tech Stack Detector Ops Pack and connecting it cleanly to Notion views and raw-grid ROI tracking.</p>

        <figure class="blueprint-fig">
          <img src="../{pin2['stem']}.webp" width="1000" height="1500" alt="{html.escape(pin2['alt'])}">
          <figcaption>
            <span>3-node n8n workflow architecture and conflict guard</span>
            <a href="{html.escape(_pin_intent_url(pin2))}" target="_blank" rel="noopener">Save Blueprint Pin on Pinterest</a>
          </figcaption>
        </figure>

        <h2>1. Import the workflow JSON and verify offline</h2>
        <p>Open your self-hosted or cloud n8n instance and import <code>tech-stack-detector-ops-pack_workflow.json</code> (2,734 bytes). It arrives inactive with a manual trigger (<code>Run example</code>) wired into <code>Sample observations</code> and <code>Flag material changes</code>.</p>
        <p>Click Execute Workflow with zero credentials configured. The built-in synthetic demo emits three points for <code>demo-1</code> (100, 110, 82 USD) and flags two material movements: <code>+10%</code> from 100 and <code>-25.45%</code> from 110. No HTTP requests leave your n8n host.</p>

        <h2>2. Enforce the 5-column CSV observation contract</h2>
        <p>Before pointing the workflow at production exports, replace <code>Sample observations</code> with your CSV reader or database query node. Every item must satisfy four strict rules enforced in node 3:</p>
        <ul>
          <li><code>id</code>: non-empty stable record key (account ID, domain slug, or SKU ID).</li>
          <li><code>metric_value</code>: strictly positive number (zero or negative values halt the run to prevent divide-by-zero percent distortion).</li>
          <li><code>currency</code>: non-empty unit or currency code so series are only compared in like units.</li>
          <li><code>captured_at</code>: valid ISO-8601 timestamp used to sort each <code>[id, currency]</code> series chronologically.</li>
        </ul>
        <p>An optional <code>entity_name</code> column is preserved into every flagged output object for human review.</p>

        <h2>3. Understand the same-timestamp conflict guard</h2>
        <pre>if (points.has(time) &amp;&amp; points.get(time).value !== value)
  throw new Error('Conflicting observations at one time');</pre>
        <p>If two rows carry the exact same <code>id</code>, <code>currency</code>, and <code>captured_at</code> with two different values, node 3 refuses to guess which record is authoritative. Resolve the duplicate upstream before re-running so your audit trail stays deterministic.</p>

        <h2>4. Pair with live website tech detection (optional)</h2>
        <p>This $99 Ops Pack reviews CSV metric exports offline and never scans websites or reads DNS directly. If your team needs live technology detection from HTTP headers, HTML, scripts, and DNS records, export runs from our separate <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Tech Stack Detector actor</a> (from $2.30 per 1,000 results) and feed aggregated numeric counts into this n8n review pipeline.</p>

        <h2>5. Map flagged rows to Notion and track real ROI</h2>
        <p>Follow <code>NOTION_TEMPLATE.md</code> to create a Master Dashboard with three views: <strong>Table</strong> (full archive), <strong>Pipeline</strong> (triage workflow), and <strong>Alerts</strong> (filtered material changes). Import <code>tech-stack-detector-ops-pack_calculator.csv</code> with formula evaluation enabled and update cells <code>C2:C5</code> so <code>C6 = C2*C4/60</code> and <code>C7 = C6*C3-C5</code> reflect your real review cadence.</p>

        <div class="cta-box">
          <div>
            <strong>Ready to import the verified 5-file ZIP?</strong>
            <div style="font-size:14px;color:var(--muted);">$99 one-time via Gumroad. Includes 600-row synthetic fixture (400 flags) and setup playbook.</div>
          </div>
          <a class="btn" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Ops Pack ($99 Once)</a>
        </div>
      </article>
    </div>
  </main>
  <script src="../../packs.js"></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    return f"""# {PRODUCT_NAME}

> One-time $99 offline n8n change-review kit for B2B SaaS Ops teams: importable 3-node n8n workflow JSON, 600-row synthetic CSV across 200 record IDs (400 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI spreadsheet calculator, and setup playbook.

- Owned-domain Product Rich Pin page: {CANONICAL}
- Owned-domain Article Rich Pin setup guide: {GUIDE_CANONICAL}
- Direct Gumroad checkout ($99 one-time, instant ZIP): {GUMROAD_URL}
- Ungated 12-row sample CSV: {SAMPLE_URL}
- Pinterest Visual Catalog CSV: {CANONICAL}pinterest-catalog.csv
- Pinterest Merchant RSS XML: {CANONICAL}catalog.xml
- Structured catalog manifest JSON: {CANONICAL}pinterest-catalog.json
- Live website detection (separate actor): {APIFY_ACTOR_URL}

## Verified ZIP Contents (7,538 bytes, SHA-256 `{ZIP_SHA256}`)

1. `tech-stack-detector-ops-pack_workflow.json` (2,734 bytes): 3-node offline n8n workflow (`Run example`, `Sample observations`, `Flag material changes`). Default demo flags `+10%` (100 -> 110) and `-25.45%` (110 -> 82).
2. `tech-stack-detector-ops-pack_sample_600.csv` (60,379 bytes): 600 synthetic observations across 200 series (`id,entity_name,metric_value,currency,captured_at`) producing 400 flags at `minimumPercent = 10`.
3. `NOTION_TEMPLATE.md` (162 bytes): Master Dashboard outline naming `Table`, `Pipeline`, and `Alerts` views.
4. `tech-stack-detector-ops-pack_calculator.csv` (477 bytes): Raw-grid ROI spreadsheet (`C6 = =C2*C4/60`, `C7 = =C6*C3-C5`; 600 records x 1 min / 60 = 10 hours; 10 x $65 - $50 = $600 net monthly savings).
5. `PLAYBOOK.md` (1,245 bytes): 5-step quickstart, validation contract, and explicit scope limits.

## Explicit Scope Limits

- Offline CSV review kit: does not scan live websites, send HTTP requests, or query DNS.
- Halts immediately on non-positive `metric_value`, missing `id`/`currency`, invalid `captured_at`, or conflicting values at the same timestamp.
- 600-row CSV is synthetic test data; replace with your own operational export before live review.
- Notion file is a 162-byte structural outline, not a pre-populated hosted workspace.

## 2:3 Pinterest Visual Search Pins (1400x2100 PNG / 1000x1500 WebP)

- Pin 1: [{PIN_SPECS[0]['pinTitle']}]({CANONICAL}{PIN_SPECS[0]['stem']}.png)
- Pin 2: [{PIN_SPECS[1]['pinTitle']}]({CANONICAL}{PIN_SPECS[1]['stem']}.png)
- Pin 3: [{PIN_SPECS[2]['pinTitle']}]({CANONICAL}{PIN_SPECS[2]['stem']}.png)
"""


def write_catalog_feeds(out_dir: Path, rendered: dict[str, dict[str, Any]]) -> None:
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
        "id", "title", "description", "link", "image_link", "additional_image_link",
        "price", "availability", "condition", "brand", "google_product_category",
        "product_type", "custom_label_0", "custom_label_1",
    ]
    all_pngs = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for idx, p in enumerate(PIN_SPECS):
            primary = all_pngs[idx]
            others = ",".join(u for j, u in enumerate(all_pngs) if j != idx)
            writer.writerow(
                {
                    "id": p["id"],
                    "title": p["title"],
                    "description": p["description"],
                    "link": p["link"],
                    "image_link": primary,
                    "additional_image_link": others,
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": BRAND,
                    "google_product_category": "Software > Business & Productivity Software",
                    "product_type": "Digital Downloads > Workflow Templates > B2B SaaS Ops & n8n",
                    "custom_label_0": p["custom_label_0"],
                    "custom_label_1": p["custom_label_1"],
                }
            )

    ET.register_namespace("g", "http://base.google.com/ns/1.0")
    G = "{http://base.google.com/ns/1.0}"
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} ($99 one-time)."
    )
    for idx, p in enumerate(PIN_SPECS):
        primary = all_pngs[idx]
        others = ",".join(u for j, u in enumerate(all_pngs) if j != idx)
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, f"{G}id").text = p["id"]
        ET.SubElement(item, "title").text = p["title"]
        ET.SubElement(item, "description").text = p["description"]
        ET.SubElement(item, "link").text = p["link"]
        ET.SubElement(item, f"{G}image_link").text = primary
        ET.SubElement(item, f"{G}additional_image_link").text = others
        ET.SubElement(item, f"{G}price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, f"{G}availability").text = "in stock"
        ET.SubElement(item, f"{G}condition").text = "new"
        ET.SubElement(item, f"{G}brand").text = BRAND
        ET.SubElement(item, f"{G}google_product_category").text = "Software > Business & Productivity Software"
        ET.SubElement(item, f"{G}product_type").text = "Digital Downloads > Workflow Templates > B2B SaaS Ops & n8n"

    ET.indent(rss, space="  ")
    xml_path = out_dir / "catalog.xml"
    xml_path.write_text(
        ET.tostring(rss, encoding="unicode", xml_declaration=True),
        encoding="utf-8",
    )

    manifest = {
        "slug": SLUG,
        "productName": PRODUCT_NAME,
        "brand": BRAND,
        "priceUsd": PRICE_USD,
        "priceStr": PRICE_STR,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "markdownTwinUrl": MD_URL,
        "sampleCsvUrl": SAMPLE_URL,
        "gumroadUrl": GUMROAD_URL,
        "apifyActorUrl": APIFY_ACTOR_URL,
        "zipBytes": ZIP_BYTES,
        "zipSha256": ZIP_SHA256,
        "updatedAt": TODAY,
        "pins": [],
    }
    for p in PIN_SPECS:
        info = rendered[p["stem"]]
        manifest["pins"].append(
            {
                "id": p["id"],
                "stem": p["stem"],
                "title": p["title"],
                "pinTitle": p["pinTitle"],
                "description": p["description"],
                "link": p["link"],
                "alt": p["alt"],
                "imageUrl": f"{CANONICAL}{p['stem']}.png",
                "webpUrl": f"{CANONICAL}{p['stem']}.webp",
                "pngDimensions": info["pngDimensions"],
                "webpDimensions": info["webpDimensions"],
                "pngBytes": info["pngBytes"],
                "webpBytes": info["webpBytes"],
                "sha256": info["sha256"],
                "dhash": info["dhash"],
            }
        )
    (out_dir / "pinterest-catalog.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def verify_artifacts(out_dir: Path) -> list[str]:
    errors: list[str] = []
    required_files = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / SAMPLE_FILENAME,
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

    # Verify sample CSV matches canonical repo sample
    if (out_dir / SAMPLE_FILENAME).read_text(encoding="utf-8") != SAMPLE_SRC.read_text(encoding="utf-8"):
        errors.append("Mirrored sample_observations.csv does not match repo sample")

    # Verify pins: exact dimensions, WebP budget, and dHash uniqueness >= 10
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
            errors.append(f"{webp.name} bytes {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        dh = dhash(png)
        for existing_name, existing_dh in EXISTING_COVER_DHASHES.items():
            dist = hamming(dh, existing_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{png.name} dHash too close to {existing_name} (dist={dist})")
        for prev_name, prev_dh in pin_hashes:
            dist = hamming(dh, prev_dh)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{png.name} dHash too close to sibling {prev_name} (dist={dist})")
        pin_hashes.append((png.name, dh))

    # Verify CSV + XML + JSON consistency
    with (out_dir / "pinterest-catalog.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        if len(rows) != 3:
            errors.append(f"Expected 3 CSV rows, got {len(rows)}")
    root = ET.fromstring((out_dir / "catalog.xml").read_text(encoding="utf-8"))
    items = root.findall("./channel/item")
    if len(items) != 3:
        errors.append(f"Expected 3 XML items, got {len(items)}")

    manifest = json.loads((out_dir / "pinterest-catalog.json").read_text(encoding="utf-8"))
    if len(manifest.get("pins", [])) != 3:
        errors.append("Expected 3 pins in pinterest-catalog.json")

    return errors


def build_all(out_dir: Path, *, dry_run: bool) -> None:
    if dry_run:
        sample_flags = compute_sample_flags(10.0)
        roi = compute_playbook_roi()
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} (${PRICE_STR} once, Gumroad {GUMROAD_URL})")
        print(f"[DRY-RUN] Canonical Product Rich Pin: {CANONICAL}")
        print(f"[DRY-RUN] Canonical Article Rich Pin: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Sample verification: {len(SAMPLE_CSV_ROWS)} rows -> {len(sample_flags)} flags at 10%")
        print(f"[DRY-RUN] Playbook ROI check: {roi}")
        print(f"[DRY-RUN] Would generate {len(PIN_SPECS)} 2:3 PNG+WebP pins + HTML + CSV/XML/JSON feeds under {out_dir}")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "guide").mkdir(parents=True, exist_ok=True)

    rendered = render_pins(out_dir)
    (out_dir / SAMPLE_FILENAME).write_text(SAMPLE_SRC.read_text(encoding="utf-8"), encoding="utf-8")
    (out_dir / "index.html").write_text(build_product_html(), encoding="utf-8")
    (out_dir / "guide" / "index.html").write_text(build_guide_html(), encoding="utf-8")
    MD_TWIN.write_text(build_markdown_twin(), encoding="utf-8")
    write_catalog_feeds(out_dir, rendered)

    errs = verify_artifacts(out_dir)
    if errs:
        for e in errs:
            print(f"VERIFY FAIL: {e}", file=sys.stderr)
        sys.exit(1)

    for stem, info in rendered.items():
        print(
            f"OK {stem}: PNG {info['pngDimensions']} ({info['pngBytes']:,} B) | "
            f"WebP {info['webpDimensions']} ({info['webpBytes']:,} B) | dHash={info['dhash']}"
        )
    print(f"BUILT AND VERIFIED {SLUG} Pinterest Rich Pins & 2:3 visual catalog under {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Preview build plan and math without writing")
    parser.add_argument("--write", action="store_true", help="Render 2:3 pins, HTML pages, and catalog feeds")
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts on disk")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.verify:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"VERIFY FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: all Tech Stack Detector Ops Pack Rich Pin & 2:3 catalog artifacts valid.")
        return

    build_all(OUT_DIR, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
