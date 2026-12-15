#!/usr/bin/env python3
"""Build, verify, and syndicate Pinterest Rich Pins & 2:3 Visual Search Catalog for SaaS Onboarding & Billing Ops Pack.

Target product (live Gumroad storefront verified 2026-12-15):
  Name:        SaaS Onboarding & Billing Ops Pack
  Gumroad ID:  7ulwvZyREkiKaJZPURVBHg==
  Live URL:    https://benthepythondev.gumroad.com/l/iaftw
  Price:       $89 one-time (8900 cents)
  ZIP size:    6.06 KB

Generates under saas-onboarding-billing-ops-pack/:
  index.html                     Product Rich Pin landing page (Open Graph Product + Schema.org Product/SoftwareApplication)
  guide/index.html               Article Rich Pin technical walkthrough (Open Graph Article + Schema.org Article)
  styles.css                     Ledger-inspired editorial stylesheet (zero AI-slop tells)
  app.js                         First-party gclid/utm capture, live ROI calculator + CSV export, sample CSV/JSON inspector
  pins/pin-01-overview-2x3.png   1400x2100 (2:3) Product Overview Pin
  pins/pin-02-n8n-pipeline-2x3.png  1400x2100 (2:3) 3-Node n8n Pipeline Architecture Pin
  pins/pin-03-schema-notion-2x3.png 1400x2100 (2:3) 450-Row CSV Schema & Notion Workspace Pin
  pins/pin-04-roi-benchmark-2x3.png 1400x2100 (2:3) One-Time $89 vs Recurring SaaS Cost Pin
  og-1200x630.png                1200x630 landscape social fallback preview
  catalog.xml                    Pinterest Catalog RSS 2.0 / Google Merchant XML feed
  pinterest-catalog.json         Machine-readable Visual Catalog & Pinterest API v5 syndication manifest
  llms.txt                       AI/agent discovery manifest
  sitemap.xml                    XML sitemap with Google Image sitemap extensions

Usage:
  python3 scripts/build_saas_onboarding_pinterest_catalog.py --dry-run
  python3 scripts/build_saas_onboarding_pinterest_catalog.py --render
  python3 scripts/build_saas_onboarding_pinterest_catalog.py --verify
  python3 scripts/build_saas_onboarding_pinterest_catalog.py --syndicate --dry-run
  python3 scripts/build_saas_onboarding_pinterest_catalog.py --syndicate --execute
"""
from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from PIL import Image  # type: ignore
except ImportError:  # pragma: no cover - stdlib + ImageMagick fallback
    Image = None

REPO_ROOT = Path(__file__).resolve().parent.parent
SLUG = "saas-onboarding-billing-ops-pack"
OUT_DIR = REPO_ROOT / SLUG
PINS_DIR = OUT_DIR / "pins"
GUIDE_DIR = OUT_DIR / "guide"

PUBLIC_ORIGIN = "https://benthepythondev00.github.io"
PUBLIC_BASE = f"{PUBLIC_ORIGIN}/{SLUG}"
STOREFRONT_DOMAIN = "https://benthepythondev.gumroad.com"
GUMROAD_PRODUCT_ID = "7ulwvZyREkiKaJZPURVBHg=="
GUMROAD_PERMALINK = "iaftw"
GUMROAD_URL = f"{STOREFRONT_DOMAIN}/l/{GUMROAD_PERMALINK}"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-15"
PUBLISHED_ISO = "2026-12-15T00:00:00Z"

PRODUCT_NAME = "SaaS Onboarding & Billing Ops Pack"
PRICE_USD = 89
PRICE_STR = "89.00"
ZIP_SIZE = "6.06 KB"
CSV_ROWS = 450
WORKFLOW_NODES = 3

PIN_WIDTH = 1400
PIN_HEIGHT = 2100
OG_WIDTH = 1200
OG_HEIGHT = 630
DHASH_MIN_DISTANCE = 10
MAX_PINS_PER_ACCOUNT_PER_DAY = 3  # Standing social distribution cap

PINTEREST_TOKEN_FILE = Path.home() / ".secrets" / "pinterest-token.txt"
GUMROAD_TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"

# Existing cover dHashes across factory_bundles to guarantee zero near-duplicates.
KNOWN_REGISTRY_DHASHES: dict[str, str] = {
    "bundle-saas-onboarding-billing-ops-pack-hero": "bc837d8cc988554f",
    "bundle-saas-onboarding-billing-ops-pack-preview": "c8888859791892b6",
    "bundle-saas-churn-renewal-ops-pack-hero": "49498c45051d195a",
    "bundle-saas-churn-renewal-ops-pack-preview": "c288d89098249050",
    "bundle-cold-outbound-deliverability-icp-pack-hero": "ea6a96c2d2c6a0ea",
    "bundle-b2b-lead-enrichment-ops-pack-hero": "494994d7d1912121",
    "bundle-agency-client-reporting-pack-hero": "3d31001113714575",
}

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "iaftw-pin-01-overview",
        "filename": "pin-01-overview-2x3.png",
        "board": "SaaS Operations & Billing Templates",
        "title": "SaaS Onboarding & Billing Ops Pack — 5-File n8n, CSV & Notion Kit ($89)",
        "description": (
            "Automate B2B SaaS account onboarding and billing reconciliation with a one-time $89 kit: "
            "3-node n8n workflow JSON, 450-row structured CSV dataset, Notion workspace blueprint, "
            "ROI spreadsheet calculator, and setup playbook. Instant 6.06 KB ZIP download on Gumroad."
        ),
        "alt": (
            "Vertical 2:3 overview sheet for SaaS Onboarding & Billing Ops Pack showing the 5 included files, "
            "3-node n8n automation flow, 450-row CSV dataset, Notion views, and $89 one-time Gumroad price"
        ),
        "utm_content": "pin_01_overview",
        "rich_pin_type": "product",
        "destination_page": f"{PUBLIC_BASE}/",
    },
    {
        "id": "iaftw-pin-02-n8n-pipeline",
        "filename": "pin-02-n8n-pipeline-2x3.png",
        "board": "n8n Workflow Automation Blueprints",
        "title": "3-Node n8n SaaS Billing Sync Pipeline — Schedule Trigger to Google Sheets",
        "description": (
            "Importable 3-node n8n workflow for B2B SaaS onboarding and billing ops: Schedule Trigger "
            "pulls billing telemetry via HTTP Request and upserts clean rows (id, entity_name, metric_value, "
            "currency, captured_at) into Google Sheets without monthly iPaaS markups."
        ),
        "alt": (
            "Vertical 2:3 dark blueprint diagram showing the 3-node n8n billing pipeline: Schedule Trigger, "
            "HTTP Request Fetch Data, and Google Sheets Upsert with 5 mapped schema fields"
        ),
        "utm_content": "pin_02_n8n_pipeline",
        "rich_pin_type": "article",
        "destination_page": f"{PUBLIC_BASE}/guide/",
    },
    {
        "id": "iaftw-pin-03-schema-notion",
        "filename": "pin-03-schema-notion-2x3.png",
        "board": "Notion Ops Dashboards & CSV Schemas",
        "title": "450-Row SaaS Billing CSV Schema & Notion Onboarding Workspace Blueprint",
        "description": (
            "Test your SaaS onboarding and billing pipeline before connecting production credentials. "
            "Includes 450 structured CSV rows plus a Notion Markdown blueprint with onboarding queue, "
            "billing reconciliation ledger, and renewal alert views."
        ),
        "alt": (
            "Vertical 2:3 visual preview of the 450-row SaaS billing CSV ledger table and three Notion "
            "workspace views for onboarding queue, billing ledger, and operational alerts"
        ),
        "utm_content": "pin_03_schema_notion",
        "rich_pin_type": "product",
        "destination_page": f"{PUBLIC_BASE}/",
    },
    {
        "id": "iaftw-pin-04-roi-benchmark",
        "filename": "pin-04-roi-benchmark-2x3.png",
        "board": "B2B RevOps Tools & Cost Calculators",
        "title": "SaaS Billing Ops Cost Comparison — $89 One-Time Kit vs Monthly Seats",
        "description": (
            "Compare owning a self-hosted n8n + Notion + CSV onboarding and billing ops stack ($89 once) "
            "against recurring analytics and billing ops add-ons ($684 to $7,188/year). Includes an "
            "editable ROI calculator CSV and 3-step rollout playbook."
        ),
        "alt": (
            "Vertical 2:3 cost comparison graphic contrasting the $89 one-time SaaS Onboarding & Billing "
            "Ops Pack with recurring annual SaaS billing and analytics seat costs plus 3-step rollout"
        ),
        "utm_content": "pin_04_roi_benchmark",
        "rich_pin_type": "product",
        "destination_page": f"{PUBLIC_BASE}/",
    },
]

SAMPLE_CSV_ROWS: list[dict[str, str]] = [
    {"id": "OB-1041", "entity_name": "Northstar Cloud Analytics", "metric_value": "1490.00", "currency": "USD", "captured_at": "2026-12-01T08:00:00Z", "stage": "Reconciled"},
    {"id": "OB-1042", "entity_name": "Kestrel Logistics Software", "metric_value": "2850.00", "currency": "USD", "captured_at": "2026-12-02T08:00:00Z", "stage": "Provisioning"},
    {"id": "OB-1043", "entity_name": "Rheinwerk Data GmbH", "metric_value": "1180.00", "currency": "EUR", "captured_at": "2026-12-03T08:00:00Z", "stage": "Invoice Check"},
    {"id": "OB-1044", "entity_name": "Bramwell FinOps Ltd", "metric_value": "940.00", "currency": "GBP", "captured_at": "2026-12-04T08:00:00Z", "stage": "Reconciled"},
    {"id": "OB-1045", "entity_name": "Helios Telemetry Inc", "metric_value": "3400.00", "currency": "USD", "captured_at": "2026-12-05T08:00:00Z", "stage": "Reconciled"},
    {"id": "OB-1046", "entity_name": "AlpenGrid Systems AG", "metric_value": "2150.00", "currency": "EUR", "captured_at": "2026-12-06T08:00:00Z", "stage": "Provisioning"},
    {"id": "OB-1047", "entity_name": "Cinder Robotics Corp", "metric_value": "4200.00", "currency": "USD", "captured_at": "2026-12-07T08:00:00Z", "stage": "Invoice Check"},
    {"id": "OB-1048", "entity_name": "Thames Harbor Payroll", "metric_value": "1620.00", "currency": "GBP", "captured_at": "2026-12-08T08:00:00Z", "stage": "Reconciled"},
]

WORKFLOW_JSON_PREVIEW = json.dumps(
    {
        "name": "SaaS Onboarding & Billing Ops Sync",
        "nodes": [
            {
                "id": "node-1",
                "name": "Schedule Trigger",
                "type": "n8n-nodes-base.scheduleTrigger",
                "position": [220, 300],
                "parameters": {"rule": {"interval": [{"field": "hours", "hoursInterval": 6}]}},
            },
            {
                "id": "node-2",
                "name": "Fetch Data",
                "type": "n8n-nodes-base.httpRequest",
                "position": [500, 300],
                "parameters": {
                    "method": "GET",
                    "url": "={{$env.BILLING_METRICS_ENDPOINT}}",
                    "options": {"response": {"response": {"responseFormat": "json"}}},
                },
            },
            {
                "id": "node-3",
                "name": "Upsert Sheet",
                "type": "n8n-nodes-base.googleSheets",
                "position": [780, 300],
                "parameters": {
                    "operation": "appendOrUpdate",
                    "matchingColumns": ["id"],
                    "columns": {
                        "mappingMode": "defineBelow",
                        "value": {
                            "id": "={{$json.id}}",
                            "entity_name": "={{$json.entity_name}}",
                            "metric_value": "={{$json.metric_value}}",
                            "currency": "={{$json.currency}}",
                            "captured_at": "={{$json.captured_at}}",
                        },
                    },
                },
            },
        ],
        "connections": {
            "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
            "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
        },
    },
    indent=2,
)


def find_chrome() -> str:
    for candidate in (
        os.environ.get("PW_CHROME", ""),
        "/opt/google/chrome/chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        if candidate and Path(candidate).is_file():
            return candidate
    found = shutil.which("chromium") or shutil.which("google-chrome")
    if found:
        return found
    raise FileNotFoundError("No Chromium/Chrome binary found for rendering PNG assets")


def read_png_dimensions(image_path: Path) -> tuple[int, int]:
    """Read (width, height) from PNG IHDR header with zero external dependencies."""
    header = image_path.read_bytes()[:24]
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"Not a valid PNG file: {image_path}")
    width, height = struct.unpack(">II", header[16:24])
    return int(width), int(height)


def compute_dhash(image_path: Path) -> str:
    """Compute 64-bit difference hash (dHash) matching the repo's cover registry standard."""
    if Image is not None:
        with Image.open(image_path) as img:
            gray = img.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
            pixels = list(gray.getdata())
    else:
        raw = subprocess.check_output(
            ["convert", str(image_path), "-colorspace", "Gray", "-resize", "9x8!", "-depth", "8", "gray:-"],
            timeout=20,
        )
        if len(raw) != 72:
            raise RuntimeError(f"Unexpected gray buffer length {len(raw)} for {image_path}")
        pixels = list(raw)
    bits = 0
    for row in range(8):
        offset = row * 9
        for col in range(8):
            bits = (bits << 1) | (1 if pixels[offset + col] < pixels[offset + col + 1] else 0)
    return f"{bits:016x}"


def hamming_distance(hex_a: str, hex_b: str) -> int:
    return (int(hex_a, 16) ^ int(hex_b, 16)).bit_count()


def render_html_to_png(html_doc: str, out_path: Path, width: int, height: int) -> None:
    chrome = find_chrome()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        html_file = Path(tmp) / "render.html"
        html_file.write_text(html_doc, encoding="utf-8")
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=6000",
            f"--screenshot={out_path}",
            html_file.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not out_path.is_file():
            raise RuntimeError(f"Chrome render failed for {out_path}: {res.stderr[:400]}")

    # Enforce exact target dimensions & crisp RGB PNG
    cur_w, cur_h = read_png_dimensions(out_path)
    if Image is not None:
        with Image.open(out_path) as im:
            if (cur_w, cur_h) != (width, height):
                im = im.crop((0, 0, width, height)) if (cur_w >= width and cur_h >= height) else im.resize((width, height), Image.Resampling.LANCZOS)
            im.convert("RGB").save(out_path, format="PNG", optimize=True)
    elif shutil.which("convert"):
        args = ["convert", str(out_path)]
        if (cur_w, cur_h) != (width, height):
            args.extend(["-crop", f"{width}x{height}+0+0", "+repage"])
        args.extend(["-alpha", "off", "-strip", f"PNG24:{out_path}"])
        subprocess.run(args, check=True, timeout=30)


def attributed_gumroad_url(utm_medium: str = "rich_pin", utm_content: str = "primary_cta") -> str:
    params = urllib.parse.urlencode(
        {
            "utm_source": "pinterest",
            "utm_medium": utm_medium,
            "utm_campaign": "saas_onboarding_billing_ops_pack",
            "utm_content": utm_content,
        }
    )
    return f"{GUMROAD_URL}?{params}"


def pinterest_save_url(pin: dict[str, Any]) -> str:
    pin_image = f"{PUBLIC_BASE}/pins/{pin['filename']}"
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {
            "url": pin["destination_page"],
            "media": pin_image,
            "description": f"{pin['title']} — {pin['description']}",
        }
    )


def _pin_fonts_head() -> str:
    return """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Instrument+Sans:wght@500;600;700&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet">"""


def build_pin_01_html() -> str:
    """Pin 01 (1400x2100): Light Architectural Ledger Overview Pin."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_fonts_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F4F6F9; color: #0F172A;
    font-family: 'Instrument Sans', system-ui, sans-serif;
    padding: 96px 88px 88px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .top-bar {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 32px; border-bottom: 3px solid #0F172A;
  }}
  .brand {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 32px;
    letter-spacing: -0.02em; color: #0F172A;
  }}
  .price-flag {{
    background: #0F6E56; color: #FFFFFF; padding: 14px 28px;
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 30px;
    letter-spacing: -0.01em;
  }}
  .hero {{ margin-top: 48px; }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
    font-size: 92px; line-height: 1.02; letter-spacing: -0.035em;
    color: #0F172A; max-width: 1180px;
  }}
  .lead {{
    margin-top: 30px; font-size: 36px; line-height: 1.38; color: #334155;
    max-width: 1120px; font-weight: 500;
  }}
  .flow-band {{
    margin-top: 52px; background: #101826; color: #F8FAFC;
    padding: 44px 48px;
  }}
  .flow-title {{
    font-size: 24px; font-weight: 600; color: #86D9C0; margin-bottom: 28px;
  }}
  .nodes {{
    display: grid; grid-template-columns: 1fr 48px 1fr 48px 1fr; align-items: center;
  }}
  .node {{
    background: #1B263B; padding: 28px 26px; border-top: 4px solid #10B981;
  }}
  .node-step {{
    font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #86D9C0; margin-bottom: 10px;
  }}
  .node-name {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 32px; font-weight: 700; color: #FFFFFF;
  }}
  .node-sub {{
    margin-top: 8px; font-size: 22px; color: #CBD5E1;
  }}
  .arrow {{
    text-align: center; font-size: 36px; font-weight: 700; color: #86D9C0;
  }}
  .manifest {{
    margin-top: 44px; background: #FFFFFF; padding: 44px 48px;
    border: 2px solid #D5DCE6;
  }}
  .manifest-h {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 34px; font-weight: 800;
    margin-bottom: 28px; color: #0F172A;
  }}
  .file-row {{
    display: grid; grid-template-columns: 1.25fr 1fr; gap: 24px;
    padding: 22px 0; border-top: 1px solid #E2E8F0; align-items: baseline;
  }}
  .file-row:first-of-type {{ border-top: 2px solid #0F172A; }}
  .fname {{
    font-family: 'IBM Plex Mono', monospace; font-size: 25px; font-weight: 600; color: #0F172A;
  }}
  .fdesc {{
    font-size: 25px; color: #334155; font-weight: 500;
  }}
  .footer {{
    margin-top: 44px; background: #0F6E56; color: #FFFFFF;
    padding: 40px 48px; display: flex; justify-content: space-between; align-items: center;
  }}
  .footer-left {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 36px; font-weight: 800;
    letter-spacing: -0.02em;
  }}
  .footer-sub {{
    font-size: 24px; color: #D1FAE5; margin-top: 6px; font-weight: 500;
  }}
  .footer-url {{
    font-family: 'IBM Plex Mono', monospace; font-size: 26px; font-weight: 600;
    background: #0A4F3E; padding: 18px 28px; color: #FFFFFF;
  }}
</style>
</head>
<body>
  <div>
    <div class="top-bar">
      <div class="brand">SaaS Billing &amp; Onboarding Kit</div>
      <div class="price-flag">$89 ONE-TIME</div>
    </div>
    <div class="hero">
      <h1>SaaS Onboarding &amp; Billing Ops Pack</h1>
      <p class="lead">Own your n8n workflow, 450-row billing CSV schema, Notion workspace blueprint, and ROI calculator in one 6.06 KB ZIP.</p>
    </div>
    <div class="flow-band">
      <div class="flow-title">Included 3-node n8n automation pipeline</div>
      <div class="nodes">
        <div class="node">
          <div class="node-step">01 · scheduleTrigger</div>
          <div class="node-name">Schedule Trigger</div>
          <div class="node-sub">Recurring ops cadence</div>
        </div>
        <div class="arrow">&#8594;</div>
        <div class="node">
          <div class="node-step">02 · httpRequest</div>
          <div class="node-name">Fetch Data</div>
          <div class="node-sub">Live billing API pull</div>
        </div>
        <div class="arrow">&#8594;</div>
        <div class="node">
          <div class="node-step">03 · googleSheets</div>
          <div class="node-name">Upsert Sheet</div>
          <div class="node-sub">Idempotent row sync</div>
        </div>
      </div>
    </div>
    <div class="manifest">
      <div class="manifest-h">5 Verified Files Inside the Instant ZIP Download</div>
      <div class="file-row"><div class="fname">..._workflow.json</div><div class="fdesc">Importable 3-node n8n pipeline</div></div>
      <div class="file-row"><div class="fname">..._sample_450.csv</div><div class="fdesc">450 populated rows across 5 billing columns</div></div>
      <div class="file-row"><div class="fname">NOTION_TEMPLATE.md</div><div class="fdesc">Tables, onboarding pipelines &amp; ops alerts</div></div>
      <div class="file-row"><div class="fname">..._calculator.csv</div><div class="fdesc">Capacity &amp; monthly savings ROI model</div></div>
      <div class="file-row"><div class="fname">PLAYBOOK.md</div><div class="fdesc">Credential wiring &amp; rollout checklist</div></div>
    </div>
  </div>
  <div class="footer">
    <div>
      <div class="footer-left">Instant Gumroad Download</div>
      <div class="footer-sub">No recurring seat fees · 60-day money-back guarantee</div>
    </div>
    <div class="footer-url">benthepythondev.gumroad.com/l/iaftw</div>
  </div>
</body>
</html>"""


def build_pin_02_html() -> str:
    """Pin 02 (1400x2100): Dark Technical Blueprint — 3-Node n8n Billing Pipeline."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_fonts_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #0B1220; color: #F8FAFC;
    font-family: 'Instrument Sans', system-ui, sans-serif;
    padding: 96px 90px 88px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .header-row {{
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 2px solid #24324A; padding-bottom: 28px;
  }}
  .tag {{
    font-family: 'IBM Plex Mono', monospace; font-size: 26px; color: #34D399; font-weight: 600;
  }}
  .meta {{
    font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: #94A3B8;
  }}
  h1 {{
    margin-top: 44px; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
    font-size: 86px; line-height: 1.03; letter-spacing: -0.03em; color: #FFFFFF;
  }}
  .sub {{
    margin-top: 24px; font-size: 34px; line-height: 1.4; color: #CBD5E1; max-width: 1120px;
  }}
  .stack {{
    margin-top: 52px; display: flex; flex-direction: column; gap: 22px;
  }}
  .stage {{
    background: #141E30; border: 2px solid #273752; border-left: 10px solid #10B981;
    padding: 36px 40px; display: grid; grid-template-columns: 110px 1fr; gap: 28px; align-items: start;
  }}
  .stage.stage-mid {{ border-left-color: #38BDF8; }}
  .stage.stage-end {{ border-left-color: #F59E0B; }}
  .num {{
    font-family: 'IBM Plex Mono', monospace; font-size: 46px; font-weight: 600; color: #94A3B8;
  }}
  .st-title {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 40px; font-weight: 800; color: #FFFFFF;
  }}
  .st-type {{
    font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: #34D399; margin-top: 6px;
  }}
  .stage.stage-mid .st-type {{ color: #38BDF8; }}
  .stage.stage-end .st-type {{ color: #FBBF24; }}
  .st-desc {{
    margin-top: 14px; font-size: 27px; line-height: 1.38; color: #CBD5E1;
  }}
  .connector {{
    margin-left: 52px; width: 4px; height: 28px; background: #34D399;
  }}
  .schema-box {{
    margin-top: 44px; background: #101A2B; border: 2px solid #24324A; padding: 36px 42px;
  }}
  .schema-title {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 30px; font-weight: 700; color: #FFFFFF;
    margin-bottom: 22px;
  }}
  .fields {{
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px;
  }}
  .field {{
    background: #1B2A42; padding: 18px 16px; text-align: center;
    font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600; color: #E2E8F0;
  }}
  .foot {{
    margin-top: 44px; border-top: 2px solid #24324A; padding-top: 34px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-l {{ font-size: 30px; font-weight: 700; color: #FFFFFF; }}
  .foot-r {{
    background: #10B981; color: #052E24; padding: 18px 34px;
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 28px; font-weight: 800;
  }}
</style>
</head>
<body>
  <div>
    <div class="header-row">
      <div class="tag">n8n WORKFLOW ARCHITECTURE</div>
      <div class="meta">saas-onboarding-billing-ops-pack_workflow.json</div>
    </div>
    <h1>Automate SaaS Billing Sync in 3 n8n Nodes</h1>
    <p class="sub">Import once, wire your HTTP endpoint and Google Sheet, and stop reconciling onboarding invoices by hand.</p>

    <div class="stack">
      <div class="stage">
        <div class="num">01</div>
        <div>
          <div class="st-title">Schedule Trigger</div>
          <div class="st-type">n8n-nodes-base.scheduleTrigger</div>
          <div class="st-desc">Runs every 6 hours or daily before finance standup without manual CSV exports.</div>
        </div>
      </div>
      <div class="connector"></div>
      <div class="stage stage-mid">
        <div class="num">02</div>
        <div>
          <div class="st-title">Fetch Billing &amp; Onboarding Data</div>
          <div class="st-type">n8n-nodes-base.httpRequest</div>
          <div class="st-desc">Pulls account telemetry, subscription amounts, and timestamps from your own API or webhook feed.</div>
        </div>
      </div>
      <div class="connector"></div>
      <div class="stage stage-end">
        <div class="num">03</div>
        <div>
          <div class="st-title">Upsert Google Sheets Ledger</div>
          <div class="st-type">n8n-nodes-base.googleSheets</div>
          <div class="st-desc">Deduplicates on account id and writes normalized rows ready for Notion views and ROI tracking.</div>
        </div>
      </div>
    </div>

    <div class="schema-box">
      <div class="schema-title">Verified 5-Column Schema (450 Sample Rows Included)</div>
      <div class="fields">
        <div class="field">id</div>
        <div class="field">entity_name</div>
        <div class="field">metric_value</div>
        <div class="field">currency</div>
        <div class="field">captured_at</div>
      </div>
    </div>
  </div>

  <div class="foot">
    <div class="foot-l">SaaS Onboarding &amp; Billing Ops Pack · $89 one-time</div>
    <div class="foot-r">gumroad.com/l/iaftw</div>
  </div>
</body>
</html>"""


def build_pin_03_html() -> str:
    """Pin 03 (1400x2100): Full-Bleed Emerald Header + 450-Row CSV Ledger & Notion Workspace."""
    rows_html = ""
    for row in SAMPLE_CSV_ROWS[:6]:
        rows_html += (
            f"<tr>"
            f"<td class='mono'>{html_lib.escape(row['id'])}</td>"
            f"<td>{html_lib.escape(row['entity_name'])}</td>"
            f"<td class='num'>{html_lib.escape(row['metric_value'])}</td>"
            f"<td class='mono'>{html_lib.escape(row['currency'])}</td>"
            f"<td class='mono'>{html_lib.escape(row['captured_at'][:10])}</td>"
            f"</tr>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_fonts_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FFFFFF; color: #0F172A;
    font-family: 'Instrument Sans', system-ui, sans-serif;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .banner {{
    background: #0F6E56; color: #FFFFFF; padding: 92px 88px 72px;
  }}
  .kicker {{
    font-size: 26px; font-weight: 600; color: #A7F3D0; margin-bottom: 20px;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
    font-size: 82px; line-height: 1.04; letter-spacing: -0.03em;
  }}
  .banner p {{
    margin-top: 24px; font-size: 33px; line-height: 1.38; color: #E6F7F1; max-width: 1140px;
  }}
  .content {{
    padding: 56px 88px 0; flex: 1; display: flex; flex-direction: column; gap: 44px;
  }}
  .sec-head {{
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 20px;
  }}
  h2 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 36px; font-weight: 800; color: #0F172A;
  }}
  .badge {{
    font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #0F6E56; font-weight: 600;
  }}
  table {{
    width: 100%; border-collapse: collapse; border: 2px solid #CBD5E1;
  }}
  th {{
    background: #EEF2F6; text-align: left; padding: 20px 22px;
    font-family: 'IBM Plex Mono', monospace; font-size: 22px; font-weight: 600;
    color: #0F172A; border-bottom: 2px solid #0F172A;
  }}
  td {{
    padding: 20px 22px; font-size: 24px; color: #1E293B; border-top: 1px solid #E2E8F0;
    font-weight: 500;
  }}
  td.mono {{ font-family: 'IBM Plex Mono', monospace; font-size: 22px; color: #334155; }}
  td.num {{
    font-family: 'IBM Plex Mono', monospace; font-size: 24px; font-weight: 600;
    color: #0F6E56; font-variant-numeric: tabular-nums;
  }}
  .notion-grid {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px;
  }}
  .n-col {{
    background: #F4F6F9; padding: 30px 28px; border-top: 5px solid #0F172A;
  }}
  .n-col h3 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 28px; font-weight: 800;
    margin-bottom: 14px; color: #0F172A;
  }}
  .n-col p {{
    font-size: 23px; line-height: 1.42; color: #334155;
  }}
  .bar {{
    margin: 48px 88px 80px; background: #0F172A; color: #FFFFFF;
    padding: 36px 44px; display: flex; justify-content: space-between; align-items: center;
  }}
  .bar-t {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 32px; font-weight: 800;
  }}
  .bar-u {{
    font-family: 'IBM Plex Mono', monospace; font-size: 25px; color: #6EE7B7; font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="banner">
    <div class="kicker">Schema Benchmark + Notion Ops Blueprint</div>
    <h1>450-Row Billing CSV &amp; Notion Workspace</h1>
    <p>Validate field mapping on 450 populated records before wiring production billing APIs into your Notion ops views.</p>
  </div>
  <div class="content">
    <div>
      <div class="sec-head">
        <h2>Sample CSV Schema</h2>
        <div class="badge">saas-onboarding-billing-ops-pack_sample_450.csv</div>
      </div>
      <table>
        <thead>
          <tr><th>id</th><th>entity_name</th><th>metric_value</th><th>currency</th><th>captured_at</th></tr>
        </thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
    <div>
      <div class="sec-head">
        <h2>Notion Workspace Views (NOTION_TEMPLATE.md)</h2>
        <div class="badge" style="white-space:nowrap;">3 Ops Views</div>
      </div>
      <div class="notion-grid">
        <div class="n-col">
          <h3>Onboarding Queue</h3>
          <p>Tracks each new B2B account from kickoff call through credential verification and go-live.</p>
        </div>
        <div class="n-col">
          <h3>Billing Ledger</h3>
          <p>Logs metric values, currency codes, and sync timestamps matched to your Sheets upsert.</p>
        </div>
        <div class="n-col">
          <h3>Ops Alert Board</h3>
          <p>Flags stalled onboarding handoffs and invoice sync discrepancies before renewal review.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="bar">
    <div class="bar-t" style="white-space:nowrap;">Complete 5-File Pack &middot; $89 Once</div>
    <div class="bar-u" style="white-space:nowrap;">benthepythondev.gumroad.com/l/iaftw</div>
  </div>
</body>
</html>"""


def build_pin_04_html() -> str:
    """Pin 04 (1400x2100): Editorial Cost Comparison & ROI Payback Pin."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_fonts_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #E8EEF4; color: #0F172A;
    font-family: 'Instrument Sans', system-ui, sans-serif;
    padding: 96px 88px 88px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .top-box {{
    background: #FFFFFF; padding: 60px 62px; border-top: 10px solid #0F172A;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
    font-size: 84px; line-height: 1.03; letter-spacing: -0.03em; color: #0F172A;
  }}
  .sub {{
    margin-top: 24px; font-size: 33px; line-height: 1.4; color: #334155;
  }}
  .bars {{
    margin-top: 48px; display: flex; flex-direction: column; gap: 34px;
  }}
  .bar-item {{ display: flex; flex-direction: column; gap: 12px; }}
  .bar-meta {{
    display: flex; justify-content: space-between; align-items: baseline;
  }}
  .bar-label {{ font-size: 29px; font-weight: 700; color: #0F172A; }}
  .bar-val {{
    font-family: 'IBM Plex Mono', monospace; font-size: 30px; font-weight: 600;
    font-variant-numeric: tabular-nums;
  }}
  .track {{ height: 48px; background: #EEF2F6; width: 100%; overflow: hidden; }}
  .fill-ours {{ height: 100%; width: 6%; background: #0F6E56; }}
  .fill-mid {{ height: 100%; width: 22%; background: #475569; }}
  .fill-high {{ height: 100%; width: 100%; background: #1E293B; }}
  .note {{
    margin-top: 32px; font-size: 22px; color: #475569; line-height: 1.4;
  }}
  .metrics-strip {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px;
  }}
  .m-card {{
    background: #FFFFFF; padding: 34px 36px; border-left: 8px solid #0F6E56;
  }}
  .m-val {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 52px; font-weight: 800;
    color: #0F172A; font-variant-numeric: tabular-nums;
  }}
  .m-lbl {{
    margin-top: 8px; font-size: 24px; color: #334155; font-weight: 600;
  }}
  .rollout {{
    background: #0F172A; color: #FFFFFF; padding: 52px 62px;
  }}
  .rollout h2 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 38px; font-weight: 800;
    margin-bottom: 30px; color: #FFFFFF;
  }}
  .steps {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 32px;
  }}
  .step-n {{
    font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: #6EE7B7; margin-bottom: 10px;
  }}
  .step-h {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 29px; font-weight: 700; margin-bottom: 10px;
  }}
  .step-p {{ font-size: 23px; line-height: 1.4; color: #CBD5E1; }}
  .cta {{
    background: #FFFFFF; padding: 40px 56px; border: 3px solid #0F6E56;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .cta-l {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-size: 36px; font-weight: 800; color: #0F172A;
  }}
  .cta-sub {{ font-size: 24px; color: #334155; margin-top: 6px; }}
  .cta-r {{
    background: #0F6E56; color: #FFFFFF; padding: 20px 34px;
    font-family: 'IBM Plex Mono', monospace; font-size: 25px; font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="top-box">
    <h1>$89 Once vs Recurring Billing Ops Seats</h1>
    <p class="sub">Self-owned n8n + Notion + CSV onboarding ops pack with included ROI calculator. Zero per-seat renewals.</p>

    <div class="bars">
      <div class="bar-item">
        <div class="bar-meta">
          <div class="bar-label">SaaS Onboarding &amp; Billing Ops Pack (One-Time)</div>
          <div class="bar-val" style="color:#0F6E56;">$89 once</div>
        </div>
        <div class="track"><div class="fill-ours"></div></div>
      </div>

      <div class="bar-item">
        <div class="bar-meta">
          <div class="bar-label">ChartMogul Pro (Annualized base tier, scales by ARR)</div>
          <div class="bar-val">$1,188/yr</div>
        </div>
        <div class="track"><div class="fill-mid"></div></div>
      </div>

      <div class="bar-item">
        <div class="bar-meta">
          <div class="bar-label">Chargebee Performance (Annualized base plan)</div>
          <div class="bar-val">$7,188/yr</div>
        </div>
        <div class="track"><div class="fill-high"></div></div>
      </div>
    </div>
    <p class="note">Benchmarks verified Dec 2026. This pack runs internal ops syncs in your own n8n + Sheets + Notion stack; it does not replace payment processing gateways.</p>
  </div>

  <div class="metrics-strip">
    <div class="m-card">
      <div class="m-val">234 hrs</div>
      <div class="m-lbl">Annual ops time reclaimed (4.5 hrs/wk)</div>
    </div>
    <div class="m-card">
      <div class="m-val">2 days</div>
      <div class="m-lbl">Typical payback at $75/hr ops rate</div>
    </div>
    <div class="m-card">
      <div class="m-val">$0 / mo</div>
      <div class="m-lbl">Recurring platform or seat fees</div>
    </div>
  </div>

  <div class="rollout">
    <h2>3-Step Rollout Included in PLAYBOOK.md</h2>
    <div class="steps">
      <div>
        <div class="step-n">STEP 1</div>
        <div class="step-h">Unzip &amp; Import</div>
        <div class="step-p">Load workflow.json into n8n Cloud or self-hosted n8n in 2 minutes.</div>
      </div>
      <div>
        <div class="step-n">STEP 2</div>
        <div class="step-h">Verify 450 Rows</div>
        <div class="step-p">Check column mapping and ROI math against the included sample CSVs.</div>
      </div>
      <div>
        <div class="step-n">STEP 3</div>
        <div class="step-h">Activate Schedule</div>
        <div class="step-p">Connect live HTTP + Google Sheets credentials and enable automated sync.</div>
      </div>
    </div>
  </div>

  <div class="cta">
    <div>
      <div class="cta-l">60-Day Money-Back Guarantee</div>
      <div class="cta-sub">Instant 6.06 KB ZIP · Gumroad VAT invoice</div>
    </div>
    <div class="cta-r">gumroad.com/l/iaftw</div>
  </div>
</body>
</html>"""


def build_og_1200x630_html() -> str:
    """1200x630 landscape preview card for Twitter/LinkedIn fallback."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_fonts_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1200px; height: 630px; overflow: hidden;
    background: #F4F6F9; color: #0F172A;
    font-family: 'Instrument Sans', system-ui, sans-serif;
    padding: 56px 64px; display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 48px; align-items: center;
  }}
  h1 {{
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
    font-size: 56px; line-height: 1.05; letter-spacing: -0.03em; color: #0F172A;
  }}
  .lead {{ margin-top: 20px; font-size: 24px; line-height: 1.42; color: #334155; }}
  .bar {{
    margin-top: 32px; display: flex; gap: 18px; align-items: center;
  }}
  .price {{
    background: #0F6E56; color: #FFFFFF; padding: 14px 24px;
    font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 26px;
  }}
  .url {{
    font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #334155; font-weight: 600;
  }}
  .card {{
    background: #101826; color: #F8FAFC; padding: 34px 32px; border-top: 6px solid #10B981;
  }}
  .card-h {{
    font-family: 'IBM Plex Mono', monospace; font-size: 18px; color: #6EE7B7; margin-bottom: 20px;
  }}
  .item {{
    padding: 13px 0; border-top: 1px solid #24324A; display: flex; justify-content: space-between;
    font-size: 20px;
  }}
  .item span:first-child {{ font-family: 'IBM Plex Mono', monospace; color: #FFFFFF; font-size: 17px; }}
  .item span:last-child {{ color: #CBD5E1; font-size: 18px; }}
</style>
</head>
<body>
  <div>
    <h1>SaaS Onboarding &amp; Billing Ops Pack</h1>
    <p class="lead">Importable 3-node n8n workflow, 450-row billing CSV schema, Notion blueprint, ROI calculator, and setup playbook.</p>
    <div class="bar">
      <div class="price">$89 One-Time</div>
      <div class="url">gumroad.com/l/iaftw</div>
    </div>
  </div>
  <div class="card">
    <div class="card-h">INSTANT 6.06 KB ZIP · 5 FILES</div>
    <div class="item"><span>workflow.json</span><span>3-node n8n sync</span></div>
    <div class="item"><span>sample_450.csv</span><span>450 billing rows</span></div>
    <div class="item"><span>NOTION_TEMPLATE.md</span><span>3 ops views</span></div>
    <div class="item"><span>calculator.csv</span><span>ROI payback sheet</span></div>
    <div class="item"><span>PLAYBOOK.md</span><span>Rollout checklist</span></div>
  </div>
</body>
</html>"""


def build_styles_css() -> str:
    return """/* SaaS Onboarding & Billing Ops Pack — Ledger Editorial Design System */
:root {
  --ground: #F6F7F9;
  --surface: #FFFFFF;
  --surface-alt: #ECEFF4;
  --ink: #0F172A;
  --ink-soft: #3E4C5E;
  --ink-muted: #526071;
  --accent: #0F6E56;
  --accent-hover: #0B5542;
  --accent-tint: #E6F4EF;
  --warn-ink: #92400E;
  --warn-bg: #FEF3C7;
  --code-bg: #101826;
  --code-surface: #1A2438;
  --code-ink: #E2E8F0;
  --code-accent: #6EE7B7;
  --border: #D5DCE6;
  --border-strong: #0F172A;
  --font-display: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  --font-body: 'Instrument Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
  --max-w: 1200px;
}

*, *::before, *::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  background: var(--ground);
  color: var(--ink);
}

::selection {
  background: var(--accent);
  color: #FFFFFF;
}

body {
  margin: 0;
  font-family: var(--font-body);
  font-size: 17px;
  line-height: 1.58;
  color: var(--ink);
  background: var(--ground);
  -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}

a {
  color: var(--accent);
  text-underline-offset: 3px;
}

a:focus-visible,
button:focus-visible,
input:focus-visible,
select:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}

.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: var(--ink);
  color: #FFFFFF;
  padding: 12px 18px;
  z-index: 100;
  font-weight: 600;
}

.skip-link:focus {
  left: 16px;
  top: 16px;
}

.wrap {
  width: 100%;
  max-width: var(--max-w);
  margin: 0 auto;
  padding: 0 28px;
}

/* Header */
.site-header {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  min-height: 72px;
}

.wordmark {
  font-family: var(--font-display);
  font-weight: 800;
  font-size: 18px;
  letter-spacing: -0.02em;
  color: var(--ink);
  text-decoration: none;
}

.top-nav {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.top-nav a:not(.btn) {
  color: var(--ink-soft);
  text-decoration: none;
  font-weight: 500;
  font-size: 15px;
  padding: 8px 2px;
}

.top-nav a:not(.btn):hover,
.top-nav a:not(.btn)[aria-current="page"] {
  color: var(--ink);
  text-decoration: underline;
}

.top-nav a.btn-primary,
.btn-primary {
  background: var(--accent);
  color: #FFFFFF;
  border-color: var(--accent);
  text-decoration: none;
}

.top-nav a.btn-primary:hover,
.btn-primary:hover {
  background: var(--accent-hover);
  border-color: var(--accent-hover);
  color: #FFFFFF;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 46px;
  padding: 12px 22px;
  font-family: var(--font-display);
  font-weight: 700;
  font-size: 15px;
  text-decoration: none;
  border: 2px solid transparent;
  cursor: pointer;
  transition: background-color 180ms ease, color 180ms ease, transform 120ms ease;
}

.btn:active {
  transform: translateY(1px);
}

.btn-secondary {
  background: var(--surface);
  color: var(--ink);
  border-color: var(--ink);
}

.btn-secondary:hover {
  background: var(--ink);
  color: #FFFFFF;
}

.btn-sm {
  min-height: 44px;
  padding: 9px 16px;
  font-size: 14px;
}

/* Hero — Asymmetric 55/45 split with live ledger preview */
.hero {
  padding: 64px 0 80px;
}

.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.04fr) minmax(0, 0.96fr);
  gap: 44px;
  align-items: start;
}

.hero-grid > *,
.section-head > *,
.calc-grid > *,
.pin-gallery > *,
.pin-item > *,
.split-2 > *,
.qa-grid > *,
.article-layout > * {
  min-width: 0;
}

h1, h2, h3 {
  font-family: var(--font-display);
  color: var(--ink);
  margin: 0;
  text-wrap: balance;
}

h1 {
  font-size: clamp(2rem, 3.6vw, 3.05rem);
  font-weight: 800;
  line-height: 1.07;
  letter-spacing: -0.03em;
}

h2 {
  font-size: clamp(1.65rem, 2.8vw, 2.35rem);
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.025em;
}

h3 {
  font-size: 1.15rem;
  font-weight: 700;
  line-height: 1.3;
}

.hero-lead {
  margin: 22px 0 0;
  font-size: 19px;
  line-height: 1.55;
  color: var(--ink-soft);
  max-width: 58ch;
}

.hero-actions {
  margin-top: 30px;
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  align-items: center;
}

.hero-facts {
  margin: 26px 0 0;
  padding: 20px 0 0;
  border-top: 1px solid var(--border);
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}

.fact dt {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-muted);
}

.fact dd {
  margin: 4px 0 0;
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}

/* Real interface fragment (data-ui) */
.ledger-fragment {
  background: var(--code-bg);
  color: var(--code-ink);
  border: 1px solid #24324A;
  padding: 24px;
}

.ledger-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid #24324A;
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--code-accent);
}

.pipe-strip {
  margin-top: 18px;
  display: grid;
  grid-template-columns: 1fr auto 1fr auto 1fr;
  gap: 10px;
  align-items: center;
}

.pipe-node {
  background: var(--code-surface);
  padding: 12px;
  border-top: 3px solid var(--code-accent);
}

.pipe-node strong {
  display: block;
  font-size: 13px;
  color: #FFFFFF;
}

.pipe-node span {
  display: block;
  margin-top: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: #94A3B8;
}

.pipe-arrow {
  color: var(--code-accent);
  font-weight: 700;
}

.mini-table-wrap {
  margin-top: 18px;
  overflow-x: auto;
}

.mini-table {
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-mono);
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
}

.mini-table th,
.mini-table td {
  padding: 8px 6px;
  text-align: left;
  border-bottom: 1px solid #24324A;
  white-space: nowrap;
}

.mini-table th {
  color: #94A3B8;
  font-weight: 500;
}

.mini-table td.val {
  color: var(--code-accent);
  font-weight: 600;
}

.ledger-foot {
  margin-top: 14px;
  font-size: 13px;
  color: #CBD5E1;
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

/* Sections */
.section {
  padding: 88px 0;
}

.section-surface {
  background: var(--surface);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

.section-head {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 32px;
  align-items: end;
  margin-bottom: 40px;
}

.section-head p {
  margin: 0;
  color: var(--ink-soft);
  max-width: 58ch;
}

/* Interactive Workbench */
.tab-bar {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 24px;
  border-bottom: 2px solid var(--ink);
  padding-bottom: 12px;
}

.tab-btn {
  min-height: 44px;
  padding: 10px 18px;
  background: var(--surface-alt);
  color: var(--ink);
  border: 1px solid var(--border);
  font-family: var(--font-display);
  font-weight: 700;
  font-size: 15px;
  cursor: pointer;
}

.tab-btn[aria-selected="true"] {
  background: var(--ink);
  color: #FFFFFF;
  border-color: var(--ink);
}

.tab-panel[hidden] {
  display: none;
}

.calc-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 32px;
  align-items: start;
}

.calc-inputs {
  background: var(--ground);
  padding: 28px;
  display: grid;
  gap: 18px;
}

.field-group label {
  display: flex;
  justify-content: space-between;
  font-weight: 600;
  font-size: 15px;
  margin-bottom: 8px;
}

.field-group input[type="number"],
.field-group select {
  width: 100%;
  min-height: 44px;
  padding: 10px 12px;
  font-family: var(--font-body);
  font-size: 16px;
  font-variant-numeric: tabular-nums;
  border: 1px solid #94A3B8;
  background: #FFFFFF;
  color: var(--ink);
}

.calc-output {
  background: var(--surface);
  border: 2px solid var(--ink);
  padding: 28px;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
  margin: 18px 0 24px;
}

.kpi {
  background: var(--ground);
  padding: 16px;
}

.kpi-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-muted);
}

.kpi-num {
  margin-top: 6px;
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}

.kpi-num.accent {
  color: var(--accent);
}

.calc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
}

/* Sample inspector */
.inspector-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  margin-bottom: 18px;
}

.data-table-wrap {
  width: 100%;
  overflow-x: auto;
  background: var(--surface);
  border: 1px solid var(--border);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}

.data-table th,
.data-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid var(--border);
  font-size: 15px;
}

.data-table th {
  background: var(--surface-alt);
  font-family: var(--font-display);
  font-weight: 700;
  color: var(--ink);
}

.data-table td code {
  font-family: var(--font-mono);
  font-size: 13px;
  background: var(--surface-alt);
  padding: 2px 6px;
}

.status-tag {
  display: inline-block;
  padding: 3px 9px;
  font-size: 13px;
  font-weight: 600;
  background: var(--accent-tint);
  color: var(--accent);
}

.status-tag.warn {
  background: var(--warn-bg);
  color: var(--warn-ink);
}

.code-block {
  margin: 0;
  padding: 20px;
  background: var(--code-bg);
  color: var(--code-ink);
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.55;
  max-width: 100%;
  overflow-x: auto;
}

.prose code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  background: var(--surface-alt);
  padding: 1px 5px;
  overflow-wrap: anywhere;
}

/* Pinterest 2:3 Visual Catalog Gallery */
.pin-gallery {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 36px;
}

.pin-item {
  background: var(--surface);
  border: 1px solid var(--border);
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 0;
}

.pin-media {
  background: var(--surface-alt);
  padding: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.pin-media img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border: 1px solid var(--border);
}

.pin-body {
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 16px;
}

.pin-meta {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-muted);
}

.pin-body h3 {
  margin-top: 8px;
}

.pin-body p {
  margin: 10px 0 0;
  font-size: 15px;
  color: var(--ink-soft);
}

.pin-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.feed-strip {
  margin-top: 32px;
  background: var(--surface-alt);
  padding: 24px 28px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.feed-links {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-weight: 600;
}

/* Tradeoffs & Q&A */
.split-2 {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 36px;
  align-items: start;
}

.plain-list {
  margin: 16px 0 0;
  padding-left: 20px;
  display: grid;
  gap: 12px;
  color: var(--ink-soft);
}

.qa-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 32px 44px;
}

.qa-item h3 {
  font-size: 18px;
}

.qa-item p {
  margin: 10px 0 0;
  color: var(--ink-soft);
}

/* Article layout */
.article-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 340px;
  gap: 56px;
  align-items: start;
  padding: 64px 0 88px;
}

.prose {
  max-width: 72ch;
}

.prose h2 {
  margin-top: 48px;
  margin-bottom: 16px;
}

.prose p {
  margin: 0 0 18px;
  color: var(--ink-soft);
}

.article-rail {
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 24px;
  position: sticky;
  top: 24px;
}

.article-rail img {
  width: 100%;
  height: auto;
  aspect-ratio: 2 / 3;
  display: block;
  margin-bottom: 18px;
  border: 1px solid var(--border);
}

/* Capture & Footer */
.capture-band {
  background: var(--ink);
  color: #FFFFFF;
  padding: 56px 0;
}

.capture-band h2,
.capture-band p {
  color: #FFFFFF;
}

.capture-band p {
  color: #CBD5E1;
  max-width: 60ch;
}

.site-footer {
  background: var(--surface);
  border-top: 1px solid var(--border);
  padding: 44px 0;
  font-size: 15px;
  color: var(--ink-soft);
}

.footer-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 28px;
  flex-wrap: wrap;
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.status-msg {
  font-size: 14px;
  font-weight: 600;
  color: var(--accent);
  min-height: 22px;
}

@media (max-width: 1040px) {
  .hero-grid,
  .section-head,
  .calc-grid,
  .pin-gallery,
  .split-2,
  .qa-grid,
  .article-layout {
    grid-template-columns: 1fr;
  }
  .article-rail {
    position: static;
  }
}

@media (max-width: 640px) {
  .wrap {
    padding: 0 18px;
  }
  .header-inner {
    flex-wrap: wrap;
    padding: 12px 0;
  }
  .hero {
    padding: 36px 0 52px;
  }
  .section {
    padding: 56px 0;
  }
  .hero-facts {
    grid-template-columns: 1fr;
  }
  .pipe-strip {
    grid-template-columns: 1fr;
  }
  .pipe-arrow {
    display: none;
  }
  .pin-item {
    grid-template-columns: 1fr;
  }
  .kpi-grid {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .btn { transition: none; }
}
"""


def build_app_js() -> str:
    sample_json = json.dumps(SAMPLE_CSV_ROWS)
    return f"""/* First-party attribution (gclid + utm_*), interactive ROI calculator & CSV/n8n inspector */
(function () {{
  'use strict';

  var ATTRIB_KEYS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var STORAGE_KEY = 'fb_saas_ob_attrib_v1';
  var PACK_PRICE = {PRICE_USD};
  var SAMPLE_ROWS = {sample_json};

  function captureAttribution() {{
    var stored = {{}};
    try {{
      stored = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{{}}');
    }} catch (e) {{
      stored = {{}};
    }}
    var params = new URLSearchParams(window.location.search);
    var changed = false;
    ATTRIB_KEYS.forEach(function (key) {{
      var val = params.get(key);
      if (val && val.trim()) {{
        stored[key] = val.trim();
        changed = true;
      }}
    }});
    if (changed) {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify(stored));
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(stored));
      }} catch (e) {{}}
    }}
    return stored;
  }}

  function decorateCheckoutLinks(attrib) {{
    var links = document.querySelectorAll('a[data-gumroad-checkout]');
    links.forEach(function (link) {{
      try {{
        var url = new URL(link.getAttribute('href'), window.location.href);
        ATTRIB_KEYS.forEach(function (key) {{
          if (attrib[key]) {{
            url.searchParams.set(key, attrib[key]);
          }}
        }});
        link.setAttribute('href', url.toString());
      }} catch (e) {{}}
    }});
  }}

  function initTabs() {{
    var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
    if (!tabs.length) return;
    tabs.forEach(function (tab) {{
      tab.addEventListener('click', function () {{
        tabs.forEach(function (other) {{
          var selected = other === tab;
          other.setAttribute('aria-selected', selected ? 'true' : 'false');
          var panelId = other.getAttribute('aria-controls');
          var panel = panelId ? document.getElementById(panelId) : null;
          if (panel) panel.hidden = !selected;
        }});
      }});
    }});
  }}

  function initRoiCalculator() {{
    var hoursEl = document.getElementById('calc-hours');
    var rateEl = document.getElementById('calc-rate');
    var saasEl = document.getElementById('calc-saas');
    var accountsEl = document.getElementById('calc-accounts');
    if (!hoursEl || !rateEl || !saasEl || !accountsEl) return;

    var outHours = document.getElementById('out-hours');
    var outAnnual = document.getElementById('out-annual');
    var outPayback = document.getElementById('out-payback');
    var outNet = document.getElementById('out-net');
    var exportBtn = document.getElementById('btn-export-roi-csv');
    var statusEl = document.getElementById('calc-status');

    function compute() {{
      var hrs = Math.max(0.5, parseFloat(hoursEl.value) || 0);
      var rate = Math.max(15, parseFloat(rateEl.value) || 0);
      var saas = Math.max(0, parseFloat(saasEl.value) || 0);
      var accts = Math.max(1, parseInt(accountsEl.value, 10) || 1);

      var annualHours = Math.round(hrs * 52);
      var annualLabor = annualHours * rate;
      var annualSaas = saas * 12;
      var totalAnnual = Math.round(annualLabor + annualSaas);
      var netYearOne = totalAnnual - PACK_PRICE;
      var dailySavings = totalAnnual / 365;
      var paybackDays = dailySavings > 0 ? Math.max(1, Math.ceil(PACK_PRICE / dailySavings)) : 365;

      if (outHours) outHours.textContent = annualHours.toLocaleString('en-US') + ' hrs/yr';
      if (outAnnual) outAnnual.textContent = '$' + totalAnnual.toLocaleString('en-US');
      if (outPayback) outPayback.textContent = paybackDays + ' days';
      if (outNet) outNet.textContent = '$' + netYearOne.toLocaleString('en-US');

      return {{
        hrs: hrs, rate: rate, saas: saas, accts: accts,
        annualHours: annualHours, totalAnnual: totalAnnual,
        paybackDays: paybackDays, netYearOne: netYearOne
      }};
    }}

    [hoursEl, rateEl, saasEl, accountsEl].forEach(function (el) {{
      el.addEventListener('input', compute);
    }});

    if (exportBtn) {{
      exportBtn.addEventListener('click', function () {{
        var r = compute();
        var csv = [
          'metric,value,unit',
          'new_accounts_per_week,' + r.accts + ',accounts',
          'manual_ops_hours_per_week,' + r.hrs + ',hours',
          'ops_hourly_rate,' + r.rate + ',USD',
          'replaced_saas_monthly,' + r.saas + ',USD',
          'pack_one_time_price,' + PACK_PRICE + ',USD',
          'annual_hours_saved,' + r.annualHours + ',hours',
          'annual_gross_savings,' + r.totalAnnual + ',USD',
          'year_one_net_savings,' + r.netYearOne + ',USD',
          'estimated_payback,' + r.paybackDays + ',days'
        ].join('\\n');
        var blob = new Blob([csv], {{ type: 'text/csv;charset=utf-8' }});
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'saas-onboarding-billing-roi-estimate.csv';
        document.body.appendChild(a);
        a.click();
        a.remove();
        if (statusEl) statusEl.textContent = 'Downloaded saas-onboarding-billing-roi-estimate.csv.';
      }});
    }}

    compute();
  }}

  function initSampleFilter() {{
    var filterEl = document.getElementById('sample-currency-filter');
    var tbody = document.getElementById('sample-csv-body');
    var copyCsvBtn = document.getElementById('btn-copy-csv');
    var copyJsonBtn = document.getElementById('btn-copy-json');
    var statusEl = document.getElementById('inspector-status');
    if (!filterEl || !tbody) return;

    function renderRows() {{
      var cur = filterEl.value;
      var rows = SAMPLE_ROWS.filter(function (row) {{
        return cur === 'ALL' || row.currency === cur;
      }});
      tbody.innerHTML = rows.map(function (row) {{
        var tagCls = row.stage === 'Invoice Check' ? 'status-tag warn' : 'status-tag';
        return (
          '<tr>' +
          '<td><code>' + row.id + '</code></td>' +
          '<td>' + row.entity_name + '</td>' +
          '<td>' + row.metric_value + '</td>' +
          '<td><code>' + row.currency + '</code></td>' +
          '<td><code>' + row.captured_at + '</code></td>' +
          '<td><span class="' + tagCls + '">' + row.stage + '</span></td>' +
          '</tr>'
        );
      }}).join('');
    }}

    filterEl.addEventListener('change', renderRows);
    renderRows();

    if (copyCsvBtn) {{
      copyCsvBtn.addEventListener('click', function () {{
        var lines = ['id,entity_name,metric_value,currency,captured_at'];
        SAMPLE_ROWS.forEach(function (r) {{
          lines.push([r.id, '"' + r.entity_name + '"', r.metric_value, r.currency, r.captured_at].join(','));
        }});
        navigator.clipboard.writeText(lines.join('\\n')).then(function () {{
          if (statusEl) statusEl.textContent = 'Copied 8-row sample CSV excerpt to clipboard.';
        }}).catch(function () {{
          if (statusEl) statusEl.textContent = 'Clipboard unavailable in this browser context.';
        }});
      }});
    }}

    if (copyJsonBtn) {{
      copyJsonBtn.addEventListener('click', function () {{
        var pre = document.getElementById('n8n-json-code');
        if (!pre) return;
        navigator.clipboard.writeText(pre.textContent || '').then(function () {{
          if (statusEl) statusEl.textContent = 'Copied 3-node n8n workflow JSON structure.';
        }}).catch(function () {{
          if (statusEl) statusEl.textContent = 'Clipboard unavailable in this browser context.';
        }});
      }});
    }}
  }}

  function initPinCopyButtons() {{
    document.querySelectorAll('[data-copy-pin]').forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        var text = btn.getAttribute('data-copy-pin') || '';
        var orig = btn.textContent;
        navigator.clipboard.writeText(text).then(function () {{
          btn.textContent = 'Copied pin copy';
          setTimeout(function () {{ btn.textContent = orig; }}, 1800);
        }}).catch(function () {{}});
      }});
    }});
  }}

  function initCaptureWidget() {{
    var slot = document.getElementById('ie-capture-slot');
    if (!slot) return;
    if (/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(window.location.hostname)) {{
      return;
    }}
    var script = document.createElement('script');
    script.src = '/api/public/capture/widget.js';
    script.async = true;
    script.setAttribute('data-source', 'saas-onboarding-billing-ops-pack');
    slot.appendChild(script);
  }}

  var attrib = captureAttribution();
  decorateCheckoutLinks(attrib);
  initTabs();
  initRoiCalculator();
  initSampleFilter();
  initPinCopyButtons();
  initCaptureWidget();
}})();
"""


def build_product_page_html() -> str:
    canonical = f"{PUBLIC_BASE}/"
    primary_pin = f"{PUBLIC_BASE}/pins/{PIN_SPECS[0]['filename']}"
    og_fallback = f"{PUBLIC_BASE}/og-1200x630.png"
    checkout_hero = attributed_gumroad_url("rich_pin", "hero_cta")
    checkout_nav = attributed_gumroad_url("rich_pin", "nav_cta")
    checkout_calc = attributed_gumroad_url("rich_pin", "calculator_cta")
    checkout_bottom = attributed_gumroad_url("rich_pin", "footer_cta")

    all_pin_urls = [f"{PUBLIC_BASE}/pins/{p['filename']}" for p in PIN_SPECS]
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Gumroad Storefront", "item": f"{STOREFRONT_DOMAIN}/"},
                    {"@type": "ListItem", "position": 2, "name": PRODUCT_NAME, "item": canonical},
                ],
            },
            {
                "@type": "Product",
                "name": PRODUCT_NAME,
                "sku": GUMROAD_PERMALINK,
                "description": (
                    "One-time $89 operational kit for B2B SaaS ops teams: an importable 3-node n8n workflow JSON, "
                    "450-row structured billing CSV dataset, Notion workspace blueprint, ROI spreadsheet calculator, "
                    "and quickstart setup playbook."
                ),
                "brand": {"@type": "Brand", "name": "benthepythondev"},
                "url": canonical,
                "image": all_pin_urls,
                "category": "Software > Business & Productivity Software",
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "priceValidUntil": "2027-12-31",
                    "seller": {"@type": "Organization", "name": "benthepythondev", "url": f"{STOREFRONT_DOMAIN}/"},
                },
            },
            {
                "@type": "SoftwareApplication",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Google Sheets, Notion, Excel",
                "url": canonical,
                "downloadUrl": GUMROAD_URL,
                "fileSize": ZIP_SIZE,
                "image": primary_pin,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
                "featureList": [
                    "Importable 3-node n8n workflow JSON (Schedule Trigger -> Fetch Data -> Upsert Sheet)",
                    "450-row structured sample CSV dataset across id, entity_name, metric_value, currency, captured_at",
                    "Notion workspace blueprint Markdown with onboarding queue, billing ledger, and ops alert views",
                    "Editable ROI spreadsheet calculator CSV for capacity and monthly savings modeling",
                    "Quickstart setup playbook Markdown covering credential wiring and schedule activation",
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "contentUrl": f"{PUBLIC_BASE}/pins/{p['filename']}",
                    "name": p["title"],
                    "description": p["alt"],
                    "width": PIN_WIDTH,
                    "height": PIN_HEIGHT,
                    "encodingFormat": "image/png",
                }
                for p in PIN_SPECS
            ],
        ],
    }

    mini_rows_html = ""
    for r in SAMPLE_CSV_ROWS[:4]:
        mini_rows_html += (
            f"<tr><td>{html_lib.escape(r['id'])}</td>"
            f"<td>{html_lib.escape(r['entity_name'])}</td>"
            f"<td class='val'>{html_lib.escape(r['metric_value'])} {html_lib.escape(r['currency'])}</td>"
            f"<td>{html_lib.escape(r['captured_at'][:10])}</td></tr>"
        )

    sample_fallback_rows = ""
    for r in SAMPLE_CSV_ROWS:
        tag_cls = "status-tag warn" if r["stage"] == "Invoice Check" else "status-tag"
        sample_fallback_rows += (
            f"<tr>"
            f"<td><code>{html_lib.escape(r['id'])}</code></td>"
            f"<td>{html_lib.escape(r['entity_name'])}</td>"
            f"<td>{html_lib.escape(r['metric_value'])}</td>"
            f"<td><code>{html_lib.escape(r['currency'])}</code></td>"
            f"<td><code>{html_lib.escape(r['captured_at'])}</code></td>"
            f"<td><span class='{tag_cls}'>{html_lib.escape(r['stage'])}</span></td>"
            f"</tr>"
        )

    pin_cards_html = ""
    for idx, p in enumerate(PIN_SPECS, start=1):
        img_rel = f"pins/{p['filename']}"
        save_href = pinterest_save_url(p)
        copy_payload = html_lib.escape(f"{p['title']}\n\n{p['description']}\n\n{attributed_gumroad_url('rich_pin', p['utm_content'])}")
        loading_attr = 'fetchpriority="high"' if idx == 1 else 'loading="lazy" decoding="async"'
        pin_cards_html += f"""
        <article class="pin-item">
          <div class="pin-media">
            <img src="{img_rel}" alt="{html_lib.escape(p['alt'])}" width="{PIN_WIDTH}" height="{PIN_HEIGHT}" {loading_attr}>
          </div>
          <div class="pin-body">
            <div>
              <div class="pin-meta">2:3 Visual Pin ({PIN_WIDTH}&times;{PIN_HEIGHT} px) &middot; Board: {html_lib.escape(p['board'])}</div>
              <h3>{html_lib.escape(p['title'])}</h3>
              <p>{html_lib.escape(p['description'])}</p>
            </div>
            <div class="pin-actions">
              <a class="btn btn-primary btn-sm" href="{html_lib.escape(save_href)}" target="_blank" rel="noopener noreferrer">Save on Pinterest</a>
              <button type="button" class="btn btn-secondary btn-sm" data-copy-pin="{copy_payload}">Copy pin text</button>
            </div>
          </div>
        </article>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SaaS Onboarding &amp; Billing Ops Pack ($89 One-Time Kit)</title>
  <meta name="description" content="Own a 3-node n8n billing sync workflow, 450-row CSV schema, Notion workspace blueprint, and ROI calculator for $89 once. Live preview and Pinterest 2:3 catalog.">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="/favicon.ico">
  <link rel="alternate" type="application/rss+xml" title="Pinterest Visual Catalog Feed" href="{PUBLIC_BASE}/catalog.xml">

  <!-- Pinterest Product Rich Pin & Open Graph Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="benthepythondev Ops Packs">
  <meta property="og:title" content="{PRODUCT_NAME}">
  <meta property="og:description" content="One-time $89 operational kit for B2B SaaS ops teams: importable 3-node n8n workflow, 450-row structured billing CSV, Notion blueprint, ROI calculator, and setup playbook.">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{primary_pin}">
  <meta property="og:image:width" content="{PIN_WIDTH}">
  <meta property="og:image:height" content="{PIN_HEIGHT}">
  <meta property="og:image:alt" content="{html_lib.escape(PIN_SPECS[0]['alt'])}">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="og:availability" content="instock">
  <meta property="product:availability" content="instock">
  <meta property="product:retailer_item_id" content="{GUMROAD_PERMALINK}">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{PRODUCT_NAME} ($89 One-Time)">
  <meta name="twitter:description" content="3-node n8n billing sync workflow, 450-row CSV schema, Notion ops blueprint, ROI calculator, and playbook. Instant Gumroad ZIP download.">
  <meta name="twitter:image" content="{og_fallback}">
  <meta name="twitter:image:alt" content="SaaS Onboarding and Billing Ops Pack 5-file instant ZIP summary card">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Instrument+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->

  <script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="wordmark" href="./">SaaS Onboarding &amp; Billing Ops Pack</a>
      <nav class="top-nav" aria-label="Primary">
        <a href="#workbench">Live ROI &amp; CSV</a>
        <a href="#contents">5 Files</a>
        <a href="#visual-catalog">Pinterest Catalog</a>
        <a href="guide/">Architecture Guide</a>
        <a class="btn btn-primary btn-sm" data-gumroad-checkout href="{html_lib.escape(checkout_nav)}">Get pack &mdash; $89</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>SaaS onboarding &amp; billing ops, owned for $89</h1>
          <p class="hero-lead">
            The SaaS Onboarding &amp; Billing Ops Pack is a five-file operational kit for B2B SaaS teams.
            Import the 3-node n8n workflow, validate your mapping on 450 structured billing rows, and run your Notion onboarding ledger without monthly seat fees.
          </p>
          <div class="hero-actions">
            <a class="btn btn-primary" data-gumroad-checkout href="{html_lib.escape(checkout_hero)}">Download on Gumroad &mdash; $89 once</a>
            <a class="btn btn-secondary" href="#workbench">Inspect sample CSV &amp; ROI</a>
          </div>
          <dl class="hero-facts">
            <div class="fact">
              <dt>Instant ZIP Archive</dt>
              <dd>{ZIP_SIZE} &middot; 5 files</dd>
            </div>
            <div class="fact">
              <dt>Sample Benchmark</dt>
              <dd>{CSV_ROWS} CSV rows</dd>
            </div>
            <div class="fact">
              <dt>Refund Guarantee</dt>
              <dd>60 days, no questions</dd>
            </div>
          </dl>
        </div>

        <div class="ledger-fragment" data-ui aria-label="Live preview of the 3-node n8n workflow and billing ledger output">
          <div class="ledger-bar">
            <span>saas-onboarding-billing-ops-pack_workflow.json</span>
            <span>3 NODES &middot; 450 ROWS</span>
          </div>
          <div class="pipe-strip">
            <div class="pipe-node">
              <strong>01. Schedule Trigger</strong>
              <span>scheduleTrigger</span>
            </div>
            <div class="pipe-arrow" aria-hidden="true">&#8594;</div>
            <div class="pipe-node">
              <strong>02. Fetch Data</strong>
              <span>httpRequest</span>
            </div>
            <div class="pipe-arrow" aria-hidden="true">&#8594;</div>
            <div class="pipe-node">
              <strong>03. Upsert Sheet</strong>
              <span>googleSheets</span>
            </div>
          </div>
          <div class="mini-table-wrap">
            <table class="mini-table">
              <thead>
                <tr><th>id</th><th>entity_name</th><th>metric_value</th><th>date</th></tr>
              </thead>
              <tbody>{mini_rows_html}</tbody>
            </table>
          </div>
          <div class="ledger-foot">
            <span>Schema: id, entity_name, metric_value, currency, captured_at</span>
            <span>Gumroad VAT invoice included</span>
          </div>
        </div>
      </div>
    </section>

    <section id="workbench" class="section section-surface">
      <div class="wrap">
        <div class="section-head">
          <h2>Test the ROI calculator and billing schema before buying</h2>
          <p>Model your team's weekly reconciliation time against the $89 one-time price, or inspect sample rows and the 3-node n8n JSON structure directly in your browser.</p>
        </div>

        <div class="tab-bar" role="tablist" aria-label="Interactive pack preview">
          <button type="button" class="tab-btn" role="tab" id="tab-roi" aria-selected="true" aria-controls="panel-roi">ROI &amp; Payback Calculator</button>
          <button type="button" class="tab-btn" role="tab" id="tab-csv" aria-selected="false" aria-controls="panel-csv">Sample CSV Schema (450-row spec)</button>
          <button type="button" class="tab-btn" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">3-Node n8n JSON Preview</button>
        </div>

        <div id="panel-roi" class="tab-panel" role="tabpanel" aria-labelledby="tab-roi">
          <div class="calc-grid">
            <div class="calc-inputs">
              <div class="field-group">
                <label for="calc-accounts">New B2B accounts onboarded per week</label>
                <input id="calc-accounts" type="number" min="1" max="500" step="1" value="8">
              </div>
              <div class="field-group">
                <label for="calc-hours">Manual onboarding &amp; billing sync hours per week</label>
                <input id="calc-hours" type="number" min="0.5" max="80" step="0.5" value="4.5">
              </div>
              <div class="field-group">
                <label for="calc-rate">Loaded RevOps / Finance hourly rate (USD)</label>
                <input id="calc-rate" type="number" min="15" max="500" step="5" value="75">
              </div>
              <div class="field-group">
                <label for="calc-saas">Replaced monthly ops tool / seat spend (USD/mo)</label>
                <input id="calc-saas" type="number" min="0" max="5000" step="10" value="99">
              </div>
            </div>

            <div class="calc-output">
              <h3>Estimated Year-One Impact vs $89 One-Time Pack</h3>
              <div class="kpi-grid">
                <div class="kpi">
                  <div class="kpi-label">Annual Ops Hours Reclaimed</div>
                  <div class="kpi-num" id="out-hours">234 hrs/yr</div>
                </div>
                <div class="kpi">
                  <div class="kpi-label">Estimated Payback Period</div>
                  <div class="kpi-num accent" id="out-payback">2 days</div>
                </div>
                <div class="kpi">
                  <div class="kpi-label">Gross Annual Labor + Tool Savings</div>
                  <div class="kpi-num" id="out-annual">$18,738</div>
                </div>
                <div class="kpi">
                  <div class="kpi-label">Year-One Net After $89 Pack</div>
                  <div class="kpi-num accent" id="out-net">$18,649</div>
                </div>
              </div>
              <div class="calc-actions">
                <button type="button" class="btn btn-secondary btn-sm" id="btn-export-roi-csv">Download estimate as CSV</button>
                <a class="btn btn-primary btn-sm" data-gumroad-checkout href="{html_lib.escape(checkout_calc)}">Buy full 5-file pack &mdash; $89</a>
              </div>
              <p class="status-msg" id="calc-status" aria-live="polite"></p>
            </div>
          </div>
        </div>

        <div id="panel-csv" class="tab-panel" role="tabpanel" aria-labelledby="tab-csv" hidden>
          <div class="inspector-controls">
            <label for="sample-currency-filter"><strong>Filter currency:</strong></label>
            <select id="sample-currency-filter" style="min-height:44px;padding:8px 12px;border:1px solid #94A3B8;background:#FFF;">
              <option value="ALL">All currencies (USD, EUR, GBP)</option>
              <option value="USD">USD only</option>
              <option value="EUR">EUR only</option>
              <option value="GBP">GBP only</option>
            </select>
            <button type="button" class="btn btn-secondary btn-sm" id="btn-copy-csv">Copy 8-row CSV sample</button>
            <span class="status-msg" id="inspector-status" aria-live="polite"></span>
          </div>
          <div class="data-table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>id</th>
                  <th>entity_name</th>
                  <th>metric_value</th>
                  <th>currency</th>
                  <th>captured_at</th>
                  <th>Ops Stage</th>
                </tr>
              </thead>
              <tbody id="sample-csv-body">{sample_fallback_rows}</tbody>
            </table>
          </div>
        </div>

        <div id="panel-n8n" class="tab-panel" role="tabpanel" aria-labelledby="tab-n8n" hidden>
          <div class="inspector-controls">
            <button type="button" class="btn btn-secondary btn-sm" id="btn-copy-json">Copy workflow JSON skeleton</button>
            <a href="guide/">Read the full 3-node architecture walkthrough</a>
          </div>
          <pre class="code-block" id="n8n-json-code">{html_lib.escape(WORKFLOW_JSON_PREVIEW)}</pre>
        </div>
      </div>
    </section>

    <section id="contents" class="section">
      <div class="wrap">
        <div class="section-head">
          <h2>Exact files delivered in the {ZIP_SIZE} ZIP archive</h2>
          <p>Every filename, node count, and row count below matches the live Gumroad product package verified on {TODAY}. No locked binaries or proprietary runtime dependencies.</p>
        </div>
        <div class="data-table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Filename</th>
                <th>Format</th>
                <th>Verified Scope</th>
                <th>Operational Role</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><code>saas-onboarding-billing-ops-pack_workflow.json</code></td>
                <td>n8n JSON</td>
                <td>3 connected nodes</td>
                <td>Scheduled trigger, HTTP billing data pull, and idempotent Google Sheets upsert.</td>
              </tr>
              <tr>
                <td><code>saas-onboarding-billing-ops-pack_sample_450.csv</code></td>
                <td>UTF-8 CSV</td>
                <td>450 populated rows</td>
                <td>Structured test dataset (<code>id, entity_name, metric_value, currency, captured_at</code>) to verify mapping before live cutover.</td>
              </tr>
              <tr>
                <td><code>NOTION_TEMPLATE.md</code></td>
                <td>Markdown Blueprint</td>
                <td>Tables, pipelines &amp; alerts</td>
                <td>Database schema and filtered views for account onboarding, billing reconciliation, and ops escalations.</td>
              </tr>
              <tr>
                <td><code>saas-onboarding-billing-ops-pack_calculator.csv</code></td>
                <td>Spreadsheet CSV</td>
                <td>Editable ROI model</td>
                <td>Capacity and monthly labor savings model ready for Excel or Google Sheets.</td>
              </tr>
              <tr>
                <td><code>PLAYBOOK.md</code></td>
                <td>Markdown Guide</td>
                <td>3-step rollout checklist</td>
                <td>Credential wiring instructions, CSV schema verification, and schedule activation checklist.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="visual-catalog" class="section section-surface">
      <div class="wrap">
        <div class="section-head">
          <h2>Pinterest 2:3 visual search catalog and Rich Pin assets</h2>
          <p>Four distinct 1400&times;2100 px (2:3 vertical) visual pin mockups engineered for Pinterest Visual Search and Product/Article Rich Pins, backed by a valid RSS/XML catalog feed.</p>
        </div>

        <div class="pin-gallery">{pin_cards_html}
        </div>

        <div class="feed-strip">
          <div>
            <strong>Machine-Readable Pinterest &amp; AI Discovery Feeds</strong>
            <div style="color:var(--ink-soft);font-size:15px;margin-top:4px;">Direct endpoints for Pinterest Catalog ingestion, Rich Pin crawlers, and visual search indexers.</div>
          </div>
          <div class="feed-links">
            <a href="catalog.xml">Pinterest RSS Catalog (catalog.xml)</a>
            <a href="pinterest-catalog.json">Visual Manifest (JSON)</a>
            <a href="guide/">Article Rich Pin Guide</a>
            <a href="llms.txt">llms.txt</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <h2>How this $89 one-time pack compares to hosted SaaS billing tools</h2>
          <p>Pricing verified December 2026 from public vendor pages. Choose a hosted billing engine if you need card processing; choose this pack if you want self-owned n8n and Notion operations.</p>
        </div>

        <div class="data-table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Solution</th>
                <th>Verified Pricing (Dec 2026)</th>
                <th>Delivery Model</th>
                <th>Best Fit</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>SaaS Onboarding &amp; Billing Ops Pack</strong></td>
                <td><strong>$89 one-time</strong></td>
                <td>Self-owned n8n JSON + CSV + Notion + ROI sheet</td>
                <td>B2B SaaS ops teams already running n8n, Google Sheets, and Notion who want zero recurring seat fees.</td>
              </tr>
              <tr>
                <td>Stripe Billing</td>
                <td>0.7% of recurring volume (+ 2.9% + $0.30 card fee)</td>
                <td>Hosted subscription billing &amp; invoicing gateway</td>
                <td>Teams needing native payment collection, proration, and automated card retries.</td>
              </tr>
              <tr>
                <td>Chargebee Performance</td>
                <td>$599/month ($7,188/yr billed annually)</td>
                <td>Enterprise subscription management platform</td>
                <td>Mid-market SaaS teams needing multi-gateway dunning, CPQ, and RevRec modules.</td>
              </tr>
              <tr>
                <td>ChartMogul Pro</td>
                <td>From $99&ndash;$119/month (scales by tracked ARR)</td>
                <td>Hosted subscription analytics &amp; MRR reporting</td>
                <td>Founders wanting turnkey MRR/cohort dashboards without building internal pipelines.</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="split-2" style="margin-top:44px;">
          <div>
            <h3>Who gets immediate leverage from this pack</h3>
            <ul class="plain-list">
              <li>B2B SaaS ops managers syncing billing exports and onboarding milestones across HTTP APIs, Google Sheets, and Notion.</li>
              <li>RevOps engineers who prefer readable, editable n8n JSON over opaque black-box iPaaS templates.</li>
              <li>Founders auditing manual onboarding hours before committing to $1,200&ndash;$7,188/year analytics or billing ops subscriptions.</li>
            </ul>
          </div>
          <div>
            <h3>Honest tradeoffs: when NOT to buy</h3>
            <ul class="plain-list">
              <li>This kit is not a payment gateway or Merchant of Record &mdash; keep Stripe, Paddle, or Chargebee for charging credit cards.</li>
              <li>The 450-row CSV is structured synthetic test data for schema checks, not live customer billing records.</li>
              <li>You bring your own n8n instance (Cloud or self-hosted), HTTP billing endpoint, and Google Sheets credentials.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-surface">
      <div class="wrap">
        <div class="section-head">
          <h2>Questions buyers ask before downloading</h2>
          <p>Plain answers about delivery format, compatibility, VAT invoicing, and the 60-day refund guarantee.</p>
        </div>
        <div class="qa-grid">
          <div class="qa-item">
            <h3>What is the SaaS Onboarding &amp; Billing Ops Pack?</h3>
            <p>It is a $89 one-time digital download containing five plain-text operational assets: a 3-node n8n workflow JSON, a 450-row sample billing CSV, a Notion workspace blueprint, an ROI spreadsheet calculator, and a quickstart setup playbook.</p>
          </div>
          <div class="qa-item">
            <h3>Does the workflow work on both n8n Cloud and self-hosted n8n?</h3>
            <p>Yes. The workflow uses standard built-in nodes (<code>scheduleTrigger</code>, <code>httpRequest</code>, and <code>googleSheets</code>) with zero custom community nodes required, so it imports cleanly on both n8n Cloud and self-hosted Docker instances.</p>
          </div>
          <div class="qa-item">
            <h3>How are VAT invoices and refunds handled?</h3>
            <p>Checkout runs through Gumroad as Merchant of Record, which automatically generates EU VAT and sales tax invoices upon purchase. If the five files do not match what is documented here, request a refund within 60 days for a full return.</p>
          </div>
          <div class="qa-item">
            <h3>How does Pinterest Rich Pins sync with this page?</h3>
            <p>This page declares complete Open Graph Product Rich Pin tags (<code>og:type=product</code>, <code>product:price:amount=89.00</code>, <code>USD</code>, <code>instock</code>), Schema.org <code>Product</code> JSON-LD, four 1400&times;2100 (2:3) vertical PNGs, and a valid RSS catalog feed at <code>catalog.xml</code>.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="capture-band">
      <div class="wrap footer-row" style="align-items:center;">
        <div>
          <h2>Ready to deploy your onboarding and billing pipeline?</h2>
          <p>Download the 6.06 KB ZIP archive immediately on Gumroad, or subscribe below for schema updates and new B2B ops kits.</p>
          <div id="ie-capture-slot" style="margin-top:16px;"></div>
        </div>
        <div>
          <a class="btn btn-primary" data-gumroad-checkout href="{html_lib.escape(checkout_bottom)}">Get the 5-file pack on Gumroad &mdash; $89</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-row">
      <div>
        <strong>SaaS Onboarding &amp; Billing Ops Pack</strong> &middot; Published by benthepythondev.<br>
        Designed with the help of AI tools and verified in code. Updated {TODAY}.
      </div>
      <div class="footer-links">
        <a data-gumroad-checkout href="{html_lib.escape(checkout_bottom)}">Gumroad Storefront ($89)</a>
        <a href="guide/">n8n Architecture Guide</a>
        <a href="catalog.xml">Pinterest Catalog XML</a>
        <a href="pinterest-catalog.json">Catalog JSON</a>
        <a href="llms.txt">llms.txt</a>
      </div>
    </div>
  </footer>

  <script src="app.js" defer></script>
</body>
</html>"""


def build_article_guide_html() -> str:
    canonical = f"{PUBLIC_BASE}/guide/"
    article_pin = f"{PUBLIC_BASE}/pins/{PIN_SPECS[1]['filename']}"
    checkout_url = attributed_gumroad_url("article_rich_pin", "guide_cta")
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Gumroad Storefront", "item": f"{STOREFRONT_DOMAIN}/"},
                    {"@type": "ListItem", "position": 2, "name": PRODUCT_NAME, "item": f"{PUBLIC_BASE}/"},
                    {"@type": "ListItem", "position": 3, "name": "3-Node n8n SaaS Billing Sync Architecture Guide", "item": canonical},
                ],
            },
            {
                "@type": "Article",
                "headline": "How to Build a 3-Node n8n SaaS Onboarding and Billing Sync Pipeline",
                "description": (
                    "Step-by-step engineering guide to wiring an n8n Schedule Trigger, HTTP Request billing pull, "
                    "and idempotent Google Sheets upsert backed by a 5-column CSV schema and Notion ops views."
                ),
                "image": [article_pin, f"{PUBLIC_BASE}/pins/{PIN_SPECS[2]['filename']}"],
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Person", "name": "Ben", "url": f"{STOREFRONT_DOMAIN}/"},
                "publisher": {"@type": "Organization", "name": "benthepythondev", "url": f"{STOREFRONT_DOMAIN}/"},
                "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
            },
        ],
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>3-Node n8n SaaS Onboarding &amp; Billing Sync Architecture Guide</title>
  <meta name="description" content="Technical walkthrough for B2B SaaS ops teams: wire a 3-node n8n billing pipeline into Google Sheets and Notion using a 5-column schema and 450-row test dataset.">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="/favicon.ico">

  <!-- Pinterest Article Rich Pin & Open Graph Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="benthepythondev Ops Packs">
  <meta property="og:title" content="How to Build a 3-Node n8n SaaS Onboarding and Billing Sync Pipeline">
  <meta property="og:description" content="Architecture walkthrough covering Schedule Trigger, HTTP Request data fetch, Google Sheets upsert deduplication, 5-column CSV schema validation, and Notion ops views.">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{article_pin}">
  <meta property="og:image:width" content="{PIN_WIDTH}">
  <meta property="og:image:height" content="{PIN_HEIGHT}">
  <meta property="og:image:alt" content="{html_lib.escape(PIN_SPECS[1]['alt'])}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta property="article:author" content="Ben">
  <meta property="article:section" content="SaaS Operations">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="3-Node n8n SaaS Onboarding &amp; Billing Sync Guide">
  <meta name="twitter:description" content="Wire Schedule Trigger -> HTTP Request -> Google Sheets Upsert with a 450-row test CSV and Notion ops views.">
  <meta name="twitter:image" content="{article_pin}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Instrument+Sans:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../styles.css">

  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->

  <script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip-link" href="#main-content">Skip to article</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="wordmark" href="../">SaaS Onboarding &amp; Billing Ops Pack</a>
      <nav class="top-nav" aria-label="Primary">
        <a href="../">Product Overview</a>
        <a href="./" aria-current="page">Architecture Guide</a>
        <a href="../catalog.xml">Catalog XML</a>
        <a class="btn btn-primary btn-sm" data-gumroad-checkout href="{html_lib.escape(checkout_url)}">Get pack &mdash; $89</a>
      </nav>
    </div>
  </header>

  <main id="main-content" class="wrap article-layout">
    <article class="prose">
      <h1>Build a 3-node n8n SaaS billing sync pipeline</h1>
      <p style="margin-top:14px;font-size:15px;color:var(--ink-muted);">By Ben &middot; Published {TODAY} &middot; SaaS Operations &amp; Automation</p>

      <p style="margin-top:24px;">
        <strong>Direct answer:</strong> A reliable B2B SaaS onboarding and billing ops pipeline needs only three standard n8n nodes &mdash;
        <code>scheduleTrigger</code>, <code>httpRequest</code>, and <code>googleSheets</code> set to <code>appendOrUpdate</code> on a stable account <code>id</code>.
        Pairing that pipeline with a strict five-column CSV schema (<code>id, entity_name, metric_value, currency, captured_at</code>) and three Notion operational views eliminates weekly manual invoice reconciliation without adding recurring per-seat iPaaS or analytics fees.
      </p>

      <h2>Why billing and onboarding handoffs break between $20k and $250k MRR</h2>
      <p>
        Early-stage B2B SaaS teams usually keep payment collection inside Stripe or Paddle, track customer kickoff milestones in Notion, and reconcile invoice totals in spreadsheets before finance reviews. As soon as weekly signups cross five to ten new business accounts, three failure modes show up: duplicate rows after manual CSV exports, mismatched currency totals across USD/EUR/GBP accounts, and delayed alerts when an onboarded workspace has not yet cleared its first invoice check.
      </p>
      <p>
        Paying $599/month ($7,188/year) for an enterprise subscription platform or $99&ndash;$119/month for multi-seat revenue analytics tools solves reporting, but it does not automatically wire your internal Notion onboarding queue to a clean, auditable ledger you control. A small, deterministic n8n workflow running on a fixed schedule closes that operational gap in under an hour.
      </p>

      <h2>The 3-node n8n execution architecture</h2>
      <p>
        Keeping the workflow down to three core built-in nodes keeps failure surfaces small and makes debugging immediate for any RevOps or engineering teammate.
      </p>
      <pre class="code-block">{html_lib.escape(WORKFLOW_JSON_PREVIEW)}</pre>

      <h2>Validating your 5-column schema on 450 synthetic rows first</h2>
      <p>
        Never point a new upsert workflow directly at your production billing ledger on day one. Load the 450-row test dataset (<code>saas-onboarding-billing-ops-pack_sample_450.csv</code>) into a staging Google Sheet first and verify five invariants:
      </p>
      <ul class="plain-list">
        <li><strong>Unique primary key (<code>id</code>):</strong> Re-running the schedule twice must update existing rows in place instead of appending duplicates.</li>
        <li><strong>Normalized company label (<code>entity_name</code>):</strong> Confirm commas and legal suffixes (GmbH, Ltd, Inc) survive UTF-8 import cleanly.</li>
        <li><strong>Numeric precision (<code>metric_value</code>):</strong> Verify decimal billing amounts parse as numbers rather than text strings so sheet sums stay accurate.</li>
        <li><strong>ISO currency codes (<code>currency</code>):</strong> Separate USD, EUR, and GBP rows cleanly before calculating consolidated MRR totals.</li>
        <li><strong>UTC timestamps (<code>captured_at</code>):</strong> Standardize ISO-8601 timestamps so your Notion alert board can spot stale syncs automatically.</li>
      </ul>

      <h2>Connecting Notion operational views and ROI tracking</h2>
      <p>
        Once Google Sheets holds the idempotent ledger, structure your Notion workspace (detailed in <code>NOTION_TEMPLATE.md</code>) around three focused views: an <strong>Onboarding Queue</strong> grouped by kickoff stage, a <strong>Billing Reconciliation Ledger</strong> sorted by <code>metric_value</code> and <code>currency</code>, and an <strong>Ops Alert Board</strong> filtered to accounts awaiting invoice confirmation.
      </p>
      <p>
        Before rolling out across your team, plug your current weekly reconciliation hours and ops hourly rate into <code>saas-onboarding-billing-ops-pack_calculator.csv</code> (or test it live in the <a href="../#workbench">browser ROI calculator</a>). For most B2B SaaS teams spending four hours a week on manual onboarding and invoice checks, a one-time $89 kit reaches payback inside the first week.
      </p>

      <h2>Get the ready-to-import 5-file kit</h2>
      <p>
        Skip wiring the JSON, 450-row test sheet, Notion schema, and ROI calculator from scratch. Download the verified 6.06 KB ZIP archive directly from our Gumroad storefront with a 60-day money-back guarantee.
      </p>
      <p>
        <a class="btn btn-primary" data-gumroad-checkout href="{html_lib.escape(checkout_url)}">Download SaaS Onboarding &amp; Billing Ops Pack &mdash; $89</a>
      </p>
    </article>

    <aside class="article-rail">
      <img src="../pins/{PIN_SPECS[1]['filename']}" alt="{html_lib.escape(PIN_SPECS[1]['alt'])}" width="{PIN_WIDTH}" height="{PIN_HEIGHT}">
      <h3>Save this 3-node blueprint</h3>
      <p style="font-size:15px;color:var(--ink-soft);margin:10px 0 16px;">Pin the 1400&times;2100 vertical diagram to your SaaS Ops or n8n board, or download the complete 5-file kit.</p>
      <div style="display:grid;gap:10px;">
        <a class="btn btn-primary btn-sm" data-gumroad-checkout href="{html_lib.escape(checkout_url)}">Buy 5-file kit &mdash; $89</a>
        <a class="btn btn-secondary btn-sm" href="{html_lib.escape(pinterest_save_url(PIN_SPECS[1]))}" target="_blank" rel="noopener noreferrer">Save Pin on Pinterest</a>
        <a class="btn btn-secondary btn-sm" href="../">Back to Product Overview</a>
      </div>
    </aside>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-row">
      <div>
        <strong>SaaS Onboarding &amp; Billing Ops Pack</strong> &middot; Article Rich Pin Guide &middot; Updated {TODAY}.
      </div>
      <div class="footer-links">
        <a href="../">Product Rich Pin Page</a>
        <a data-gumroad-checkout href="{html_lib.escape(checkout_url)}">Gumroad Storefront ($89)</a>
        <a href="../catalog.xml">Pinterest Catalog XML</a>
        <a href="../llms.txt">llms.txt</a>
      </div>
    </div>
  </footer>

  <script src="../app.js" defer></script>
</body>
</html>"""


def build_catalog_xml() -> str:
    """Build valid Pinterest Catalog RSS 2.0 XML feed with Google Merchant namespace (g:*)."""
    items_xml = []
    primary_img = f"{PUBLIC_BASE}/pins/{PIN_SPECS[0]['filename']}"
    extra_imgs = [f"{PUBLIC_BASE}/pins/{p['filename']}" for p in PIN_SPECS[1:]]

    for idx, pin in enumerate(PIN_SPECS):
        item_link = attributed_gumroad_url("catalog", pin["utm_content"])
        img_url = f"{PUBLIC_BASE}/pins/{pin['filename']}"
        addl = [u for u in [primary_img, *extra_imgs] if u != img_url]
        addl_tags = "\n".join(
            f"      <g:additional_image_link>{html_lib.escape(u)}</g:additional_image_link>" for u in addl
        )
        items_xml.append(
            f"""    <item>
      <g:id>{html_lib.escape(pin['id'])}</g:id>
      <g:item_group_id>{GUMROAD_PERMALINK}</g:item_group_id>
      <title>{html_lib.escape(pin['title'])}</title>
      <description>{html_lib.escape(pin['description'])}</description>
      <link>{html_lib.escape(item_link)}</link>
      <g:link>{html_lib.escape(item_link)}</g:link>
      <g:image_link>{html_lib.escape(img_url)}</g:image_link>
{addl_tags}
      <g:availability>in stock</g:availability>
      <g:price>{PRICE_STR} USD</g:price>
      <g:condition>new</g:condition>
      <g:brand>benthepythondev</g:brand>
      <g:google_product_category>Software &gt; Computer Software &gt; Business &amp; Productivity Software</g:google_product_category>
      <g:product_type>B2B SaaS Operations &gt; n8n Workflow &amp; Notion Templates</g:product_type>
      <g:custom_label_0>factory_bundles</g:custom_label_0>
      <g:custom_label_1>{html_lib.escape(pin['rich_pin_type'])}_rich_pin</g:custom_label_1>
      <g:custom_label_2>variant_{idx + 1}</g:custom_label_2>
    </item>"""
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n'
        "  <channel>\n"
        f"    <title>{html_lib.escape(PRODUCT_NAME)} — Pinterest Visual Search Catalog</title>\n"
        f"    <link>{GUMROAD_URL}</link>\n"
        "    <description>Pinterest Product &amp; Article Rich Pin 2:3 visual catalog feed for SaaS Onboarding &amp; Billing Ops Pack ($89 one-time Gumroad digital kit).</description>\n"
        f"    <lastBuildDate>Tue, 15 Dec 2026 00:00:00 GMT</lastBuildDate>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )


def build_sitemap_xml() -> str:
    product_images = "\n".join(
        f"""    <image:image>
      <image:loc>{html_lib.escape(f"{PUBLIC_BASE}/pins/{p['filename']}")}</image:loc>
      <image:title>{html_lib.escape(p['title'])}</image:title>
      <image:caption>{html_lib.escape(p['alt'])}</image:caption>
    </image:image>"""
        for p in PIN_SPECS
    )
    guide_img = PIN_SPECS[1]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>{PUBLIC_BASE}/</loc>
    <lastmod>{TODAY}</lastmod>
{product_images}
  </url>
  <url>
    <loc>{PUBLIC_BASE}/guide/</loc>
    <lastmod>{TODAY}</lastmod>
    <image:image>
      <image:loc>{PUBLIC_BASE}/pins/{guide_img['filename']}</image:loc>
      <image:title>{html_lib.escape(guide_img['title'])}</image:title>
      <image:caption>{html_lib.escape(guide_img['alt'])}</image:caption>
    </image:image>
  </url>
</urlset>
"""


def build_llms_txt() -> str:
    pin_lines = "\n".join(
        f"- [{p['title']}]({PUBLIC_BASE}/pins/{p['filename']}): {PIN_WIDTH}x{PIN_HEIGHT} (2:3) vertical mockup for board '{p['board']}'"
        for p in PIN_SPECS
    )
    return f"""# {PRODUCT_NAME} — Pinterest Rich Pins & Visual Search Catalog

> One-time ${PRICE_USD} B2B SaaS operational kit (6.06 KB instant ZIP on Gumroad) combining an importable 3-node n8n workflow JSON, 450-row structured billing CSV dataset, Notion workspace blueprint, ROI spreadsheet calculator, and setup playbook.

## Live Storefront & Checkout
- [Buy on Gumroad (${PRICE_USD} one-time)]({GUMROAD_URL}): Verified live listing (`id={GUMROAD_PRODUCT_ID}`, 60-day money-back guarantee, Gumroad Merchant of Record VAT invoices).

## Rich Pin & Visual Catalog Surfaces
- [Product Rich Pin Landing Page]({PUBLIC_BASE}/): Open Graph `product` + Schema.org `Product` / `SoftwareApplication` JSON-LD, interactive ROI calculator, sample CSV inspector, and 4 vertical 2:3 pins.
- [Article Rich Pin Architecture Guide]({PUBLIC_BASE}/guide/): Open Graph `article` + Schema.org `Article` JSON-LD walkthrough of the 3-node n8n `Schedule Trigger -> Fetch Data -> Upsert Sheet` sync pipeline.
- [Pinterest Catalog RSS XML Feed]({PUBLIC_BASE}/catalog.xml): RSS 2.0 / Google Merchant (`g:*`) feed ready for Pinterest Business Catalog ingestion.
- [Visual Catalog JSON Manifest]({PUBLIC_BASE}/pinterest-catalog.json): Structured Pinterest API v5 syndication payloads, dHash fingerprints, and board taxonomy.
- [Image Sitemap]({PUBLIC_BASE}/sitemap.xml): XML sitemap with `<image:image>` metadata for visual search crawlers.

## 2:3 Visual Mockup Assets ({PIN_WIDTH}x{PIN_HEIGHT} px)
{pin_lines}

## Verified Package Contents ({ZIP_SIZE} ZIP)
- `saas-onboarding-billing-ops-pack_workflow.json`: 3-node n8n workflow (`scheduleTrigger` -> `httpRequest` -> `googleSheets`)
- `saas-onboarding-billing-ops-pack_sample_450.csv`: 450 populated rows (`id, entity_name, metric_value, currency, captured_at`)
- `NOTION_TEMPLATE.md`: Notion database views for tables, pipelines, and operational alerts
- `saas-onboarding-billing-ops-pack_calculator.csv`: Editable capacity and monthly savings ROI model
- `PLAYBOOK.md`: Credential wiring and schedule activation checklist
"""


def build_manifest_json(dhashes: dict[str, str], sizes: dict[str, int]) -> dict[str, Any]:
    pins_payload = []
    for p in PIN_SPECS:
        fname = p["filename"]
        media_url = f"{PUBLIC_BASE}/pins/{fname}"
        link_url = attributed_gumroad_url("pinterest_api_v5", p["utm_content"])
        pins_payload.append(
            {
                "id": p["id"],
                "filename": fname,
                "board_name": p["board"],
                "rich_pin_type": p["rich_pin_type"],
                "destination_page": p["destination_page"],
                "checkout_url": link_url,
                "media_url": media_url,
                "width": PIN_WIDTH,
                "height": PIN_HEIGHT,
                "aspect_ratio": "2:3",
                "file_bytes": sizes.get(fname, 0),
                "dhash": dhashes.get(fname, ""),
                "save_intent_url": pinterest_save_url(p),
                "pinterest_v5_payload": {
                    "title": p["title"][:100],
                    "description": p["description"][:500],
                    "alt_text": p["alt"][:500],
                    "link": p["destination_page"],
                    "media_source": {"source_type": "image_url", "url": media_url},
                },
            }
        )
    return {
        "schema_version": "1.0",
        "generated_at": PUBLISHED_ISO,
        "business": "factory_bundles",
        "asset_slug": SLUG,
        "product": {
            "name": PRODUCT_NAME,
            "gumroad_id": GUMROAD_PRODUCT_ID,
            "gumroad_url": GUMROAD_URL,
            "price_usd": PRICE_USD,
            "currency": "USD",
            "availability": "instock",
            "zip_size": ZIP_SIZE,
            "csv_rows": CSV_ROWS,
            "workflow_nodes": WORKFLOW_NODES,
        },
        "rich_pin_surfaces": {
            "product_page": f"{PUBLIC_BASE}/",
            "article_guide": f"{PUBLIC_BASE}/guide/",
            "catalog_rss_xml": f"{PUBLIC_BASE}/catalog.xml",
            "sitemap_xml": f"{PUBLIC_BASE}/sitemap.xml",
            "llms_txt": f"{PUBLIC_BASE}/llms.txt",
            "pinterest_rich_pin_validator": "https://developers.pinterest.com/tools/url-debugger/",
        },
        "syndication_policy": {
            "max_pins_per_account_per_day": MAX_PINS_PER_ACCOUNT_PER_DAY,
            "pinterest_api_endpoint": "https://api.pinterest.com/v5/pins",
            "required_scopes": ["boards:read", "boards:write", "pins:read", "pins:write", "catalogs:write"],
        },
        "pins": pins_payload,
    }


def render_all(*, dry_run: bool = False) -> list[Path]:
    planned = [
        OUT_DIR / "index.html",
        GUIDE_DIR / "index.html",
        OUT_DIR / "styles.css",
        OUT_DIR / "app.js",
        OUT_DIR / "catalog.xml",
        OUT_DIR / "sitemap.xml",
        OUT_DIR / "llms.txt",
        OUT_DIR / "pinterest-catalog.json",
        OUT_DIR / "og-1200x630.png",
        *[PINS_DIR / p["filename"] for p in PIN_SPECS],
    ]
    if dry_run:
        print(f"[DRY-RUN] Would generate {len(planned)} artifacts under {OUT_DIR}:")
        for path in planned:
            print(f"  - {path.relative_to(REPO_ROOT)}")
        print(f"[DRY-RUN] Checkout target: {GUMROAD_URL} (${PRICE_USD} one-time)")
        print(f"[DRY-RUN] 2:3 Pin dimensions: {PIN_WIDTH}x{PIN_HEIGHT} px ({len(PIN_SPECS)} unique visuals)")
        return planned

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PINS_DIR.mkdir(parents=True, exist_ok=True)
    GUIDE_DIR.mkdir(parents=True, exist_ok=True)

    pin_builders = {
        "pin-01-overview-2x3.png": build_pin_01_html,
        "pin-02-n8n-pipeline-2x3.png": build_pin_02_html,
        "pin-03-schema-notion-2x3.png": build_pin_03_html,
        "pin-04-roi-benchmark-2x3.png": build_pin_04_html,
    }

    dhashes: dict[str, str] = {}
    sizes: dict[str, int] = {}
    for fname, builder in pin_builders.items():
        dest = PINS_DIR / fname
        render_html_to_png(builder(), dest, PIN_WIDTH, PIN_HEIGHT)
        dhashes[fname] = compute_dhash(dest)
        sizes[fname] = dest.stat().st_size
        print(f"RENDERED {dest.relative_to(REPO_ROOT)} ({PIN_WIDTH}x{PIN_HEIGHT}, {sizes[fname]} bytes, dhash={dhashes[fname]})")

    og_dest = OUT_DIR / "og-1200x630.png"
    render_html_to_png(build_og_1200x630_html(), og_dest, OG_WIDTH, OG_HEIGHT)
    print(f"RENDERED {og_dest.relative_to(REPO_ROOT)} ({OG_WIDTH}x{OG_HEIGHT}, {og_dest.stat().st_size} bytes)")

    (OUT_DIR / "styles.css").write_text(build_styles_css(), encoding="utf-8")
    (OUT_DIR / "app.js").write_text(build_app_js(), encoding="utf-8")
    (OUT_DIR / "index.html").write_text(build_product_page_html(), encoding="utf-8")
    (GUIDE_DIR / "index.html").write_text(build_article_guide_html(), encoding="utf-8")
    (OUT_DIR / "catalog.xml").write_text(build_catalog_xml(), encoding="utf-8")
    (OUT_DIR / "sitemap.xml").write_text(build_sitemap_xml(), encoding="utf-8")
    (OUT_DIR / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")
    (OUT_DIR / "pinterest-catalog.json").write_text(
        json.dumps(build_manifest_json(dhashes, sizes), indent=2) + "\n", encoding="utf-8"
    )
    print(f"BUILT {len(planned)} artifacts under {OUT_DIR.relative_to(REPO_ROOT)}")
    return planned


def verify_all(*, check_live_gumroad: bool = False) -> list[str]:
    errors: list[str] = []

    required = [
        OUT_DIR / "index.html",
        GUIDE_DIR / "index.html",
        OUT_DIR / "styles.css",
        OUT_DIR / "app.js",
        OUT_DIR / "catalog.xml",
        OUT_DIR / "sitemap.xml",
        OUT_DIR / "llms.txt",
        OUT_DIR / "pinterest-catalog.json",
        OUT_DIR / "og-1200x630.png",
        *[PINS_DIR / p["filename"] for p in PIN_SPECS],
    ]
    for path in required:
        if not path.is_file():
            errors.append(f"Missing required artifact: {path}")
    if errors:
        return errors

    # 1. Verify 2:3 pin image dimensions, file size, and dHash uniqueness
    pin_dhashes: dict[str, str] = {}
    for p in PIN_SPECS:
        fpath = PINS_DIR / p["filename"]
        w, h = read_png_dimensions(fpath)
        if (w, h) != (PIN_WIDTH, PIN_HEIGHT):
            errors.append(f"{p['filename']} has size {(w, h)}, expected {(PIN_WIDTH, PIN_HEIGHT)}")
        ratio = w / h
        if abs(ratio - (2 / 3)) > 0.001:
            errors.append(f"{p['filename']} aspect ratio {ratio:.4f} is not 2:3")
        if fpath.stat().st_size > 2_500_000:
            errors.append(f"{p['filename']} exceeds 2.5 MB ({fpath.stat().st_size} bytes)")
        pin_dhashes[p["filename"]] = compute_dhash(fpath)

    names = list(pin_dhashes.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            dist = hamming_distance(pin_dhashes[names[i]], pin_dhashes[names[j]])
            if dist <= DHASH_MIN_DISTANCE:
                errors.append(f"Near-duplicate pins {names[i]} vs {names[j]}: dHash distance {dist} <= {DHASH_MIN_DISTANCE}")
        for reg_name, reg_hash in KNOWN_REGISTRY_DHASHES.items():
            dist = hamming_distance(pin_dhashes[names[i]], reg_hash)
            if dist <= DHASH_MIN_DISTANCE:
                errors.append(f"Pin {names[i]} collides with existing cover {reg_name}: dHash distance {dist}")

    # 2. Verify Product Rich Pin HTML
    prod_html = (OUT_DIR / "index.html").read_text(encoding="utf-8")
    for needle in (
        'property="og:type" content="product"',
        'property="product:price:amount" content="89.00"',
        'property="product:price:currency" content="USD"',
        'property="og:availability" content="instock"',
        f'property="product:retailer_item_id" content="{GUMROAD_PERMALINK}"',
        GTM_ID,
        GUMROAD_URL,
        "data-gumroad-checkout",
    ):
        if needle not in prod_html:
            errors.append(f"Product page missing required marker: {needle}")

    prod_ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', prod_html, re.S)
    if not prod_ld:
        errors.append("Product page missing JSON-LD")
    else:
        graph = json.loads(prod_ld[0]).get("@graph", [])
        types = {node.get("@type") for node in graph}
        for req_type in ("Product", "SoftwareApplication", "BreadcrumbList", "ImageObject"):
            if req_type not in types:
                errors.append(f"Product JSON-LD missing @type {req_type}")

    # 3. Verify Article Rich Pin HTML
    guide_html = (GUIDE_DIR / "index.html").read_text(encoding="utf-8")
    for needle in (
        'property="og:type" content="article"',
        'property="article:published_time"',
        'property="article:author" content="Ben"',
        GTM_ID,
        GUMROAD_URL,
    ):
        if needle not in guide_html:
            errors.append(f"Article guide missing required marker: {needle}")
    guide_ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', guide_html, re.S)
    if not guide_ld or "Article" not in {n.get("@type") for n in json.loads(guide_ld[0]).get("@graph", [])}:
        errors.append("Article guide missing Schema.org Article JSON-LD")

    # 4. Verify Pinterest Catalog RSS XML
    try:
        root = ET.fromstring((OUT_DIR / "catalog.xml").read_text(encoding="utf-8"))
        ns = {"g": "http://base.google.com/ns/1.0"}
        items = root.findall("./channel/item")
        if len(items) != len(PIN_SPECS):
            errors.append(f"catalog.xml has {len(items)} items, expected {len(PIN_SPECS)}")
        for item in items:
            price = item.findtext("g:price", default="", namespaces=ns)
            avail = item.findtext("g:availability", default="", namespaces=ns)
            link = item.findtext("g:link", default="", namespaces=ns)
            img = item.findtext("g:image_link", default="", namespaces=ns)
            if price != f"{PRICE_STR} USD":
                errors.append(f"catalog.xml wrong price: {price}")
            if avail != "in stock":
                errors.append(f"catalog.xml wrong availability: {avail}")
            if not link.startswith(GUMROAD_URL):
                errors.append(f"catalog.xml link does not target live Gumroad URL: {link}")
            if not img.startswith(f"{PUBLIC_BASE}/pins/"):
                errors.append(f"catalog.xml image_link invalid: {img}")
    except ET.ParseError as exc:
        errors.append(f"Invalid catalog.xml: {exc}")

    # 5. Verify XML Sitemap
    try:
        sm = ET.fromstring((OUT_DIR / "sitemap.xml").read_text(encoding="utf-8"))
        sm_ns = {
            "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "img": "http://www.google.com/schemas/sitemap-image/1.1",
        }
        locs = [el.text for el in sm.findall("sm:url/sm:loc", sm_ns)]
        if f"{PUBLIC_BASE}/" not in locs or f"{PUBLIC_BASE}/guide/" not in locs:
            errors.append(f"sitemap.xml missing expected page locs: {locs}")
        img_locs = [el.text for el in sm.findall("sm:url/img:image/img:loc", sm_ns)]
        if len(img_locs) < len(PIN_SPECS):
            errors.append(f"sitemap.xml image count {len(img_locs)} < {len(PIN_SPECS)}")
    except ET.ParseError as exc:
        errors.append(f"Invalid sitemap.xml: {exc}")

    # 6. Verify manifest JSON & dHash alignment
    manifest = json.loads((OUT_DIR / "pinterest-catalog.json").read_text(encoding="utf-8"))
    if len(manifest.get("pins", [])) != len(PIN_SPECS):
        errors.append("pinterest-catalog.json pin count mismatch")
    for p in manifest.get("pins", []):
        if p.get("dhash") != pin_dhashes.get(p["filename"]):
            errors.append(f"Manifest dHash mismatch for {p['filename']}")

    # 7. Optional live Gumroad check
    if check_live_gumroad:
        req = urllib.request.Request(
            GUMROAD_URL,
            headers={"User-Agent": "Mozilla/5.0", "X-IE-Probe": "1"},
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = resp.read().decode("utf-8", errors="ignore")
                if resp.status != 200:
                    errors.append(f"Live Gumroad URL returned HTTP {resp.status}")
                if "89.0" not in body and "$89" not in body:
                    errors.append("Live Gumroad page did not show expected $89 price")
        except Exception as exc:
            errors.append(f"Live Gumroad probe failed: {exc}")

    return errors


def read_pinterest_token() -> str:
    tok = os.environ.get("PINTEREST_ACCESS_TOKEN", "").strip()
    if tok:
        return tok
    if PINTEREST_TOKEN_FILE.is_file():
        return PINTEREST_TOKEN_FILE.read_text(encoding="utf-8").strip()
    return ""


def syndicate_pinterest(*, execute: bool = False, board_id: str = "") -> int:
    manifest = json.loads((OUT_DIR / "pinterest-catalog.json").read_text(encoding="utf-8"))
    pins = manifest["pins"][:MAX_PINS_PER_ACCOUNT_PER_DAY]
    if not execute:
        print(f"[DRY-RUN] Would syndicate {len(pins)} of {len(manifest['pins'])} pins (daily cap = {MAX_PINS_PER_ACCOUNT_PER_DAY}/account/day):")
        for p in pins:
            print(f"  - {p['id']}: {p['pinterest_v5_payload']['title']} -> {p['destination_page']}")
        print(f"[DRY-RUN] Pinterest Catalog feed URL to register in Pinterest Business: {PUBLIC_BASE}/catalog.xml")
        return 0

    token = read_pinterest_token()
    if not token:
        print("Missing PINTEREST_ACCESS_TOKEN (env or ~/.secrets/pinterest-token.txt).", file=sys.stderr)
        return 2

    # Verify token scopes with a read call first
    req = urllib.request.Request(
        "https://api.pinterest.com/v5/user_account",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        acct = json.loads(resp.read().decode("utf-8"))
    print(f"Verified Pinterest account: {acct.get('username')} (type={acct.get('account_type')})")

    target_board = board_id
    if not target_board:
        breq = urllib.request.Request(
            "https://api.pinterest.com/v5/boards?page_size=25",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
        )
        with urllib.request.urlopen(breq, timeout=20) as resp:
            boards = json.loads(resp.read().decode("utf-8")).get("items", [])
        for b in boards:
            if b.get("name", "").lower() == "saas operations & billing templates":
                target_board = b["id"]
                break
        if not target_board:
            create_body = json.dumps(
                {
                    "name": "SaaS Operations & Billing Templates",
                    "description": "n8n workflows, Notion ops blueprints, and CSV templates for B2B SaaS teams.",
                    "privacy": "PUBLIC",
                }
            ).encode("utf-8")
            creq = urllib.request.Request(
                "https://api.pinterest.com/v5/boards",
                data=create_body,
                method="POST",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
            )
            with urllib.request.urlopen(creq, timeout=20) as resp:
                target_board = json.loads(resp.read().decode("utf-8"))["id"]

    created = []
    for p in pins:
        payload = dict(p["pinterest_v5_payload"])
        payload["board_id"] = target_board
        preq = urllib.request.Request(
            "https://api.pinterest.com/v5/pins",
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(preq, timeout=25) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        created.append({"id": res.get("id"), "pin_key": p["id"], "url": f"https://www.pinterest.com/pin/{res.get('id')}/"})
        print(f"PUBLISHED {p['id']} -> https://www.pinterest.com/pin/{res.get('id')}/")

    receipt = OUT_DIR / "syndication-receipt.json"
    receipt.write_text(
        json.dumps({"published_at": datetime.now(timezone.utc).isoformat(), "board_id": target_board, "pins": created}, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & verify Pinterest Rich Pins + 2:3 Visual Catalog.")
    parser.add_argument("--dry-run", action="store_true", help="Preview outputs without writing files")
    parser.add_argument("--render", action="store_true", help="Generate HTML, CSS, JS, XML, JSON, and 2:3 PNG pins")
    parser.add_argument("--verify", action="store_true", help="Verify all local artifacts, dHashes, schemas, and XML")
    parser.add_argument("--check-live", action="store_true", help="Also verify live Gumroad HTTP 200 and $89 price")
    parser.add_argument("--syndicate", action="store_true", help="Syndicate pins to Pinterest API v5 (dry-run unless --execute)")
    parser.add_argument("--execute", action="store_true", help="Execute live Pinterest API v5 publishing with --syndicate")
    parser.add_argument("--board-id", default="", help="Optional Pinterest board ID for --syndicate --execute")
    args = parser.parse_args()

    if args.syndicate:
        return syndicate_pinterest(execute=args.execute, board_id=args.board_id)

    if args.render:
        render_all(dry_run=args.dry_run)
        if not args.dry_run and not args.verify:
            errs = verify_all(check_live_gumroad=args.check_live)
            if errs:
                for e in errs:
                    print(f"VERIFY FAIL: {e}", file=sys.stderr)
                return 1
            print("VERIFY PASS: all Rich Pin tags, JSON-LD, XML feeds, and 2:3 PNG dHashes verified.")
        return 0

    if args.verify:
        errs = verify_all(check_live_gumroad=args.check_live)
        if errs:
            for e in errs:
                print(f"VERIFY FAIL: {e}", file=sys.stderr)
            return 1
        print("VERIFY PASS: all Rich Pin tags, JSON-LD, XML feeds, and 2:3 PNG dHashes verified.")
        return 0

    # Default: dry-run
    render_all(dry_run=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
