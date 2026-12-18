#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, ungated 12-row sample CSV mirror, Markdown twin, and Pinterest
Catalog feeds (CSV, RSS/XML, JSON) for Expired Domains Ops Pack
($59 one-time, Gumroad /l/yvjml).

Generates under packs/expired-domains-ops-pack/:
  - index.html                                     (Owned-domain Product Rich Pin landing page)
  - guide/index.html                               (Owned-domain Article Rich Pin setup guide)
  - sample_observations.csv                        (Ungated 12-row synthetic CSV mirror)
  - pinterest-catalog.csv                          (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                    (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                         (Structured catalog manifest + SHA256 + dHashes)
  - pin-expired-domain-drop-tape-2x3.png/.webp     (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-expired-domain-n8n-flow-2x3.png/.webp
  - pin-expired-domain-year1-cost-2x3.png/.webp
And Markdown twin:
  - packs/expired-domains-ops-pack.md

Usage:
  python3 scripts/build_expired_domains_pinterest_assets.py --dry-run
  python3 scripts/build_expired_domains_pinterest_assets.py --write
  python3 scripts/build_expired_domains_pinterest_assets.py --verify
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
SLUG = "expired-domains-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SAMPLE_FILENAME = "sample_observations.csv"
SAMPLE_URL = f"{CANONICAL}{SAMPLE_FILENAME}"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/expired-domains-scraper"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/yvjml"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-18"
PUBLISHED_ISO = "2026-12-18T00:00:00Z"

BRAND = "benthepythondev"
PRODUCT_NAME = "Expired Domains Ops Pack"
PRICE_USD = 59
PRICE_STR = "59.00"
ZIP_SIZE = "6.00 KB"
ZIP_BYTES = 6001
ZIP_SHA256 = "d1a773dbc8575c775f0911778c8b72f57afd9e2f403dd8cdb10cbfe61fc47fbb"
CSV_ROWS = 400
CSV_COLS = 5
CSV_SERIES = 134
CSV_FLAGS_AT_10 = 266
WORKFLOW_NODES = 3

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing Gumroad cover and all 33 sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "gumroad-expired-domains-cover": "91594b5949595b5a",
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
    "wholesaler-ops-pin-01": "82b0a4ea48888086",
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

# Exact first 12 rows (4 series) from products/expired-domains-ops-pack/expired-domains-ops-pack_sample_400.csv
SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "expired-domains-ops-pack-0001", "entity_name": "Synthetic Agency Seo Ops Record 1", "metric_value": "100.00", "currency": "USD", "captured_at": "2026-12-01T09:15:00Z"},
    {"id": "expired-domains-ops-pack-0001", "entity_name": "Synthetic Agency Seo Ops Record 1", "metric_value": "110.00", "currency": "USD", "captured_at": "2026-12-01T09:30:00Z"},
    {"id": "expired-domains-ops-pack-0001", "entity_name": "Synthetic Agency Seo Ops Record 1", "metric_value": "82.00", "currency": "USD", "captured_at": "2026-12-01T09:45:00Z"},
    {"id": "expired-domains-ops-pack-0002", "entity_name": "Synthetic Agency Seo Ops Record 2", "metric_value": "200.00", "currency": "USD", "captured_at": "2026-12-01T10:00:00Z"},
    {"id": "expired-domains-ops-pack-0002", "entity_name": "Synthetic Agency Seo Ops Record 2", "metric_value": "220.00", "currency": "USD", "captured_at": "2026-12-01T10:15:00Z"},
    {"id": "expired-domains-ops-pack-0002", "entity_name": "Synthetic Agency Seo Ops Record 2", "metric_value": "164.00", "currency": "USD", "captured_at": "2026-12-01T10:30:00Z"},
    {"id": "expired-domains-ops-pack-0003", "entity_name": "Synthetic Agency Seo Ops Record 3", "metric_value": "300.00", "currency": "USD", "captured_at": "2026-12-01T10:45:00Z"},
    {"id": "expired-domains-ops-pack-0003", "entity_name": "Synthetic Agency Seo Ops Record 3", "metric_value": "330.00", "currency": "USD", "captured_at": "2026-12-01T11:00:00Z"},
    {"id": "expired-domains-ops-pack-0003", "entity_name": "Synthetic Agency Seo Ops Record 3", "metric_value": "246.00", "currency": "USD", "captured_at": "2026-12-01T11:15:00Z"},
    {"id": "expired-domains-ops-pack-0004", "entity_name": "Synthetic Agency Seo Ops Record 4", "metric_value": "400.00", "currency": "USD", "captured_at": "2026-12-01T11:30:00Z"},
    {"id": "expired-domains-ops-pack-0004", "entity_name": "Synthetic Agency Seo Ops Record 4", "metric_value": "440.00", "currency": "USD", "captured_at": "2026-12-01T11:45:00Z"},
    {"id": "expired-domains-ops-pack-0004", "entity_name": "Synthetic Agency Seo Ops Record 4", "metric_value": "328.00", "currency": "USD", "captured_at": "2026-12-01T12:00:00Z"},
]

# Exact formula rows matching products/expired-domains-ops-pack/expired-domains-ops-pack_calculator.csv
CALCULATOR_CSV_ROWS: list[tuple[str, str, str, str]] = [
    ("Inputs", "monthly_records", "400", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Inputs", "minutes_saved_per_record", "0", "Enter measured minutes saved per observation"),
    ("Inputs", "monthly_cost_usd", "0", "Include subscriptions and review time"),
    ("Model", "hours_saved_per_month", "=C2*C4/60", "Records times minutes divided by 60"),
    ("Summary", "net_monthly_savings_usd", "=C6*C3-C5", "Labor savings less ongoing cost"),
]

# Exact 3-node offline n8n workflow JSON structure matching expired-domains-ops-pack_workflow.json
WORKFLOW_JSON_TEXT = json.dumps(
    {
        "name": "Expired Domains Ops Pack - Review changes",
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
                        "id: 'demo-1', entity_name: 'Synthetic example', "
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
        "meta": {"instanceId": "factory-core-expired-domains-ops-pack"},
    },
    indent=2,
)

NOTION_BLUEPRINT_TEXT = """# Expired Domains Ops Pack - Notion Workspace Blueprint

## Expired Domains Ops Pack - Master Dashboard
- View: Table
- View: Pipeline
- View: Alerts"""

PLAYBOOK_TEXT = """# Expired Domains Ops Pack - Setup Playbook

- Vertical: agency_seo_ops
- Included workflow: expired-domains-ops-pack_workflow.json (import directly into n8n)
- Included dataset: expired-domains-ops-pack_sample_400.csv (400 rows)
- Included Notion blueprint: NOTION_TEMPLATE.md
- Included spreadsheet calculator: expired-domains-ops-pack_calculator.csv

## Quickstart
1. Open n8n and import the JSON workflow file.
2. Run manually without credentials. The example flags +10% and -25.45%. No external request is made.
3. Replace Sample observations with a CSV reader. Use one item per row, positive metric_value, stable id, currency and an ISO timestamp in captured_at. Only compare like units. Test on the synthetic CSV first.
4. Set minimumPercent in Flag material changes. A single observation has no prior comparison. Duplicate timestamps with conflicting values stop the run. Review flags against the source.
5. Import the calculator CSV with formula evaluation enabled. Replace C2 to C5 with your own inputs. For 600 records at $65/hour and one minute saved per record, $50 monthly cost yields $600 net savings. All records are synthetic. No live feed, credentials, data license or vendor integration is included."""

# Verified Dec 18, 2026 live USD pricing from majestic.com/plans-pricing and moz.com/products/pro/pricing
COMPETITORS: list[dict[str, Any]] = [
    {
        "tool": "Expired Domains Ops Pack",
        "billing": "$59 one-time ZIP",
        "year1": "$59",
        "year1_num": 59,
        "limits": "Offline 3-node n8n JSON, 400-row 5-col CSV, Notion 3-view outline, ROI sheet; bring your own drop-list CSV export",
    },
    {
        "tool": "Majestic Lite",
        "billing": "$49.99/mo billed monthly",
        "year1": "$600",
        "year1_num": 600,
        "limits": "1 user, 1M analysis units/mo, Fresh Index only; no Historic Index or API (verified Dec 18, 2026 at majestic.com/plans-pricing)",
    },
    {
        "tool": "Moz Pro Standard",
        "billing": "$79/mo billed yearly ($99/mo monthly)",
        "year1": "$948",
        "year1_num": 948,
        "limits": "1 user seat; recurring annual commitment for basic SEO suite (verified Dec 18, 2026 at moz.com/products/pro/pricing)",
    },
    {
        "tool": "Majestic Pro",
        "billing": "$99.99/mo billed monthly",
        "year1": "$1,200",
        "year1_num": 1200,
        "limits": "1 user, 20M analysis units/mo, Fresh + Historic Index for domain traders; no Full API (verified Dec 18, 2026)",
    },
    {
        "tool": "Moz Pro Medium",
        "billing": "$143/mo billed yearly ($179/mo monthly)",
        "year1": "$1,716",
        "year1_num": 1716,
        "limits": "2 user seats; recurring SEO + AI Search/GEO suite subscription (verified Dec 18, 2026 at moz.com/products/pro/pricing)",
    },
    {
        "tool": "Moz Pro Large",
        "billing": "$239/mo billed yearly ($299/mo monthly)",
        "year1": "$2,868",
        "year1_num": 2868,
        "limits": "3 user seats; agency-tier recurring subscription (verified Dec 18, 2026 at moz.com/products/pro/pricing)",
    },
    {
        "tool": "Majestic API",
        "billing": "$399.99/mo billed monthly",
        "year1": "$4,800",
        "year1_num": 4800,
        "limits": "5 users, 100M analysis units/mo, Full API access ($4,799.88/yr; verified Dec 18, 2026 at majestic.com/plans-pricing)",
    },
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "expired-domains-ops-pin-01-drop-tape",
        "stem": "pin-expired-domain-drop-tape-2x3",
        "rich_pin_type": "product",
        "title": "Expired Domains Ops Pack ($59 Once): n8n Drop Tape & 400-Row CSV",
        "pinTitle": "Expired Domains Ops Pack ($59): n8n JSON & 400-Row CSV",
        "description": (
            "Offline manual change-review kit for Agency SEO Ops teams tracking expired-domain auctions and drop lists: "
            "importable 3-node n8n JSON workflow (flags +10% and -25.45% with zero credentials), "
            "400-row 5-column synthetic CSV across 134 series, Notion 3-view outline, ROI calculator CSV, and setup playbook. "
            "$59 one-time ZIP on Gumroad."
        ),
        "alt": (
            "Vertical 2:3 architectural spec sheet for the Expired Domains Ops Pack showing the drop-auction "
            "bid tape (+10.00% rise and -25.45% drop flags), 5 ZIP files (6.00 KB), and $59 one-time price"
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_expired_domain_drop_tape",
        "custom_label_0": "expired_domains_ops",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "expired-domains-ops-pin-02-n8n-flow",
        "stem": "pin-expired-domain-n8n-flow-2x3",
        "rich_pin_type": "article",
        "title": "3-Node Offline n8n Expired-Domain Price Change Pipeline Guide",
        "pinTitle": "3-Node Offline n8n Expired-Domain Change Pipeline Setup Guide",
        "description": (
            "Step-by-step setup guide: import the 3-node n8n workflow JSON, verify +10.00% and -25.45% "
            "expired-domain price swings offline with zero API keys, enforce id+currency grouping and same-timestamp "
            "conflict guards, and map flagged rows to Notion Table, Pipeline, and Alerts views."
        ),
        "alt": (
            "Vertical 2:3 dark architectural schematic of the 3-node offline n8n expired-domain pipeline "
            "from Run example through Sample observations to Flag material changes with conflict guard"
        ),
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_expired_domain_n8n_flow",
        "custom_label_0": "expired_domains_ops",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "expired-domains-ops-pin-03-year1-cost",
        "stem": "pin-expired-domain-year1-cost-2x3",
        "rich_pin_type": "product",
        "title": "$59 One-Time Expired Domains Ops Pack vs $600-$4,800/yr SEO Suites",
        "pinTitle": "$59 Expired Domains n8n Kit vs $600-$4,800/yr SEO Suites",
        "description": (
            "Verified Dec 2026 Year-1 cost benchmark: $59 one-time Expired Domains Ops Pack ZIP compared against "
            "Majestic Lite ($600/yr), Moz Pro Standard ($948/yr), Majestic Pro ($1,200/yr), Moz Pro Medium ($1,716/yr), "
            "Moz Pro Large ($2,868/yr), and Majestic API ($4,800/yr). Includes Playbook ROI formula ($600 net/mo, 2.95-day payback)."
        ),
        "alt": (
            "Vertical 2:3 Year-1 cost comparison chart contrasting the $59 one-time Expired Domains Ops Pack "
            "against recurring Majestic and Moz Pro subscriptions from $600 to $4,800 per year"
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=visual_pin&utm_campaign={SLUG}&utm_content=pin_expired_domain_year1_cost#cost-comparison",
        "custom_label_0": "expired_domains_ops",
        "custom_label_1": "cost_benchmark_pin",
    },
]


def dhash(path: Path) -> str:
    """Compute 64-bit difference hash (9x8 grayscale) for visual uniqueness gating."""
    with Image.open(path) as im:
        im = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(im.get_flattened_data())
        bits = 0
        for row in range(8):
            for col in range(8):
                bits = (bits << 1) | (1 if px[row * 9 + col] > px[row * 9 + col + 1] else 0)
        return f"{bits:016x}"


def hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_sample_csv_text() -> str:
    lines = [",".join(SAMPLE_CSV_HEADERS)]
    for row in SAMPLE_CSV_ROWS:
        lines.append(",".join(row[col] for col in SAMPLE_CSV_HEADERS))
    return "\n".join(lines) + "\n"


def compute_sample_flags(minimum_percent: float = 10.0) -> list[dict[str, Any]]:
    """Python mirror of Node 3 (Flag material changes) on the 12-row sample CSV."""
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
            prev = ordered[i - 1][1][0]
            cur, row = ordered[i][1]
            pct = 100.0 * (cur - prev) / prev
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
    """Exact formula mirror of expired-domains-ops-pack_calculator.csv (C6, C7) and PLAYBOOK.md."""
    hours_saved = round(monthly_records * minutes_saved_per_record / 60.0, 2)
    net_monthly = round(hours_saved * hourly_rate - monthly_cost, 2)
    payback_days = round((PRICE_USD / net_monthly) * 30.0, 2) if net_monthly > 0 else 0.0
    year1_net = round(net_monthly * 12.0 - PRICE_USD, 2)
    return {
        "hours_saved_per_month": hours_saved,
        "net_monthly_savings_usd": net_monthly,
        "payback_days": payback_days,
        "year1_net_after_pack_usd": year1_net,
    }


def _pin_save_url(pin: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _poster_fonts_link() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=IBM+Plex+Mono:wght@500;600;700&'
        'family=IBM+Plex+Sans:wght@400;500;600;700&'
        'family=Space+Grotesk:wght@600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Poster 1 (1400x2100): Product Rich Pin Hero - Registry Drop-Auction Spec Sheet.
    Distinct macro layout: Left solid spruce-teal vertical spine (116px) + archival paper body,
    asymmetric top price slab, full-width dark bid-tape panel, and 5-file ZIP manifest grid.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_poster_fonts_link()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #F5F6F2; color: #101715; font-family: 'IBM Plex Sans', sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; display: grid; grid-template-columns: 112px 1fr; }}
  .rail {{ background: #0B5D4B; color: #F5F6F2; display: flex; flex-direction: column; justify-content: space-between; align-items: center; padding: 54px 0; }}
  .rail-mark {{ writing-mode: vertical-rl; transform: rotate(180deg); font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 28px; letter-spacing: 0.14em; color: #D5EFE7; }}
  .rail-tag {{ writing-mode: vertical-rl; transform: rotate(180deg); font-family: 'IBM Plex Mono', monospace; font-size: 20px; font-weight: 600; color: #8DD7C3; letter-spacing: 0.08em; }}
  .main {{ padding: 62px 68px 56px 64px; display: flex; flex-direction: column; justify-content: space-between; }}
  .top-row {{ display: grid; grid-template-columns: 1fr 276px; gap: 36px; align-items: start; }}
  .kicker {{ font-size: 22px; font-weight: 600; color: #0B5D4B; margin-bottom: 16px; }}
  h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 86px; font-weight: 700; line-height: 0.98; letter-spacing: -0.035em; color: #101715; }}
  .sub {{ font-size: 29px; line-height: 1.38; color: #394843; margin-top: 22px; max-width: 740px; }}
  .price-box {{ background: #101715; color: #F5F6F2; padding: 30px 28px; border-left: 8px solid #0B5D4B; }}
  .price-num {{ font-family: 'Space Grotesk', sans-serif; font-size: 86px; font-weight: 700; line-height: 1; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }}
  .price-meta {{ font-size: 21px; color: #B9CCC5; margin-top: 12px; line-height: 1.35; }}
  .tape-panel {{ background: #101715; color: #EFF5F2; padding: 40px 42px; margin-top: 38px; }}
  .tape-head {{ display: flex; justify-content: space-between; align-items: baseline; padding-bottom: 22px; border-bottom: 2px solid #263631; }}
  .tape-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700; color: #FFFFFF; }}
  .tape-rule {{ font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #67D5B8; }}
  .tape-grid {{ margin-top: 24px; display: flex; flex-direction: column; gap: 18px; }}
  .tape-row {{ display: grid; grid-template-columns: 185px 250px 1fr 220px; align-items: center; gap: 18px; background: #172320; padding: 22px 24px; border-left: 6px solid #30453E; }}
  .tape-row.rise {{ border-left-color: #2CC4A2; }}
  .tape-row.drop {{ border-left-color: #E46348; }}
  .t-time {{ font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9BB2AA; }}
  .t-series {{ font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 600; color: #FFFFFF; }}
  .t-val {{ font-family: 'IBM Plex Mono', monospace; font-size: 30px; font-weight: 700; color: #FFFFFF; font-variant-numeric: tabular-nums; }}
  .t-badge {{ text-align: center; font-family: 'IBM Plex Mono', monospace; font-size: 23px; font-weight: 700; padding: 10px 14px; }}
  .b-base {{ background: #24332F; color: #B4C8C1; }}
  .b-rise {{ background: #124C3E; color: #84F1D6; }}
  .b-drop {{ background: #5B2115; color: #FFAEA0; }}
  .tape-foot {{ display: flex; justify-content: space-between; gap: 16px; margin-top: 24px; padding-top: 20px; border-top: 2px solid #263631; font-family: 'IBM Plex Mono', monospace; font-size: 19px; color: #A6BDB5; white-space: nowrap; }}
  .manifest {{ margin-top: 44px; }}
  .manifest-h {{ font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700; color: #101715; margin-bottom: 22px; }}
  .file-list {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
  .file-item {{ background: #FFFFFF; padding: 30px 28px; border-top: 4px solid #0B5D4B; }}
  .file-item.wide {{ grid-column: span 2; display: flex; justify-content: space-between; align-items: center; background: #E6ECE7; border-top-color: #101715; padding: 26px 28px; }}
  .f-name {{ font-family: 'IBM Plex Mono', monospace; font-size: 21px; font-weight: 700; color: #101715; }}
  .f-desc {{ font-size: 21px; color: #41504B; margin-top: 8px; line-height: 1.35; }}
  .foot {{ display: flex; justify-content: space-between; align-items: center; padding-top: 28px; border-top: 3px solid #101715; margin-top: 34px; }}
  .foot-url {{ font-family: 'IBM Plex Mono', monospace; font-size: 24px; font-weight: 700; color: #0B5D4B; }}
  .foot-note {{ font-size: 21px; color: #41504B; font-weight: 500; }}
</style>
</head>
<body>
<div class="canvas">
  <aside class="rail">
    <div class="rail-mark">LISTINGRAIL / PACKS</div>
    <div class="rail-tag">OFFLINE N8N + 400 CSV</div>
  </aside>
  <main class="main">
    <section>
      <div class="top-row">
        <div>
          <div class="kicker">Agency SEO Ops workflow kit</div>
          <h1>Expired Domains Ops Pack</h1>
          <p class="sub">Importable 3-node n8n JSON, 400-row synthetic CSV across 134 series, Notion 3-view outline, and ROI workbook. Runs offline with zero API keys.</p>
        </div>
        <div class="price-box">
          <div class="price-num">$59</div>
          <div class="price-meta">One-time 6.00 KB ZIP<br>Zero subscriptions<br>Gumroad MoR</div>
        </div>
      </div>

      <div class="tape-panel">
        <div class="tape-head">
          <div class="tape-title">Drop-auction price-change tape (verified output)</div>
          <div class="tape-rule">minimumPercent = 10%</div>
        </div>
        <div class="tape-grid">
          <div class="tape-row">
            <div class="t-time">2026-12-01</div>
            <div class="t-series">demo-1 (USD)</div>
            <div class="t-val">$100.00</div>
            <div class="t-badge b-base">BASELINE</div>
          </div>
          <div class="tape-row rise">
            <div class="t-time">2026-12-02</div>
            <div class="t-series">demo-1 (USD)</div>
            <div class="t-val">$110.00</div>
            <div class="t-badge b-rise">+10.00% FLAG</div>
          </div>
          <div class="tape-row drop">
            <div class="t-time">2026-12-03</div>
            <div class="t-series">demo-1 (USD)</div>
            <div class="t-val">$82.00</div>
            <div class="t-badge b-drop">-25.45% FLAG</div>
          </div>
        </div>
        <div class="tape-foot">
          <span>400-row CSV: 134 series, 266 flags at 10%</span>
          <span>Same-timestamp conflict fail-stop</span>
        </div>
      </div>

      <div class="manifest">
        <div class="manifest-h">5 verified files inside the 6.00 KB ZIP</div>
        <div class="file-list">
          <div class="file-item">
            <div class="f-name">expired-domains-ops-pack_workflow.json</div>
            <div class="f-desc">3 connected core n8n nodes. Zero credentials or community nodes required.</div>
          </div>
          <div class="file-item">
            <div class="f-name">expired-domains-ops-pack_sample_400.csv</div>
            <div class="f-desc">400 synthetic 5-column observations (id, entity_name, metric_value, currency, captured_at).</div>
          </div>
          <div class="file-item">
            <div class="f-name">expired-domains-ops-pack_calculator.csv</div>
            <div class="f-desc">Editable Excel &amp; Sheets ROI grid (C6=C2*C4/60, C7=C6*C3-C5).</div>
          </div>
          <div class="file-item">
            <div class="f-name">NOTION_TEMPLATE.md + PLAYBOOK.md</div>
            <div class="f-desc">Master Dashboard 3-view outline (Table, Pipeline, Alerts) plus 5-step quickstart.</div>
          </div>
          <div class="file-item wide">
            <div class="f-name">Free ungated 12-row CSV mirror + live browser simulator on page</div>
            <div class="f-desc" style="margin-top:0; font-weight:700; color:#0B5D4B;">Test before buying</div>
          </div>
        </div>
      </div>
    </section>

    <footer class="foot">
      <div class="foot-url">listingrail.com/packs/expired-domains-ops-pack/</div>
      <div class="foot-note">Synthetic test rows; bring your own drop-list CSV</div>
    </footer>
  </main>
</div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Poster 2 (1400x2100): Article Rich Pin Hero - Dark Architectural 3-Node n8n Pipeline Schematic.
    Distinct macro layout: Full dark spruce-charcoal ground (#0E1514), high-contrast top white banner
    split on right, 3 full-width stepped node modules with right-side spec callouts, light footer band.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_poster_fonts_link()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #0E1514; color: #EFF5F2; font-family: 'IBM Plex Sans', sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; display: flex; flex-direction: column; justify-content: space-between; }}
  .hero-band {{ padding: 66px 76px 52px; border-bottom: 2px solid #243632; display: grid; grid-template-columns: 1fr 310px; gap: 40px; align-items: end; }}
  .kicker {{ font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #67D5B8; margin-bottom: 18px; }}
  h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 76px; font-weight: 700; line-height: 1.02; letter-spacing: -0.03em; color: #FFFFFF; }}
  .spec-pill {{ background: #F5F6F2; color: #101715; padding: 26px 28px; }}
  .spec-pill strong {{ display: block; font-family: 'Space Grotesk', sans-serif; font-size: 38px; line-height: 1.05; }}
  .spec-pill span {{ display: block; font-size: 21px; color: #394843; margin-top: 8px; line-height: 1.35; }}
  .pipeline {{ padding: 54px 76px; display: flex; flex-direction: column; gap: 28px; flex: 1; justify-content: center; }}
  .node {{ display: grid; grid-template-columns: 120px 1fr 340px; gap: 28px; align-items: stretch; background: #15211E; border: 2px solid #263A35; padding: 34px 36px; }}
  .node.active {{ background: #112A24; border-color: #2CC4A2; }}
  .n-num {{ font-family: 'Space Grotesk', sans-serif; font-size: 62px; font-weight: 700; color: #67D5B8; line-height: 1; align-self: center; }}
  .n-body h2 {{ font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700; color: #FFFFFF; margin-bottom: 10px; }}
  .n-type {{ font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #8AB7AA; margin-bottom: 14px; }}
  .n-desc {{ font-size: 23px; line-height: 1.42; color: #D4E3DD; }}
  .n-code {{ background: #0B1110; border-left: 4px solid #2CC4A2; padding: 20px 22px; font-family: 'IBM Plex Mono', monospace; font-size: 19px; line-height: 1.5; color: #AEEAD9; align-self: center; }}
  .connector {{ display: flex; align-items: center; gap: 18px; padding-left: 52px; font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #759C91; }}
  .arrow-bar {{ width: 4px; height: 42px; background: #2CC4A2; }}
  .guards {{ margin-top: 14px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }}
  .guard {{ background: #1A2724; padding: 24px 26px; border-top: 4px solid #E46348; }}
  .guard.ok {{ border-top-color: #2CC4A2; }}
  .g-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 24px; font-weight: 700; color: #FFFFFF; margin-bottom: 8px; }}
  .g-text {{ font-size: 20px; line-height: 1.38; color: #BDD1CA; }}
  .bottom-band {{ background: #F5F6F2; color: #101715; padding: 48px 76px; display: grid; grid-template-columns: 1fr auto; gap: 36px; align-items: center; }}
  .views-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 700; margin-bottom: 12px; }}
  .views-row {{ display: flex; gap: 18px; font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600; }}
  .v-chip {{ background: #101715; color: #F5F6F2; padding: 10px 20px; }}
  .v-chip.accent {{ background: #0B5D4B; }}
  .guide-url {{ text-align: right; font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 700; color: #0B5D4B; line-height: 1.45; }}
</style>
</head>
<body>
<div class="canvas">
  <header class="hero-band">
    <div>
      <div class="kicker">SETUP GUIDE / ARTICLE RICH PIN</div>
      <h1>3-node offline n8n expired-domain pipeline</h1>
    </div>
    <div class="spec-pill">
      <strong>0 API keys</strong>
      <span>Core nodes only.<br>n8n Cloud or self-hosted.<br>Verified on 400 rows.</span>
    </div>
  </header>

  <section class="pipeline">
    <div class="node">
      <div class="n-num">01</div>
      <div class="n-body">
        <div class="n-type">n8n-nodes-base.manualTrigger</div>
        <h2>Run example</h2>
        <p class="n-desc">Starts an isolated local test with zero credentials, webhooks, or external HTTP calls so your agency verifies parsing first.</p>
      </div>
      <div class="n-code">trigger: manual<br>credentials: none<br>networkCalls: 0</div>
    </div>

    <div class="connector"><div class="arrow-bar"></div><span>emits 3 ordered observations (or swap in your CSV reader node)</span></div>

    <div class="node">
      <div class="n-num">02</div>
      <div class="n-body">
        <div class="n-type">n8n-nodes-base.code (v2)</div>
        <h2>Sample observations</h2>
        <p class="n-desc">Outputs the 5-column contract: id, entity_name, metric_value, currency, and ISO captured_at across 100, 110, and 82 USD.</p>
      </div>
      <div class="n-code">id: demo-1<br>currency: USD<br>values: 100, 110, 82</div>
    </div>

    <div class="connector"><div class="arrow-bar"></div><span>groups strictly by [id, currency] and sorts chronologically</span></div>

    <div class="node active">
      <div class="n-num">03</div>
      <div class="n-body">
        <div class="n-type">n8n-nodes-base.code (v2)</div>
        <h2>Flag material changes</h2>
        <p class="n-desc">Computes percentage delta against the prior observation and outputs only moves where abs(change) &gt;= minimumPercent (default 10%).</p>
      </div>
      <div class="n-code">100 -&gt; 110: +10.00%<br>110 -&gt;  82: -25.45%<br>400-row CSV: 266 flags</div>
    </div>

    <div class="guards">
      <div class="guard">
        <div class="g-title">Conflict fail-stop</div>
        <div class="g-text">Different prices at the exact same timestamp throw an error instead of silently overwriting.</div>
      </div>
      <div class="guard">
        <div class="g-title">Strict unit key</div>
        <div class="g-text">Series key is JSON.stringify([id, currency]), preventing USD vs EUR comparisons.</div>
      </div>
      <div class="guard ok">
        <div class="g-title">Positive value check</div>
        <div class="g-text">Blank ids, invalid ISO dates, or metric_value &lt;= 0 halt before bad alerts reach Notion.</div>
      </div>
    </div>
  </section>

  <footer class="bottom-band">
    <div>
      <div class="views-title">Notion Master Dashboard 3-view blueprint</div>
      <div class="views-row">
        <span class="v-chip">Table view</span>
        <span class="v-chip">Pipeline view</span>
        <span class="v-chip accent">Alerts view (&gt;=10%)</span>
      </div>
    </div>
    <div class="guide-url">listingrail.com/packs/<br>expired-domains-ops-pack/guide/</div>
  </footer>
</div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Poster 3 (1400x2100): Year-1 Cost Comparison & Playbook ROI Poster.
    Distinct macro layout: Deep spruce-teal top third (#0B5D4B) with giant contrast headline,
    pure white middle proportional bar-chart comparing 7 verified Dec 2026 Year-1 costs,
    and bottom dark charcoal ROI proof ledger.
    """
    max_cost = 4800
    rows_html = []
    for idx, comp in enumerate(COMPETITORS):
        pct = max(4.5, round(100.0 * comp["year1_num"] / max_cost, 1))
        is_ours = idx == 0
        bar_cls = "bar-fill ours" if is_ours else "bar-fill rival"
        row_cls = "chart-row ours-row" if is_ours else "chart-row"
        rows_html.append(
            f"""<div class="{row_cls}">
              <div class="c-meta">
                <span class="c-name">{html.escape(comp['tool'])}</span>
                <span class="c-bill">{html.escape(comp['billing'])}</span>
              </div>
              <div class="c-track">
                <div class="{bar_cls}" style="width:{pct}%"></div>
              </div>
              <div class="c-price">{html.escape(comp['year1'])}</div>
            </div>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_poster_fonts_link()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #FFFFFF; color: #101715; font-family: 'IBM Plex Sans', sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; display: flex; flex-direction: column; justify-content: space-between; }}
  .top-band {{ background: #0B5D4B; color: #FFFFFF; padding: 68px 76px 58px; }}
  .top-kicker {{ font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #9DE8D2; margin-bottom: 18px; }}
  h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 82px; font-weight: 700; line-height: 0.98; letter-spacing: -0.035em; }}
  .top-sub {{ font-size: 28px; color: #DCF3EC; margin-top: 22px; line-height: 1.38; max-width: 1180px; }}
  .chart-wrap {{ padding: 48px 76px 36px; flex: 1; display: flex; flex-direction: column; justify-content: center; }}
  .chart-label {{ display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 21px; color: #4B5C57; padding-bottom: 18px; border-bottom: 3px solid #101715; margin-bottom: 22px; }}
  .chart-row {{ display: grid; grid-template-columns: 380px 1fr 165px; gap: 26px; align-items: center; padding: 26px 18px; border-bottom: 2px solid #E6ECE7; }}
  .chart-row.ours-row {{ background: #E3F3EE; border-bottom: 3px solid #0B5D4B; border-left: 8px solid #0B5D4B; }}
  .c-meta {{ display: flex; flex-direction: column; gap: 4px; }}
  .c-name {{ font-family: 'Space Grotesk', sans-serif; font-size: 27px; font-weight: 700; color: #101715; }}
  .c-bill {{ font-size: 19px; color: #4A5B55; }}
  .c-track {{ background: #EDF1EE; height: 34px; width: 100%; }}
  .bar-fill {{ height: 34px; }}
  .bar-fill.ours {{ background: #0B5D4B; }}
  .bar-fill.rival {{ background: #3B4C47; }}
  .c-price {{ font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700; text-align: right; font-variant-numeric: tabular-nums; color: #101715; }}
  .ours-row .c-price {{ color: #0B5D4B; font-size: 40px; }}
  .roi-band {{ background: #101715; color: #F5F6F2; padding: 46px 76px 52px; }}
  .roi-head {{ font-family: 'Space Grotesk', sans-serif; font-size: 27px; font-weight: 700; color: #FFFFFF; margin-bottom: 24px; white-space: nowrap; }}
  .roi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px; }}
  .roi-cell {{ background: #1A2623; padding: 24px 24px; border-top: 4px solid #2CC4A2; }}
  .roi-k {{ font-size: 19px; color: #A6BDB5; margin-bottom: 10px; }}
  .roi-v {{ font-family: 'Space Grotesk', sans-serif; font-size: 44px; font-weight: 700; color: #FFFFFF; font-variant-numeric: tabular-nums; }}
  .roi-foot {{ display: flex; justify-content: space-between; align-items: center; margin-top: 28px; padding-top: 22px; border-top: 2px solid #253631; font-family: 'IBM Plex Mono', monospace; font-size: 19px; color: #9BB2AA; white-space: nowrap; }}
  .roi-foot strong {{ color: #67D5B8; }}
</style>
</head>
<body>
<div class="canvas">
  <header class="top-band">
    <div class="top-kicker">VERIFIED DEC 18, 2026 YEAR-1 SPEND BENCHMARK</div>
    <h1>$59 once vs $600 to $4,800/yr</h1>
    <p class="top-sub">Own the offline 3-node n8n change-review workflow, 400-row CSV schema, Notion 3-view blueprint, and ROI calculator outright instead of paying per-seat SEO suite renewals.</p>
  </header>

  <section class="chart-wrap">
    <div class="chart-label">
      <span>TOOL &amp; BILLING BASIS (LIVE PRICING DEC 2026)</span>
      <span>YEAR-1 TOTAL (USD)</span>
    </div>
    {''.join(rows_html)}
  </section>

  <footer class="roi-band">
    <div class="roi-head">Playbook ROI: 600 rows/mo @ $65/hr, 1 min saved, $50/mo ops cost</div>
    <div class="roi-grid">
      <div class="roi-cell">
        <div class="roi-k">Hours saved / mo</div>
        <div class="roi-v">10.0 hrs</div>
      </div>
      <div class="roi-cell">
        <div class="roi-k">Net savings / mo</div>
        <div class="roi-v">$600</div>
      </div>
      <div class="roi-cell">
        <div class="roi-k">Pack payback</div>
        <div class="roi-v">2.95 d</div>
      </div>
      <div class="roi-cell">
        <div class="roi-k">Year-1 net gain</div>
        <div class="roi-v">$7,141</div>
      </div>
    </div>
    <div class="roi-foot">
      <strong>listingrail.com/packs/expired-domains-ops-pack/</strong>
      <span>Workflow kit only; bring your own drop-list CSV</span>
    </div>
  </footer>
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
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "description": (
                    "Offline manual change-review kit for Agency SEO Ops teams tracking expired-domain auctions "
                    "and drop lists: importable 3-node n8n workflow JSON, 400-row 5-column synthetic CSV dataset "
                    "across 134 series, Notion 3-view Master Dashboard outline, editable ROI spreadsheet calculator, "
                    "and setup playbook."
                ),
                "brand": {"@type": "Brand", "name": BRAND},
                "category": "Software > Business & Productivity Software",
                "image": [f"{CANONICAL}{pin['stem']}.png" for pin in PIN_SPECS],
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {
                        "@type": "Person",
                        "name": "Ben (benthepythondev)",
                        "url": GUMROAD_STOREFRONT,
                    },
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": f"{PRODUCT_NAME} (n8n JSON + 400-Row CSV)",
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Cross-platform (n8n, Excel, Google Sheets, Notion)",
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
                "@id": f"{CANONICAL}#overview",
                "headline": "Expired Domains Ops Pack: Offline 3-Node n8n Change-Review Kit and 400-Row CSV",
                "description": (
                    "Complete artifact inventory, interactive n8n threshold and conflict simulator, raw-grid ROI "
                    "formula workbench, and verified Year-1 cost benchmark for the $59 Expired Domains Ops Pack."
                ),
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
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
                        "name": "What files are inside the $59 Expired Domains Ops Pack ZIP?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "The 6.00 KB ZIP contains five verified files: expired-domains-ops-pack_workflow.json "
                                "(3 connected core n8n nodes), expired-domains-ops-pack_sample_400.csv (400 synthetic "
                                "observations across 134 series and 5 columns), expired-domains-ops-pack_calculator.csv "
                                "(formula-enabled ROI grid), NOTION_TEMPLATE.md (3-view dashboard outline), and PLAYBOOK.md."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "Does the n8n workflow require API keys, scraping proxies, or paid SEO tools?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "No. The 3-node workflow uses only core n8n nodes (Manual Trigger and Code v2) and runs "
                                "completely offline with zero credentials, outputting +10.00% and -25.45% flags on the built-in "
                                "sample. When moving to production, replace Node 2 with your own expired-domain CSV export."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "Does the pack include live expired-domain lists or registrar feeds?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "No. All 400 rows in the CSV are synthetic schema test records so you can verify parsing, "
                                "threshold math, and duplicate-timestamp conflict stops safely before wiring your own auction "
                                "or drop-list export."
                            ),
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "How does the conflict guard handle duplicate timestamps or mixed currencies?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": (
                                "Node 3 keys every series by [id, currency] so USD and EUR values are never compared against "
                                "each other, sorts chronologically by ISO captured_at, and throws 'Conflicting observations at "
                                "one time' if two different prices appear at the same timestamp."
                            ),
                        },
                    },
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "@id": f"{CANONICAL}#{pin['id']}",
                    "contentUrl": f"{CANONICAL}{pin['stem']}.png",
                    "url": f"{CANONICAL}{pin['stem']}.png",
                    "encodingFormat": "image/png",
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "caption": pin["alt"],
                }
                for pin in PIN_SPECS
            ],
        ],
    }
    return json.dumps(graph, indent=2)


def _article_jsonld() -> str:
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "3-Node Offline n8n Setup Guide for Expired-Domain Price-Change Reviews",
                "description": (
                    "Step-by-step setup guide to import the Expired Domains Ops Pack n8n workflow, verify +10.00% "
                    "and -25.45% flags offline, enforce same-timestamp conflict guards, and structure Notion views."
                ),
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#tech-article",
                "headline": "How to Validate Expired-Domain CSV Snapshots Offline in n8n Without API Keys",
                "proficiencyLevel": "Beginner",
                "dependencies": "n8n Cloud or self-hosted (core nodes only), Excel or Google Sheets, Notion",
                "datePublished": TODAY,
                "dateModified": TODAY,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{GUIDE_CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "3-Node Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#hero-pin",
                "contentUrl": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
                "url": f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
                "encodingFormat": "image/png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "caption": PIN_SPECS[1]["alt"],
            },
        ],
    }
    return json.dumps(graph, indent=2)


def build_product_html() -> str:
    """Build the owned-domain Pinterest Product Rich Pin landing page."""
    pin1, pin2, pin3 = PIN_SPECS
    sample_csv_preview = build_sample_csv_text()
    calc_csv_preview = "section,parameter,default_value,formula_or_notes\n" + "\n".join(
        ",".join(r) for r in CALCULATOR_CSV_ROWS
    )

    competitor_rows = []
    for idx, comp in enumerate(COMPETITORS):
        cls = ' class="is-ours"' if idx == 0 else ""
        competitor_rows.append(
            f"<tr{cls}>"
            f"<td><strong>{html.escape(comp['tool'])}</strong></td>"
            f"<td>{html.escape(comp['billing'])}</td>"
            f"<td class=\"num\">{html.escape(comp['year1'])}</td>"
            f"<td>{html.escape(comp['limits'])}</td>"
            f"</tr>"
        )

    pin_cards = []
    for idx, pin in enumerate(PIN_SPECS):
        save_href = _pin_save_url(pin)
        img_loading = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        pin_cards.append(
            f"""<article class="pin-card">
        <a class="pin-frame" href="{pin['stem']}.png" target="_blank" rel="noopener">
          <img src="{pin['stem']}.webp" alt="{html.escape(pin['alt'])}" width="1000" height="1500" {img_loading}>
        </a>
        <div class="pin-body">
          <h3>{html.escape(pin['pinTitle'])}</h3>
          <p>{html.escape(pin['description'])}</p>
          <div class="pin-actions">
            <a class="btn-pin" href="{html.escape(save_href)}" target="_blank" rel="noopener">Save Pin to Pinterest</a>
            <a class="link-quiet" href="{pin['stem']}.png" target="_blank" rel="noopener">Open 1400x2100 PNG</a>
          </div>
        </div>
      </article>"""
        )

    sample_json = json.dumps(SAMPLE_CSV_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Expired Domains Ops Pack ($59): n8n Flow &amp; 400-Row CSV</title>
  <meta name="description" content="Flag expired-domain auction price swings offline in n8n with zero API keys. Includes 3-node workflow JSON, 400-row 5-col CSV, Notion outline, and ROI workbook.">
  <link rel="canonical" href="{CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="Expired Domains Ops Pack ($59 Once): 3-Node n8n Workflow &amp; 400-Row CSV">
  <meta property="og:description" content="Offline manual change-review kit for Agency SEO Ops teams: importable 3-node n8n JSON, 400-row synthetic CSV across 134 series, Notion 3-view outline, ROI calculator, and playbook for $59 once.">
  <meta property="og:image" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin1['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Expired Domains Ops Pack ($59 Once): n8n Workflow &amp; 400-Row CSV">
  <meta name="twitter:description" content="Run offline expired-domain price-change detection in n8n with zero API keys, validate 400 synthetic CSV rows, and track alerts in Notion for $59 once.">
  <meta name="twitter:image" content="{CANONICAL}{pin1['stem']}.png">

  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_product_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #F5F6F2;
      --surface: #FFFFFF;
      --surface-alt: #ECEFE8;
      --ink: #101715;
      --ink-muted: #41504B;
      --accent: #0B5D4B;
      --accent-hover: #084739;
      --accent-soft: #E1F3EC;
      --dark: #0E1514;
      --dark-surface: #16221F;
      --dark-ink: #EFF5F2;
      --dark-muted: #9CB2AA;
      --drop-ink: #A62F18;
      --drop-bg: #FBEAE5;
      --border: #D4DCD6;
      --border-strong: #101715;
      --radius: 4px;
      --max: 1200px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--ground);
      color: var(--ink);
      font-family: 'IBM Plex Sans', system-ui, -apple-system, sans-serif;
      font-size: 16px;
      line-height: 1.55;
      font-variant-numeric: tabular-nums;
    }}
    a {{ color: var(--accent); text-underline-offset: 3px; }}
    a:hover {{ color: var(--accent-hover); }}
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {{
      outline: 3px solid var(--accent);
      outline-offset: 2px;
    }}
    .skip-link {{
      position: absolute; left: -9999px; top: 0; background: var(--ink); color: #fff; padding: 10px 16px; z-index: 50;
    }}
    .skip-link:focus {{ left: 12px; top: 12px; }}
    .wrap {{ max-width: var(--max); margin: 0 auto; padding: 0 24px; }}

    header.site-nav {{
      border-bottom: 2px solid var(--ink);
      background: var(--ground);
    }}
    .nav-inner {{
      display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 68px; flex-wrap: wrap; padding: 12px 0;
    }}
    .brand {{
      font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--ink); text-decoration: none; letter-spacing: -0.02em;
    }}
    .nav-links {{ display: flex; align-items: center; gap: 18px 22px; flex-wrap: wrap; }}
    .nav-links a {{ color: var(--ink); text-decoration: none; font-weight: 500; font-size: 0.95rem; }}
    .nav-links a:hover {{ color: var(--accent); }}
    .nav-links a.btn-primary {{ color: #FFFFFF; }}
    .nav-links a.btn-primary:hover {{ color: #FFFFFF; }}
    .btn-primary {{
      display: inline-flex; align-items: center; justify-content: center; min-height: 46px; padding: 0 22px;
      background: var(--accent); color: #FFFFFF; text-decoration: none; font-weight: 600; font-size: 0.98rem;
      border: 2px solid var(--accent); border-radius: var(--radius); cursor: pointer;
      transition: background-color 180ms ease, transform 120ms ease;
    }}
    .btn-primary:hover {{ background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center; min-height: 46px; padding: 0 20px;
      background: var(--surface); color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.95rem;
      border: 2px solid var(--ink); border-radius: var(--radius); cursor: pointer;
      transition: background-color 180ms ease, transform 120ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); }}

    .hero {{
      padding: 56px 0 64px;
      border-bottom: 2px solid var(--border);
    }}
    .hero-grid {{
      display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 48px; align-items: start;
    }}
    h1 {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: clamp(2.2rem, 4.3vw, 3.45rem);
      font-weight: 700;
      line-height: 1.04;
      letter-spacing: -0.03em;
      margin: 0 0 18px;
      text-wrap: balance;
    }}
    .hero-lead {{
      font-size: 1.12rem; line-height: 1.55; color: var(--ink-muted); max-width: 58ch; margin: 0 0 26px;
    }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-bottom: 28px; }}
    .fact-strip {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px;
      padding-top: 22px; border-top: 1px solid var(--border);
    }}
    .fact-cell {{ padding-right: 8px; }}
    .fact-val {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.45rem; font-weight: 700; color: var(--ink); line-height: 1.1; }}
    .fact-lbl {{ font-size: 0.85rem; color: var(--ink-muted); margin-top: 4px; }}

    /* Bespoke Hero Motif: Interactive Drop-Auction Bid-Tape Board */
    .tape-board {{
      background: var(--dark); color: var(--dark-ink); padding: 24px; border-radius: var(--radius);
      border: 2px solid var(--ink);
    }}
    .tape-top {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
      padding-bottom: 14px; border-bottom: 1px solid #263833; margin-bottom: 16px;
    }}
    .tape-heading {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.08rem; font-weight: 700; color: #FFFFFF; }}
    .tape-controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 16px; }}
    .thresh-btn {{
      min-height: 38px; padding: 0 12px; border: 1px solid #354E47; background: #162320; color: #D2E3DD;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; font-weight: 600; cursor: pointer; border-radius: 3px;
    }}
    .thresh-btn[aria-pressed="true"] {{
      background: #2CC4A2; color: #0B1512; border-color: #2CC4A2;
    }}
    .drops-toggle {{
      margin-left: auto; display: inline-flex; align-items: center; gap: 8px; font-size: 0.86rem; color: #CDE2DB; cursor: pointer;
    }}
    .tape-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .tape-item {{
      display: grid; grid-template-columns: 96px 1fr auto; gap: 12px; align-items: center;
      background: var(--dark-surface); padding: 12px 14px; border-left: 4px solid #354E47;
    }}
    .tape-item.is-rise {{ border-left-color: #2CC4A2; }}
    .tape-item.is-drop {{ border-left-color: #E46348; }}
    .tape-item.is-skip {{ opacity: 0.58; border-left-color: #425650; }}
    .tape-ts {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; color: var(--dark-muted); }}
    .tape-price {{ font-family: 'IBM Plex Mono', monospace; font-size: 1.05rem; font-weight: 600; color: #FFFFFF; }}
    .tape-price span {{ display: block; font-size: 0.78rem; color: var(--dark-muted); font-weight: 400; }}
    .tape-badge {{
      font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; font-weight: 700; padding: 6px 10px; border-radius: 3px; white-space: nowrap;
    }}
    .badge-base {{ background: #263833; color: #B8CCC5; }}
    .badge-rise {{ background: #134D3F; color: #8EF5DC; }}
    .badge-drop {{ background: #5C2217; color: #FFB3A5; }}
    .badge-skip {{ background: #222F2C; color: #90A59E; }}
    .tape-summary {{
      margin-top: 14px; padding-top: 12px; border-top: 1px solid #263833;
      display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; color: #7EE2C8;
    }}

    section.band {{ padding: 64px 0; border-bottom: 1px solid var(--border); }}
    section.band-alt {{ background: var(--surface-alt); }}
    section.band-dark {{ background: var(--dark); color: var(--dark-ink); border-bottom-color: #21322E; }}
    h2 {{
      font-family: 'Space Grotesk', sans-serif;
      font-size: clamp(1.65rem, 2.8vw, 2.35rem);
      font-weight: 700;
      line-height: 1.1;
      letter-spacing: -0.025em;
      margin: 0 0 14px;
      text-wrap: balance;
    }}
    .section-intro {{ color: var(--ink-muted); max-width: 66ch; margin: 0 0 32px; font-size: 1.02rem; }}
    .band-dark .section-intro {{ color: var(--dark-muted); }}

    /* Answer-First AEO Block */
    .aeo-split {{
      display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr); gap: 36px; align-items: start;
    }}
    .aeo-box {{
      background: var(--surface); padding: 28px; border-left: 5px solid var(--accent);
    }}
    .aeo-box p {{ margin: 0 0 14px; max-width: 64ch; }}
    .aeo-box p:last-child {{ margin-bottom: 0; }}
    .limits-box {{
      background: var(--surface); padding: 28px; border-left: 5px solid var(--drop-ink);
    }}
    .limits-box h3 {{ font-family: 'Space Grotesk', sans-serif; margin: 0 0 12px; font-size: 1.18rem; }}
    .limits-box ul {{ margin: 0; padding-left: 20px; }}
    .limits-box li {{ margin-bottom: 8px; }}

    /* Visual Search 2:3 Catalog Gallery */
    .pin-grid {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; align-items: start;
    }}
    .pin-card {{ background: var(--surface); border: 1px solid var(--border); display: flex; flex-direction: column; }}
    .pin-frame {{ display: block; background: var(--surface-alt); overflow: hidden; }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; }}
    .pin-body {{ padding: 20px; display: flex; flex-direction: column; flex: 1; }}
    .pin-body h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.12rem; line-height: 1.25; margin: 0 0 10px; }}
    .pin-body p {{ font-size: 0.93rem; color: var(--ink-muted); margin: 0 0 18px; flex: 1; }}
    .pin-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; padding-top: 12px; border-top: 1px solid var(--border); }}
    .btn-pin {{
      display: inline-flex; align-items: center; min-height: 40px; padding: 0 14px; background: var(--ink); color: #FFFFFF;
      text-decoration: none; font-size: 0.88rem; font-weight: 600; border-radius: 3px;
    }}
    .btn-pin:hover {{ background: var(--accent); color: #FFFFFF; }}
    .link-quiet {{ font-size: 0.88rem; font-weight: 600; }}
    .feed-strip {{
      margin-top: 28px; padding: 18px 22px; background: var(--surface); border: 1px solid var(--border);
      display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; justify-content: space-between;
    }}
    .feed-links {{ display: flex; flex-wrap: wrap; gap: 16px; font-family: 'IBM Plex Mono', monospace; font-size: 0.88rem; }}

    /* Live 3-Node n8n Simulator */
    .sim-shell {{
      background: var(--dark-surface); border: 1px solid #2A3F39; padding: 26px; border-radius: var(--radius);
    }}
    .sim-controls {{
      display: grid; grid-template-columns: minmax(0, 1.4fr) repeat(3, minmax(0, 0.7fr)); gap: 16px; margin-bottom: 20px;
    }}
    .field label {{ display: block; font-size: 0.85rem; color: #BDD1CA; margin-bottom: 6px; font-weight: 500; }}
    .field select, .field input {{
      width: 100%; min-height: 44px; padding: 0 12px; background: #0C1311; color: #FFFFFF;
      border: 1px solid #354F48; border-radius: 3px; font-family: 'IBM Plex Mono', monospace; font-size: 0.92rem;
    }}
    .sim-bar {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
      padding: 12px 16px; background: #0B1210; border-left: 4px solid #2CC4A2; margin-bottom: 16px;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.9rem;
    }}
    .sim-error {{
      display: none; padding: 14px 16px; background: #4E1B11; border-left: 4px solid #F1795F; color: #FFDAD3;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.9rem; margin-bottom: 16px;
    }}
    .sim-error.visible {{ display: block; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; }}
    .sim-table th, .sim-table td {{
      text-align: left; padding: 10px 12px; border-bottom: 1px solid #253833;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.86rem; white-space: nowrap;
    }}
    .sim-table th {{ color: #91B6AB; font-weight: 600; }}
    .delta-pos {{ color: #7EEFD4; font-weight: 700; }}
    .delta-neg {{ color: #FFA290; font-weight: 700; }}

    /* Raw-Grid ROI Formula Workbench */
    .roi-layout {{
      display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr); gap: 32px; align-items: start;
    }}
    .roi-inputs {{
      background: var(--surface); border: 1px solid var(--border); padding: 24px;
    }}
    .roi-presets {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }}
    .preset-btn {{
      min-height: 38px; padding: 0 12px; background: var(--surface-alt); border: 1px solid var(--border);
      color: var(--ink); font-size: 0.86rem; font-weight: 600; cursor: pointer; border-radius: 3px;
    }}
    .preset-btn:hover {{ border-color: var(--ink); }}
    .roi-grid-inputs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    .roi-field label {{ display: block; font-size: 0.88rem; font-weight: 600; margin-bottom: 6px; }}
    .roi-field input {{
      width: 100%; min-height: 44px; padding: 0 12px; border: 1px solid var(--border-strong); background: #FFFFFF;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.96rem; border-radius: 3px;
    }}
    .roi-note {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; color: var(--ink-muted); margin-top: 14px; }}
    .roi-outputs {{
      background: var(--ink); color: #FFFFFF; padding: 26px; display: grid; grid-template-columns: 1fr 1fr; gap: 18px;
    }}
    .roi-stat {{ background: #182522; padding: 18px; border-top: 3px solid #2CC4A2; }}
    .roi-stat-k {{ font-size: 0.84rem; color: #A6BDB5; }}
    .roi-stat-v {{ font-family: 'Space Grotesk', sans-serif; font-size: 2rem; font-weight: 700; margin-top: 6px; line-height: 1.1; }}

    /* ZIP Artifact Inspector Tabs */
    .tab-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 0; border-bottom: 2px solid var(--ink); }}
    .tab-btn {{
      min-height: 44px; padding: 0 16px; background: var(--surface-alt); color: var(--ink);
      border: 1px solid var(--border); border-bottom: none; font-family: 'IBM Plex Mono', monospace;
      font-size: 0.86rem; font-weight: 600; cursor: pointer;
    }}
    .tab-btn[aria-selected="true"] {{ background: var(--ink); color: #FFFFFF; border-color: var(--ink); }}
    .tab-panel {{
      display: none; background: var(--surface); border: 1px solid var(--border); border-top: none; padding: 22px;
    }}
    .tab-panel.active {{ display: block; }}
    .tab-meta {{ font-size: 0.9rem; color: var(--ink-muted); margin: 0 0 12px; }}
    pre.code-block {{
      margin: 0; padding: 18px; background: #101715; color: #DDF0E9; overflow-x: auto;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.84rem; line-height: 1.5; max-height: 360px;
    }}

    /* Year-1 Cost Comparison Table */
    .comp-table {{ background: var(--surface); border: 1px solid var(--border); }}
    .comp-table th, .comp-table td {{
      padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top;
    }}
    .comp-table th {{ background: var(--ink); color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-weight: 600; }}
    .comp-table td.num {{ font-family: 'IBM Plex Mono', monospace; font-weight: 700; white-space: nowrap; }}
    .comp-table tr.is-ours {{ background: var(--accent-soft); }}
    .comp-table tr.is-ours td.num {{ color: var(--accent); font-size: 1.08rem; }}

    /* FAQ + Capture */
    .faq-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }}
    .faq-item {{ background: var(--surface); padding: 24px; border-top: 3px solid var(--ink); }}
    .faq-item h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.1rem; margin: 0 0 10px; }}
    .faq-item p {{ margin: 0; color: var(--ink-muted); font-size: 0.95rem; }}

    .cta-close {{
      background: var(--accent); color: #FFFFFF; padding: 48px 36px; display: grid; grid-template-columns: 1fr auto; gap: 28px; align-items: center;
    }}
    .cta-close h2 {{ color: #FFFFFF; margin-bottom: 8px; }}
    .cta-close p {{ color: #DCF3EC; margin: 0; max-width: 58ch; }}
    .btn-invert {{
      display: inline-flex; align-items: center; justify-content: center; min-height: 50px; padding: 0 26px;
      background: #FFFFFF; color: var(--ink); text-decoration: none; font-weight: 700; border-radius: var(--radius);
    }}
    .btn-invert:hover {{ background: #E3F3EE; color: var(--ink); }}

    footer.site-foot {{
      padding: 40px 0 56px; font-size: 0.92rem; color: var(--ink-muted);
    }}
    .foot-grid {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 20px; align-items: center; }}
    .foot-links {{ display: flex; flex-wrap: wrap; gap: 18px; }}

    @media (max-width: 960px) {{
      .hero-grid, .aeo-split, .roi-layout, .pin-grid, .faq-grid, .cta-close {{ grid-template-columns: 1fr; }}
      .sim-controls {{ grid-template-columns: 1fr 1fr; }}
      .fact-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    @media (max-width: 560px) {{
      .wrap {{ padding: 0 16px; }}
      .nav-inner {{ padding: 14px 0; gap: 12px; }}
      .nav-links {{ gap: 10px 14px; width: 100%; justify-content: space-between; }}
      .nav-links a.btn-primary {{ min-height: 40px; padding: 0 14px; font-size: 0.9rem; }}
      .hero {{ padding: 34px 0 44px; }}
      section.band {{ padding: 44px 0; }}
      .sim-controls, .roi-grid-inputs, .roi-outputs {{ grid-template-columns: 1fr; }}
      .tape-item {{ grid-template-columns: 1fr; gap: 6px; }}
      .drops-toggle {{ margin-left: 0; }}
      .cta-close {{ padding: 32px 20px; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-nav">
    <div class="wrap nav-inner">
      <a class="brand" href="/packs/">Listingrail Ops Packs</a>
      <nav class="nav-links" aria-label="Primary">
        <a href="#visual-catalog">2:3 Pins</a>
        <a href="#simulator">Live Simulator</a>
        <a href="#roi-workbench">ROI Grid</a>
        <a href="guide/">Setup Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy ZIP ($59)</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Flag expired-domain swings in n8n</h1>
          <p class="hero-lead">Expired Domains Ops Pack is a $59 one-time manual change-review kit for Agency SEO Ops teams: an importable 3-node n8n workflow JSON, a 400-row 5-column synthetic CSV across 134 series, a Notion 3-view dashboard outline, an editable ROI spreadsheet, and a 5-step setup playbook.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get Expired Domains Ops Pack ($59)</a>
            <a class="btn-secondary" href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download Free 12-Row Sample CSV</a>
          </div>
          <div class="fact-strip">
            <div class="fact-cell">
              <div class="fact-val">$59</div>
              <div class="fact-lbl">One-time ZIP ({ZIP_SIZE})</div>
            </div>
            <div class="fact-cell">
              <div class="fact-val">3 nodes</div>
              <div class="fact-lbl">Zero API keys needed</div>
            </div>
            <div class="fact-cell">
              <div class="fact-val">400 rows</div>
              <div class="fact-lbl">134 series, 266 flags</div>
            </div>
            <div class="fact-cell">
              <div class="fact-val">Fail-stop</div>
              <div class="fact-lbl">Duplicate timestamp guard</div>
            </div>
          </div>
        </div>

        <div class="tape-board" data-ui aria-label="Interactive drop-auction bid-tape threshold board">
          <div class="tape-top">
            <div class="tape-heading">Live Drop-Auction Bid Tape (demo-1, USD)</div>
            <span style="font-family:'IBM Plex Mono',monospace;font-size:0.82rem;color:#8ED6C1;">Node 3 exact math</span>
          </div>
          <div class="tape-controls">
            <button type="button" class="thresh-btn" data-hero-thresh="5" aria-pressed="false">5%</button>
            <button type="button" class="thresh-btn" data-hero-thresh="10" aria-pressed="true">10% default</button>
            <button type="button" class="thresh-btn" data-hero-thresh="15" aria-pressed="false">15%</button>
            <button type="button" class="thresh-btn" data-hero-thresh="26" aria-pressed="false">26%</button>
            <label class="drops-toggle">
              <input type="checkbox" id="hero-drops-only">
              <span>Drops only</span>
            </label>
          </div>
          <div class="tape-list">
            <div class="tape-item">
              <div class="tape-ts">2026-12-01</div>
              <div class="tape-price">$100.00 <span>prior: none (first capture)</span></div>
              <div class="tape-badge badge-base">BASELINE</div>
            </div>
            <div class="tape-item is-rise" id="hero-row-2">
              <div class="tape-ts">2026-12-02</div>
              <div class="tape-price">$110.00 <span>prior: $100.00</span></div>
              <div class="tape-badge badge-rise" id="hero-badge-2">+10.00% FLAG</div>
            </div>
            <div class="tape-item is-drop" id="hero-row-3">
              <div class="tape-ts">2026-12-03</div>
              <div class="tape-price">$82.00 <span>prior: $110.00</span></div>
              <div class="tape-badge badge-drop" id="hero-badge-3">-25.45% FLAG</div>
            </div>
          </div>
          <div class="tape-summary">
            <span id="hero-tape-summary">2 of 2 moves flagged at 10% threshold</span>
            <span>key: [id, currency]</span>
          </div>
        </div>
      </div>
    </section>

    <section class="band">
      <div class="wrap aeo-split">
        <div class="aeo-box">
          <h2>What Expired Domains Ops Pack does</h2>
          <p><strong>Expired Domains Ops Pack</strong> gives agency SEO teams and domain buyers a deterministic, self-owned workflow for reviewing recurring price or metric exports from expired-domain auctions, drop lists, and watchlists. Instead of hand-diffing spreadsheets or locking into recurring SaaS seats, you import one 3-node n8n JSON file, verify +10.00% and -25.45% movements offline with zero credentials, validate against 400 synthetic observations, and swap in your own CSV reader.</p>
          <p>Every observation is grouped strictly by <code>[id, currency]</code>, sorted by ISO <code>captured_at</code>, and checked for positive numeric values. Conflicting values at the same timestamp stop the run cleanly so bad auction exports never trigger false Notion alerts. Full technical setup lives in the <a href="guide/">3-node offline n8n setup guide</a>.</p>
        </div>
        <div class="limits-box">
          <h3>Explicit boundaries before you buy</h3>
          <ul>
            <li><strong>Synthetic schema data only:</strong> All 400 rows in <code>expired-domains-ops-pack_sample_400.csv</code> are synthetic test fixtures, not live expired-domain lists or registrar drops.</li>
            <li><strong>No live scraper or API keys inside the ZIP:</strong> No WHOIS credentials, proxy accounts, or third-party data licenses are bundled. Pair with your own CSV exports or a separate collector such as the <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Expired Domains Scraper on Apify</a> (separate product).</li>
            <li><strong>Lightweight Notion outline:</strong> <code>NOTION_TEMPLATE.md</code> (154 bytes) specifies the Master Dashboard structure (Table, Pipeline, Alerts views) to build in your workspace; it is not a hosted Notion share link.</li>
            <li><strong>Independent kit:</strong> Created with AI tools and verified in code; not affiliated with GoDaddy, ExpiredDomains.net, Ahrefs, Moz, or Majestic.</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="band band-alt" id="visual-catalog">
      <div class="wrap">
        <h2>2:3 Pinterest visual search catalog and Rich Pin feeds</h2>
        <p class="section-intro">Three bespoke 1400x2100 PNG (plus 1000x1500 WebP) vertical visual specs mapped to Product and Article Rich Pin metadata, backed by machine-readable CSV, RSS/XML, and JSON catalog feeds.</p>
        <div class="pin-grid">
          {''.join(pin_cards)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable catalog feeds &amp; free sample:</strong>
          <div class="feed-links">
            <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
            <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
            <a href="pinterest-catalog.json">pinterest-catalog.json</a>
            <a href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">sample_observations.csv (12 rows)</a>
            <a href="../{SLUG}.md">Markdown twin (.md)</a>
          </div>
        </div>
      </div>
    </section>

    <section class="band band-dark" id="simulator">
      <div class="wrap">
        <h2>Interactive 3-node n8n change-review simulator</h2>
        <p class="section-intro">Test the exact JavaScript validation, series grouping, percentage threshold, and conflict-stop rules from <code>expired-domains-ops-pack_workflow.json</code> directly in your browser before importing into n8n.</p>
        <div class="sim-shell" data-ui>
          <div class="sim-controls">
            <div class="field">
              <label for="sim-preset">Observation dataset preset</label>
              <select id="sim-preset">
                <option value="sample12">Ungated 12-row CSV mirror (4 series)</option>
                <option value="demo3">Built-in Node 2 demo (demo-1: 100, 110, 82)</option>
                <option value="single">Single observation only (no prior row)</option>
                <option value="conflict">Duplicate-timestamp conflict (fail-stop test)</option>
                <option value="invalid">Invalid non-positive metric_value (guard test)</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-threshold">minimumPercent (%)</label>
              <input id="sim-threshold" type="number" min="0" max="500" step="1" value="10">
            </div>
            <div class="field">
              <label for="sim-drops">Direction filter</label>
              <select id="sim-drops">
                <option value="all">All material swings</option>
                <option value="drops">Price drops only</option>
              </select>
            </div>
            <div class="field">
              <label for="sim-cap">Budget cap USD (0 = off)</label>
              <input id="sim-cap" type="number" min="0" step="10" value="0">
            </div>
          </div>

          <div class="sim-bar">
            <span id="sim-summary">8 material changes across 4 series at 10%</span>
            <span style="color:#9CB2AA;">Full 400-row ZIP fixture: 266 flags across 134 series at 10%</span>
          </div>
          <div class="sim-error" id="sim-error" role="alert"></div>
          <div class="table-wrap">
            <table class="sim-table">
              <thead>
                <tr>
                  <th>id</th>
                  <th>entity_name</th>
                  <th>captured_at</th>
                  <th>previous</th>
                  <th>metric_value</th>
                  <th>change_percent</th>
                </tr>
              </thead>
              <tbody id="sim-rows"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="roi-workbench">
      <div class="wrap">
        <h2>Raw-grid ROI formula workbench</h2>
        <p class="section-intro">Mirrors the exact Excel and Google Sheets formulas inside <code>expired-domains-ops-pack_calculator.csv</code> (<code>C6 = C2*C4/60</code> and <code>C7 = C6*C3-C5</code>). Defaults load the Playbook worked example (600 records/mo, $65/hr, 1 min saved, $50/mo ops cost).</p>
        <div class="roi-layout">
          <div class="roi-inputs" data-ui>
            <div class="roi-presets">
              <button type="button" class="preset-btn" id="roi-preset-playbook">Playbook benchmark (600 rows)</button>
              <button type="button" class="preset-btn" id="roi-preset-defaults">Raw CSV defaults (400 rows, 0 min)</button>
            </div>
            <div class="roi-grid-inputs">
              <div class="roi-field">
                <label for="roi-c2">C2: monthly_records</label>
                <input id="roi-c2" type="number" min="0" step="50" value="600">
              </div>
              <div class="roi-field">
                <label for="roi-c3">C3: hourly_analyst_rate_usd ($)</label>
                <input id="roi-c3" type="number" min="0" step="5" value="65">
              </div>
              <div class="roi-field">
                <label for="roi-c4">C4: minutes_saved_per_record</label>
                <input id="roi-c4" type="number" min="0" step="0.5" value="1">
              </div>
              <div class="roi-field">
                <label for="roi-c5">C5: monthly_cost_usd ($)</label>
                <input id="roi-c5" type="number" min="0" step="10" value="50">
              </div>
            </div>
            <p class="roi-note">Formula mirror: C6 = =C2*C4/60 | C7 = =C6*C3-C5 | Payback = ($59 / C7) * 30 days</p>
          </div>
          <div class="roi-outputs" aria-live="polite">
            <div class="roi-stat">
              <div class="roi-stat-k">C6: Hours saved / month</div>
              <div class="roi-stat-v" id="roi-out-hours">10.0</div>
            </div>
            <div class="roi-stat">
              <div class="roi-stat-k">C7: Net monthly savings</div>
              <div class="roi-stat-v" id="roi-out-net">$600</div>
            </div>
            <div class="roi-stat">
              <div class="roi-stat-k">$59 pack payback</div>
              <div class="roi-stat-v" id="roi-out-payback">2.95 days</div>
            </div>
            <div class="roi-stat">
              <div class="roi-stat-k">Year-1 net after $59 pack</div>
              <div class="roi-stat-v" id="roi-out-yr1">$7,141</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band band-alt" id="zip-inspector">
      <div class="wrap">
        <h2>Inspect all 5 files inside the 6.00 KB ZIP</h2>
        <p class="section-intro">Exact verified contents from archive SHA-256 <code>{ZIP_SHA256[:16]}...</code> ({ZIP_BYTES:,} bytes). Review every artifact before checkout.</p>
        <div role="tablist" aria-label="ZIP artifact files" class="tab-bar">
          <button type="button" role="tab" class="tab-btn" id="tab-workflow" aria-selected="true" aria-controls="panel-workflow">workflow.json (2,726 B)</button>
          <button type="button" role="tab" class="tab-btn" id="tab-csv" aria-selected="false" aria-controls="panel-csv">sample_400.csv (12 of 400)</button>
          <button type="button" role="tab" class="tab-btn" id="tab-notion" aria-selected="false" aria-controls="panel-notion">NOTION_TEMPLATE.md (154 B)</button>
          <button type="button" role="tab" class="tab-btn" id="tab-roi" aria-selected="false" aria-controls="panel-roi">calculator.csv (477 B)</button>
          <button type="button" role="tab" class="tab-btn" id="tab-playbook" aria-selected="false" aria-controls="panel-playbook">PLAYBOOK.md (1,231 B)</button>
        </div>
        <div id="panel-workflow" role="tabpanel" aria-labelledby="tab-workflow" class="tab-panel active">
          <p class="tab-meta">3 core n8n nodes (Manual Trigger + two Code v2 nodes). Runs offline with zero credentials.</p>
          <pre class="code-block"><code>{html.escape(WORKFLOW_JSON_TEXT)}</code></pre>
        </div>
        <div id="panel-csv" role="tabpanel" aria-labelledby="tab-csv" class="tab-panel">
          <p class="tab-meta">First 12 rows (4 of 134 synthetic USD series) from <code>expired-domains-ops-pack_sample_400.csv</code> (39,361 bytes total). <a href="{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Download exact 12-row CSV</a>.</p>
          <pre class="code-block"><code>{html.escape(sample_csv_preview)}</code></pre>
        </div>
        <div id="panel-notion" role="tabpanel" aria-labelledby="tab-notion" class="tab-panel">
          <p class="tab-meta">Exact 154-byte workspace outline naming the three views to create in Notion.</p>
          <pre class="code-block"><code>{html.escape(NOTION_BLUEPRINT_TEXT)}</code></pre>
        </div>
        <div id="panel-roi" role="tabpanel" aria-labelledby="tab-roi" class="tab-panel">
          <p class="tab-meta">Exact 477-byte formula-enabled ROI spreadsheet CSV (A1:D7).</p>
          <pre class="code-block"><code>{html.escape(calc_csv_preview)}</code></pre>
        </div>
        <div id="panel-playbook" role="tabpanel" aria-labelledby="tab-playbook" class="tab-panel">
          <p class="tab-meta">Exact 1,231-byte 5-step quickstart and rollout checklist.</p>
          <pre class="code-block"><code>{html.escape(PLAYBOOK_TEXT)}</code></pre>
        </div>
      </div>
    </section>

    <section class="band" id="cost-comparison">
      <div class="wrap">
        <h2>Verified Dec 18, 2026 Year-1 cost comparison</h2>
        <p class="section-intro">Live pricing verified directly on Majestic and Moz Pro pricing pages on December 18, 2026. These SaaS tools sell hosted backlink databases; Expired Domains Ops Pack is an offline change-review workflow kit you own after one $59 payment.</p>
        <div class="table-wrap">
          <table class="comp-table">
            <thead>
              <tr>
                <th>Product / Plan</th>
                <th>Billing Basis</th>
                <th>Year-1 Spend</th>
                <th>Scope &amp; Verified Notes</th>
              </tr>
            </thead>
            <tbody>
              {''.join(competitor_rows)}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="band band-alt" id="faq">
      <div class="wrap">
        <h2>Frequently asked questions</h2>
        <div class="faq-grid">
          <div class="faq-item">
            <h3>What files are inside the $59 ZIP?</h3>
            <p>Five verified files totaling 6.00 KB: the 3-node n8n workflow JSON, 400-row 5-column synthetic CSV across 134 series, Notion 3-view Master Dashboard outline, formula-enabled ROI CSV, and 5-step setup playbook.</p>
          </div>
          <div class="faq-item">
            <h3>Do I need API keys or community n8n nodes?</h3>
            <p>No. Every node is built-in core n8n (Manual Trigger and Code v2). Import the JSON on n8n Cloud or self-hosted and run immediately with zero credentials or outbound requests.</p>
          </div>
          <div class="faq-item">
            <h3>Does the pack include live expired-domain lists?</h3>
            <p>No. The 400-row CSV is synthetic test data for schema and threshold validation. In production, swap Node 2 for your own drop-list CSV export or pair separately with a collector like the Expired Domains Scraper on Apify.</p>
          </div>
          <div class="faq-item">
            <h3>How are duplicate timestamps and currencies handled?</h3>
            <p>Series are keyed strictly by [id, currency] and sorted chronologically. Conflicting values at one timestamp throw an explicit error so corrupt exports never emit bad alerts.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="band">
      <div class="wrap">
        <div class="cta-close">
          <div>
            <h2>Own the offline expired-domain change-review kit</h2>
            <p>One-time $59 ZIP delivered instantly through Gumroad Merchant of Record (EU VAT handled at checkout). Zero recurring seats.</p>
          </div>
          <a class="btn-invert" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy on Gumroad ($59)</a>
        </div>
        <div style="margin-top:28px;" data-ie-capture="expired-domains-ops-pack"></div>
      </div>
    </section>
  </main>

  <footer class="site-foot">
    <div class="wrap foot-grid">
      <div>Published {TODAY} by Ben (benthepythondev) on Listingrail.</div>
      <div class="foot-links">
        <a href="/packs/">All Ops Packs</a>
        <a href="guide/">3-Node Setup Guide</a>
        <a href="../{SLUG}.md">Markdown Twin</a>
        <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Apify Collector (separate)</a>
        <a href="{GUMROAD_STOREFRONT}" target="_blank" rel="noopener">Gumroad Storefront</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script src="/api/public/capture/widget.js" defer></script>
  <script>
  (function () {{
    'use strict';

    // 1. Hero interactive Drop-Auction Bid-Tape threshold board
    var heroThresh = 10;
    var heroDropsOnly = false;
    var heroBtns = document.querySelectorAll('button[data-hero-thresh]');
    var heroDropsInput = document.getElementById('hero-drops-only');
    var heroRow2 = document.getElementById('hero-row-2');
    var heroRow3 = document.getElementById('hero-row-3');
    var heroBadge2 = document.getElementById('hero-badge-2');
    var heroBadge3 = document.getElementById('hero-badge-3');
    var heroSummary = document.getElementById('hero-tape-summary');

    function renderHeroTape() {{
      var riseFlag = !heroDropsOnly && 10.0 >= heroThresh;
      var dropFlag = 25.45 >= heroThresh;
      var count = (riseFlag ? 1 : 0) + (dropFlag ? 1 : 0);

      heroBadge2.textContent = riseFlag ? '+10.00% FLAG' : '+10.00% SKIP';
      heroBadge2.className = 'tape-badge ' + (riseFlag ? 'badge-rise' : 'badge-skip');
      heroRow2.className = 'tape-item ' + (riseFlag ? 'is-rise' : 'is-skip');

      heroBadge3.textContent = dropFlag ? '-25.45% FLAG' : '-25.45% SKIP';
      heroBadge3.className = 'tape-badge ' + (dropFlag ? 'badge-drop' : 'badge-skip');
      heroRow3.className = 'tape-item ' + (dropFlag ? 'is-drop' : 'is-skip');

      var modeSuffix = heroDropsOnly ? ' (drops only)' : '';
      heroSummary.textContent = count + ' of 2 moves flagged at ' + heroThresh + '% threshold' + modeSuffix;
    }}

    heroBtns.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        heroThresh = Number(btn.getAttribute('data-hero-thresh')) || 10;
        heroBtns.forEach(function (b) {{ b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); }});
        renderHeroTape();
      }});
    }});
    if (heroDropsInput) {{
      heroDropsInput.addEventListener('change', function () {{
        heroDropsOnly = !!heroDropsInput.checked;
        renderHeroTape();
      }});
    }}

    // 2. Live 3-node n8n simulator (exact Node 3 JS semantics)
    var SAMPLE_12 = {sample_json};
    var PRESETS = {{
      sample12: SAMPLE_12,
      demo3: [
        {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
        {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '110.00', currency: 'USD', captured_at: '2026-12-02T09:00:00Z' }},
        {{ id: 'demo-1', entity_name: 'Synthetic example', metric_value: '82.00', currency: 'USD', captured_at: '2026-12-03T09:00:00Z' }}
      ],
      single: [
        {{ id: 'expired-domains-ops-pack-0134', entity_name: 'Synthetic Agency Seo Ops Record 134', metric_value: '13400.00', currency: 'USD', captured_at: '2026-12-05T14:00:00Z' }}
      ],
      conflict: [
        {{ id: 'demo-conflict', entity_name: 'Conflicting auction snapshot', metric_value: '100.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }},
        {{ id: 'demo-conflict', entity_name: 'Conflicting auction snapshot', metric_value: '125.00', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
      ],
      invalid: [
        {{ id: 'demo-bad', entity_name: 'Zero price row', metric_value: '0', currency: 'USD', captured_at: '2026-12-01T09:00:00Z' }}
      ]
    }};

    var simPreset = document.getElementById('sim-preset');
    var simThreshold = document.getElementById('sim-threshold');
    var simDrops = document.getElementById('sim-drops');
    var simCap = document.getElementById('sim-cap');
    var simSummary = document.getElementById('sim-summary');
    var simError = document.getElementById('sim-error');
    var simRows = document.getElementById('sim-rows');

    function runSim() {{
      var rows = PRESETS[simPreset.value] || SAMPLE_12;
      var minPct = Number(simThreshold.value);
      if (!Number.isFinite(minPct) || minPct < 0) minPct = 10;
      var dropsOnly = simDrops.value === 'drops';
      var cap = Number(simCap.value);
      if (!Number.isFinite(cap) || cap < 0) cap = 0;

      simError.textContent = '';
      simError.classList.remove('visible');
      simRows.innerHTML = '';

      try {{
        var series = new Map();
        for (var i = 0; i < rows.length; i++) {{
          var row = rows[i];
          var val = Number(row.metric_value);
          var t = Date.parse(row.captured_at);
          if (!String(row.id || '').trim() || !row.currency || !Number.isFinite(t) || !Number.isFinite(val) || val <= 0) {{
            throw new Error('Check id, currency, captured_at and positive metric_value');
          }}
          var key = JSON.stringify([row.id, row.currency]);
          if (!series.has(key)) series.set(key, new Map());
          var pts = series.get(key);
          if (pts.has(t) && pts.get(t).value !== val) {{
            throw new Error('Conflicting observations at one time');
          }}
          pts.set(t, {{ value: val, row: row }});
        }}
        var flagged = [];
        series.forEach(function (pts) {{
          var sorted = Array.from(pts.entries()).sort(function (a, b) {{ return a[0] - b[0]; }});
          for (var j = 1; j < sorted.length; j++) {{
            var prev = sorted[j - 1][1].value;
            var cur = sorted[j][1].value;
            var r = sorted[j][1].row;
            var chg = 100 * (cur - prev) / prev;
            var keep = Math.abs(chg) >= minPct;
            if (keep && dropsOnly && chg >= 0) keep = false;
            if (keep && cap > 0 && cur > cap) keep = false;
            if (keep) {{
              flagged.push({{
                id: r.id,
                entity_name: r.entity_name,
                captured_at: r.captured_at,
                previous: prev,
                metric_value: cur,
                change_percent: +chg.toFixed(2)
              }});
            }}
          }}
        }});

        simSummary.textContent = flagged.length + ' material changes across ' + series.size + ' series at ' + minPct + '%';
        flagged.forEach(function (item) {{
          var tr = document.createElement('tr');
          var sign = item.change_percent > 0 ? '+' : '';
          var cls = item.change_percent >= 0 ? 'delta-pos' : 'delta-neg';
          tr.innerHTML =
            '<td>' + item.id + '</td>' +
            '<td>' + item.entity_name + '</td>' +
            '<td>' + item.captured_at + '</td>' +
            '<td>$' + item.previous.toFixed(2) + '</td>' +
            '<td>$' + item.metric_value.toFixed(2) + '</td>' +
            '<td class="' + cls + '">' + sign + item.change_percent.toFixed(2) + '%</td>';
          simRows.appendChild(tr);
        }});
      }} catch (err) {{
        simSummary.textContent = 'Run stopped by validation guard';
        simError.textContent = 'Error: ' + err.message;
        simError.classList.add('visible');
      }}
    }}

    [simPreset, simThreshold, simDrops, simCap].forEach(function (el) {{
      el.addEventListener('input', runSim);
      el.addEventListener('change', runSim);
    }});
    runSim();

    // 3. Raw-grid ROI formula workbench
    var c2 = document.getElementById('roi-c2');
    var c3 = document.getElementById('roi-c3');
    var c4 = document.getElementById('roi-c4');
    var c5 = document.getElementById('roi-c5');
    var outH = document.getElementById('roi-out-hours');
    var outNet = document.getElementById('roi-out-net');
    var outPay = document.getElementById('roi-out-payback');
    var outYr1 = document.getElementById('roi-out-yr1');

    function fmtUsd(v) {{
      var neg = v < 0;
      var abs = Math.abs(Math.round(v)).toLocaleString('en-US');
      return (neg ? '-$' : '$') + abs;
    }}

    function calcRoi() {{
      var recs = Math.max(0, Number(c2.value) || 0);
      var rate = Math.max(0, Number(c3.value) || 0);
      var mins = Math.max(0, Number(c4.value) || 0);
      var cost = Math.max(0, Number(c5.value) || 0);
      var hours = recs * mins / 60;
      var net = hours * rate - cost;
      var yr1 = net * 12 - {PRICE_USD};
      outH.textContent = hours.toFixed(1);
      outNet.textContent = fmtUsd(net);
      outPay.textContent = net > 0 ? (({PRICE_USD} / net) * 30).toFixed(2) + ' days' : 'N/A';
      outYr1.textContent = fmtUsd(yr1);
    }}

    [c2, c3, c4, c5].forEach(function (el) {{
      el.addEventListener('input', calcRoi);
    }});
    document.getElementById('roi-preset-playbook').addEventListener('click', function () {{
      c2.value = '600'; c3.value = '65'; c4.value = '1'; c5.value = '50'; calcRoi();
    }});
    document.getElementById('roi-preset-defaults').addEventListener('click', function () {{
      c2.value = '400'; c3.value = '65'; c4.value = '0'; c5.value = '0'; calcRoi();
    }});
    calcRoi();

    // 4. ZIP Artifact Inspector tabs
    var tabs = document.querySelectorAll('[role="tab"]');
    tabs.forEach(function (tab) {{
      tab.addEventListener('click', function () {{
        tabs.forEach(function (t) {{
          t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
          var panel = document.getElementById(t.getAttribute('aria-controls'));
          if (panel) panel.classList.toggle('active', t === tab);
        }});
      }});
    }});
  }})();
  </script>
</body>
</html>
"""


def build_guide_html() -> str:
    """Build the owned-domain Pinterest Article Rich Pin setup guide page."""
    pin2 = PIN_SPECS[1]
    save_href = _pin_save_url(pin2)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node Offline n8n Setup Guide | Expired Domains Ops Pack</title>
  <meta name="description" content="Step-by-step setup guide to import the Expired Domains Ops Pack 3-node n8n workflow, verify +10% and -25.45% flags offline, and wire Notion views.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="pinterest-rich-pin" content="true">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="3-Node Offline n8n Setup Guide for Expired Domains Ops Pack">
  <meta property="og:description" content="Import expired-domains-ops-pack_workflow.json, run offline with zero credentials, validate 400 synthetic CSV rows, and configure Notion Table, Pipeline, and Alerts views.">
  <meta property="og:image" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:secure_url" content="{CANONICAL}{pin2['stem']}.png">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Agency SEO &amp; Domain Ops">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node Offline n8n Setup Guide | Expired Domains Ops Pack">
  <meta name="twitter:description" content="Verify expired-domain price changes (+10% and -25.45%) offline in n8n with zero API keys.">
  <meta name="twitter:image" content="{CANONICAL}{pin2['stem']}.png">

  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <script type="application/ld+json">
{_article_jsonld()}
  </script>
  <style>
    :root {{
      --ground: #F5F6F2;
      --surface: #FFFFFF;
      --surface-alt: #ECEFE8;
      --ink: #101715;
      --ink-muted: #41504B;
      --accent: #0B5D4B;
      --accent-hover: #084739;
      --border: #D4DCD6;
      --max: 980px;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--ground); color: var(--ink);
      font-family: 'IBM Plex Sans', system-ui, sans-serif; font-size: 16px; line-height: 1.6;
    }}
    a {{ color: var(--accent); }}
    .wrap {{ max-width: var(--max); margin: 0 auto; padding: 0 24px; }}
    header.nav {{ border-bottom: 2px solid var(--ink); background: var(--ground); }}
    .nav-inner {{ display: flex; justify-content: space-between; align-items: center; gap: 12px 16px; min-height: 64px; flex-wrap: wrap; padding: 14px 0; }}
    .brand {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; color: var(--ink); text-decoration: none; }}
    .nav-links {{ display: flex; gap: 14px 18px; align-items: center; flex-wrap: wrap; }}
    .nav-links a {{ text-decoration: none; font-weight: 500; color: var(--ink); }}
    .nav-links a.btn {{ color: #FFFFFF; }}
    .nav-links a.btn:hover {{ color: #FFFFFF; }}
    .btn {{
      display: inline-flex; align-items: center; min-height: 44px; padding: 0 18px;
      background: var(--accent); color: #FFFFFF; text-decoration: none; font-weight: 600; border-radius: 4px;
    }}
    .btn:hover {{ background: var(--accent-hover); color: #FFFFFF; }}
    main {{ padding: 48px 0 64px; }}
    .guide-hero {{ display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr); gap: 36px; align-items: start; margin-bottom: 44px; }}
    h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: clamp(2rem, 3.8vw, 3rem); line-height: 1.06; letter-spacing: -0.03em; margin: 0 0 16px; }}
    h2 {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.55rem; margin: 36px 0 12px; }}
    .meta {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.86rem; color: var(--ink-muted); margin-bottom: 18px; }}
    .poster-box {{ background: var(--surface); border: 1px solid var(--border); padding: 14px; }}
    .poster-box img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; }}
    .poster-actions {{ display: flex; justify-content: space-between; gap: 10px; margin-top: 12px; flex-wrap: wrap; font-size: 0.88rem; }}
    .step-list {{ display: flex; flex-direction: column; gap: 18px; }}
    .step-card {{ background: var(--surface); border-left: 5px solid var(--accent); padding: 22px 24px; }}
    .step-card h3 {{ font-family: 'Space Grotesk', sans-serif; margin: 0 0 8px; font-size: 1.15rem; }}
    pre {{ background: #101715; color: #DDF0E9; padding: 16px; overflow-x: auto; font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; line-height: 1.5; }}
    footer {{ border-top: 1px solid var(--border); padding: 28px 0 48px; color: var(--ink-muted); font-size: 0.92rem; }}
    @media (max-width: 780px) {{
      .guide-hero {{ grid-template-columns: 1fr; }}
      .wrap {{ padding: 0 16px; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="../">Expired Domains Ops Pack</a>
      <nav class="nav-links">
        <a href="../">Product Overview</a>
        <a href="../{SAMPLE_FILENAME}" download="{SAMPLE_FILENAME}">Sample CSV</a>
        <a class="btn" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy Pack ($59)</a>
      </nav>
    </div>
  </header>

  <main class="wrap">
    <article>
      <div class="guide-hero">
        <div>
          <div class="meta">Published {TODAY} | Author: Ben (benthepythondev) | Agency SEO &amp; Domain Ops</div>
          <h1>3-node n8n expired-domain guide</h1>
          <p>This guide walks through importing <code>expired-domains-ops-pack_workflow.json</code> into n8n Cloud or self-hosted n8n, verifying the deterministic +10.00% and -25.45% flags offline with zero API keys, testing the 400-row synthetic CSV fixture, and replacing Node 2 with your own expired-domain auction or drop-list CSV export.</p>
          <p style="margin-top:20px;">
            <a class="btn" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get the Complete 5-File ZIP ($59)</a>
          </p>
        </div>
        <aside class="poster-box">
          <img src="../{pin2['stem']}.webp" alt="{html.escape(pin2['alt'])}" width="1000" height="1500">
          <div class="poster-actions">
            <a href="{html.escape(save_href)}" target="_blank" rel="noopener">Save Pin to Pinterest</a>
            <a href="../{pin2['stem']}.png" target="_blank" rel="noopener">1400x2100 PNG</a>
          </div>
        </aside>
      </div>

      <h2>Five-step verified rollout</h2>
      <div class="step-list">
        <div class="step-card">
          <h3>Step 1: Import the 3-node workflow JSON</h3>
          <p>Unzip the 6.00 KB Gumroad archive and import <code>expired-domains-ops-pack_workflow.json</code> into a fresh n8n workflow. All three nodes (<code>Run example</code>, <code>Sample observations</code>, and <code>Flag material changes</code>) use core n8n nodes only.</p>
        </div>
        <div class="step-card">
          <h3>Step 2: Run offline without credentials</h3>
          <p>Click <strong>Test workflow</strong> on <code>Run example</code>. Node 2 emits three synthetic USD observations (<code>100</code>, <code>110</code>, <code>82</code>). Node 3 outputs exactly two flagged changes: <code>+10.00%</code> and <code>-25.45%</code>. Zero external network requests occur.</p>
        </div>
        <div class="step-card">
          <h3>Step 3: Validate the 5-column CSV schema on 400 synthetic rows</h3>
          <p>Swap Node 2 for n8n's Read Binary File + Extract from File (CSV) nodes pointed at <code>expired-domains-ops-pack_sample_400.csv</code>. Every row must supply <code>id</code>, <code>entity_name</code>, positive numeric <code>metric_value</code>, <code>currency</code>, and ISO <code>captured_at</code>. At <code>minimumPercent = 10</code>, the 400-row fixture produces 266 flags across 134 series.</p>
        </div>
        <div class="step-card">
          <h3>Step 4: Rely on the strict unit and conflict guards</h3>
          <p>Node 3 keys every series by <code>JSON.stringify([row.id, row.currency])</code> and sorts chronologically by timestamp. A single observation has no prior comparison. Two different values at the exact same timestamp throw <code>Conflicting observations at one time</code> so corrupt exports halt before alerting.</p>
        </div>
        <div class="step-card">
          <h3>Step 5: Model team payback and configure Notion views</h3>
          <p>Open <code>expired-domains-ops-pack_calculator.csv</code> with formula evaluation enabled (<code>C6 = =C2*C4/60</code>, <code>C7 = =C6*C3-C5</code>). Create the three views outlined in <code>NOTION_TEMPLATE.md</code> (Table, Pipeline, Alerts) and connect your own auction or drop-list CSV exports.</p>
        </div>
      </div>

      <h2>Exact 5-column CSV contract</h2>
      <pre><code>id,entity_name,metric_value,currency,captured_at
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,100.00,USD,2026-12-01T09:15:00Z
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,110.00,USD,2026-12-01T09:30:00Z
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,82.00,USD,2026-12-01T09:45:00Z</code></pre>

      <h2>What is not included</h2>
      <p>The ZIP contains synthetic test rows only and no live scraping credentials, WHOIS tokens, or registrar data licenses. If you want an automated source collector for ExpiredDomains.net, evaluate the separate <a href="{APIFY_ACTOR_URL}" target="_blank" rel="noopener">Expired Domains Scraper on Apify</a> and feed its CSV export into Node 2.</p>
    </article>
  </main>

  <footer>
    <div class="wrap">
      <a href="../">Back to Expired Domains Ops Pack</a> | <a href="/packs/">All Ops Packs</a> | <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy on Gumroad ($59)</a>
    </div>
  </footer>
  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    rows = "\n".join(
        f"| {c['tool']} | {c['billing']} | {c['year1']} |" for c in COMPETITORS
    )
    return f"""# Expired Domains Ops Pack ($59 One-Time)

> Owned-domain Pinterest Product & Article Rich Pin landing page, 2:3 visual search catalog, ungated 12-row sample CSV, and live 3-node n8n change-review simulator for the **Expired Domains Ops Pack** ($59 one-time ZIP on Gumroad).

- Canonical Product Rich Pin URL: {CANONICAL}
- Canonical Setup Guide (Article Rich Pin): {GUIDE_CANONICAL}
- Ungated 12-row Sample CSV: {SAMPLE_URL}
- Gumroad Checkout ($59 one-time, EU VAT handled by Gumroad MoR): {GUMROAD_URL}
- Related Live Apify Collector (separate product): {APIFY_ACTOR_URL}
- Pinterest Catalog Feeds:
  - CSV: {CANONICAL}pinterest-catalog.csv
  - RSS/XML: {CANONICAL}catalog.xml
  - JSON Manifest: {CANONICAL}pinterest-catalog.json

## Verified ZIP Contents ({ZIP_SIZE}, 5 Files, SHA-256 {ZIP_SHA256[:16]}...)

1. `expired-domains-ops-pack_workflow.json` (2,726 bytes): 3 connected core n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, `[id, currency]` series key, and same-timestamp conflict fail-stop.
2. `expired-domains-ops-pack_sample_400.csv` (39,361 bytes): 400 synthetic observations across 5 columns (`id, entity_name, metric_value, currency, captured_at`) and 134 series (266 material flags at 10%).
3. `NOTION_TEMPLATE.md` (154 bytes): Master Dashboard outline naming `Table`, `Pipeline`, and `Alerts` views.
4. `expired-domains-ops-pack_calculator.csv` (477 bytes): Editable capacity and monthly savings spreadsheet (`C6 = C2*C4/60`, `C7 = C6*C3-C5`; Playbook example 600 records/mo, $65/hr, 1 min/row, $50/mo cost -> 10.0 hrs/mo, $600 net/mo, 2.95-day payback, $7,141 Year-1 net).
5. `PLAYBOOK.md` (1,231 bytes): 5-step quickstart with expected +10.00% and -25.45% sample output and rollout notes.

## Explicit Limits

- All 400 sample rows are synthetic schema test records, not live expired-domain listings or registrar drop feeds.
- No live domain scraping, WHOIS API keys, proxy credentials, or third-party data licenses are included in the ZIP.
- `NOTION_TEMPLATE.md` is a lightweight 3-view workspace outline, not a hosted Notion template share link.
- Independent workflow kit created with AI tools and verified in code; not affiliated with GoDaddy, ExpiredDomains.net, Ahrefs, Moz, or Majestic.

## Verified Dec 18, 2026 Year-1 Cost Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
{rows}
"""


def build_catalog_files(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    """Write pinterest-catalog.csv, catalog.xml (RSS 2.0), and pinterest-catalog.json."""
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
                    "product_type": "Digital Workflow Kits > Agency SEO & Domain Ops",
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
        "apifyActorUrl": APIFY_ACTOR_URL,
        "generatedDate": TODAY,
        "zipSize": ZIP_SIZE,
        "zipBytes": ZIP_BYTES,
        "zipSha256": ZIP_SHA256,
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
