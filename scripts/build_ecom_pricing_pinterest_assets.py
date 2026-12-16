#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, and Pinterest Catalog feeds (CSV, RSS/XML, JSON)
for the E-Commerce Competitor Pricing & SKU Audit Pack ($59 one-time, Gumroad /l/oncwp).

Generates under packs/ecom-catalog-pricing-pack/:
  - index.html                        (Owned-domain Product Rich Pin landing page)
  - guide/index.html                  (Owned-domain Article Rich Pin walkthrough)
  - pinterest-catalog.csv             (Pinterest Visual Catalog CSV feed)
  - catalog.xml                       (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json            (Structured catalog manifest + SHA256 + dHashes)
  - pin-sku-audit-sheet-2x3.png       (1400x2100 HiDPI 2:3 PNG)
  - pin-sku-audit-sheet-2x3.webp      (1000x1500 fast WebP < 150 KB)
  - pin-n8n-shopify-pipeline-2x3.png / .webp
  - pin-saas-cost-benchmark-2x3.png / .webp
And Markdown twin:
  - packs/ecom-catalog-pricing-pack.md

Usage:
  python3 scripts/build_ecom_pricing_pinterest_assets.py --dry-run
  python3 scripts/build_ecom_pricing_pinterest_assets.py --write
  python3 scripts/build_ecom_pricing_pinterest_assets.py --verify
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
CONFIG_PATH = ROOT / "config" / "ecom-catalog-pricing-pack.json"
PREVIEW_CSV_PATH = ROOT / "data" / "ecom-catalog-pricing-pack" / "preview.csv"

SLUG = "ecom-catalog-pricing-pack"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
SISTER_GUIDE_URL = f"{SITE_ORIGIN}/packs/ecommerce-competitor-pricing-sku-audit/"
STARTER_REPO_URL = "https://github.com/benthepythondev00/ecom-catalog-pricing-pack-starter"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/oncwp"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-16"
PUBLISHED_ISO = "2026-12-16T00:00:00Z"

PRODUCT_NAME = "E-Commerce Competitor Pricing & SKU Audit Pack"
PRICE_USD = 59
PRICE_STR = "59.00"
ZIP_SIZE = "28.9 KB"
CSV_ROWS = 750
CSV_COLS = 16
WORKFLOW_NODES = 5

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing cover dHashes for this pack in the visual registry (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
    "bundle-ecom-catalog-pricing-pack-preview": "535500415911786e",
    "wholesaler-pin-deal-pipeline": "c484c4c48486c6cc",
}

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "ecom-pricing-pin-01-sku-audit-sheet",
        "stem": "pin-sku-audit-sheet-2x3",
        "rich_pin_type": "product",
        "title": "E-Commerce SKU Margin, Price Gap & MAP Audit Sheet ($59 One-Time)",
        "pin_title": "E-Commerce SKU Margin, Price Gap & MAP Audit Pack ($59 One-Time)",
        "description": (
            "Audit 750 Shopify or DTC SKUs for gross margin, competitor price gap, and MAP floor violations "
            "without a $99-$399/mo subscription. Includes 750-row 16-column CSV, 5-node n8n Shopify workflow JSON, "
            "2-database Notion tracker, ROI payback calculator, and setup playbook. Instant 28.9 KB ZIP on Gumroad."
        ),
        "alt": (
            "Vertical 2:3 ledger preview of the E-Commerce Competitor Pricing and SKU Audit Pack showing real "
            "sample SKU rows with competitor price, gross margin percentage, price gap, and below-MAP flags at $59 one-time."
        ),
        "caption": "Product Rich Pin mockup: 16-column SKU margin, rival price gap, and MAP floor audit sheet.",
        "destination": CANONICAL,
        "utm_content": "pin_01_sku_audit_sheet",
        "custom_label_0": "sku_audit_csv",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "ecom-pricing-pin-02-n8n-shopify-pipeline",
        "stem": "pin-n8n-shopify-pipeline-2x3",
        "rich_pin_type": "article",
        "title": "5-Node n8n Shopify Catalog Margin & Google Sheets Append Workflow",
        "pin_title": "5-Node n8n Shopify SKU Margin & MAP Audit Workflow Template",
        "description": (
            "Technical architecture guide and importable 5-node n8n JSON workflow for Shopify catalog teams: "
            "daily schedule trigger, settings, Shopify Admin API read_products fetch, Code node computing variant "
            "gross margin, and Google Sheets append, paired with a 3-view Notion tracker."
        ),
        "alt": (
            "Vertical 2:3 dark architectural blueprint of the 5-node Shopify catalog margin n8n workflow feeding "
            "a 16-column Google Sheet and 3-view Notion MAP and low-margin audit workspace."
        ),
        "caption": "Article Rich Pin mockup: 5-node Shopify read_products n8n workflow and Notion 3-view schema.",
        "destination": GUIDE_CANONICAL,
        "utm_content": "pin_02_n8n_shopify_pipeline",
        "custom_label_0": "n8n_shopify_workflow",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "ecom-pricing-pin-03-saas-cost-benchmark",
        "stem": "pin-saas-cost-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "One-Time $59 SKU Audit Kit vs $1,188-$5,988/Yr Repricing SaaS",
        "pin_title": "$59 One-Time SKU Audit Kit vs $1,188+/Yr Price Monitoring SaaS",
        "description": (
            "Honest Year-1 cost benchmark comparing a one-time $59 SKU audit kit against recurring price monitoring "
            "subscriptions (Prisync $99-$399/mo, Priceva $0-$199/mo, Repricer.com $99-$499/mo, verified Dec 2026). "
            "Ideal when you already have distributor price sheets and run weekly or monthly catalog checks."
        ),
        "alt": (
            "Vertical 2:3 Year-1 cost benchmark chart comparing the $59 one-time E-Commerce SKU Audit Pack against "
            "Prisync, Priceva, and Repricer.com annual subscription costs with payback formula."
        ),
        "caption": "Visual search benchmark pin: Year-1 cost comparison vs recurring repricing subscriptions.",
        "destination": f"{CANONICAL}#compare",
        "utm_content": "pin_03_saas_cost_benchmark",
        "custom_label_0": "saas_cost_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

WORKFLOW_JSON_PREVIEW = json.dumps(
    {
        "name": "Shopify SKU Margin & Audit Append",
        "active": False,
        "nodes": [
            {"id": "1", "name": "Daily Catalog Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
            {"id": "2", "name": "Store & Margin Settings", "type": "n8n-nodes-base.set"},
            {"id": "3", "name": "Fetch Shopify Catalog", "type": "n8n-nodes-base.httpRequest"},
            {"id": "4", "name": "Compute Variant Margin & Gap", "type": "n8n-nodes-base.code"},
            {"id": "5", "name": "Append Audit Row to Sheets", "type": "n8n-nodes-base.googleSheets"},
        ],
        "connections": {
            "Daily Catalog Trigger": {"main": [[{"node": "Store & Margin Settings", "type": "main", "index": 0}]]},
            "Store & Margin Settings": {"main": [[{"node": "Fetch Shopify Catalog", "type": "main", "index": 0}]]},
            "Fetch Shopify Catalog": {"main": [[{"node": "Compute Variant Margin & Gap", "type": "main", "index": 0}]]},
            "Compute Variant Margin & Gap": {"main": [[{"node": "Append Audit Row to Sheets", "type": "main", "index": 0}]]},
        },
    },
    indent=2,
)

NOTION_VIEWS = [
    "Below-MAP Alert View — filtered to below_map = yes so channel-floor conflicts surface first.",
    "Low-Margin SKU Table — sorted ascending by margin_pct to catch SKUs under 30% gross margin.",
    "Stock & Price-Gap Board — grouped by stock_status and gap_pct for weekly catalog review.",
]

DELIVERABLES = [
    (
        "SKU Audit Sheet (ecom-catalog-pricing-pack_sku_audit_750.csv)",
        "750 rows, 16 columns",
        "One row per SKU and competitor: rival price, our price, landed unit cost, gross margin ($ and %), "
        "price gap ($ and %), MAP floor, below-MAP flag, stock state, and capture timestamp.",
    ),
    (
        "Importable n8n Workflow (ecom-catalog-pricing-pack_workflow.json)",
        "5 working nodes + setup note",
        "Daily schedule trigger, settings node, Shopify Admin API catalog fetch (read_products), Code node "
        "computing gross margin per variant, and Google Sheets append. Never scrapes rival websites.",
    ),
    (
        "Notion Tracker Blueprint (NOTION_TEMPLATE.md)",
        "2 databases, 3 saved views",
        "Exact property types and formula text for margin, price gap, and below-MAP flags, plus three "
        "saved views built for a weekly merchandising review.",
    ),
    (
        "ROI Payback Calculator (ecom-catalog-pricing-pack_calculator.csv)",
        "Editable formulas written out",
        "Input your SKU audit count, minutes per check, hourly team rate, and pack price to calculate "
        "monthly hours saved, payback weeks, and Year-1 savings.",
    ),
    (
        "Setup Playbook (PLAYBOOK.md)",
        "10-minute rollout checklist",
        "Step-by-step Shopify Admin API token setup, Google Sheet column mapping, n8n import order, "
        "explicit scope limits, and 60-day refund terms.",
    ),
]

COMPETITORS = [
    (
        "This Pack (Gumroad)",
        "$59 once",
        "$59",
        "5-node n8n JSON + 16-col CSV + Notion blueprint",
        "Weekly or monthly SKU margin and MAP audits using your own catalog and distributor sheets",
        "Does not scrape rival websites automatically",
    ),
    (
        "Prisync",
        "$99-$399/mo",
        "$1,188-$4,788",
        "Hosted SaaS monitoring (100-5,000 SKUs)",
        "Teams needing automated 3x/day scraping of competitor URLs and dynamic repricing rules",
        "Recurring monthly subscription ($1,188/yr minimum)",
    ),
    (
        "Priceva",
        "$0-$199/mo",
        "$0-$2,388",
        "Hosted SaaS with metered price checks",
        "Teams wanting managed competitor tracking with a small free Starter tier",
        "Metered check caps; $99-$199/mo Business/Pro tiers",
    ),
    (
        "Repricer.com",
        "$99-$499/mo",
        "$1,188-$5,988",
        "Automated marketplace Buy Box repricer",
        "High-volume Amazon, eBay, and Walmart sellers competing for the Buy Box",
        "Built for marketplace Buy Box automation, not DTC margin audits",
    ),
]

TRADEOFFS = [
    (
        "No competitor site scraping",
        "The n8n workflow reads your own Shopify catalog via read_products. Competitor prices stay blank "
        "until you paste a distributor sheet, manual spot-check, or paid feed you already own.",
    ),
    (
        "Fictional 750-row sample dataset",
        "Every SKU, brand, and rival price in the 750-row CSV is generated sample data for testing schemas, "
        "formulas, and Notion views before you import your real catalog.",
    ),
    (
        "Self-hosted n8n and Google Sheets required for automation",
        "Nothing runs on hosted servers on our side. The CSV sheet, Notion blueprint, and ROI calculator "
        "work standalone in Excel or Google Sheets without n8n.",
    ),
    (
        "Single-team internal license",
        "Covers unlimited internal catalog audits inside one company. Resale or redistribution of the files "
        "is not permitted; agencies running client audits buy one pack per client team.",
    ),
]

FAQS = [
    (
        "Does the E-Commerce Competitor Pricing & SKU Audit Pack scrape competitor websites?",
        "No. The 5-node n8n workflow reads your own Shopify catalog using a read_products Admin API token and "
        "appends variant rows to Google Sheets. You supply competitor prices from your own distributor sheet, "
        "manual spot-checks, or a licensed price feed.",
    ),
    (
        "Are the 750 sample rows live retail prices?",
        "No. All 750 rows across the 16 columns are generated fictional sample data so you can verify margin, "
        "price-gap, and below-MAP formulas before replacing them with your own store export.",
    ),
    (
        "What tools do I need to use the pack?",
        "Google Sheets or Excel opens the 750-row audit CSV and ROI calculator immediately. To run the "
        "automated catalog sync, you need n8n (Cloud or self-hosted), a Google Sheet, and a Shopify Admin "
        "API token with read_products scope.",
    ),
    (
        "How does this compare to Prisync, Priceva, or Repricer.com?",
        "Those tools are recurring $99-$499/month subscriptions that actively crawl competitor URLs or reprice "
        "Amazon Buy Box listings. This $59 one-time kit is for teams that already have rival price inputs "
        "and want clean margin, gap, and MAP audit plumbing they own forever.",
    ),
    (
        "What is the refund guarantee?",
        "Every purchase includes a 60-day money-back guarantee. Write to benthepythondev0@gmail.com with "
        "your Gumroad receipt within 60 days for a full refund.",
    ),
]


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def load_preview_rows() -> tuple[list[str], list[dict[str, str]]]:
    with PREVIEW_CSV_PATH.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = list(reader.fieldnames or [])
        rows = list(reader)
    return headers, rows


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
            "description": f"{pin['pin_title']} — {pin['description']}",
        }
    )


def _pin_1_html(rows: list[dict[str, str]]) -> str:
    """Pin 1 (Light Architectural Paper Ledger): Real SKU Margin, Gap & MAP Audit Sheet."""
    pick = [rows[0], rows[1], rows[2], rows[3], rows[4], rows[8], rows[12], rows[15]]
    tr_html = []
    for r in pick:
        gap = float(r["gap_pct"])
        margin = float(r["margin_pct"])
        below = r["below_map"].strip().lower() == "yes"
        gap_cls = "ok" if gap < 0 else "warn"
        margin_cls = "alert" if margin < 30 else ""
        map_badge = '<span class="flag yes">BELOW MAP</span>' if below else '<span class="flag no">OK</span>'
        tr_html.append(
            f"<tr>"
            f"<td class='mono bold'>{html.escape(r['sku'])}</td>"
            f"<td class='name'>{html.escape(r['product_name'].split(',')[0])}</td>"
            f"<td class='num mono'>${float(r['competitor_price_usd']):.2f}</td>"
            f"<td class='num mono bold'>${float(r['our_price_usd']):.2f}</td>"
            f"<td class='num mono {gap_cls}'>{gap:+.1f}%</td>"
            f"<td class='num mono {margin_cls}'>{margin:.1f}%</td>"
            f"<td class='center'>{map_badge}</td>"
            f"</tr>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Public+Sans:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #F5F4EF; color: #171715; font-family: 'Public Sans', system-ui, sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; padding: 72px 76px 68px; display: flex; flex-direction: column; justify-content: space-between; border: 14px solid #171715; background: #F5F4EF; }}
  .top-bar {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 4px solid #171715; padding-bottom: 26px; }}
  .brand {{ display: flex; align-items: center; gap: 18px; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 32px; letter-spacing: -0.02em; }}
  .mark {{ width: 52px; height: 52px; background: #171715; color: #F5BE2E; display: grid; place-items: center; font-size: 24px; font-weight: 700; }}
  .price-tag {{ background: #F5BE2E; color: #171715; border: 3px solid #171715; padding: 14px 26px; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 34px; letter-spacing: -0.02em; }}
  .hero {{ margin-top: 44px; }}
  h1 {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 86px; line-height: 1.01; letter-spacing: -0.035em; color: #171715; max-width: 1220px; }}
  .sub {{ margin-top: 26px; font-size: 33px; line-height: 1.38; color: #3D3D38; max-width: 1180px; font-weight: 400; }}
  .sheet {{ margin-top: 42px; background: #FFFFFF; border: 4px solid #171715; }}
  .sheet-bar {{ background: #171715; color: #F5F4EF; padding: 20px 28px; display: flex; justify-content: space-between; align-items: center; font-family: 'JetBrains Mono', monospace; font-size: 22px; }}
  .sheet-bar .gold {{ color: #F5BE2E; font-weight: 700; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 23px; }}
  th {{ text-align: left; padding: 18px 16px; background: #ECEAE1; border-bottom: 3px solid #171715; font-weight: 700; font-size: 20px; color: #171715; }}
  td {{ padding: 20px 16px; border-bottom: 2px solid #D8D6CC; vertical-align: middle; }}
  tr:last-child td {{ border-bottom: none; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .bold {{ font-weight: 700; }}
  .num {{ text-align: right; }}
  .center {{ text-align: center; }}
  .name {{ font-weight: 600; color: #171715; }}
  .ok {{ color: #124E38; font-weight: 700; }}
  .warn {{ color: #9A4A12; font-weight: 700; }}
  .alert {{ color: #9A4A12; font-weight: 700; background: #FDF0E6; }}
  .flag {{ display: inline-block; padding: 6px 12px; font-family: 'JetBrains Mono', monospace; font-size: 18px; font-weight: 700; }}
  .flag.yes {{ background: #9A4A12; color: #FFFFFF; }}
  .flag.no {{ background: #E4EDE8; color: #124E38; }}
  .callout {{ margin-top: 30px; background: #ECEAE1; border-left: 8px solid #124E38; padding: 24px 28px; font-size: 26px; line-height: 1.42; color: #171715; }}
  .callout strong {{ color: #124E38; }}
  .files-grid {{ margin-top: 34px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; }}
  .fbox {{ background: #FFFFFF; border: 3px solid #171715; padding: 20px 18px; }}
  .fbox b {{ display: block; font-family: 'Space Grotesk', sans-serif; font-size: 26px; line-height: 1.1; color: #171715; }}
  .fbox span {{ display: block; margin-top: 8px; font-size: 20px; color: #4B4B45; line-height: 1.3; }}
  .footer {{ margin-top: 34px; border-top: 4px solid #171715; padding-top: 24px; display: flex; justify-content: space-between; align-items: center; }}
  .foot-url {{ font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700; color: #124E38; }}
  .foot-meta {{ font-size: 24px; color: #4B4B45; font-weight: 600; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="top-bar">
        <div class="brand"><span class="mark">LR</span><span>E-Commerce Pricing &amp; SKU Audit Pack</span></div>
        <div class="price-tag">$59 One-Time</div>
      </div>

      <div class="hero">
        <h1>Audit 750 SKUs for margin, price gap &amp; MAP floors.</h1>
        <p class="sub">Stop paying $99 to $399 every month just to spot under-margin SKUs and MAP conflicts. Import the sheet, run the 5-node Shopify n8n workflow, own the files forever.</p>
      </div>

      <div class="sheet">
        <div class="sheet-bar">
          <span>ecom-catalog-pricing-pack_sku_audit_750.csv</span>
          <span class="gold">16 COLUMNS · 750 SAMPLE ROWS</span>
        </div>
        <table>
          <thead>
            <tr>
              <th>SKU</th>
              <th>Product</th>
              <th class="num">Rival</th>
              <th class="num">Ours</th>
              <th class="num">Gap</th>
              <th class="num">Margin</th>
              <th class="center">MAP Floor</th>
            </tr>
          </thead>
          <tbody>
            {"".join(tr_html)}
          </tbody>
        </table>
      </div>

      <div class="callout">
        <strong>Row 1 insight (BE-1001):</strong> Pricing $1.16 cheaper than Juniper Row (-6.8%) still violates a $16.43 MAP floor while keeping 50.9% gross margin. One sheet catches both margin erosion and channel conflicts at once.
      </div>

      <div class="files-grid">
        <div class="fbox"><b>750-Row CSV</b><span>16 audit columns</span></div>
        <div class="fbox"><b>5-Node n8n</b><span>Shopify JSON</span></div>
        <div class="fbox"><b>Notion Kit</b><span>2 DBs, 3 views</span></div>
        <div class="fbox"><b>ROI Sheet</b><span>Payback math</span></div>
        <div class="fbox"><b>Playbook</b><span>10-min setup</span></div>
      </div>
    </div>

    <div class="footer">
      <div class="foot-url">listingrail.com/packs/ecom-catalog-pricing-pack/</div>
      <div class="foot-meta">Instant 28.9 KB ZIP · 60-day guarantee</div>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (Deep Blueprint Charcoal + Signal Gold): 5-Node Shopify n8n Pipeline & Notion Blueprint."""
    nodes = [
        ("1", "Daily Catalog Trigger", "n8n-nodes-base.scheduleTrigger", "Runs on your chosen cadence (daily or weekly audit window)."),
        ("2", "Store & Margin Settings", "n8n-nodes-base.set", "Sets store domain, Google Sheet ID, tab name, and margin floor."),
        ("3", "Fetch Shopify Catalog", "n8n-nodes-base.httpRequest", "Calls your own Shopify Admin API with read_products scope."),
        ("4", "Compute Variant Margin & Gap", "n8n-nodes-base.code", "Calculates gross_margin_usd, margin_pct, price_gap, and below_map."),
        ("5", "Append Audit Row to Sheets", "n8n-nodes-base.googleSheets", "Writes one structured 16-column row per Shopify variant."),
    ]
    node_cards = []
    for idx, title, ntype, desc in nodes:
        node_cards.append(
            f"""<div class="node">
              <div class="num-col">{idx}</div>
              <div class="node-body">
                <div class="node-head"><strong>{html.escape(title)}</strong><span class="ntype">{html.escape(ntype)}</span></div>
                <p>{html.escape(desc)}</p>
              </div>
            </div>"""
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Public+Sans:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1400px; height: 2100px; overflow: hidden; background: #141413; color: #F5F4EF; font-family: 'Public Sans', system-ui, sans-serif; }}
  .canvas {{ width: 1400px; height: 2100px; padding: 72px 76px 68px; display: flex; flex-direction: column; justify-content: space-between; border: 14px solid #F5BE2E; background: #141413; }}
  .top-bar {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid #353531; padding-bottom: 24px; }}
  .brand {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 30px; color: #F5BE2E; }}
  .tag {{ font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #D7D5CB; background: #22221F; border: 2px solid #4A4A43; padding: 10px 20px; }}
  .hero {{ margin-top: 40px; }}
  h1 {{ font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 82px; line-height: 1.02; letter-spacing: -0.03em; color: #FFFFFF; }}
  .sub {{ margin-top: 22px; font-size: 31px; line-height: 1.4; color: #C9C7BC; max-width: 1180px; }}
  .pipeline {{ margin-top: 42px; display: flex; flex-direction: column; gap: 18px; }}
  .node {{ display: grid; grid-template-columns: 78px 1fr; background: #1D1D1B; border: 2px solid #3E3E39; }}
  .num-col {{ background: #F5BE2E; color: #141413; display: grid; place-items: center; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 36px; }}
  .node-body {{ padding: 20px 26px; }}
  .node-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; }}
  .node-head strong {{ font-family: 'Space Grotesk', sans-serif; font-size: 30px; color: #FFFFFF; }}
  .ntype {{ font-family: 'JetBrains Mono', monospace; font-size: 19px; color: #9DD6B0; }}
  .node-body p {{ margin-top: 8px; font-size: 23px; color: #C9C7BC; line-height: 1.35; }}
  .bottom-split {{ margin-top: 34px; display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 22px; }}
  .code-box {{ background: #0C0C0B; border: 2px solid #3E3E39; padding: 24px 26px; }}
  .box-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 25px; color: #F5BE2E; margin-bottom: 14px; font-weight: 700; }}
  pre {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; line-height: 1.5; color: #ECEBE4; white-space: pre-wrap; }}
  .notion-box {{ background: #1E2E26; border: 2px solid #3C6E56; padding: 24px 26px; }}
  .notion-box ul {{ list-style: none; display: flex; flex-direction: column; gap: 14px; }}
  .notion-box li {{ font-size: 22px; line-height: 1.35; color: #EAF2ED; padding-left: 20px; border-left: 4px solid #F5BE2E; }}
  .footer {{ margin-top: 30px; border-top: 3px solid #353531; padding-top: 24px; display: flex; justify-content: space-between; align-items: center; }}
  .foot-url {{ font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700; color: #F5BE2E; }}
  .foot-meta {{ font-size: 24px; color: #D7D5CB; font-weight: 600; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="top-bar">
        <div class="brand">Shopify SKU Audit Architecture</div>
        <div class="tag">n8n JSON · read_products · Google Sheets</div>
      </div>

      <div class="hero">
        <h1>5-node n8n workflow for weekly SKU margin audits.</h1>
        <p class="sub">Reads your own Shopify catalog, calculates variant margin and MAP status, and appends clean rows into Google Sheets and Notion. Zero external scraping.</p>
      </div>

      <div class="pipeline">
        {"".join(node_cards)}
      </div>

      <div class="bottom-split">
        <div class="code-box">
          <div class="box-title">Formula Logic (Node 4)</div>
<pre>gross_margin = our_price - unit_cost
margin_pct   = gross_margin / our_price
price_gap    = our_price - rival_price
gap_pct      = price_gap / rival_price
below_map    = our_price &lt; map_price</pre>
        </div>
        <div class="notion-box">
          <div class="box-title">3 Saved Notion Audit Views</div>
          <ul>
            <li>Below-MAP Alert View (channel conflicts)</li>
            <li>Low-Margin SKU Table (&lt; 30% gross margin)</li>
            <li>Stock &amp; Price-Gap Board (restock triage)</li>
          </ul>
        </div>
      </div>

      <div style="margin-top:26px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;">
        <div style="background:#1D1D1B;border:2px solid #3E3E39;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#F5BE2E;">Import JSON</div>
          <p style="margin-top:8px;font-size:21px;color:#C9C7BC;line-height:1.35;">Load the 5-node file into n8n Cloud or self-hosted in under 2 minutes.</p>
        </div>
        <div style="background:#1D1D1B;border:2px solid #3E3E39;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#F5BE2E;">Connect Shopify</div>
          <p style="margin-top:8px;font-size:21px;color:#C9C7BC;line-height:1.35;">Paste your read_products Admin API token and Google Sheet ID.</p>
        </div>
        <div style="background:#1D1D1B;border:2px solid #3E3E39;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#F5BE2E;">Review 3 Views</div>
          <p style="margin-top:8px;font-size:21px;color:#C9C7BC;line-height:1.35;">Spot below-MAP SKUs, low-margin items, and stock alerts every week.</p>
        </div>
      </div>
    </div>

    <div class="footer">
      <div class="foot-url">listingrail.com/packs/ecom-catalog-pricing-pack/guide/</div>
      <div class="foot-meta">Full 5-file kit: $59 one-time</div>
    </div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (Deep Pine Top Band + White Data Ledger): Year-1 Cost Comparison & Payback."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Public+Sans:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1400px; height: 2100px; overflow: hidden; background: #FFFFFF; color: #171715; font-family: 'Public Sans', system-ui, sans-serif; }
  .canvas { width: 1400px; height: 2100px; display: flex; flex-direction: column; justify-content: space-between; border: 14px solid #124E38; background: #FFFFFF; }
  .header-band { background: #124E38; color: #FFFFFF; padding: 66px 76px 60px; }
  .top-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 34px; }
  .kicker { font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #F5BE2E; font-weight: 700; }
  .date-note { font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #C5DFD3; }
  h1 { font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 84px; line-height: 1.02; letter-spacing: -0.03em; color: #FFFFFF; }
  .sub { margin-top: 24px; font-size: 31px; line-height: 1.38; color: #DDF0E7; max-width: 1180px; }
  .body-area { padding: 54px 76px 40px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; }
  .chart-title { font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700; color: #171715; margin-bottom: 26px; }
  .bars { display: flex; flex-direction: column; gap: 28px; }
  .bar-row { display: flex; flex-direction: column; gap: 10px; }
  .bar-head { display: flex; justify-content: space-between; align-items: baseline; }
  .bar-name { font-family: 'Space Grotesk', sans-serif; font-size: 30px; font-weight: 700; color: #171715; }
  .bar-val { font-family: 'JetBrains Mono', monospace; font-size: 28px; font-weight: 700; color: #171715; }
  .bar-track { width: 100%; height: 48px; background: #ECEAE1; border: 2px solid #171715; position: relative; }
  .bar-fill { height: 100%; }
  .bar-fill.ours { width: 4%; min-width: 44px; background: #F5BE2E; border-right: 3px solid #171715; }
  .bar-fill.priceva { width: 40%; background: #4B4B45; }
  .bar-fill.prisync { width: 80%; background: #2D2D2A; }
  .bar-fill.repricer { width: 100%; background: #171715; }
  .bar-desc { font-size: 22px; color: #4B4B45; }
  .math-grid { margin-top: 38px; display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
  .mcard { background: #F5F4EF; border: 3px solid #171715; padding: 28px 30px; }
  .mcard.accent { background: #FFF8DF; border-color: #171715; }
  .mcard h2 { font-family: 'Space Grotesk', sans-serif; font-size: 28px; margin-bottom: 12px; color: #171715; }
  .mcard p { font-size: 23px; line-height: 1.42; color: #363631; }
  .big-num { font-family: 'Space Grotesk', sans-serif; font-size: 62px; font-weight: 700; color: #124E38; line-height: 1.05; margin: 10px 0; font-variant-numeric: tabular-nums; }
  .footer { padding: 28px 76px 46px; border-top: 4px solid #171715; display: flex; justify-content: space-between; align-items: center; background: #F5F4EF; }
  .foot-url { font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700; color: #124E38; }
  .foot-meta { font-size: 23px; color: #4B4B45; font-weight: 600; }
</style>
</head>
<body>
  <div class="canvas">
    <div class="header-band">
      <div class="top-row">
        <div class="kicker">Year-1 Cost Benchmark</div>
        <div class="date-note">Vendor prices read Dec 9, 2026</div>
      </div>
      <h1>$59 once vs $1,188 to $5,988 every year.</h1>
      <p class="sub">Recurring price-monitoring SaaS makes sense for automated daily scraping. If you audit margins weekly from your own feeds, own the workflow instead.</p>
    </div>

    <div class="body-area">
      <div>
        <div class="chart-title">Year-1 software cost for a DTC catalog team (USD)</div>
        <div class="bars">
          <div class="bar-row">
            <div class="bar-head"><span class="bar-name">E-Commerce Pricing &amp; SKU Audit Pack</span><span class="bar-val">$59 one-time</span></div>
            <div class="bar-track"><div class="bar-fill ours"></div></div>
            <div class="bar-desc">750-row 16-col CSV + 5-node Shopify n8n workflow + Notion blueprint + ROI calculator. No seat renewals.</div>
          </div>
          <div class="bar-row">
            <div class="bar-head"><span class="bar-name">Priceva (Business / Pro)</span><span class="bar-val">$1,188 – $2,388 / yr</span></div>
            <div class="bar-track"><div class="bar-fill priceva"></div></div>
            <div class="bar-desc">Hosted SaaS ($99-$199/mo paid tiers; free Starter tier with metered checks).</div>
          </div>
          <div class="bar-row">
            <div class="bar-head"><span class="bar-name">Prisync (Professional / Platinum)</span><span class="bar-val">$1,188 – $4,788 / yr</span></div>
            <div class="bar-track"><div class="bar-fill prisync"></div></div>
            <div class="bar-desc">Hosted competitor price scraping ($99/mo for 100 SKUs up to $399/mo for 5,000 SKUs).</div>
          </div>
          <div class="bar-row">
            <div class="bar-head"><span class="bar-name">Repricer.com</span><span class="bar-val">$1,188 – $5,988 / yr</span></div>
            <div class="bar-track"><div class="bar-fill repricer"></div></div>
            <div class="bar-desc">Automated Amazon, eBay, and Walmart Buy Box repricing ($99-$499/mo).</div>
          </div>
        </div>
      </div>

      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:24px;">
        <div style="background:#F5F4EF;border:2px solid #171715;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:32px;font-weight:700;color:#124E38;">750 Rows</div>
          <div style="margin-top:6px;font-size:21px;color:#363631;">16-column audit CSV with margin, gap &amp; MAP flags</div>
        </div>
        <div style="background:#F5F4EF;border:2px solid #171715;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:32px;font-weight:700;color:#124E38;">5 Nodes</div>
          <div style="margin-top:6px;font-size:21px;color:#363631;">Importable Shopify read_products n8n JSON</div>
        </div>
        <div style="background:#F5F4EF;border:2px solid #171715;padding:22px 24px;">
          <div style="font-family:'Space Grotesk',sans-serif;font-size:32px;font-weight:700;color:#124E38;">$0 / mo</div>
          <div style="margin-top:6px;font-size:21px;color:#363631;">Owned ZIP kit with Notion views &amp; ROI sheet</div>
        </div>
      </div>

      <div class="math-grid">
        <div class="mcard accent">
          <h2>Modeled payback</h2>
          <div class="big-num">&lt; 1 week</div>
          <p>Replacing 4 hrs/wk of manual catalog checks at $75/hr plus a $199/mo tool pays back the $59 kit on its first audit run.</p>
        </div>
        <div class="mcard">
          <h2>Honest scope boundary</h2>
          <p><strong>No scraping included.</strong> Use this kit when you already have distributor sheets or your own feed. Need automated daily crawling of rival URLs? Pick Prisync or Priceva.</p>
        </div>
      </div>
    </div>

    <div class="footer">
      <div class="foot-url">listingrail.com/packs/ecom-catalog-pricing-pack/</div>
      <div class="foot-meta">Direct Gumroad download · 60-day refund</div>
    </div>
  </div>
</body>
</html>"""


def render_pins(out_dir: Path, rows: list[dict[str, str]]) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical mockups via Playwright Chromium at 2x HiDPI."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_docs = {
        PIN_SPECS[0]["stem"]: _pin_1_html(rows),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }

    with tempfile.TemporaryDirectory(prefix="ecom-pins-") as td:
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
            png_path = out_dir / f"{stem}.png"
            webp_path = out_dir / f"{stem}.webp"
            with Image.open(job["raw"]) as im:
                rgb = im.convert("RGB")
                png_img = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                png_img.save(png_path, format="PNG", optimize=True)
                webp_img = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
                webp_img.save(webp_path, format="WEBP", quality=84, method=6)
            results[stem] = {
                "pngPath": str(png_path),
                "webpPath": str(webp_path),
                "pngBytes": png_path.stat().st_size,
                "webpBytes": webp_path.stat().st_size,
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "sha256": sha256_file(png_path),
                "dhash": dhash(png_path),
            }
    return results


def build_product_rich_pin_html(rows: list[dict[str, str]]) -> str:
    """Build owned-domain Product Rich Pin landing page at packs/ecom-catalog-pricing-pack/index.html."""
    primary_pin = PIN_SPECS[0]
    primary_img = f"{CANONICAL}{primary_pin['stem']}.png"

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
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
                "brand": {"@type": "Brand", "name": "benthepythondev"},
                "category": "Software > Business & Productivity Software > E-Commerce Operations Templates",
                "url": CANONICAL,
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "description": (
                    "One-time $59 SKU margin, price-gap, and MAP audit kit for Shopify and DTC catalog teams: "
                    "750-row 16-column sample CSV, importable 5-node n8n Shopify workflow JSON, 2-database "
                    "Notion tracker blueprint, ROI payback calculator, and setup playbook."
                ),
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
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, Google Sheets, Excel",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "fileSize": ZIP_SIZE,
                "description": (
                    "Importable 5-node n8n workflow JSON, 750-row 16-column SKU audit CSV, Notion 3-view blueprint, "
                    "and ROI payback spreadsheet for Shopify and DTC catalog teams."
                ),
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "TechArticle",
                "headline": "E-Commerce Competitor Pricing & SKU Audit Pack: 16-Column Schema, 5-Node n8n Workflow & MAP Math",
                "description": (
                    "Complete technical specification and free sample preview for auditing Shopify SKU margins, "
                    "competitor price gaps, and MAP floors without recurring SaaS subscriptions."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": CANONICAL,
                "image": primary_img,
            },
            *[
                {
                    "@type": "ImageObject",
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "url": f"{CANONICAL}{p['stem']}.png",
                    "name": p["title"],
                    "description": p["alt"],
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "encodingFormat": "image/png",
                }
                for p in PIN_SPECS
            ],
        ],
    }

    # Build real sample rows table (first 8 rows from canonical preview.csv + copyable full 24-row CSV)
    sample_trs = []
    for r in rows[:8]:
        gap = float(r["gap_pct"])
        below = r["below_map"].strip().lower() == "yes"
        gap_cls = "ok-num" if gap < 0 else "warn-num"
        flag_cls = "flag-yes" if below else "flag-no"
        sample_trs.append(
            f"<tr>"
            f"<td><code>{html.escape(r['sku'])}</code></td>"
            f"<td>{html.escape(r['product_name'])}</td>"
            f"<td>{html.escape(r['competitor'])}</td>"
            f"<td class='num'>${float(r['competitor_price_usd']):.2f}</td>"
            f"<td class='num'>${float(r['our_price_usd']):.2f}</td>"
            f"<td class='num'>${float(r['unit_cost_usd']):.2f}</td>"
            f"<td class='num'>{float(r['margin_pct']):.1f}%</td>"
            f"<td class='num {gap_cls}'>{gap:+.1f}%</td>"
            f"<td class='num'>${float(r['map_price_usd']):.2f}</td>"
            f"<td class='{flag_cls}'>{html.escape(r['below_map'])}</td>"
            f"</tr>"
        )

    raw_csv_text = PREVIEW_CSV_PATH.read_text(encoding="utf-8").strip()

    pin_cards_html = []
    for idx, p in enumerate(PIN_SPECS):
        save_url = _pin_save_button_url(p)
        loading_attr = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        pin_cards_html.append(
            f"""<figure class="pin-card">
          <div class="pin-frame">
            <picture>
              <source srcset="{html.escape(p['stem'])}.webp" type="image/webp">
              <img src="{html.escape(p['stem'])}.png" alt="{html.escape(p['alt'])}" width="{PNG_SIZE[0]}" height="{PNG_SIZE[1]}" {loading_attr}>
            </picture>
          </div>
          <figcaption class="pin-meta">
            <h3>{html.escape(p['title'])}</h3>
            <p>{html.escape(p['caption'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary pin-save" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save 2:3 Pin on Pinterest</a>
              <a class="pin-raw" href="{html.escape(p['stem'])}.png">PNG ({PNG_SIZE[0]}&times;{PNG_SIZE[1]})</a>
            </div>
          </figcaption>
        </figure>"""
        )

    deliv_rows = []
    for name, meta, desc in DELIVERABLES:
        deliv_rows.append(
            f"""<div class="deliverable-row">
          <div>
            <h3>{html.escape(name)}</h3>
            <p class="deliverable-meta">{html.escape(meta)}</p>
          </div>
          <p>{html.escape(desc)}</p>
        </div>"""
        )

    comp_rows = []
    for idx, (tool, monthly, yr1, model, best, trade) in enumerate(COMPETITORS):
        row_cls = ' class="ours-row"' if idx == 0 else ""
        comp_rows.append(
            f"<tr{row_cls}>"
            f"<th scope='row'>{html.escape(tool)}</th>"
            f"<td class='num'>{html.escape(monthly)}</td>"
            f"<td class='num'>{html.escape(yr1)}</td>"
            f"<td>{html.escape(model)}</td>"
            f"<td>{html.escape(best)}</td>"
            f"<td>{html.escape(trade)}</td>"
            f"</tr>"
        )

    limit_items = []
    for head, body in TRADEOFFS:
        limit_items.append(f"<div class='limit-item'><h3>{html.escape(head)}</h3><p>{html.escape(body)}</p></div>")

    faq_items = []
    for q, a in FAQS:
        faq_items.append(
            f"<details class='faq-item'><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
        )

    r0 = rows[0]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>E-Commerce Competitor Pricing &amp; SKU Audit Pack ($59 One-Time)</title>
  <meta name="description" content="Audit 750 Shopify SKUs for gross margin, competitor price gap, and MAP floor violations without monthly SaaS fees. 16-col CSV, 5-node n8n JSON, Notion kit, $59.">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin & Visual Search Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="E-Commerce Competitor Pricing &amp; SKU Audit Pack ($59 One-Time)">
  <meta property="og:description" content="Audit 750 Shopify SKUs for gross margin, competitor price gap, and MAP floor violations without monthly SaaS fees. 16-col CSV, 5-node n8n JSON, Notion kit, $59.">
  <meta property="og:image" content="{primary_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(primary_pin['alt'])}">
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
  <meta name="twitter:title" content="E-Commerce Competitor Pricing &amp; SKU Audit Pack ($59 One-Time)">
  <meta name="twitter:description" content="750-row 16-col SKU audit CSV, 5-node Shopify n8n workflow JSON, Notion blueprint, and ROI calculator. $59 one-time.">
  <meta name="twitter:image" content="{primary_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    ::selection {{ background: var(--signal); color: var(--ink); }}
    .sku-telemetry {{
      background: var(--surface);
      border: 2px solid var(--rule);
      padding: 20px 22px;
    }}
    .sku-telemetry-head {{
      display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
      border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px;
    }}
    .sku-code {{
      font-family: var(--font-mono); font-weight: 700; font-size: 0.95rem;
      background: var(--ink); color: var(--signal); padding: 4px 9px;
    }}
    .sku-flag-pill {{
      font-family: var(--font-mono); font-weight: 700; font-size: 0.82rem;
      background: var(--warn); color: #fff; padding: 4px 8px;
    }}
    .sku-title {{ font-family: var(--font-display); font-weight: 700; font-size: 1.12rem; margin: 0 0 12px; }}
    .sku-kv {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 14px; margin-bottom: 16px; }}
    .sku-kv div {{ background: var(--surface-tint); padding: 10px 12px; }}
    .sku-kv span {{ display: block; font-size: 0.8rem; color: var(--ink-subtle); }}
    .sku-kv strong {{ display: block; font-family: var(--font-mono); font-size: 1.05rem; font-variant-numeric: tabular-nums; margin-top: 2px; }}
    .sku-kv strong.ok-num {{ color: var(--ok); }}
    .sku-kv strong.warn-num {{ color: var(--warn); }}
    .answer-strip {{
      margin-top: 20px; padding: 15px 18px; background: var(--surface-tint);
      border: 1px solid var(--rule-soft); max-width: 64ch; font-size: 0.96rem;
    }}
    .answer-strip p {{ margin: 0; }}
    .workbench-grid {{
      display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 32px; align-items: start;
    }}
    .sku-calc {{
      background: var(--code-bg); color: var(--code-ink); padding: 24px; border: 2px solid var(--rule);
    }}
    .sku-calc h3 {{ color: #fff; margin: 0 0 6px; }}
    .sku-calc .hint {{ color: #b9b8af; font-size: 0.9rem; margin: 0 0 16px; }}
    .calc-inputs {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
    .calc-inputs label {{ display: block; font-size: 0.85rem; color: #d5d4cb; margin-bottom: 5px; }}
    .calc-inputs input {{
      width: 100%; min-height: 44px; padding: 9px 11px; border: 1px solid #494943;
      background: #1f1f1d; color: #fff; font-family: var(--font-mono); font-size: 1rem;
      font-variant-numeric: tabular-nums;
    }}
    .calc-outputs {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px;
      margin-top: 18px; padding-top: 16px; border-top: 1px solid #393934;
    }}
    .calc-outputs b {{ display: block; font-family: var(--font-display); font-size: 1.55rem; font-variant-numeric: tabular-nums; color: var(--signal); }}
    .calc-outputs span {{ display: block; font-size: 0.82rem; color: #b9b8af; margin-top: 3px; }}
    .calc-verdict {{ margin: 14px 0 0; font-size: 0.94rem; color: #ecebe4; }}
    .pin-gallery {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; margin-top: 24px;
    }}
    .pin-card {{
      margin: 0; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-direction: column;
    }}
    .pin-frame {{ background: var(--surface-tint); border-bottom: 2px solid var(--rule); overflow: hidden; }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; }}
    .pin-meta {{ padding: 18px 20px; display: flex; flex-direction: column; flex: 1; }}
    .pin-meta h3 {{ font-size: 1.05rem; margin: 0 0 8px; line-height: 1.25; }}
    .pin-meta p {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 16px; flex: 1; }}
    .pin-actions {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }}
    .pin-save {{ font-size: 0.86rem; padding: 9px 14px; min-height: 44px; }}
    .pin-raw {{ font-family: var(--font-mono); font-size: 0.82rem; color: var(--ink-muted); }}
    .feed-strip {{
      margin-top: 22px; padding: 16px 20px; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; font-size: 0.92rem;
    }}
    .feed-strip a {{ font-family: var(--font-mono); font-size: 0.86rem; font-weight: 600; }}
    .deliverable-list {{ border-top: 2px solid var(--rule); margin-top: 22px; }}
    .deliverable-row {{
      display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.35fr); gap: 18px 32px;
      padding: 18px 0; border-bottom: 1px solid var(--rule-soft);
    }}
    .deliverable-row p {{ margin: 0; color: var(--ink-muted); }}
    .deliverable-meta {{ font-family: var(--font-mono); font-size: 0.84rem; color: var(--link); margin-top: 4px !important; }}
    .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .ok-num {{ color: var(--ok); font-weight: 600; }}
    .warn-num {{ color: var(--warn); font-weight: 600; }}
    .flag-yes {{ color: var(--warn); font-weight: 700; }}
    .flag-no {{ color: var(--ink-subtle); }}
    .ours-row td, .ours-row th {{ background: #fff9e3; font-weight: 600; }}
    .limits-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-top: 20px; }}
    .limit-item {{ background: var(--surface); border: 1px solid var(--rule-soft); padding: 18px 20px; }}
    .limit-item p {{ margin: 6px 0 0; color: var(--ink-muted); font-size: 0.94rem; }}
    .faq-list {{ margin-top: 20px; display: grid; gap: 12px; }}
    .faq-item {{ background: var(--surface); border: 1px solid var(--rule-soft); padding: 16px 20px; }}
    .faq-item summary {{ font-weight: 700; cursor: pointer; font-family: var(--font-display); font-size: 1.04rem; }}
    .faq-item p {{ margin: 10px 0 0; color: var(--ink-muted); }}
    @media (max-width: 960px) {{
      .hero-grid, .workbench-grid, .pin-gallery, .deliverable-row, .limits-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 560px) {{
      .calc-inputs, .calc-outputs {{ grid-template-columns: 1fr; }}
    }}
  </style>
  <script type="application/ld+json">{json.dumps(jsonld, separators=(",", ":"))}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{SITE_ORIGIN}/">
        <span class="brand-mark" aria-hidden="true">LR</span>
        <span class="brand-name">Listingrail</span>
      </a>
      <nav class="site-nav" aria-label="Primary">
        <a href="#visual-catalog">2:3 Visual Catalog</a>
        <a href="#sku-workbench">SKU Math</a>
        <a href="#sample-preview">Sample Files</a>
        <a href="#compare">Compare SaaS</a>
        <a href="guide/">Workflow Guide</a>
      </nav>
      <a class="nav-cta" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get pack — ${PRICE_USD}</a>
    </div>
  </header>

  <main id="main">
    <div class="wrap">
      <nav class="crumb" aria-label="Breadcrumb">
        <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>{html.escape(PRODUCT_NAME)}</span>
      </nav>
    </div>

    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Audit 750 SKUs for margin, gap, and MAP</h1>
          <p class="lede">A $59 one-time catalog pricing kit for Shopify and DTC teams: a 750-row 16-column SKU audit sheet, an importable 5-node n8n Shopify workflow, a 2-database Notion tracker, an ROI calculator, and a 10-minute setup playbook.</p>
          <div class="cta-row">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get the pack on Gumroad — ${PRICE_USD}</a>
            <a class="btn-secondary" href="#visual-catalog">Inspect 2:3 visual pins</a>
          </div>
          <div class="answer-strip">
            <p><strong>What this pack is:</strong> an owned spreadsheet, n8n JSON workflow, and Notion audit schema that flags SKUs sitting below MAP floor, under 30% gross margin, or mispriced against competitor sheets. One-time ${PRICE_USD} ZIP download ({ZIP_SIZE}) on Gumroad with a 60-day money-back guarantee. No subscription or scraping lock-in.</p>
          </div>
        </div>

        <aside class="sku-telemetry" aria-label="Sample row 1 telemetry and package specs">
          <div class="sku-telemetry-head">
            <span class="sku-code">{html.escape(r0['sku'])}</span>
            <span class="sku-flag-pill">BELOW MAP (-$0.44)</span>
          </div>
          <p class="sku-title">{html.escape(r0['product_name'])} vs {html.escape(r0['competitor'])}</p>
          <div class="sku-kv">
            <div><span>Our price</span><strong>${float(r0['our_price_usd']):.2f}</strong></div>
            <div><span>Competitor price</span><strong>${float(r0['competitor_price_usd']):.2f}</strong></div>
            <div><span>Gross margin</span><strong class="ok-num">{float(r0['margin_pct']):.1f}% ($8.14)</strong></div>
            <div><span>Price gap vs rival</span><strong class="warn-num">{float(r0['gap_pct']):+.1f}% ($16.43 MAP)</strong></div>
          </div>
          <dl class="spec-dl">
            <dt>Price</dt><dd>${PRICE_USD} one-time</dd>
            <dt>ZIP size</dt><dd>{ZIP_SIZE} (5 files)</dd>
            <dt>Sample CSV</dt><dd>{CSV_ROWS} rows &times; {CSV_COLS} cols</dd>
            <dt>n8n workflow</dt><dd>{WORKFLOW_NODES} working nodes</dd>
            <dt>Merchant of Record</dt><dd>Gumroad (VAT receipt)</dd>
          </dl>
          <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy instant download — ${PRICE_USD}</a>
          <p class="spec-note">Direct checkout at benthepythondev.gumroad.com/l/oncwp. 60-day money-back guarantee.</p>
        </aside>
      </div>
    </section>

    <section class="band" id="visual-catalog" aria-labelledby="visual-h">
      <div class="wrap">
        <h2 id="visual-h">Pinterest Rich Pins and 2:3 visual search catalog</h2>
        <p class="lede">Three bespoke 2:3 vertical spec sheets (1400&times;2100 PNG and fast WebP) structured for Pinterest Product and Article Rich Pins. Each sheet links straight to this owned domain and its live Gumroad checkout.</p>
        <div class="pin-gallery">
          {"".join(pin_cards_html)}
        </div>
        <div class="feed-strip" aria-label="Machine-readable Pinterest catalog feeds">
          <strong>Machine-readable catalog feeds:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="guide/">Article Rich Pin walkthrough</a>
          <a href="{MD_URL}">Markdown twin (.md)</a>
        </div>
      </div>
    </section>

    <section class="band" id="sku-workbench" aria-labelledby="workbench-h">
      <div class="wrap workbench-grid">
        <div>
          <h2 id="workbench-h">Test the exact margin and MAP formula on one SKU</h2>
          <p class="lede">Every row in the 750-row CSV and Node 4 of the n8n workflow runs this arithmetic. Enter any product price, rival price, landed unit cost, and MAP floor to preview the verdict before downloading the pack.</p>
          <div class="deliverable-list">
            {"".join(deliv_rows)}
          </div>
        </div>

        <form class="sku-calc" id="sku-gap-workbench" novalidate>
          <h3>Live single-SKU margin and MAP check</h3>
          <p class="hint">Pre-filled with sample row 1 ({html.escape(r0['sku'])}: {html.escape(r0['product_name'])}).</p>
          <div class="calc-inputs">
            <div><label for="w-our">Our price (USD)</label><input id="w-our" type="number" step="0.01" min="0" value="{float(r0['our_price_usd']):.2f}"></div>
            <div><label for="w-rival">Competitor price (USD)</label><input id="w-rival" type="number" step="0.01" min="0" value="{float(r0['competitor_price_usd']):.2f}"></div>
            <div><label for="w-cost">Landed unit cost (USD)</label><input id="w-cost" type="number" step="0.01" min="0" value="{float(r0['unit_cost_usd']):.2f}"></div>
            <div><label for="w-map">MAP floor price (USD)</label><input id="w-map" type="number" step="0.01" min="0" value="{float(r0['map_price_usd']):.2f}"></div>
          </div>
          <div class="calc-outputs" aria-live="polite">
            <div><b id="w-gap">-6.8%</b><span>Price gap vs rival</span></div>
            <div><b id="w-margin">50.9%</b><span>Gross margin</span></div>
            <div><b id="w-below">YES</b><span>Below MAP floor</span></div>
          </div>
          <p class="calc-verdict" id="w-verdict">You are $1.16 cheaper than the rival and $0.44 under the MAP floor (gross profit $8.14 per unit).</p>
        </form>
      </div>
    </section>

    <section class="band" id="sample-preview" aria-labelledby="preview-h">
      <div class="wrap">
        <h2 id="preview-h">Free sample preview: inspect every file before buying</h2>
        <p class="lede">Real excerpt from the 750-row CSV schema, exact 5-node n8n Shopify workflow structure, Notion 3-view blueprint, and live payback estimator.</p>

        <div class="inspector" data-inspector>
          <div class="inspector-tabs" role="tablist" aria-label="Pack file previews">
            <button type="button" class="inspector-tab" role="tab" id="tab-csv" aria-selected="true" aria-controls="panel-csv">Sample CSV (8 of 750 rows)</button>
            <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">5-Node n8n JSON</button>
            <button type="button" class="inspector-tab" role="tab" id="tab-notion" aria-selected="false" aria-controls="panel-notion">Notion Blueprint</button>
            <button type="button" class="inspector-tab" role="tab" id="tab-roi" aria-selected="false" aria-controls="panel-roi">ROI Payback Calculator</button>
          </div>

          <div class="inspector-panel" role="tabpanel" id="panel-csv" aria-labelledby="tab-csv">
            <div class="inspector-bar">
              <span>Canonical schema excerpt from <code>ecom-catalog-pricing-pack_sku_audit_750.csv</code> (24-row copyable preview)</span>
              <button type="button" class="copy-btn" data-copy-target="raw-csv">Copy 24-row CSV</button>
            </div>
            <div style="overflow-x:auto">
              <table class="sample-table">
                <thead>
                  <tr>
                    <th>SKU</th><th>Product</th><th>Rival</th><th class="num">Rival $</th><th class="num">Our $</th>
                    <th class="num">Cost $</th><th class="num">Margin</th><th class="num">Gap</th><th class="num">MAP $</th><th>Below MAP</th>
                  </tr>
                </thead>
                <tbody>
                  {"".join(sample_trs)}
                </tbody>
              </table>
            </div>
            <pre id="raw-csv" hidden>{html.escape(raw_csv_text)}</pre>
          </div>

          <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n" hidden>
            <div class="inspector-bar">
              <span>Importable workflow topology for <code>ecom-catalog-pricing-pack_workflow.json</code></span>
              <button type="button" class="copy-btn" data-copy-target="raw-n8n">Copy JSON preview</button>
            </div>
            <pre class="code-well" id="raw-n8n">{html.escape(WORKFLOW_JSON_PREVIEW)}</pre>
          </div>

          <div class="inspector-panel" role="tabpanel" id="panel-notion" aria-labelledby="tab-notion" hidden>
            <div class="inspector-bar">
              <span>Database views specified in <code>NOTION_TEMPLATE.md</code></span>
            </div>
            <div style="padding:18px 20px">
              <ul>
                {"".join(f"<li>{html.escape(v)}</li>" for v in NOTION_VIEWS)}
              </ul>
              <p style="margin-top:12px;color:var(--ink-muted)">Core properties: <code>sku</code>, <code>product_name</code>, <code>competitor</code>, <code>competitor_price_usd</code>, <code>our_price_usd</code>, <code>unit_cost_usd</code>, <code>gross_margin_usd</code>, <code>margin_pct</code>, <code>price_gap_usd</code>, <code>gap_pct</code>, <code>map_price_usd</code>, <code>below_map</code>, <code>stock_status</code>, <code>captured_at</code>.</p>
            </div>
          </div>

          <div class="inspector-panel" role="tabpanel" id="panel-roi" aria-labelledby="tab-roi" hidden>
            <div class="inspector-bar">
              <span>Interactive model matching <code>ecom-catalog-pricing-pack_calculator.csv</code></span>
            </div>
            <div class="roi-box" data-roi-calc data-pack-price="{PRICE_USD}" style="padding:20px">
              <div class="roi-inputs" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px">
                <label>Manual audit hrs/wk<input type="number" data-roi-hours value="4" min="0.5" step="0.5" style="width:100%;min-height:44px;margin-top:6px;padding:8px"></label>
                <label>Blended hourly rate ($)<input type="number" data-roi-rate value="75" min="10" step="5" style="width:100%;min-height:44px;margin-top:6px;padding:8px"></label>
                <label>Replaced SaaS/mo ($)<input type="number" data-roi-saas value="199" min="0" step="10" style="width:100%;min-height:44px;margin-top:6px;padding:8px"></label>
              </div>
              <div class="roi-results" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:18px">
                <div><span style="display:block;font-size:.85rem;color:var(--ink-subtle)">Modeled monthly value</span><strong data-out-monthly style="font-size:1.5rem;font-family:var(--font-display)">$1,498</strong></div>
                <div><span style="display:block;font-size:.85rem;color:var(--ink-subtle)">Payback window</span><strong data-out-payback style="font-size:1.5rem;font-family:var(--font-display)">&lt; 1 week</strong></div>
                <div><span style="display:block;font-size:.85rem;color:var(--ink-subtle)">Year-1 net savings</span><strong data-out-year1 style="font-size:1.5rem;font-family:var(--font-display)">$17,917</strong></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="compare" aria-labelledby="compare-h">
      <div class="wrap">
        <h2 id="compare-h">Honest comparison: one-time $59 kit vs recurring monitoring SaaS</h2>
        <p class="lede">Competitor subscription prices below were verified directly from each vendor's public pricing page on December 9, 2026. Choose a hosted SaaS if you need automated daily scraping; choose this kit if you own your price inputs and want zero recurring seat cost.</p>
        <div style="overflow-x:auto">
          <table class="sample-table">
            <thead>
              <tr>
                <th>Product</th><th class="num">Pricing</th><th class="num">Year-1 Cost</th><th>Delivery Model</th><th>Best Fit</th><th>Main Tradeoff</th>
              </tr>
            </thead>
            <tbody>
              {"".join(comp_rows)}
            </tbody>
          </table>
        </div>
        <p style="margin-top:14px;font-size:0.9rem;color:var(--ink-muted)">
          Sources: <a href="https://prisync.com/compare-plans/" target="_blank" rel="noopener">Prisync plans</a>,
          <a href="https://priceva.com/subscription" target="_blank" rel="noopener">Priceva subscription</a>,
          <a href="https://www.repricer.com/pricing/" target="_blank" rel="noopener">Repricer.com pricing</a>.
        </p>
      </div>
    </section>

    <section class="band" id="limits" aria-labelledby="limits-h">
      <div class="wrap">
        <h2 id="limits-h">Explicit limits before you buy</h2>
        <p class="lede">Every edge of the pack is stated up front so you never buy an audit spreadsheet expecting a hosted scraper.</p>
        <div class="limits-grid">
          {"".join(limit_items)}
        </div>
      </div>
    </section>

    <section class="band" id="faq" aria-labelledby="faq-h">
      <div class="wrap">
        <h2 id="faq-h">Questions buyers ask</h2>
        <div class="faq-list">
          {"".join(faq_items)}
        </div>
        <div class="cta-row" style="margin-top:28px">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Download the 5-file kit on Gumroad — ${PRICE_USD}</a>
          <a class="btn-secondary" href="guide/">Read the 5-node n8n workflow guide</a>
          <a class="btn-secondary" href="{STARTER_REPO_URL}" target="_blank" rel="noopener">Try the free MIT SKU Audit CLI</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer" style="border-top:2px solid var(--rule);padding:36px 0;margin-top:48px">
    <div class="wrap" style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:20px;font-size:0.92rem;color:var(--ink-muted)">
      <div>
        <strong style="color:var(--ink)">{html.escape(PRODUCT_NAME)}</strong><br>
        Published by <a href="{GUMROAD_STOREFRONT}" target="_blank" rel="noopener">benthepythondev</a> on Listingrail. Support: <a href="mailto:benthepythondev0@gmail.com">benthepythondev0@gmail.com</a>.
      </div>
      <div style="display:flex;gap:18px;flex-wrap:wrap;align-items:center">
        <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy on Gumroad (${PRICE_USD})</a>
        <a href="{SISTER_GUIDE_URL}">Buyer guide</a>
        <a href="guide/">Workflow walkthrough</a>
        <a href="pinterest-catalog.csv">Catalog CSV</a>
        <a href="catalog.xml">Catalog XML</a>
        <a href="{SITE_ORIGIN}/packs/">All Ops Packs</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
    (function () {{
      'use strict';
      var form = document.getElementById('sku-gap-workbench');
      if (!form) return;
      var iOur = document.getElementById('w-our');
      var iRival = document.getElementById('w-rival');
      var iCost = document.getElementById('w-cost');
      var iMap = document.getElementById('w-map');
      var oGap = document.getElementById('w-gap');
      var oMargin = document.getElementById('w-margin');
      var oBelow = document.getElementById('w-below');
      var oVerdict = document.getElementById('w-verdict');

      function update() {{
        var our = parseFloat(iOur.value);
        var rival = parseFloat(iRival.value);
        var cost = parseFloat(iCost.value);
        var map = parseFloat(iMap.value);
        if (!(our > 0) || !(rival > 0)) {{
          oGap.textContent = 'n/a';
          oMargin.textContent = 'n/a';
          oBelow.textContent = 'n/a';
          oVerdict.textContent = 'Enter a selling price and competitor price above zero.';
          return;
        }}
        var gapUsd = our - rival;
        var gapPct = (gapUsd / rival) * 100;
        var marginUsd = our - (isFinite(cost) ? cost : 0);
        var marginPct = isFinite(cost) && cost >= 0 ? (marginUsd / our) * 100 : NaN;
        var below = isFinite(map) && map > 0 && our < map - 0.005;

        oGap.textContent = (gapPct >= 0 ? '+' : '') + gapPct.toFixed(1) + '%';
        oMargin.textContent = isFinite(marginPct) ? marginPct.toFixed(1) + '%' : 'n/a';
        oBelow.textContent = below ? 'YES' : 'NO';
        var dir = gapUsd < 0 ? 'cheaper than' : (gapUsd > 0 ? 'above' : 'matched with');
        var mapPart = below
          ? ' and $' + (map - our).toFixed(2) + ' under the MAP floor'
          : (isFinite(map) && map > 0 ? ' and $' + (our - map).toFixed(2) + ' above the MAP floor' : '');
        var marginPart = isFinite(marginPct) ? ' (gross profit $' + marginUsd.toFixed(2) + ' per unit).' : '.';
        oVerdict.textContent = 'You are $' + Math.abs(gapUsd).toFixed(2) + ' ' + dir + ' the rival' + mapPart + marginPart;
      }}
      form.addEventListener('input', update);
      update();
    }})();
  </script>
</body>
</html>
"""


def build_article_rich_pin_html(rows: list[dict[str, str]]) -> str:
    """Build owned-domain Article Rich Pin guide at packs/ecom-catalog-pricing-pack/guide/index.html."""
    pin2 = PIN_SPECS[1]
    pin2_img = f"{CANONICAL}{pin2['stem']}.png"
    save_url = _pin_save_button_url(pin2)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "B2B Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "Workflow & MAP Audit Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "Article",
                "headline": "How to Audit 750 Shopify SKUs for Gross Margin, Price Gaps, and MAP Floors with n8n",
                "description": (
                    "Step-by-step technical guide to connecting a 5-node Shopify read_products n8n workflow to a "
                    "16-column Google Sheet and 3-view Notion tracker without monthly price-monitoring subscriptions."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "mainEntityOfPage": GUIDE_CANONICAL,
                "image": pin2_img,
                "articleSection": "E-Commerce Operations",
                "keywords": "shopify sku audit n8n workflow, map compliance spreadsheet, ecommerce gross margin audit",
            },
            {
                "@type": "ImageObject",
                "contentUrl": pin2_img,
                "url": pin2_img,
                "name": pin2["title"],
                "description": pin2["alt"],
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }

    r0 = rows[0]
    r12 = rows[12]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>How to Audit Shopify SKU Margins &amp; MAP Floors in n8n</title>
  <meta name="description" content="Technical walkthrough for Shopify catalog teams: wire a 5-node n8n read_products workflow to a 16-column SKU margin, price-gap, and MAP audit sheet.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="How to Audit Shopify SKU Margins &amp; MAP Floors with a 5-Node n8n Workflow">
  <meta property="og:description" content="Technical walkthrough for Shopify catalog teams: wire a 5-node n8n read_products workflow to a 16-column SKU margin, price-gap, and MAP audit sheet.">
  <meta property="og:image" content="{pin2_img}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="E-Commerce Operations">
  <meta property="article:tag" content="Shopify SKU Audit">
  <meta property="article:tag" content="n8n Workflow">
  <meta property="article:tag" content="MAP Compliance">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="How to Audit Shopify SKU Margins &amp; MAP Floors with a 5-Node n8n Workflow">
  <meta name="twitter:description" content="Wire a 5-node Shopify read_products n8n workflow to a 16-column margin, price-gap, and MAP audit sheet.">
  <meta name="twitter:image" content="{pin2_img}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    .guide-grid {{ display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(280px, 0.7fr); gap: 36px; align-items: start; margin-top: 28px; }}
    .prose {{ min-width: 0; }}
    .prose h2 {{ margin-top: 34px; }}
    .prose p, .prose li {{ max-width: 66ch; color: var(--ink-muted); }}
    .prose strong {{ color: var(--ink); }}
    .prose .code-well {{ max-width: 100%; overflow-x: auto; }}
    .pin-aside {{ background: var(--surface); border: 2px solid var(--rule); padding: 18px; min-width: 0; }}
    .pin-aside img {{ width: 100%; height: auto; aspect-ratio: 2 / 3; display: block; border: 1px solid var(--rule-soft); margin-bottom: 14px; }}
    @media (max-width: 920px) {{ .guide-grid {{ grid-template-columns: minmax(0, 1fr); }} }}
  </style>
  <script type="application/ld+json">{json.dumps(jsonld, separators=(",", ":"))}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{SITE_ORIGIN}/">
        <span class="brand-mark" aria-hidden="true">LR</span>
        <span class="brand-name">Listingrail</span>
      </a>
      <nav class="site-nav" aria-label="Primary">
        <a href="../">Product Rich Pin Page</a>
        <a href="../#visual-catalog">2:3 Pins</a>
        <a href="../#compare">Compare SaaS</a>
        <a href="{SITE_ORIGIN}/packs/">All Ops Packs</a>
      </nav>
      <a class="nav-cta" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get pack — ${PRICE_USD}</a>
    </div>
  </header>

  <main id="main" class="wrap" style="padding-bottom:64px">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <a href="../">{html.escape(PRODUCT_NAME)}</a> / <span>Workflow Guide</span>
    </nav>

    <article class="guide-grid">
      <div class="prose">
        <h1 style="margin-top:18px">Audit Shopify SKU margins in five n8n nodes</h1>
        <p class="lede">Published December 16, 2026 by Ben (benthepythondev). A practical walkthrough for DTC catalog operators who want clean weekly margin and MAP audits without signing a $99-$399/month monitoring contract.</p>

        <h2>Why price-gap checks alone miss real margin leaks</h2>
        <p>Most spreadsheets compare your retail price against a rival price and stop there. Two failure modes slip right past that check. First, as shown in sample row <code>{html.escape(r0['sku'])}</code> ({html.escape(r0['product_name'])}), pricing at <strong>${float(r0['our_price_usd']):.2f}</strong> looks 6.8% cheaper than a $17.15 rival while silently breaching a <strong>${float(r0['map_price_usd']):.2f}</strong> MAP floor by $0.44. Second, sample row <code>{html.escape(r12['sku'])}</code> ({html.escape(r12['product_name'])}) sits within 10% of the rival at $4.39 yet collapses to <strong>{float(r12['margin_pct']):.1f}%</strong> gross margin on a $3.51 landed cost.</p>

        <h2>The 5-node n8n workflow architecture</h2>
        <ol>
          <li><strong>Daily Catalog Trigger (<code>scheduleTrigger</code>):</strong> runs once per day or week at your chosen merchandising review hour.</li>
          <li><strong>Store &amp; Margin Settings (<code>set</code>):</strong> centralizes your Shopify domain, target Google Sheet ID, tab name, and low-margin threshold so credentials stay out of code.</li>
          <li><strong>Fetch Shopify Catalog (<code>httpRequest</code>):</strong> queries your own Shopify Admin API with a <code>read_products</code> token. No competitor site is scraped.</li>
          <li><strong>Compute Variant Margin &amp; Gap (<code>code</code>):</strong> normalizes one output row per variant, computes <code>gross_margin_usd</code> and <code>margin_pct</code> whenever unit cost exists, and preserves blank competitor columns for your distributor sheet.</li>
          <li><strong>Append Audit Row to Sheets (<code>googleSheets</code>):</strong> writes every variant into the exact 16-column schema expected by the Notion tracker views.</li>
        </ol>

        <pre class="code-well" style="margin-top:18px">{html.escape(WORKFLOW_JSON_PREVIEW)}</pre>

        <h2>Three Notion views that run the weekly review</h2>
        <ul>
          {"".join(f"<li>{html.escape(v)}</li>" for v in NOTION_VIEWS)}
        </ul>

        <h2>When to buy the $59 one-time kit vs a $99+/mo monitor</h2>
        <p>If you need automated 3x/day scraping across hundreds of competitor product URLs or real-time Amazon Buy Box repricing, use Prisync, Priceva, or Repricer.com. If you already receive weekly distributor sheets or run periodic spot checks and want the 750-row audit schema, 5-node n8n JSON, Notion blueprint, and ROI calculator ready to import today, grab the one-time kit below.</p>

        <div class="cta-row" style="margin-top:26px">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get the complete 5-file kit — ${PRICE_USD}</a>
          <a class="btn-secondary" href="../">Back to Product Rich Pin &amp; visual catalog</a>
        </div>
      </div>

      <aside class="pin-aside" aria-label="2:3 workflow blueprint pin">
        <picture>
          <source srcset="../{html.escape(pin2['stem'])}.webp" type="image/webp">
          <img src="../{html.escape(pin2['stem'])}.png" alt="{html.escape(pin2['alt'])}" width="{PNG_SIZE[0]}" height="{PNG_SIZE[1]}" fetchpriority="high">
        </picture>
        <h3 style="margin:0 0 8px">2:3 Workflow Blueprint Pin</h3>
        <p style="margin:0 0 14px;font-size:0.9rem;color:var(--ink-muted)">Save the 5-node Shopify n8n workflow blueprint to your e-commerce ops board on Pinterest.</p>
        <a class="btn-secondary" style="width:100%" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save Article Pin on Pinterest</a>
      </aside>
    </article>
  </main>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin(rows: list[dict[str, str]]) -> str:
    """Build AEO Markdown twin at packs/ecom-catalog-pricing-pack.md."""
    attributed_buy = (
        f"{GUMROAD_URL}?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles"
    )
    sample_md_rows = "\n".join(
        f"| {r['sku']} | {r['product_name']} | {r['competitor']} | ${float(r['competitor_price_usd']):.2f} | "
        f"${float(r['our_price_usd']):.2f} | ${float(r['unit_cost_usd']):.2f} | {float(r['margin_pct']):.1f}% | "
        f"{float(r['gap_pct']):+.1f}% | ${float(r['map_price_usd']):.2f} | {r['below_map']} |"
        for r in rows[:6]
    )
    pin_lines = "\n".join(
        f"- **{p['title']}** ({p['rich_pin_type']} Rich Pin): {CANONICAL}{p['stem']}.png ({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG) | {CANONICAL}{p['stem']}.webp ({WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)"
        for p in PIN_SPECS
    )
    faq_md = "\n\n".join(f"**{q}**\n\n{a}" for q, a in FAQS)
    comp_md = "\n".join(
        f"| {t} | {m} | {y} | {d} | {b} | {tr} |" for t, m, y, d, b, tr in COMPETITORS
    )

    return f"""# {PRODUCT_NAME}

> One-time ${PRICE_USD} SKU margin, price-gap, and MAP floor audit kit for Shopify and DTC catalog teams: 750-row 16-column sample CSV, importable 5-node n8n Shopify workflow JSON, 2-database Notion tracker blueprint, ROI payback calculator CSV, setup playbook, and Pinterest Rich Pins 2:3 visual search catalog.

- **Price:** ${PRICE_USD} one-time, instant {ZIP_SIZE} ZIP download (60-day money-back guarantee)
- **Buy on Gumroad:** {attributed_buy}
- **Product Rich Pin landing page:** {CANONICAL}
- **Article Rich Pin workflow guide:** {GUIDE_CANONICAL}
- **Pinterest Visual Catalog CSV:** {CANONICAL}pinterest-catalog.csv
- **Pinterest Visual Catalog XML (RSS 2.0):** {CANONICAL}catalog.xml
- **Pinterest Visual Catalog JSON:** {CANONICAL}pinterest-catalog.json
- **Free MIT SKU Audit CLI:** {STARTER_REPO_URL}
- **Official Gumroad storefront:** {GUMROAD_STOREFRONT}
- **Verified:** {TODAY}

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Shopify & DTC catalog teams |
| Price | ${PRICE_USD} one-time (no recurring seat fee) |
| ZIP archive | {ZIP_SIZE} (5 files) |
| Sample CSV | {CSV_ROWS} rows across {CSV_COLS} columns (`ecom-catalog-pricing-pack_sku_audit_750.csv`) |
| n8n workflow | {WORKFLOW_NODES} working nodes (`ecom-catalog-pricing-pack_workflow.json`) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | {TODAY} |

## 2:3 Pinterest Visual Search Catalog assets

{pin_lines}

## Sample CSV excerpt (6 of 750 generated schema-test rows)

| sku | product_name | competitor | competitor_price | our_price | unit_cost | margin_pct | gap_pct | map_price | below_map |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{sample_md_rows}

## 5-node n8n workflow preview

```json
{WORKFLOW_JSON_PREVIEW}
```

## Honest comparison: one-time kit vs recurring SaaS (prices verified 2026-12-09)

| Product | Pricing | Year-1 Cost | Delivery Model | Best Fit | Main Tradeoff |
| --- | --- | --- | --- | --- | --- |
{comp_md}

## Tradeoffs and limits

- No competitor website scraping: the workflow reads your own Shopify catalog via `read_products`; you supply competitor prices from your own feed or distributor sheets.
- Generated sample rows: all 750 CSV rows use fictional products, brands, and rivals for schema and formula testing.
- Requires n8n (Cloud or self-hosted) and Google Sheets for the automated workflow; the CSV and ROI calculator work standalone in Excel or Google Sheets.

## FAQ

{faq_md}
"""


def write_catalog_feeds(out_dir: Path, pin_metrics: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Write pinterest-catalog.csv, catalog.xml (RSS 2.0), and pinterest-catalog.json."""
    csv_path = out_dir / "pinterest-catalog.csv"
    xml_path = out_dir / "catalog.xml"
    json_path = out_dir / "pinterest-catalog.json"

    fieldnames = [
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

    all_png_urls = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    csv_rows: list[dict[str, str]] = []
    manifest_pins: list[dict[str, Any]] = []

    for idx, p in enumerate(PIN_SPECS):
        img_url = f"{CANONICAL}{p['stem']}.png"
        webp_url = f"{CANONICAL}{p['stem']}.webp"
        other_imgs = ",".join(u for i, u in enumerate(all_png_urls) if i != idx)
        dest_link = _pin_utm_url(p["destination"], p["utm_content"])
        row = {
            "id": p["id"],
            "title": p["title"],
            "description": p["description"],
            "link": dest_link,
            "image_link": img_url,
            "additional_image_link": other_imgs,
            "price": f"{PRICE_STR} USD",
            "availability": "in stock",
            "condition": "new",
            "brand": "benthepythondev",
            "google_product_category": "Software > Business & Productivity Software",
            "product_type": "Digital Templates > E-Commerce Operations > SKU Pricing Audit",
            "custom_label_0": p["custom_label_0"],
            "custom_label_1": p["custom_label_1"],
        }
        csv_rows.append(row)
        metrics = pin_metrics[p["stem"]]
        manifest_pins.append(
            {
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
                "pngDimensions": metrics["pngDimensions"],
                "webpDimensions": metrics["webpDimensions"],
                "pngBytes": metrics["pngBytes"],
                "webpBytes": metrics["webpBytes"],
                "sha256": metrics["sha256"],
                "dhash": metrics["dhash"],
            }
        )

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)

    # Build Pinterest / Google Merchant RSS 2.0 XML feed
    ET.register_namespace("g", "http://base.google.com/ns/1.0")
    rss = ET.Element("rss", {"version": "2.0", "xmlns:g": "http://base.google.com/ns/1.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{PRODUCT_NAME} — Pinterest Visual Search Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Catalog RSS feed for {PRODUCT_NAME} (${PRICE_USD} one-time digital kit on Gumroad)."
    )
    for row in csv_rows:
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

    # Verify image dimensions, sizes, and dHash uniqueness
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

    # Verify HTML anti-slop & domain hygiene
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

    # Verify CSV + XML + JSON parse cleanly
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

    cfg = load_config()
    _, rows = load_preview_rows()

    if args.dry_run:
        print(f"[DRY-RUN] Canonical config: {cfg['name']} (${cfg['priceUsd']} | {cfg['checkoutUrl']})")
        print(f"[DRY-RUN] Loaded {len(rows)} canonical sample rows from {PREVIEW_CSV_PATH}")
        print(f"[DRY-RUN] Would write Product Rich Pin page: {OUT_DIR / 'index.html'}")
        print(f"[DRY-RUN] Would write Article Rich Pin guide: {GUIDE_DIR / 'index.html'}")
        print(f"[DRY-RUN] Would render {len(PIN_SPECS)} 2:3 pins ({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG + {WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)")
        print(f"[DRY-RUN] Would write pinterest-catalog.csv, catalog.xml, pinterest-catalog.json, and {MD_TWIN}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        pin_metrics = render_pins(OUT_DIR, rows)
        (OUT_DIR / "index.html").write_text(build_product_rich_pin_html(rows), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(build_article_rich_pin_html(rows), encoding="utf-8")
        MD_TWIN.write_text(build_markdown_twin(rows), encoding="utf-8")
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
