#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing page, 2:3 visual search catalog mockups,
Markdown twin, and Pinterest Catalog feeds for the Real Estate Wholesaler
Deal Pipeline Ops Pack ($89 one-time, Gumroad /l/jlyufu).

Generates under packs/real-estate-wholesaler-deal-ops-pack/:
  - index.html                      (Owned-domain Product/Article Rich Pin page)
  - pinterest-catalog.csv           (Pinterest Visual Catalog feed)
  - pinterest-catalog.json          (Structured catalog manifest + dHashes)
  - pin-deal-pipeline-2x3.png       (1000x1500 Pinterest-optimal PNG)
  - pin-deal-pipeline-2x3.webp      (1000x1500 WebP for fast web delivery)
  - pin-workflow-architecture-2x3.png / .webp
  - pin-roi-comparison-2x3.png / .webp
  - pin-*-2x3-hires.png             (only in --keep-hires; default writes 2000x3000 to TMPDIR for QA or packs/ if requested)
And Markdown twin:
  - packs/real-estate-wholesaler-deal-ops-pack.md

Usage:
  python3 scripts/build_wholesaler_pinterest_assets.py --dry-run
  python3 scripts/build_wholesaler_pinterest_assets.py --write
  python3 scripts/build_wholesaler_pinterest_assets.py --verify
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
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SLUG = "real-estate-wholesaler-deal-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"
SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/jlyufu"
STARTER_REPO_URL = "https://github.com/benthepythondev00/real-estate-wholesaler-deal-ops-pack-starter"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-15"
PUBLISHED_ISO = "2026-12-15T00:00:00Z"

PRODUCT_NAME = "Real Estate Wholesaler Deal Pipeline Ops Pack"
PRICE_USD = 89
PRICE_STR = "89.00"
ZIP_SIZE = "6.7 KB"
CSV_ROWS = 500
WORKFLOW_NODES = 3

# Sibling cover dHashes already in the registry (must keep Hamming distance >= 10)
EXISTING_COVER_DHASHES = {
    "bundle-real-estate-wholesaler-deal-ops-pack-hero": "868eaeacacacaaae",
    "bundle-real-estate-wholesaler-deal-ops-pack-preview": "a48a8a8a9a989881",
}

# Verified exact sample rows from real-estate-wholesaler-deal-ops-pack_sample_500.csv
CSV_HEADERS = ["id", "entity_name", "metric_value", "currency", "captured_at"]
CSV_SAMPLE_ROWS = [
    ["real-estate-wholesaler-deal-ops-pack-0001", "Proptech Real Estate Record 1", "52.75", "USD", "2026-12-01T09:15:00Z"],
    ["real-estate-wholesaler-deal-ops-pack-0002", "Proptech Real Estate Record 2", "56.50", "USD", "2026-12-01T09:30:00Z"],
    ["real-estate-wholesaler-deal-ops-pack-0003", "Proptech Real Estate Record 3", "60.25", "USD", "2026-12-01T09:45:00Z"],
    ["real-estate-wholesaler-deal-ops-pack-0004", "Proptech Real Estate Record 4", "64.00", "USD", "2026-12-01T10:00:00Z"],
    ["real-estate-wholesaler-deal-ops-pack-0005", "Proptech Real Estate Record 5", "67.75", "USD", "2026-12-01T10:15:00Z"],
]

WORKFLOW_JSON_PREVIEW = json.dumps(
    {
        "name": "Real Estate Wholesaler Deal Pipeline Ops Pack Daily Sync",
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
        "meta": {"instanceId": "factory-core-real-estate-wholesaler-deal-ops-pack"},
    },
    indent=2,
)

# Verified exact calculator rows from real-estate-wholesaler-deal-ops-pack_calculator.csv
CALC_ROWS = [
    ("Inputs", "monthly_records", "500", "Expected records processed per month"),
    ("Inputs", "hourly_analyst_rate_usd", "65.00", "Blended ops team hourly cost"),
    ("Model", "hours_saved_per_month", "14.0", "Automated sync + alerting time savings"),
    ("Summary", "estimated_monthly_roi_usd", "910.00", "=hours_saved_per_month * hourly_analyst_rate_usd"),
]

NOTION_VIEWS = [
    "Master Dashboard — Table view (structured record log synced from CSV/Sheets schema)",
    "Master Dashboard — Pipeline view (deal stages from intake through disposition)",
    "Master Dashboard — Alerts view (flag high-priority or stale records for follow-up)",
]

DELIVERABLES = [
    "Importable n8n Workflow (real-estate-wholesaler-deal-ops-pack_workflow.json) — 3-node inactive-by-default pipeline: Schedule Trigger, HTTP Request Fetch Data, and Google Sheets Upsert Sheet.",
    "Structured Sample Dataset (real-estate-wholesaler-deal-ops-pack_sample_500.csv) — 500 synthetic populated records across 5 columns (id, entity_name, metric_value, currency, captured_at) for immediate schema mapping and dry-run import checks.",
    "Notion Workspace Blueprint (NOTION_TEMPLATE.md) — Master Dashboard layout specifying Table, Pipeline, and Alerts views.",
    "ROI Spreadsheet Calculator (real-estate-wholesaler-deal-ops-pack_calculator.csv) — editable monthly records, hourly analyst rate ($65 default), and time-savings model (14 hrs/mo = $910/mo modeled value).",
    "Quickstart Setup Playbook (PLAYBOOK.md) — step-by-step rollout checklist covering n8n JSON import, HTTP source + Google Sheets credential wiring, and schedule activation.",
]

TRADEOFFS = [
    "Bring your own live data source: the 500-row CSV is synthetic sample data for schema and import verification, not live distressed-seller phone numbers or MLS property records.",
    "Bring your own credentials: connect your own n8n instance (Cloud or self-hosted), HTTP data feed (such as Listingrail API or a county/portal export endpoint), and Google Sheets OAuth credential.",
    "Starter 3-node workflow shell: ships inactive with empty parameter placeholders so your first test run never overwrites a live sheet before you map columns.",
    "No built-in dialer, SMS blaster, or skip-tracing credits: if you need an all-in-one outbound phone/SMS CRM with bundled nationwide property data, a recurring SaaS like PropStream, BatchLeads, DealMachine, or REsimpli fits better.",
]

COMPETITORS = [
    (
        "Real Estate Wholesaler Deal Pipeline Ops Pack (This kit)",
        "$89 one-time",
        "Self-hosted n8n + CSV + Notion ZIP",
        "Acquisitions ops teams already using n8n and Google Sheets who want repeatable sync plumbing without another monthly SaaS seat",
        "Requires connecting your own HTTP data source and Google Sheets credentials; no bundled skip-tracing or dialer",
    ),
    (
        "PropStream",
        "From $99/mo (published tier)",
        "Recurring SaaS subscription",
        "Investors needing nationwide public-record search, comps, and built-in list filtering in one portal",
        "Ongoing monthly subscription cost and per-record export limits; custom workflow automation still requires external glue",
    ),
    (
        "BatchLeads",
        "Recurring monthly SaaS",
        "Subscription + usage credits",
        "High-volume wholesaling teams buying skip-tracing, list stacking, and built-in dialer workflows together",
        "Recurring monthly seat and credit spend even during slow deal months",
    ),
    (
        "DealMachine",
        "Recurring monthly SaaS",
        "Subscription + mail/data add-ons",
        "Driving-for-dollars teams and field wholesalers running direct mail and owner lookup from mobile",
        "Subscription lock-in; overkill if you only want structured HTTP-to-Sheets pipeline automation",
    ),
    (
        "REsimpli",
        "Recurring monthly CRM",
        "All-in-one investor CRM",
        "Teams wanting calling, SMS, eSign, and accounting bundled inside a single hosted investor CRM",
        "Higher recurring monthly price; rigid schema compared to owning your own n8n + Sheets + Notion stack",
    ),
]

FAQS = [
    (
        "What exact files are inside the Real Estate Wholesaler Deal Pipeline Ops Pack ZIP?",
        "The instant-download ZIP (6.7 KB) contains five verified files: real-estate-wholesaler-deal-ops-pack_workflow.json (3-node n8n workflow), real-estate-wholesaler-deal-ops-pack_sample_500.csv (500 structured sample rows across 5 columns), NOTION_TEMPLATE.md (Master Dashboard blueprint with Table, Pipeline, and Alerts views), real-estate-wholesaler-deal-ops-pack_calculator.csv (editable ROI model), and PLAYBOOK.md (quickstart setup checklist).",
    ),
    (
        "Does the 500-row sample CSV contain real motivated-seller addresses or phone numbers?",
        "No. The 500-row CSV uses structured synthetic records (id, entity_name, metric_value, currency, captured_at) so you can validate your n8n column mapping, spreadsheet formulas, and Notion views immediately without exposing real personal data. To pull live property listings, point the HTTP Request node at your own property API or feed.",
    ),
    (
        "Is this a recurring subscription or a one-time purchase?",
        "It is a one-time $89 payment processed through Gumroad as Merchant of Record. Gumroad delivers the ZIP immediately after checkout and issues automatic EU VAT and sales tax invoices. There are no recurring per-seat renewals.",
    ),
    (
        "How does the 3-node n8n workflow run?",
        "The workflow imports in an inactive state and chains three standard n8n nodes: Schedule Trigger (node-1) triggers Fetch Data via HTTP Request (node-2), which feeds Upsert Sheet via Google Sheets (node-3). You attach your own HTTP endpoint and Google Sheets credential before toggling the schedule on.",
    ),
    (
        "How does this compare to PropStream, BatchLeads, DealMachine, or REsimpli?",
        "Those platforms are recurring monthly SaaS products that bundle nationwide property databases, skip-tracing, or built-in calling/SMS. This $89 kit is self-hosted automation plumbing (n8n JSON + CSV schema + Notion layout + ROI calculator) for teams that already source their own leads or API feeds and want zero monthly workflow software rent.",
    ),
    (
        "Can I test the deal pipeline model before buying?",
        "Yes. You can inspect the exact CSV headers, 5 real sample rows, full 3-node n8n JSON, Notion views, and interactive ROI calculator right on this page, or clone the free open-core starter CLI repo on GitHub before deciding whether to buy the full $89 Gumroad pack.",
    ),
]

PIN_SPECS = [
    {
        "id": "wholesaler-ops-pin-01-spec",
        "stem": "pin-deal-pipeline-2x3",
        "title": "Real Estate Wholesaler Deal Pipeline Ops Pack — n8n + CSV + Notion ($89)",
        "pin_title": "Real Estate Wholesaler Deal Pipeline Ops Pack ($89 One-Time n8n + CSV Kit)",
        "description": (
            "One-time $89 real estate wholesaling deal pipeline ops pack: importable 3-node n8n "
            "Schedule-to-HTTP-to-Google-Sheets workflow JSON, 500-row sample CSV schema, Notion "
            "Master Dashboard blueprint (Table, Pipeline, Alerts), ROI calculator, and setup playbook."
        ),
        "alt": (
            "Real Estate Wholesaler Deal Pipeline Ops Pack editorial spec sheet showing 3-node n8n "
            "workflow flow, 5 sample rows from the 500-row CSV schema, and $89 one-time ZIP price."
        ),
        "board_suggestion": "Real Estate & Ops Automation Templates",
        "angle": "Hero Product Rich Pin — Editorial Spec Sheet",
    },
    {
        "id": "wholesaler-ops-pin-02-workflow",
        "stem": "pin-workflow-architecture-2x3",
        "title": "3-Node n8n Real Estate Deal Sync & Notion Blueprint ($89 One-Time)",
        "pin_title": "3-Node n8n Real Estate Wholesaler Sync Workflow + Notion Blueprint",
        "description": (
            "Visual blueprint of the Real Estate Wholesaler Deal Pipeline Ops Pack: Schedule Trigger, "
            "HTTP Request Fetch Data, and Google Sheets Upsert Sheet in n8n paired with Notion Table, "
            "Pipeline, and Alerts views. $89 one-time instant ZIP on Gumroad."
        ),
        "alt": (
            "Dark architectural blueprint diagram of the 3-node n8n workflow (Schedule Trigger to HTTP "
            "Request to Google Sheets Upsert) and Notion Master Dashboard views included in the $89 pack."
        ),
        "board_suggestion": "Real Estate & Ops Automation Templates",
        "angle": "Workflow Architecture Pin — Dark Blueprint Canvas",
    },
    {
        "id": "wholesaler-ops-pin-03-roi",
        "stem": "pin-roi-comparison-2x3",
        "title": "Wholesaler Deal Ops ROI Ledger: $89 One-Time vs Recurring SaaS",
        "pin_title": "Real Estate Wholesaler Ops Calculator: 14 Hrs/Mo Saved for $89 One-Time",
        "description": (
            "Compare recurring $99-$199/mo real estate CRM rent against a one-time $89 self-hosted "
            "n8n + CSV + Notion workflow kit. Includes the editable ROI spreadsheet model (500 records/mo, "
            "14 hours saved at $65/hr = $910/mo modeled ops value)."
        ),
        "alt": (
            "Editorial ROI ledger comparing recurring monthly real estate SaaS fees with the $89 one-time "
            "Real Estate Wholesaler Deal Pipeline Ops Pack calculator showing 14 hours saved per month."
        ),
        "board_suggestion": "Real Estate & Ops Automation Templates",
        "angle": "ROI & Cost-Comparison Pin — Split Editorial Ledger",
    },
]

TITLE = "Real Estate Wholesaler Deal Pipeline Ops Pack ($89)"
META_DESC = (
    "One-time $89 real estate wholesaling ops kit: 3-node n8n sync JSON, 500-row sample CSV, "
    "Notion Master Dashboard blueprint, and ROI payback calculator."
)
KEYWORDS = [
    "real estate wholesaler deal pipeline ops pack",
    "real estate wholesaling n8n workflow template",
    "wholesaler deal pipeline spreadsheet csv",
    "real estate wholesaler notion dashboard blueprint",
    "proptech deal pipeline automation kit",
    "real estate ops roi calculator csv",
]


def esc(val: str) -> str:
    return html.escape(str(val), quote=True)


def dhash(path: Path) -> str:
    from PIL import Image

    with Image.open(path) as im:
        im = im.convert("L").resize((9, 8))
        pixels = list(im.getdata())
    bits = "".join(
        "1" if pixels[y * 9 + x] > pixels[y * 9 + x + 1] else "0"
        for y in range(8)
        for x in range(8)
    )
    return f"{int(bits, 2):016x}"


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def _pin_common_fonts() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com" />'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />'
        '<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />'
    )


def render_pin_01_html() -> str:
    """2000x3000 (2:3) Editorial Spec Sheet — Light Architectural Paper."""
    rows_html = "\n".join(
        f"""<tr{' class="alt"' if i % 2 else ''}>
          <td class="mono">{esc(r[0].replace('real-estate-wholesaler-deal-ops-pack-', 'deal-'))}</td>
          <td>{esc(r[1])}</td>
          <td class="num">{esc(r[2])}</td>
          <td class="mono">{esc(r[3])}</td>
          <td class="mono">{esc(r[4][:16].replace('T', ' '))}</td>
        </tr>"""
        for i, r in enumerate(CSV_SAMPLE_ROWS)
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
{_pin_common_fonts()}
<style>
  :root {{
    --paper: #f5f4ef;
    --surface: #ffffff;
    --tint: #eceae1;
    --ink: #171715;
    --muted: #4b4b45;
    --signal: #f5be2e;
    --pine: #124e38;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2000px; height: 3000px;
    background: var(--paper); color: var(--ink);
    font-family: 'Public Sans', 'DejaVu Sans', sans-serif;
    overflow: hidden;
  }}
  body {{ display: flex; flex-direction: column; padding: 112px 112px 96px; }}
  .mast {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 38px; border-bottom: 5px solid var(--ink);
  }}
  .brand {{
    display: flex; align-items: center; gap: 24px;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 46px;
  }}
  .mark {{
    width: 74px; height: 74px; background: var(--ink); color: var(--signal);
    display: grid; place-items: center; font-size: 34px; letter-spacing: 0.04em;
  }}
  .domain {{ font-size: 34px; font-weight: 600; color: var(--muted); }}
  h1 {{
    margin-top: 76px;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 138px; line-height: 0.98; letter-spacing: -0.04em;
    max-width: 1740px;
  }}
  .deck {{
    margin-top: 42px; font-size: 46px; line-height: 1.38; color: var(--muted);
    max-width: 1620px;
  }}
  .flow {{
    margin-top: 78px; display: grid; grid-template-columns: 1fr 72px 1fr 72px 1fr;
    align-items: center;
  }}
  .node {{
    background: var(--surface); border: 4px solid var(--ink);
    padding: 36px 34px;
  }}
  .node-name {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 40px;
  }}
  .node-type {{
    margin-top: 12px; font-family: 'JetBrains Mono', monospace; font-size: 26px;
    color: var(--pine);
  }}
  .rail {{
    height: 8px; background: var(--ink); position: relative;
  }}
  .rail::after {{
    content: ""; position: absolute; right: -4px; top: -12px;
    border-left: 24px solid var(--ink); border-top: 16px solid transparent;
    border-bottom: 16px solid transparent;
  }}
  .sheet-title {{
    margin-top: 84px; margin-bottom: 24px;
    display: flex; justify-content: space-between; align-items: baseline;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 44px;
  }}
  .sheet-title span {{
    font-family: 'JetBrains Mono', monospace; font-size: 30px; font-weight: 400; color: var(--muted);
  }}
  table {{
    width: 100%; border-collapse: collapse; background: var(--surface);
    border: 4px solid var(--ink); font-variant-numeric: tabular-nums;
  }}
  thead th {{
    background: var(--ink); color: var(--paper); text-align: left;
    padding: 28px 26px; font-size: 28px; font-weight: 600;
  }}
  thead th.num, tbody td.num {{ text-align: right; }}
  tbody td {{
    padding: 30px 26px; font-size: 31px; border-bottom: 2px solid #d7d5ca;
  }}
  tbody tr.alt td {{ background: var(--tint); }}
  tbody td.mono {{ font-family: 'JetBrains Mono', monospace; font-size: 26px; color: var(--muted); }}
  tbody td.num {{ font-family: 'JetBrains Mono', monospace; font-weight: 600; color: var(--pine); }}
  .inventory {{
    margin-top: 56px; display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
  }}
  .inv-item {{
    background: var(--tint); padding: 34px 36px; border-top: 5px solid var(--ink);
  }}
  .inv-item strong {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 38px;
  }}
  .inv-item span {{
    display: block; margin-top: 10px; font-size: 32px; color: var(--muted);
  }}
  .rollout {{
    margin-top: 52px; background: var(--surface); border: 4px solid var(--ink);
    padding: 40px 44px;
  }}
  .rollout-head {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 38px;
    margin-bottom: 24px;
  }}
  .rollout ol {{
    padding-left: 44px; display: flex; flex-direction: column; gap: 18px;
    font-size: 32px; line-height: 1.38; color: var(--ink);
  }}
  .rollout code {{
    font-family: 'JetBrains Mono', monospace; font-size: 27px; color: var(--pine);
  }}
  .footer-bar {{
    margin-top: auto; background: var(--signal); border: 5px solid var(--ink);
    padding: 52px 60px; display: flex; justify-content: space-between; align-items: center;
  }}
  .price-wrap {{ display: flex; align-items: baseline; gap: 28px; }}
  .price {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 132px; line-height: 0.9; letter-spacing: -0.04em;
  }}
  .price-note {{ font-size: 38px; font-weight: 700; line-height: 1.25; }}
  .cta-note {{
    text-align: right; font-size: 34px; font-weight: 600; line-height: 1.35;
  }}
</style>
</head>
<body>
  <header class="mast">
    <div class="brand"><span class="mark">LR</span><span>Listingrail Ops Packs</span></div>
    <div class="domain">listingrail.com/packs</div>
  </header>

  <h1>Real Estate Wholesaler Deal Pipeline Ops Pack</h1>
  <p class="deck">Importable 3-node n8n sync workflow, 500-row structured CSV schema, Notion Master Dashboard blueprint, and ROI calculator.</p>

  <section class="flow" aria-label="3-node n8n workflow">
    <div class="node">
      <div class="node-name">Schedule Trigger</div>
      <div class="node-type">n8n.scheduleTrigger</div>
    </div>
    <div class="rail"></div>
    <div class="node">
      <div class="node-name">Fetch Data</div>
      <div class="node-type">n8n.httpRequest</div>
    </div>
    <div class="rail"></div>
    <div class="node">
      <div class="node-name">Upsert Sheet</div>
      <div class="node-type">n8n.googleSheets</div>
    </div>
  </section>

  <div class="sheet-title">
    <div>Sample CSV Schema (5 of 500 Rows)</div>
    <span>sample_500.csv</span>
  </div>
  <table>
    <thead>
      <tr><th>id</th><th>entity_name</th><th class="num">metric</th><th>ccy</th><th>captured_at</th></tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>

  <section class="inventory">
    <div class="inv-item">
      <strong>Notion Workspace Blueprint</strong>
      <span>Master Dashboard: Table, Pipeline &amp; Alerts views</span>
    </div>
    <div class="inv-item">
      <strong>ROI Calculator + Playbook</strong>
      <span>14 hrs/mo saved at $65/hr = $910/mo modeled ops value</span>
    </div>
  </section>

  <section class="rollout">
    <div class="rollout-head">15-Minute Rollout Checklist (PLAYBOOK.md)</div>
    <ol>
      <li>Download and unzip the 6.7 KB digital bundle archive after Gumroad checkout.</li>
      <li>Import <code>workflow.json</code> into n8n and wire your HTTP source + Google Sheets credentials.</li>
      <li>Load <code>sample_500.csv</code> and <code>calculator.csv</code> to verify column mapping before enabling the trigger.</li>
    </ol>
  </section>

  <footer class="footer-bar">
    <div class="price-wrap">
      <div class="price">$89</div>
      <div class="price-note">One-time ZIP<br />No monthly seats</div>
    </div>
    <div class="cta-note">5 verified files (6.7 KB)<br />Inspect free preview online</div>
  </footer>
</body>
</html>"""


def render_pin_02_html() -> str:
    """2000x3000 (2:3) Workflow Architecture Blueprint — Dark Slate Canvas."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
{_pin_common_fonts()}
<style>
  :root {{
    --slate: #141413;
    --panel: #1f1f1c;
    --paper: #f5f4ef;
    --ink: #171715;
    --muted-light: #b8b6ac;
    --muted-dark: #4b4b45;
    --signal: #f5be2e;
    --mint: #9dd6b0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2000px; height: 3000px;
    background: var(--slate); color: var(--paper);
    font-family: 'Public Sans', 'DejaVu Sans', sans-serif;
    overflow: hidden;
  }}
  body {{ display: flex; flex-direction: column; padding: 112px 112px 96px; }}
  .top {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 36px; border-bottom: 4px solid #353530;
  }}
  .top-left {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 44px; color: var(--signal);
  }}
  .top-right {{ font-size: 34px; color: var(--muted-light); }}
  h1 {{
    margin-top: 72px;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 134px; line-height: 0.98; letter-spacing: -0.04em;
    max-width: 1700px;
  }}
  .sub {{
    margin-top: 38px; font-size: 44px; line-height: 1.4; color: var(--muted-light);
    max-width: 1580px;
  }}
  .stack {{
    margin-top: 76px; display: flex; flex-direction: column; gap: 0;
  }}
  .step-card {{
    background: var(--paper); color: var(--ink);
    padding: 46px 54px; display: grid; grid-template-columns: 1fr 480px;
    gap: 36px; align-items: center; border-left: 14px solid var(--signal);
  }}
  .step-title {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 52px;
  }}
  .step-desc {{
    margin-top: 12px; font-size: 34px; line-height: 1.35; color: var(--muted-dark);
  }}
  .step-code {{
    background: var(--slate); color: var(--mint);
    font-family: 'JetBrains Mono', monospace; font-size: 27px;
    padding: 28px 30px; line-height: 1.5;
  }}
  .connector {{
    width: 10px; height: 56px; background: var(--signal); margin-left: 72px;
  }}
  .notion-box {{
    margin-top: 78px; background: var(--panel); border: 3px solid #3a3a34;
    padding: 52px 54px;
  }}
  .notion-head {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 48px;
    color: var(--signal); margin-bottom: 32px;
  }}
  .views {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 30px;
  }}
  .view {{
    background: #141413; padding: 34px 30px; border-top: 5px solid var(--mint);
  }}
  .view strong {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 38px;
    color: var(--paper);
  }}
  .view p {{
    margin-top: 12px; font-size: 29px; line-height: 1.4; color: var(--muted-light);
  }}
  .schema-strip {{
    margin-top: 44px; background: var(--panel); border: 3px solid #3a3a34;
    padding: 40px 54px;
  }}
  .schema-strip-head {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 40px;
    color: var(--paper); margin-bottom: 24px;
  }}
  .schema-cols {{
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px;
  }}
  .schema-col {{
    background: #141413; padding: 22px 20px; border-top: 4px solid var(--signal);
  }}
  .schema-col code {{
    display: block; font-family: 'JetBrains Mono', monospace; font-size: 26px;
    color: var(--signal); font-weight: 600;
  }}
  .schema-col span {{
    display: block; margin-top: 8px; font-size: 24px; color: var(--muted-light);
  }}
  .bottom {{
    margin-top: auto; padding-top: 54px; border-top: 4px solid #353530;
    display: flex; justify-content: space-between; align-items: flex-end;
  }}
  .zip-files {{
    font-family: 'JetBrains Mono', monospace; font-size: 28px; line-height: 1.65;
    color: var(--muted-light);
  }}
  .zip-files b {{ color: var(--paper); }}
  .tag-price {{
    background: var(--signal); color: var(--ink);
    padding: 40px 54px; text-align: right;
  }}
  .tag-price strong {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 108px; line-height: 0.92; letter-spacing: -0.04em;
  }}
  .tag-price span {{
    display: block; margin-top: 14px; font-size: 34px; font-weight: 700;
  }}
</style>
</head>
<body>
  <header class="top">
    <div class="top-left">n8n + Notion Blueprint</div>
    <div class="top-right">listingrail.com/packs</div>
  </header>

  <h1>3-Node Deal Pipeline Sync for Wholesalers</h1>
  <p class="sub">Ships inactive so you wire your own HTTP feed and Google Sheets credentials safely before turning on scheduled runs.</p>

  <section class="stack">
    <div class="step-card">
      <div>
        <div class="step-title">Schedule Trigger</div>
        <div class="step-desc">Runs your recurring deal-list sync on the cadence your acquisitions team sets.</div>
      </div>
      <div class="step-code">node-1<br />n8n-nodes-base<br />.scheduleTrigger</div>
    </div>
    <div class="connector"></div>
    <div class="step-card">
      <div>
        <div class="step-title">Fetch Data (HTTP)</div>
        <div class="step-desc">Pulls structured records from your own property API, county feed, or webhook source.</div>
      </div>
      <div class="step-code">node-2<br />n8n-nodes-base<br />.httpRequest</div>
    </div>
    <div class="connector"></div>
    <div class="step-card">
      <div>
        <div class="step-title">Upsert Google Sheet</div>
        <div class="step-desc">Writes mapped rows cleanly into your live deal tracker sheet alongside the 500-row sample schema.</div>
      </div>
      <div class="step-code">node-3<br />n8n-nodes-base<br />.googleSheets</div>
    </div>
  </section>

  <section class="notion-box">
    <div class="notion-head">Paired Notion Master Dashboard Views</div>
    <div class="views">
      <div class="view">
        <strong>Table View</strong>
        <p>Full structured deal ledger matching the 5-column sample CSV schema.</p>
      </div>
      <div class="view">
        <strong>Pipeline View</strong>
        <p>Track properties from intake to underwriting and buyer disposition.</p>
      </div>
      <div class="view">
        <strong>Alerts View</strong>
        <p>Surface price shifts, stale leads, and records waiting on follow-up.</p>
      </div>
    </div>
  </section>

  <section class="schema-strip">
    <div class="schema-strip-head">Verified 500-Row Sample CSV Columns (sample_500.csv)</div>
    <div class="schema-cols">
      <div class="schema-col"><code>id</code><span>Unique record key</span></div>
      <div class="schema-col"><code>entity_name</code><span>Property / lead label</span></div>
      <div class="schema-col"><code>metric_value</code><span>Numeric score / value</span></div>
      <div class="schema-col"><code>currency</code><span>ISO currency (USD)</span></div>
      <div class="schema-col"><code>captured_at</code><span>UTC ISO timestamp</span></div>
    </div>
  </section>

  <footer class="bottom">
    <div class="zip-files">
      <b>Included in the 6.7 KB ZIP:</b><br />
      real-estate-wholesaler-deal-ops-pack_workflow.json<br />
      real-estate-wholesaler-deal-ops-pack_sample_500.csv<br />
      NOTION_TEMPLATE.md &middot; calculator.csv &middot; PLAYBOOK.md
    </div>
    <div class="tag-price">
      <strong>$89</strong>
      <span>One-Time Pack</span>
    </div>
  </footer>
</body>
</html>"""


def render_pin_03_html() -> str:
    """2000x3000 (2:3) ROI & Cost Comparison Ledger — Deep Pine Split Editorial."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
{_pin_common_fonts()}
<style>
  :root {{
    --pine: #124e38;
    --pine-dark: #0d3a2a;
    --paper: #f5f4ef;
    --surface: #ffffff;
    --tint: #eceae1;
    --ink: #171715;
    --muted: #4b4b45;
    --signal: #f5be2e;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2000px; height: 3000px;
    background: var(--paper); color: var(--ink);
    font-family: 'Public Sans', 'DejaVu Sans', sans-serif;
    overflow: hidden;
  }}
  .hero-band {{
    background: var(--pine); color: var(--paper);
    padding: 112px 112px 104px;
  }}
  .kicker-row {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 34px; border-bottom: 3px solid rgba(245, 244, 239, 0.28);
    font-size: 36px; font-weight: 600; color: #d8e7df;
  }}
  h1 {{
    margin-top: 68px;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 132px; line-height: 0.99; letter-spacing: -0.04em;
    max-width: 1740px;
  }}
  .hero-sub {{
    margin-top: 38px; font-size: 45px; line-height: 1.38; color: #dcebe3;
    max-width: 1620px;
  }}
  .body-band {{
    padding: 96px 112px 96px; display: flex; flex-direction: column; height: 1930px;
  }}
  h2 {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 56px;
    margin-bottom: 32px;
  }}
  .calc-table {{
    width: 100%; border-collapse: collapse; background: var(--surface);
    border: 4px solid var(--ink); font-variant-numeric: tabular-nums;
  }}
  .calc-table th {{
    background: var(--ink); color: var(--paper); text-align: left;
    padding: 28px 32px; font-size: 30px; font-weight: 600;
  }}
  .calc-table td {{
    padding: 34px 32px; font-size: 36px; border-bottom: 2px solid #d7d5ca;
  }}
  .calc-table tr.total td {{
    background: var(--signal); font-weight: 700; border-bottom: none;
  }}
  .calc-table .num {{
    text-align: right; font-family: 'JetBrains Mono', monospace; font-weight: 600;
  }}
  .compare-grid {{
    margin-top: 74px; display: grid; grid-template-columns: 1fr 1fr; gap: 36px;
  }}
  .col-box {{
    background: var(--surface); border: 4px solid var(--ink); padding: 48px 44px;
  }}
  .col-box.highlight {{ background: var(--tint); border-width: 6px; }}
  .col-head {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 46px;
  }}
  .col-price {{
    margin-top: 18px; font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 86px; line-height: 1; color: var(--pine);
  }}
  .col-box.saas .col-price {{ color: var(--muted); }}
  .col-list {{
    margin-top: 30px; list-style: none; display: flex; flex-direction: column; gap: 20px;
    font-size: 33px; line-height: 1.38; color: var(--ink);
  }}
  .col-list li {{ padding-left: 34px; position: relative; }}
  .col-list li::before {{
    content: ""; position: absolute; left: 0; top: 15px;
    width: 16px; height: 16px; background: var(--pine);
  }}
  .col-box.saas .col-list li::before {{ background: var(--muted); }}
  .payback-bar {{
    margin-top: 56px; background: var(--ink); color: var(--paper);
    padding: 40px 48px; display: flex; justify-content: space-between; align-items: center;
  }}
  .payback-bar strong {{
    font-family: 'Space Grotesk', sans-serif; font-size: 46px; color: var(--signal);
  }}
  .payback-bar span {{
    font-size: 34px; color: #e2e0d6;
  }}
  .foot {{
    margin-top: auto; padding-top: 44px; border-top: 5px solid var(--ink);
    display: flex; justify-content: space-between; align-items: center;
  }}
  .foot-left {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 46px;
  }}
  .foot-right {{
    background: var(--ink); color: var(--signal);
    padding: 28px 46px; font-family: 'Space Grotesk', sans-serif;
    font-weight: 700; font-size: 40px;
  }}
</style>
</head>
<body>
  <section class="hero-band">
    <div class="kicker-row">
      <span>Listingrail Deal Ops Ledger</span>
      <span>listingrail.com/packs</span>
    </div>
    <h1>Own Your Deal Sync Plumbing for $89 One-Time</h1>
    <p class="hero-sub">Built from the verified calculator shipped inside the Real Estate Wholesaler Deal Pipeline Ops Pack.</p>
  </section>

  <section class="body-band">
    <h2>Included ROI Model (calculator.csv)</h2>
    <table class="calc-table">
      <thead>
        <tr><th>Parameter</th><th>Default Assumption</th><th class="num">Value</th></tr>
      </thead>
      <tbody>
        <tr><td>monthly_records</td><td>Records synced per month</td><td class="num">500</td></tr>
        <tr><td>hourly_analyst_rate_usd</td><td>Blended ops team hourly cost</td><td class="num">$65.00/hr</td></tr>
        <tr><td>hours_saved_per_month</td><td>Automated sync + alerting savings</td><td class="num">14.0 hrs</td></tr>
        <tr class="total"><td>estimated_monthly_roi_usd</td><td>hours_saved &times; hourly_rate</td><td class="num">$910.00/mo</td></tr>
      </tbody>
    </table>

    <div class="compare-grid">
      <div class="col-box saas">
        <div class="col-head">Recurring PropTech SaaS</div>
        <div class="col-price">$99+/mo</div>
        <ul class="col-list">
          <li>Monthly per-seat rent (PropStream, BatchLeads, REsimpli)</li>
          <li>Great if you need built-in data + dialer</li>
          <li>Ongoing spend even between closings</li>
        </ul>
      </div>
      <div class="col-box highlight">
        <div class="col-head">Wholesaler Ops Pack</div>
        <div class="col-price">$89 once</div>
        <ul class="col-list">
          <li>3-node n8n JSON + 500-row sample CSV</li>
          <li>Notion Master Dashboard + Playbook</li>
          <li>Zero monthly renewal fees (Gumroad MoR)</li>
        </ul>
      </div>
    </div>

    <div class="payback-bar">
      <strong>~3-Day Modeled Payback</strong>
      <span>$89 one-time vs $910/mo ops labor savings</span>
    </div>

    <footer class="foot">
      <div class="foot-left">Real Estate Wholesaler Deal Pipeline Ops Pack</div>
      <div class="foot-right">Inspect Free Preview</div>
    </footer>
  </section>
</body>
</html>"""


def render_page_html(pin_manifest: list[dict[str, Any]]) -> str:
    """Render the owned-domain Pinterest Rich Pin landing page."""
    primary_pin_url = f"{CANONICAL}{PIN_SPECS[0]['stem']}.png"
    csv_preview_text = "\n".join([",".join(CSV_HEADERS)] + [",".join(r) for r in CSV_SAMPLE_ROWS])
    csv_head_html = "".join(f"<th>{esc(h)}</th>" for h in CSV_HEADERS)
    csv_rows_html = "".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
        for row in CSV_SAMPLE_ROWS
    )
    calc_rows_html = "".join(
        f"<tr><td>{esc(sec)}</td><td><code>{esc(param)}</code></td><td class=\"num\">{esc(val)}</td><td>{esc(note)}</td></tr>"
        for sec, param, val, note in CALC_ROWS
    )
    notion_html = "".join(f"<li>{esc(v)}</li>" for v in NOTION_VIEWS)
    deliverables_html = "".join(f"<li>{esc(d)}</li>" for d in DELIVERABLES)
    tradeoffs_html = "".join(f"<li>{esc(t)}</li>" for t in TRADEOFFS)
    comp_rows_html = "".join(
        f"""<tr>
          <th scope="row">{esc(tool)}</th>
          <td class="num"><strong>{esc(pricing)}</strong></td>
          <td>{esc(model)}</td>
          <td>{esc(best)}</td>
          <td>{esc(tradeoff)}</td>
        </tr>"""
        for tool, pricing, model, best, tradeoff in COMPETITORS
    )
    faq_html = "".join(
        f"""<article class="faq-item">
          <h3>{esc(q)}</h3>
          <p>{esc(a)}</p>
        </article>"""
        for q, a in FAQS
    )

    # Pinterest Visual Search Catalog cards (2:3 vertical mockups with Save-to-Pinterest intent URLs)
    from urllib.parse import urlencode

    pin_cards_html = []
    image_objects = []
    for idx, spec in enumerate(PIN_SPECS):
        png_url = f"{CANONICAL}{spec['stem']}.png"
        webp_rel = f"{spec['stem']}.webp"
        png_rel = f"{spec['stem']}.png"
        img_loading = 'fetchpriority="high"' if idx == 0 else 'loading="lazy" decoding="async"'
        pin_intent = "https://www.pinterest.com/pin/create/button/?" + urlencode(
            {
                "url": CANONICAL,
                "media": png_url,
                "description": f"{spec['pin_title']} — {spec['description']}",
            }
        )
        pin_cards_html.append(
            f"""<figure class="pin-card">
          <a href="{esc(png_rel)}" class="pin-media-link" title="Open full 1000x1500 Pinterest visual mockup">
            <picture>
              <source srcset="{esc(webp_rel)}" type="image/webp">
              <img src="{esc(png_rel)}" alt="{esc(spec['alt'])}" width="1000" height="1500" {img_loading}>
            </picture>
          </a>
          <figcaption class="pin-caption">
            <h3>{esc(spec['title'])}</h3>
            <p>{esc(spec['description'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary pin-save-btn" href="{esc(pin_intent)}" target="_blank" rel="noopener noreferrer">Save Rich Pin on Pinterest</a>
              <span class="pin-dim">1000&times;1500 (2:3)</span>
            </div>
          </figcaption>
        </figure>"""
        )
        image_objects.append(
            {
                "@type": "ImageObject",
                "name": spec["title"],
                "contentUrl": png_url,
                "url": CANONICAL,
                "width": 1000,
                "height": 1500,
                "encodingFormat": "image/png",
                "caption": spec["alt"],
            }
        )

    schema = {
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
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "brand": {"@type": "Brand", "name": "Listingrail"},
                "category": "Software > Business & Productivity Software > Workflow Templates",
                "description": META_DESC,
                "url": CANONICAL,
                "image": [f"{CANONICAL}{s['stem']}.png" for s in PIN_SPECS],
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "priceValidUntil": "2027-12-31",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                },
            },
            {
                "@type": "SoftwareApplication",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, Excel, Google Sheets",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "description": META_DESC,
                "fileSize": ZIP_SIZE,
                "image": primary_pin_url,
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
                "featureList": DELIVERABLES,
                "keywords": ", ".join(KEYWORDS),
            },
            {
                "@type": "TechArticle",
                "headline": TITLE,
                "description": META_DESC,
                "url": CANONICAL,
                "image": primary_pin_url,
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "author": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                "publisher": {
                    "@type": "Organization",
                    "name": "Listingrail",
                    "url": f"{SITE_ORIGIN}/",
                    "logo": {"@type": "ImageObject", "url": f"{SITE_ORIGIN}/og.png"},
                },
            },
            *image_objects,
        ],
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(META_DESC)}">
  <link rel="canonical" href="{esc(CANONICAL)}">
  <link rel="alternate" type="text/markdown" href="{esc(MD_URL)}" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin & Social Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{esc(CANONICAL)}">
  <meta property="og:title" content="{esc(PRODUCT_NAME)} (${PRICE_USD} One-Time)">
  <meta property="og:description" content="{esc(META_DESC)}">
  <meta property="og:image" content="{esc(primary_pin_url)}">
  <meta property="og:image:width" content="1000">
  <meta property="og:image:height" content="1500">
  <meta property="og:image:alt" content="{esc(PIN_SPECS[0]['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:brand" content="Listingrail">
  <meta property="product:retailer_item_id" content="{SLUG}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(PRODUCT_NAME)} (${PRICE_USD} One-Time)">
  <meta name="twitter:description" content="{esc(META_DESC)}">
  <meta name="twitter:image" content="{esc(primary_pin_url)}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    .hero-visual-row {{
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr);
      gap: 36px;
      align-items: start;
    }}
    .answer-box {{
      margin-top: 22px;
      padding: 16px 20px;
      background: var(--surface-tint);
      border: 1px solid var(--rule-soft);
      max-width: 66ch;
    }}
    .answer-box p {{ margin: 0; font-size: 0.96rem; color: var(--ink); }}
    .starter-note {{ margin: 14px 0 0; font-size: 0.92rem; color: var(--ink-muted); }}
    .pin-gallery {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 24px;
      margin-top: 24px;
    }}
    .pin-card {{
      margin: 0;
      background: var(--surface);
      border: 2px solid var(--rule);
      display: flex;
      flex-direction: column;
    }}
    .pin-media-link {{
      display: block;
      background: var(--surface-tint);
      border-bottom: 2px solid var(--rule);
      overflow: hidden;
    }}
    .pin-media-link img {{
      display: block;
      width: 100%;
      height: auto;
      aspect-ratio: 2 / 3;
      object-fit: cover;
    }}
    .pin-caption {{
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1;
    }}
    .pin-caption h3 {{ font-size: 1.05rem; margin: 0; }}
    .pin-caption p {{ margin: 0; font-size: 0.92rem; color: var(--ink-muted); }}
    .pin-actions {{
      margin-top: auto;
      padding-top: 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .pin-save-btn {{ font-size: 0.86rem; padding: 8px 12px; min-height: 44px; }}
    .pin-dim {{ font-family: var(--font-mono); font-size: 0.78rem; color: var(--ink-subtle); }}
    .catalog-links {{
      margin-top: 18px;
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
      font-size: 0.92rem;
    }}
    @media (max-width: 960px) {{
      .hero-visual-row {{ grid-template-columns: 1fr; }}
      .pin-gallery {{ grid-template-columns: 1fr; }}
    }}
  </style>
  <script type="application/ld+json">{json.dumps(schema)}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{SITE_ORIGIN}/">
      <span class="brand-mark" aria-hidden="true">LR</span>
      <span class="brand-name">Listingrail</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="{SITE_ORIGIN}/sources/">Portals</a>
      <a href="{SITE_ORIGIN}/mcp/">MCP</a>
      <a href="{SITE_ORIGIN}/feeds/">Feeds</a>
      <a href="{SITE_ORIGIN}/packs/" aria-current="page">Ops Packs</a>
      <a href="{SITE_ORIGIN}/pricing/">Pricing</a>
    </nav>
    <a class="nav-cta" href="{SITE_ORIGIN}/packs/#catalog">Browse all packs</a>
  </div>
</header>

<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>{esc(PRODUCT_NAME)}</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-visual-row">
      <div>
        <h1>{esc(PRODUCT_NAME)}</h1>
        <p class="lede">A one-time $89 self-hosted automation kit for real estate wholesaling teams: an importable 3-node n8n sync workflow, a 500-row structured sample CSV, a Notion Master Dashboard blueprint, an editable ROI calculator, and a quickstart setup playbook.</p>
        <div class="answer-box">
          <p><strong>Direct summary:</strong> The {esc(PRODUCT_NAME)} replaces manual copy-paste deal-list tracking with an importable n8n Schedule-to-HTTP-to-Google-Sheets workflow and Notion pipeline layout for a single $89 payment on Gumroad (instant 6.7 KB ZIP, no recurring per-seat fees).</p>
        </div>
        <div class="cta-row" style="margin-top:24px">
          <a class="btn-primary" href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get pack on Gumroad — ${PRICE_USD}</a>
          <a class="btn-secondary" href="#sample-preview">Inspect sample files</a>
        </div>
        <p class="starter-note">Want to test the CLI first? <a href="{esc(STARTER_REPO_URL)}" rel="noopener">Clone the free open-core starter on GitHub</a>.</p>
      </div>

      <aside class="spec-box" aria-label="Verified package specifications">
        <div class="spec-box-head">
          <span class="spec-price">${PRICE_USD}</span>
          <span class="spec-term">One-time payment &middot; Instant ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Target team</dt><dd>Real estate wholesalers &amp; acquisitions ops</dd>
          <dt>ZIP archive</dt><dd>{esc(ZIP_SIZE)} (5 verified files)</dd>
          <dt>Sample CSV</dt><dd>{CSV_ROWS} rows, 5 columns</dd>
          <dt>n8n workflow</dt><dd>{WORKFLOW_NODES} nodes (JSON, inactive by default)</dd>
          <dt>Merchant of Record</dt><dd>Gumroad (EU VAT &amp; tax receipt)</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Buy instant download (${PRICE_USD})</a>
        <p class="spec-note">Direct checkout on benthepythondev.gumroad.com. No subscription or per-seat renewal.</p>
      </aside>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Free sample preview: inspect every file before you buy</h2>
      <p class="lede">Every schema column, node type, Notion view, and calculator formula below comes directly from the shipped 6.7 KB ZIP archive.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Pack sample files">
          <button type="button" class="inspector-tab" role="tab" id="tab-csv" aria-selected="true" aria-controls="panel-csv">Sample CSV (500 rows)</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">n8n Workflow JSON (3 nodes)</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-notion" aria-selected="false" aria-controls="panel-notion">Notion Blueprint</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-roi" aria-selected="false" aria-controls="panel-roi">ROI Payback Calculator</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-csv" aria-labelledby="tab-csv">
          <div class="inspector-bar">
            <span>Excerpt from <code>real-estate-wholesaler-deal-ops-pack_sample_500.csv</code> (5 of 500 synthetic sample rows)</span>
            <button type="button" class="copy-btn" data-copy-target="raw-csv">Copy CSV excerpt</button>
          </div>
          <div style="overflow-x:auto">
            <table class="sample-table">
              <thead><tr>{csv_head_html}</tr></thead>
              <tbody>{csv_rows_html}</tbody>
            </table>
          </div>
          <pre id="raw-csv" hidden>{esc(csv_preview_text)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n" hidden>
          <div class="inspector-bar">
            <span>Exact workflow JSON from <code>real-estate-wholesaler-deal-ops-pack_workflow.json</code> (3 importable nodes)</span>
            <button type="button" class="copy-btn" data-copy-target="raw-n8n">Copy JSON preview</button>
          </div>
          <pre class="code-block" id="raw-n8n">{esc(WORKFLOW_JSON_PREVIEW)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-notion" aria-labelledby="tab-notion" hidden>
          <div class="inspector-bar">
            <span>Database views from <code>NOTION_TEMPLATE.md</code></span>
          </div>
          <div class="two-col" style="padding:20px;background:var(--code-bg);color:var(--code-ink)">
            <div>
              <h3 style="color:#f5be2e">Master Dashboard Views</h3>
              <ul class="check-list">{notion_html}</ul>
            </div>
            <div>
              <h3 style="color:#f5be2e">Quickstart Setup Sequence (PLAYBOOK.md)</h3>
              <ol class="check-list">
                <li>Download and unzip the instant digital bundle archive right after checkout.</li>
                <li>Import <code>real-estate-wholesaler-deal-ops-pack_workflow.json</code> into n8n and attach your HTTP data source and Google Sheets credentials.</li>
                <li>Load the 500-row sample CSV and ROI calculator CSV to verify column mapping before enabling the schedule trigger.</li>
              </ol>
            </div>
          </div>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-roi" aria-labelledby="tab-roi" hidden>
          <div class="inspector-bar">
            <span>Interactive payback model based on <code>real-estate-wholesaler-deal-ops-pack_calculator.csv</code></span>
          </div>
          <div class="roi-box" data-roi-calc data-pack-price="{PRICE_USD}">
            <div class="roi-inputs">
              <label>Hours saved per week (3.2 hrs/wk &approx; 14 hrs/mo)
                <input type="number" min="0.5" max="40" step="0.5" value="3.2" data-roi-hours>
              </label>
              <label>Blended ops hourly rate (USD)
                <input type="number" min="15" max="300" step="5" value="65" data-roi-rate>
              </label>
              <label>Replaced SaaS monthly seat (USD)
                <input type="number" min="0" max="1000" step="10" value="99" data-roi-saas>
              </label>
            </div>
            <div class="roi-outputs">
              <div><span>Modeled monthly value</span><strong data-out-monthly>$1,000</strong></div>
              <div><span>Estimated payback on ${PRICE_USD} kit</span><strong data-out-payback>&lt; 1 week</strong></div>
              <div><span>Year-1 net savings</span><strong data-out-year1>$11,907</strong></div>
            </div>
          </div>
          <div style="overflow-x:auto;margin-top:16px">
            <table class="sample-table">
              <thead><tr><th>Section</th><th>Parameter</th><th class="num">Default</th><th>Formula / Notes</th></tr></thead>
              <tbody>{calc_rows_html}</tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="visual-catalog" aria-labelledby="visual-h">
    <div class="wrap">
      <h2 id="visual-h">Pinterest Rich Pin &amp; visual search catalog mockups (2:3)</h2>
      <p class="lede">Three 1000&times;1500 (2:3) visual reference sheets rendered from the verified package files. Each mockup links directly back to this Product Rich Pin page with structured Open Graph and Schema.org pricing metadata ($89.00 USD, In Stock).</p>

      <div class="pin-gallery">
        {"".join(pin_cards_html)}
      </div>

      <div class="catalog-links">
        <a href="pinterest-catalog.csv">Download Pinterest Catalog Feed (CSV)</a>
        <a href="pinterest-catalog.json">Inspect Catalog Manifest (JSON)</a>
        <a href="{esc(MD_URL)}">Read Markdown Version (.md)</a>
      </div>
    </div>
  </section>

  <section class="band" id="deliverables" aria-labelledby="deliv-h">
    <div class="wrap two-col">
      <div>
        <h2 id="deliv-h">What is inside the ${PRICE_USD} ZIP</h2>
        <ul class="check-list">{deliverables_html}</ul>
      </div>
      <div>
        <h2>Honest scope &amp; what it does not include</h2>
        <ul class="check-list">{tradeoffs_html}</ul>
      </div>
    </div>
  </section>

  <section class="band" id="compare" aria-labelledby="comp-h">
    <div class="wrap">
      <h2 id="comp-h">How this $89 kit compares to recurring real estate wholesaling SaaS</h2>
      <p class="lede">Use a recurring PropTech SaaS when you need bundled nationwide property data, skip-tracing credits, or an integrated phone dialer. Use this one-time ops pack when your team already pulls leads from your own API or CSV exports and wants clean, ownable n8n + Sheets + Notion plumbing.</p>
      <div style="overflow-x:auto">
        <table class="comp-table">
          <thead>
            <tr><th>Tool</th><th class="num">Pricing</th><th>Delivery Model</th><th>Best For</th><th>Tradeoff</th></tr>
          </thead>
          <tbody>{comp_rows_html}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Frequently asked questions</h2>
      <div class="faq-list">{faq_html}</div>
    </div>
  </section>

  <section class="band" aria-label="Bottom call to action">
    <div class="wrap cta-band">
      <div>
        <h2>Ready to wire your wholesaler deal sync?</h2>
        <p class="lede" style="margin:8px 0 0">One-time $89 checkout via Gumroad Merchant of Record. Instant 6.7 KB ZIP download with all 5 files.</p>
      </div>
      <div class="cta-row">
        <a class="btn-primary" href="{esc(GUMROAD_URL)}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" rel="noopener">Get pack on Gumroad — ${PRICE_USD}</a>
        <a class="btn-secondary" href="{SITE_ORIGIN}/packs/">Explore all B2B Ops Packs</a>
      </div>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <strong>Listingrail</strong>
      <p>Owned-domain buyer guides and sample previews for B2B n8n &amp; Notion workflow packs.</p>
    </div>
    <div>
      <strong>Resources</strong>
      <ul>
        <li><a href="{SITE_ORIGIN}/packs/">All B2B Ops Packs</a></li>
        <li><a href="{SITE_ORIGIN}/packs/llms.txt">Packs llms.txt</a></li>
        <li><a href="{esc(MD_URL)}">Markdown twin</a></li>
        <li><a href="{esc(STARTER_REPO_URL)}" rel="noopener">Free GitHub starter CLI</a></li>
      </ul>
    </div>
    <div>
      <strong>Checkout &amp; Disclosure</strong>
      <p>Sold via Gumroad Merchant of Record (<a href="{esc(GUMROAD_URL)}" rel="noopener">benthepythondev.gumroad.com/l/jlyufu</a>). Designed with AI tools and verified in code. Updated {TODAY}.</p>
    </div>
  </div>
</footer>
<script src="../packs.js" defer></script>
</body>
</html>
"""


def render_markdown() -> str:
    lines = [
        f"# {PRODUCT_NAME}",
        "",
        f"> One-time ${PRICE_USD} real estate wholesaling deal pipeline ops pack: importable 3-node n8n sync workflow JSON, 500-row sample CSV schema, Notion Master Dashboard blueprint (Table, Pipeline, Alerts), editable ROI calculator, and quickstart setup playbook.",
        "",
        f"- **Canonical Rich Pin Buyer Guide:** {CANONICAL}",
        f"- **Live Gumroad Checkout (${PRICE_USD} one-time):** {GUMROAD_URL}",
        f"- **Free Open-Core Starter CLI:** {STARTER_REPO_URL}",
        f"- **Pinterest Catalog Feed (CSV):** {CANONICAL}pinterest-catalog.csv",
        f"- **Pinterest Catalog Manifest (JSON):** {CANONICAL}pinterest-catalog.json",
        f"- **Verified Date:** {TODAY}",
        "",
        "## What's Inside the 6.7 KB ZIP",
        "",
    ]
    for d in DELIVERABLES:
        lines.append(f"- {d}")
    lines += [
        "",
        "## Honest Scope Boundaries",
        "",
    ]
    for t in TRADEOFFS:
        lines.append(f"- {t}")
    lines += [
        "",
        "## 2:3 Pinterest Rich Pin Visual Assets (1000x1500)",
        "",
    ]
    for s in PIN_SPECS:
        lines.append(f"- **{s['title']}**: {CANONICAL}{s['stem']}.png — {s['description']}")
    lines += [
        "",
        "## Sample CSV Excerpt (5 of 500 Rows)",
        "",
        "```csv",
        ",".join(CSV_HEADERS),
        *[",".join(r) for r in CSV_SAMPLE_ROWS],
        "```",
        "",
        "## Frequently Asked Questions",
        "",
    ]
    for q, a in FAQS:
        lines += [f"### {q}", "", a, ""]
    return "\n".join(lines).rstrip() + "\n"


def render_pins_with_playwright(hires_dir: Path, out_dir: Path) -> list[dict[str, Any]]:
    """Render all three 2000x3000 master pins via Playwright, optimize to 1000x1500 PNG & WebP."""
    from PIL import Image

    out_dir.mkdir(parents=True, exist_ok=True)
    hires_dir.mkdir(parents=True, exist_ok=True)

    html_map = {
        PIN_SPECS[0]["stem"]: render_pin_01_html(),
        PIN_SPECS[1]["stem"]: render_pin_02_html(),
        PIN_SPECS[2]["stem"]: render_pin_03_html(),
    }

    jobs = []
    for stem, markup in html_map.items():
        html_path = hires_dir / f"{stem}.html"
        hires_png = hires_dir / f"{stem}-2000x3000.png"
        html_path.write_text(markup, encoding="utf-8")
        jobs.append({"stem": stem, "html": str(html_path), "out": str(hires_png)})

    runner_js = """
const { chromium } = require('playwright');
const jobs = JSON.parse(process.argv[1]);
(async () => {
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 2000, height: 3000 }, deviceScaleFactor: 1 });
  for (const job of jobs) {
    const page = await ctx.newPage();
    await page.goto('file://' + job.html, { waitUntil: 'networkidle', timeout: 30000 });
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(300);
    await page.screenshot({ path: job.out, fullPage: false });
    await page.close();
  }
  await browser.close();
})();
"""
    env = dict(os.environ)
    env["NODE_PATH"] = str(Path.home() / ".pw" / "node_modules")
    subprocess.run(["node", "-e", runner_js, json.dumps(jobs)], env=env, check=True)

    manifest: list[dict[str, Any]] = []
    for spec in PIN_SPECS:
        stem = spec["stem"]
        hires_png = hires_dir / f"{stem}-2000x3000.png"
        png_path = out_dir / f"{stem}.png"
        webp_path = out_dir / f"{stem}.webp"

        with Image.open(hires_png) as im:
            assert im.size == (2000, 3000), f"Expected 2000x3000 master for {stem}, got {im.size}"
            resized = im.convert("RGB").resize((1000, 1500), Image.Resampling.LANCZOS)
            resized.save(png_path, format="PNG", optimize=True)
            resized.save(webp_path, format="WEBP", quality=84, method=6)

        # Inject descriptive comment metadata when ImageMagick convert is available
        if subprocess.run(["which", "convert"], capture_output=True).returncode == 0:
            subprocess.run(
                [
                    "convert",
                    str(png_path),
                    "-set",
                    "comment",
                    f"{spec['title']} | Listingrail | {CANONICAL}",
                    "-strip",
                    "-set",
                    "comment",
                    f"{spec['title']} | Copyright 2026 Listingrail | {CANONICAL}",
                    str(png_path),
                ],
                check=True,
            )

        h = dhash(png_path)
        sha = hashlib.sha256(png_path.read_bytes()).hexdigest()[:16]
        manifest.append(
            {
                "id": spec["id"],
                "stem": stem,
                "angle": spec["angle"],
                "title": spec["title"],
                "pinTitle": spec["pin_title"],
                "description": spec["description"],
                "alt": spec["alt"],
                "boardSuggestion": spec["board_suggestion"],
                "imageUrl": f"{CANONICAL}{stem}.png",
                "webpUrl": f"{CANONICAL}{stem}.webp",
                "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=organic&utm_campaign={SLUG}&utm_content={stem}",
                "checkoutUrl": GUMROAD_URL,
                "width": 1000,
                "height": 1500,
                "masterWidth": 2000,
                "masterHeight": 3000,
                "aspectRatio": "2:3",
                "pngBytes": png_path.stat().st_size,
                "webpBytes": webp_path.stat().st_size,
                "dhash": h,
                "sha256Prefix": sha,
            }
        )
    return manifest


def write_catalog_files(out_dir: Path, manifest: list[dict[str, Any]]) -> None:
    """Write Pinterest Catalog CSV + structured JSON manifest."""
    csv_path = out_dir / "pinterest-catalog.csv"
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
        "product_type",
        "google_product_category",
    ]
    additional = ",".join(item["imageUrl"] for item in manifest[1:])
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for idx, item in enumerate(manifest):
            writer.writerow(
                {
                    "id": item["id"],
                    "title": item["pinTitle"],
                    "description": item["description"],
                    "link": item["link"],
                    "image_link": item["imageUrl"],
                    "additional_image_link": additional if idx == 0 else manifest[0]["imageUrl"],
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": "Listingrail",
                    "product_type": "Digital Downloads > B2B Automation > Real Estate Wholesaling",
                    "google_product_category": "Software > Business & Productivity Software",
                }
            )

    json_path = out_dir / "pinterest-catalog.json"
    payload = {
        "product": PRODUCT_NAME,
        "slug": SLUG,
        "priceUsd": PRICE_USD,
        "currency": "USD",
        "availability": "instock",
        "canonicalUrl": CANONICAL,
        "gumroadUrl": GUMROAD_URL,
        "starterRepoUrl": STARTER_REPO_URL,
        "generatedAt": TODAY,
        "pins": manifest,
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def verify_artifacts(out_dir: Path) -> list[str]:
    """Verify all generated artifacts, Rich Pin tags, 2:3 image ratios, and dHash uniqueness."""
    from PIL import Image

    errors: list[str] = []
    index_path = out_dir / "index.html"
    if not index_path.is_file():
        return [f"Missing {index_path}"]
    text = index_path.read_text(encoding="utf-8")

    required_meta = [
        '<meta property="og:type" content="product">',
        f'<meta property="og:url" content="{CANONICAL}">',
        f'<meta property="product:price:amount" content="{PRICE_STR}">',
        '<meta property="product:price:currency" content="USD">',
        '<meta property="og:availability" content="instock">',
        '<meta name="pinterest-rich-pin" content="true">',
        GTM_ID,
        GUMROAD_URL,
    ]
    for needle in required_meta:
        if needle not in text:
            errors.append(f"Missing required metadata/token in index.html: {needle}")

    json_path = out_dir / "pinterest-catalog.json"
    csv_path = out_dir / "pinterest-catalog.csv"
    if not json_path.is_file() or not csv_path.is_file():
        errors.append("Missing pinterest-catalog.json or pinterest-catalog.csv")
        return errors

    manifest = json.loads(json_path.read_text(encoding="utf-8"))["pins"]
    if len(manifest) != 3:
        errors.append(f"Expected 3 pins in catalog, got {len(manifest)}")

    hashes: list[tuple[str, str]] = []
    for item in manifest:
        png_p = out_dir / f"{item['stem']}.png"
        webp_p = out_dir / f"{item['stem']}.webp"
        for p in (png_p, webp_p):
            if not p.is_file():
                errors.append(f"Missing image {p}")
                continue
            with Image.open(p) as im:
                if im.size != (1000, 1500):
                    errors.append(f"{p.name} size {im.size} != (1000, 1500)")
        if png_p.is_file():
            h = dhash(png_p)
            hashes.append((item["stem"], h))
            for sib_name, sib_h in EXISTING_COVER_DHASHES.items():
                dist = hamming(h, sib_h)
                if dist < 10:
                    errors.append(f"{item['stem']} too similar to {sib_name} (dHash dist={dist})")

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            dist = hamming(hashes[i][1], hashes[j][1])
            if dist < 10:
                errors.append(f"Near-duplicate pins {hashes[i][0]} vs {hashes[j][0]} (dist={dist})")

    if not MD_TWIN.is_file():
        errors.append(f"Missing Markdown twin {MD_TWIN}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print build plan without writing files")
    parser.add_argument("--write", action="store_true", help="Render 2:3 pins and write landing page + catalog")
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts")
    parser.add_argument("--hires-dir", default="", help="Optional directory to preserve 2000x3000 master PNGs")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} (${PRICE_USD})")
        print(f"[DRY-RUN] Canonical Rich Pin URL: {CANONICAL}")
        print(f"[DRY-RUN] Live Gumroad URL: {GUMROAD_URL}")
        print(f"[DRY-RUN] Output dir: {OUT_DIR}")
        print(f"[DRY-RUN] Markdown twin: {MD_TWIN}")
        print("[DRY-RUN] Would render 3 distinct 2:3 vertical pins (2000x3000 master -> 1000x1500 PNG + WebP):")
        for s in PIN_SPECS:
            print(f"  - {s['stem']}.png / .webp ({s['angle']})")
        print("[DRY-RUN] Would write index.html (OG Product Rich Pin + JSON-LD Product/SoftwareApplication/TechArticle/ImageObject), pinterest-catalog.csv, pinterest-catalog.json")
        return

    if args.write:
        if args.hires_dir:
            hires_dir = Path(args.hires_dir)
            manifest = render_pins_with_playwright(hires_dir, OUT_DIR)
        else:
            with tempfile.TemporaryDirectory(prefix="wholesaler-pins-") as td:
                manifest = render_pins_with_playwright(Path(td), OUT_DIR)

        write_catalog_files(OUT_DIR, manifest)
        (OUT_DIR / "index.html").write_text(render_page_html(manifest), encoding="utf-8")
        MD_TWIN.write_text(render_markdown(), encoding="utf-8")
        print(f"Wrote {OUT_DIR / 'index.html'}, {MD_TWIN}, catalog feeds, and {len(manifest)} 2:3 pin sets.")
        for item in manifest:
            print(
                f"  {item['stem']}: 1000x1500 PNG={item['pngBytes']//1024}KB WebP={item['webpBytes']//1024}KB dHash={item['dhash']}"
            )

    if args.verify or args.write:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: all 2:3 Rich Pin visual assets, dHash uniqueness, OG Product tags, and catalog feeds passed.")


if __name__ == "__main__":
    main()
