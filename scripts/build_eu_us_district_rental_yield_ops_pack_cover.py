#!/usr/bin/env python3
"""Build, verify, and publish the V2 cover and workflow preview for EU & US District Rental Yield Ops Pack.

The old factory artwork showed the V1 change-review kit (generic schema columns,
Sample observations -> Flag material changes nodes, a scheduled feed, a 60-day
guarantee and legacy filenames). These two 2000x2000 PNGs show only the delivered
V2 district rental yield workflow: the three real nodes, the six CSV columns, the
six-file V2 manifest and the verified sample outcomes.

  python3 scripts/build_eu_us_district_rental_yield_ops_pack_cover.py --render
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_cover.py --verify
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_cover.py --check
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_cover.py --publish-factory
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_cover.py --upload --cover-url https://...
"""

from __future__ import annotations

import argparse
import hashlib
import html as html_lib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SLUG = "eu-us-district-rental-yield-ops-pack"
CONFIG_PATH = ROOT / "config" / f"{SLUG}.json"
CFG = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
PRODUCT_TITLE = CFG["name"]
PRODUCT_ID = CFG["gumroadProductId"]
LISTING_URL = CFG["checkoutUrl"]
PRICE_LABEL = f"${CFG['priceUsd']:g} one-time"
DATASET_ROWS = int(CFG["datasetRows"])
VERTICAL = CFG["vertical"]
HERO_PATH = ROOT / "covers" / f"{SLUG}.png"
PREVIEW_PATH = ROOT / "covers" / f"{SLUG}-preview.png"
MANIFEST_PATH = ROOT / "data" / "gumroad-covers" / f"{SLUG}.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")
FACTORY_PUBLIC_DIR = Path("/opt/income-engine/data/public/factory")

API = "https://api.gumroad.com/v2"
HERO_PUBLIC_NAME = f"bundle-{SLUG}-hero.png"
PREVIEW_PUBLIC_NAME = f"bundle-{SLUG}-preview.png"
HERO_PUBLIC_URL = f"https://benthepythondev00.github.io/covers/{SLUG}.png"
PREVIEW_PUBLIC_URL = f"https://benthepythondev00.github.io/covers/{SLUG}-preview.png"
COVER_SIZE = 2000
DHASH_MIN_DISTANCE = 10

# Offline snapshot of known factory/books covers so unit tests enforce visual uniqueness without
# access to the engine database. Mirrors data/gumroad-covers manifests and cover builder lists.
KNOWN_REGISTRY_DHASHES: dict[str, str] = {
    "bundle-proptech-deal-ops-pack-hero": "3d11003191317169",
    "bundle-proptech-deal-ops-pack-preview": "c2c8d191b9255151",
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
    "bundle-ecom-catalog-pricing-pack-preview": "535500415911786e",
    "bundle-b2b-lead-enrichment-ops-pack-hero": "494994d7d1912121",
    "bundle-b2b-lead-enrichment-ops-pack-preview": "8cc4843632a6a6a6",
    "bundle-agency-client-reporting-pack-hero": "3d31001113714575",
    "bundle-agency-client-reporting-pack-preview": "58595859595a595b",
    "bundle-fmcsa-freight-broker-intake-pack-hero": "0ca2a6d2da8caaaa",
    "bundle-fmcsa-freight-broker-intake-pack-preview": "c288c85d119bd6a6",
    "bundle-sec-form-d-deal-flow-kit-hero": "a3a7a484a4868686",
    "bundle-sec-form-d-deal-flow-kit-preview": "d2b2b000a8951519",
    "bundle-federal-sled-grant-pipeline-pack-hero": "1ca2a6a6da8ae6a2",
    "bundle-federal-sled-grant-pipeline-pack-preview": "88889a924646c6ce",
    "bundle-shopify-plus-margin-sku-audit-kit-hero": "45a5a54545e52579",
    "bundle-shopify-plus-margin-sku-audit-kit-preview": "0123159d195167ee",
    "bundle-cold-outbound-deliverability-icp-pack-hero": "ea6a96c2d2c6a0ea",
    "bundle-cold-outbound-deliverability-icp-pack-preview": "ad893588ca6d6d51",
    "bundle-saas-onboarding-billing-ops-pack-hero": "bc837d8cc988554f",
    "bundle-saas-onboarding-billing-ops-pack-preview": "c8888859791892b6",
    "bundle-saas-churn-renewal-ops-pack-hero": "49498c45051d195a",
    "bundle-saas-churn-renewal-ops-pack-preview": "c288d89098249050",
    "bundle-google-maps-ops-pack-hero": "18e2e6a2da8a1e9a",
    "bundle-google-maps-ops-pack-preview": "53550023599d1176",
}

V2_NODE_NAMES = ("Run example", CFG["sampleNodeName"], CFG["processNodeName"])
V2_CSV_COLUMNS = tuple(CFG["datasetColumns"])
V2_MANIFEST_FILES = (
    "PLAYBOOK.md",
    "NOTION_TEMPLATE.md",
    CFG["workflowFilename"],
    f"{SLUG}_sample_{DATASET_ROWS}.csv",
    f"{SLUG}_expected_output.json",
    f"{SLUG}_calculator.csv",
)
SAMPLE_INPUT_ROWS = tuple(CFG["sampleRows"])
EXPECTED_ROWS = tuple(CFG["sampleExpectedOutput"])
TRIAGE_ROWS = (
    ("SYN-A", "District-01", "EUR", "included", "Included", "monthly rent x12 = 12,000", "12,000", "5%"),
    ("SYN-B", "District-01", "EUR", "included", "Included", "annual rent x1 = 12,000", "12,000", "5%"),
    ("SYN-C", "District-01", "EUR", "invalid_or_zero_purchase_price", "Excluded", "zero purchase price", "—", "—"),
    ("SYN-D", "District-01", "USD", "incomparable_currency", "Excluded", "mixed currency in district", "—", "—"),
    ("SYN-E", "District-01", "EUR", "missing_or_unsupported_rent_interval", "Excluded", "missing rent interval", "—", "—"),
)

# Copy that must never appear on the refreshed V2 artwork.
FORBIDDEN_ARTWORK_TEXT = (
    "60-day",
    "60 day",
    "guarantee",
    "cron",
    "scheduled",
    "live http",
    "auto-synced",
    "synced table",
    "verified csv",
    "automation pipeline",
    "daily sync",
    "comps sync",
    "deal hub",
    "table, pipeline",
    "pipeline & alerts",
    "flag material changes",
    "sample observations",
    "ready-to-deploy",
    "eu-us-district_workflow.json",
    "eu-us-district_sample.csv",
    "eu-us-district_calc.csv",
    "entity_name",
    "metric_value",
    "captured_at",
    "5 files",
    "5-file",
)


def _nodes_html() -> str:
    kinds = ("manualTrigger", "code", "code")
    cards = [
        f'<div class="node"><div class="node-name">{html_lib.escape(name)}</div>'
        f'<div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, kinds)
    ]
    return '<div class="arrow"></div>'.join(cards)


def _result_cell(status_key: str, status_label: str, detail: str) -> str:
    pill_class = "included" if status_key == "included" else "excluded"
    return (
        f'<div class="cell result"><span class="status {pill_class}">{status_label}</span>'
        f'<span class="code-key mono">{html_lib.escape(status_key)}</span>'
        f'<span class="reason">{html_lib.escape(detail)}</span></div>'
    )


def _hero_template() -> str:
    rows = []
    for listing_id, district, currency, status_key, status_label, detail, annual, yield_pct in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{listing_id}</div>'
            f'<div class="cell">{district}</div>'
            f'<div class="cell mono">{currency}</div>'
            f'{_result_cell(status_key, status_label, detail)}'
            f'<div class="cell mono">{annual}</div>'
            f'<div class="cell mono strong">{yield_pct}</div>'
            f'</div>'
        )
    nodes = _nodes_html()
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    input_head = "".join(f"<div>{name}</div>" for name in V2_CSV_COLUMNS)
    input_rows = "".join(
        '<div class="input-row input-grid">'
        + "".join(
            f'<div class="mono">{html_lib.escape(str(row[name]))}</div>'
            for name in V2_CSV_COLUMNS
        )
        + "</div>"
        for row in SAMPLE_INPUT_ROWS
    )
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {
    --bg: #101922;
    --panel: #182530;
    --panel-2: #22323F;
    --ink: #F3EFE6;
    --ink-2: #CBD5DC;
    --muted: #95A4B0;
    --gold: #F0B849;
    --gold-soft: #3D3117;
    --green: #63D2A2;
    --green-bg: #12382B;
    --red: #FF9C8B;
    --red-bg: #4A211C;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1000px; height: 1000px; overflow: hidden; background: var(--bg); color: var(--ink); font-family: 'Roboto', 'Liberation Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }
  .canvas { position: relative; width: 1000px; height: 1000px; padding: 30px 42px 20px; display: flex; flex-direction: column; background: var(--bg); }
  .mono { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; }
  code { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: .92em; color: var(--gold); }
  .topbar { display: flex; align-items: center; justify-content: space-between; }
  .top-left { display: flex; align-items: center; gap: 9px; }
  .vtag { font-size: 10.5px; font-weight: 700; color: var(--gold); background: var(--gold-soft); padding: 4px 9px; border-radius: 2px; }
  .meta-group { display: flex; align-items: center; gap: 16px; }
  .meta-note { font-size: 10.5px; color: var(--muted); }
  .price { background: var(--gold); color: #1B1504; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }
  .hero { display: flex; gap: 24px; align-items: flex-start; margin-top: 15px; }
  .hero-copy { flex: 1; min-width: 0; }
  h1 { font-size: 43px; line-height: 1.0; letter-spacing: -1.1px; font-weight: 800; color: var(--ink); }
  .sub { margin-top: 11px; font-size: 13px; line-height: 1.42; color: var(--ink-2); max-width: 600px; }
  .sub strong { font-weight: 700; color: var(--ink); }
  .proof { width: 280px; flex-shrink: 0; background: var(--panel); border-top: 4px solid var(--gold); padding: 12px 13px 10px; }
  .proof-head { display: flex; justify-content: space-between; align-items: baseline; font-size: 10.5px; font-weight: 700; color: var(--ink); }
  .proof-head span { font-weight: 400; color: var(--muted); }
  .evidence { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; margin: 10px 0 8px; }
  .evidence .box { background: var(--panel-2); padding: 8px 9px 7px; }
  .evidence .k { font-size: 8.8px; color: var(--muted); font-weight: 600; }
  .evidence .v { font-size: 15px; font-weight: 800; margin-top: 2px; color: var(--ink); }
  .evidence .t { font-size: 8.3px; color: var(--muted); margin-top: 2px; }
  .proof-list { border-top: 1px solid #30414F; padding-top: 7px; display: flex; flex-direction: column; gap: 4px; }
  .proof-item { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 8.8px; color: var(--ink-2); }
  .proof-item b { font-weight: 700; color: var(--ink); }
  .proof-foot { display: flex; justify-content: space-between; align-items: center; border-top: 1px solid #30414F; margin-top: 7px; padding-top: 6px; font-size: 9px; color: var(--muted); }
  .proof-foot b { color: var(--gold); }
  .table-card { margin-top: 12px; background: var(--panel); padding: 10px 14px 5px; }
  .card-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }
  .card-head h2 { font-size: 13.5px; font-weight: 800; color: var(--ink); }
  .card-head span { font-size: 9.3px; color: var(--muted); }
  .grid-row { display: grid; grid-template-columns: .62fr 1fr .52fr 2.3fr .78fr .62fr; align-items: center; column-gap: 9px; }
  .thead { background: var(--panel-2); padding: 6px 8px; font-size: 9.2px; font-weight: 700; color: var(--ink-2); }
  .trow { border-bottom: 1px solid #2C3C49; padding: 7px 8px; min-height: 56px; }
  .trow:last-child { border-bottom: 0; }
  .cell { font-size: 11px; color: var(--ink-2); }
  .cell.strong { font-weight: 700; color: var(--ink); }
  .result { display: flex; flex-direction: column; align-items: flex-start; gap: 1px; }
  .status { display: inline-block; font-size: 9.6px; font-weight: 700; padding: 2px 7px; border-radius: 2px; white-space: nowrap; }
  .status.included { color: var(--green); background: var(--green-bg); }
  .status.excluded { color: var(--red); background: var(--red-bg); }
  .code-key { font-size: 7.8px; color: var(--muted); }
  .reason { font-size: 8.4px; color: var(--muted); }
  .workflow { margin-top: 11px; }
  .section-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }
  .section-head h2 { font-size: 13px; font-weight: 800; color: var(--ink); }
  .section-head span { font-size: 9.2px; color: var(--muted); }
  .nodes { display: flex; align-items: stretch; }
  .node { background: var(--panel); padding: 9px 11px; flex: 1; min-width: 0; border-left: 3px solid var(--gold); }
  .node:nth-child(3) { flex: 1.5; }
  .node-name { font-size: 12px; font-weight: 700; color: var(--ink); line-height: 1.15; }
  .node-type { font-size: 8.3px; color: var(--gold); margin-top: 4px; }
  .arrow { width: 26px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }
  .arrow::before { content: ''; position: absolute; left: 4px; right: 5px; height: 2px; background: var(--gold); }
  .arrow::after { content: ''; position: absolute; right: 3px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--gold); }
  .manifest { margin-top: 10px; }
  .files { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 22px; padding-top: 2px; }
  .file { font-size: 9px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .bottom { display: grid; grid-template-columns: 1.04fr .96fr; gap: 14px; margin-top: 10px; }
  .inputs { background: var(--panel); padding: 9px 12px 8px; }
  .cols { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 3px; }
  .col { font-size: 8.4px; color: var(--gold); background: var(--gold-soft); padding: 3px 6px; border-radius: 2px; white-space: nowrap; }
  .input-grid { display: grid; grid-template-columns: .7fr 1.12fr .78fr .78fr .78fr .58fr; column-gap: 4px; align-items: center; }
  .input-head { background: var(--panel-2); padding: 5px 5px; margin-top: 7px; font-size: 7.3px; font-weight: 700; color: var(--ink-2); }
  .input-row { border-bottom: 1px solid #2C3C49; padding: 4px 5px; font-size: 7.2px; color: var(--ink-2); }
  .input-row:last-child { border-bottom: 0; }
  .note { margin-top: 6px; font-size: 8.8px; line-height: 1.32; color: var(--muted); }
  .rules { background: #0B141C; color: #DCE5EC; padding: 9px 12px 8px; }
  .rules .section-head h2 { color: #FFFFFF; }
  .rules .section-head span { color: #A9B9C6; }
  .rule { display: flex; gap: 6px; align-items: flex-start; padding: 4px 0; }
  .rule.first { padding-top: 0; }
  .rule b { width: 78px; flex-shrink: 0; font-size: 8.5px; color: var(--gold); }
  .rule span { font-size: 8.5px; line-height: 1.32; color: #DCE5EC; }
  .footer { margin-top: auto; padding-top: 6px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.3px; color: var(--muted); }
  .footer .url { font-size: 9.3px; color: var(--ink); font-weight: 700; }
</style>
</head>
<body>
<div class="canvas">
  <div class="topbar">
    <div class="top-left"><span class="price">__PRICE__</span><span class="vtag">V2 domain release</span></div>
    <div class="meta-group"><span class="meta-note">__ROWS__ synthetic listings</span><span class="meta-note">3-node workflow</span></div>
  </div>
  <div class="hero">
    <div class="hero-copy">
      <h1>EU &amp; US District<br />Rental Yield<br />Ops Pack</h1>
      <p class="sub">Offline n8n gross rental yield workflow that normalizes <strong>monthly (x12)</strong> and <strong>annual (x1)</strong> rent into <code>annual_rent</code> and <code>gross_yield_pct</code>, and excludes zero prices, missing intervals and mixed currencies. Bring your own rows; no live property feed or currency conversion service is included.</p>
    </div>
    <div class="proof">
      <div class="proof-head">Sample outcomes <span>5 verified rows</span></div>
      <div class="evidence">
        <div class="box"><div class="k">Monthly rent</div><div class="v mono">12,000</div><div class="t">1,000/mo x12 at 240,000</div></div>
        <div class="box"><div class="k">Annual rent</div><div class="v mono">12,000</div><div class="t">12,000/yr x1 at 240,000</div></div>
      </div>
      <div class="proof-list">
        <div class="proof-item"><span>SYN-A / SYN-B</span><b>5% gross yield</b></div>
        <div class="proof-item"><span>SYN-C</span><b>zero purchase price</b></div>
        <div class="proof-item"><span>SYN-D</span><b>mixed currency</b></div>
        <div class="proof-item"><span>SYN-E</span><b>missing interval</b></div>
      </div>
      <div class="proof-foot"><span>Expected output</span><b class="mono">5 items</b></div>
    </div>
  </div>
  <div class="table-card">
    <div class="card-head"><h2>Sample output</h2><span class="mono">matches expected_output.json on sample rows</span></div>
    <div class="grid-row thead"><div>Listing</div><div>District</div><div>Currency</div><div>Result and rule</div><div>annual_rent</div><div>gross_yield_pct</div></div>
    __ROWS_HTML__
  </div>
  <div class="workflow">
    <div class="section-head"><h2>Workflow nodes</h2><span>Manual trigger, no credentials or network calls</span></div>
    <div class="nodes">__NODES__</div>
  </div>
  <div class="manifest">
    <div class="section-head"><h2>V2 ZIP manifest, 6 files</h2><span>Inside V2-eu-us-district-rental-yield-ops-pack.zip</span></div>
    <div class="files">__MANIFEST__</div>
  </div>
  <div class="bottom">
    <div class="inputs">
      <div class="section-head"><h2>Sample CSV columns</h2><span>sample node rows, 5 rows</span></div>
      <div class="cols">__COLUMNS__</div>
      <div class="input-grid input-head">__INPUT_HEAD__</div>
      __INPUT_ROWS__
      <div class="note">Sample rows cover monthly and annual rent plus EUR/USD mismatch, zero price and an empty interval. All 600 rows are synthetic.</div>
    </div>
    <div class="rules">
      <div class="section-head"><h2>Verified rules</h2><span>From workflow_v2.json</span></div>
      <div class="rule first"><b>Annual rent</b><span>Monthly x12, annual x1, quarterly x4 and weekly x52 become annual_rent; gross_yield_pct is 100 x annual_rent / purchase_price rounded to 2 decimals.</span></div>
      <div class="rule"><b>Excluded rows</b><span>Zero or missing purchase price and missing or unsupported rent_interval are excluded with a named reason; a blank or zero rent is also excluded.</span></div>
      <div class="rule"><b>Currency check</b><span>Never mixes currencies across a district (incomparable_currency) and never infers an unstated rent interval.</span></div>
      <div class="rule"><b>Offline only</b><span>All listings, districts and prices are synthetic. No live property feed or vendor integration is included.</span></div>
    </div>
  </div>
  <div class="footer">
    <span>Offline manual-trigger workflow. All listings synthetic. No live property feed included.</span>
    <span class="url mono">__URL__</span>
  </div>
</div>
</body>
</html>""".replace("__ROWS__", str(DATASET_ROWS)).replace("__PRICE__", PRICE_LABEL).replace(
        "__ROWS_HTML__", "".join(rows)
    ).replace("__NODES__", nodes).replace("__MANIFEST__", manifest).replace(
        "__COLUMNS__", columns
    ).replace("__INPUT_HEAD__", input_head).replace("__INPUT_ROWS__", input_rows).replace(
        "__URL__", LISTING_URL.removeprefix("https://")
    )


def _preview_template() -> str:
    rows = []
    for listing_id, district, currency, status_key, status_label, detail, annual, yield_pct in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{listing_id}</div>'
            f'<div class="cell">{district}</div>'
            f'<div class="cell mono">{currency}</div>'
            f'{_result_cell(status_key, status_label, detail)}'
            f'<div class="cell mono">{annual}</div>'
            f'<div class="cell mono strong">{yield_pct}</div>'
            f'</div>'
        )
    nodes = _nodes_html()
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {
    --paper: #F4F0E6;
    --surface: #FFFFFF;
    --paper-2: #E8E2D3;
    --ink: #17222B;
    --ink-2: #344655;
    --muted: #667786;
    --line: #D2CBB9;
    --navy: #153B5C;
    --navy-soft: #E3ECF4;
    --green: #0E6B45;
    --green-bg: #E2F2E9;
    --red: #A92C20;
    --red-bg: #FBE9E6;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1000px; height: 1000px; overflow: hidden; background: var(--paper); color: var(--ink); font-family: 'Roboto', 'Liberation Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }
  .canvas { position: relative; width: 1000px; height: 1000px; padding: 34px 44px 22px; display: flex; flex-direction: column; background: var(--paper); }
  .mono { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; }
  code { font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace; font-size: .92em; color: var(--navy); }
  .topbar { display: flex; justify-content: space-between; align-items: center; gap: 20px; }
  .top-left { display: flex; align-items: center; gap: 8px; }
  .h1 { font-size: 44px; line-height: 1.02; letter-spacing: -1.1px; font-weight: 800; margin-top: 13px; color: var(--ink); }
  .sub { margin-top: 9px; font-size: 13px; line-height: 1.4; color: var(--ink-2); max-width: 760px; }
  .sub strong { color: var(--ink); }
  .price { background: var(--ink); color: #FFFFFF; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }
  .vtag { font-size: 10px; font-weight: 700; color: var(--navy); background: var(--navy-soft); padding: 4px 8px; border-radius: 2px; }
  .meta-note { font-size: 10.5px; color: var(--muted); }
  .panel { margin-top: 13px; background: var(--surface); padding: 11px 15px 10px; border-top: 3px solid var(--navy); }
  .section-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }
  .section-head h2 { font-size: 13.5px; font-weight: 800; color: var(--ink); }
  .section-head span { font-size: 9.5px; color: var(--muted); }
  .nodes { display: flex; align-items: stretch; }
  .node { background: var(--navy-soft); padding: 10px 12px; flex: 1; min-width: 0; border-left: 3px solid var(--navy); }
  .node:nth-child(3) { flex: 1.5; }
  .node-name { font-size: 12.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }
  .node-type { font-size: 8.6px; color: var(--navy); margin-top: 4px; }
  .arrow { width: 26px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }
  .arrow::before { content: ''; position: absolute; left: 4px; right: 5px; height: 2px; background: var(--navy); }
  .arrow::after { content: ''; position: absolute; right: 3px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--navy); }
  .grid-row { display: grid; grid-template-columns: .62fr 1fr .52fr 2.3fr .78fr .62fr; align-items: center; column-gap: 8px; }
  .thead { background: var(--paper-2); padding: 6px 7px; font-size: 9px; font-weight: 700; color: var(--ink-2); }
  .trow { border-bottom: 1px solid var(--line); padding: 7px 7px; min-height: 50px; }
  .trow:last-child { border-bottom: 0; }
  .cell { font-size: 10.6px; color: var(--ink-2); }
  .cell.strong { font-weight: 700; color: var(--ink); }
  .result { display: flex; flex-direction: column; align-items: flex-start; gap: 1px; }
  .status { display: inline-block; font-size: 9.2px; font-weight: 700; padding: 2px 7px; border-radius: 2px; white-space: nowrap; }
  .status.included { color: var(--green); background: var(--green-bg); }
  .status.excluded { color: var(--red); background: var(--red-bg); }
  .code-key { font-size: 7.5px; color: var(--muted); }
  .reason { font-size: 8.2px; color: var(--muted); }
  .bottom { display: grid; grid-template-columns: 1fr 1.06fr; gap: 14px; margin-top: 13px; }
  .bottom .panel { margin-top: 0; display: flex; flex-direction: column; min-height: 150px; }
  .cols { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 1px; }
  .col { font-size: 8.8px; color: var(--navy); background: var(--navy-soft); padding: 3px 6px; border-radius: 2px; white-space: nowrap; }
  .files { display: grid; grid-template-columns: 1fr; gap: 4px; margin-top: 1px; }
  .file { font-size: 9px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .note { margin-top: 8px; font-size: 9.2px; line-height: 1.38; color: var(--muted); }
  .rules-panel { margin-top: 13px; }
  .rules-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }
  .rule-title { font-size: 11px; font-weight: 700; color: var(--ink); margin-bottom: 3px; }
  .rule-text { font-size: 9.2px; line-height: 1.4; color: var(--ink-2); }
  .footer { margin-top: auto; padding-top: 8px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.5px; color: var(--muted); }
  .footer .url { font-size: 9.5px; color: var(--ink); font-weight: 700; }
</style>
</head>
<body>
<div class="canvas">
  <div class="topbar">
    <div class="top-left"><span class="price">__PRICE__</span><span class="vtag">V2.0 offline manual trigger</span></div>
    <span class="meta-note">__ROWS__ synthetic listings, 3-node workflow</span>
  </div>
  <div class="h1">EU &amp; US District Rental Yield Ops Pack</div>
  <p class="sub">District gross rental yield workflow on __ROWS__ synthetic listings: normalizes <strong>monthly (x12)</strong> and <strong>annual (x1)</strong> rent into annual_rent and gross_yield_pct, then excludes zero prices, missing intervals and mixed currencies.</p>
  <div class="panel">
    <div class="section-head"><h2>Workflow, 3 nodes</h2><span>Runs without credentials or network access</span></div>
    <div class="nodes">__NODES__</div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Verified sample output, 5 items</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>Listing</div><div>District</div><div>Currency</div><div>Result and rule</div><div>annual_rent</div><div>gross_yield_pct</div></div>
    __ROWS_HTML__
  </div>
  <div class="bottom">
    <div class="panel">
      <div class="section-head"><h2>CSV input columns</h2><span>__ROWS__ synthetic rows</span></div>
      <div class="cols">__COLUMNS__</div>
      <div class="note">Sample node rows use monthly and annual rent. SYN-C has a zero purchase price, SYN-D switches to USD in the same district, and SYN-E leaves rent_interval blank.</div>
    </div>
    <div class="panel">
      <div class="section-head"><h2>V2 ZIP manifest, 6 files</h2><span>Plus original archive for reference</span></div>
      <div class="files">__MANIFEST__</div>
      <div class="note">No live property feed, currency conversion service or vendor data source is included. All listings, districts and rents are synthetic.</div>
    </div>
  </div>
  <div class="panel rules-panel">
    <div class="section-head"><h2>Rule behavior</h2><span>Offline code nodes, no credentials or network calls</span></div>
    <div class="rules-grid">
      <div><div class="rule-title">Annual rent and yield</div><div class="rule-text">Monthly x12 and annual x1 become annual_rent; gross_yield_pct is 100 x annual_rent / purchase_price rounded to 2 decimals.</div></div>
      <div><div class="rule-title">Excluded rows</div><div class="rule-text">Zero or missing purchase price, missing or unsupported rent_interval and blank or zero rent are excluded with named reasons.</div></div>
      <div><div class="rule-title">Currency and offline limits</div><div class="rule-text">Never mixes currencies across a district and never infers an unstated interval. No live property feed or vendor integration is included.</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Manual trigger, no credentials or network calls. All listings synthetic.</span>
    <span class="url mono">__URL__</span>
  </div>
</div>
</body>
</html>""".replace("__ROWS__", str(DATASET_ROWS)).replace("__PRICE__", PRICE_LABEL).replace(
        "__ROWS_HTML__", "".join(rows)
    ).replace("__NODES__", nodes).replace("__MANIFEST__", manifest).replace(
        "__COLUMNS__", columns
    ).replace("__URL__", LISTING_URL.removeprefix("https://")
    )


def render_hero_html() -> str:
    return _hero_template()


def render_preview_html() -> str:
    return _preview_template()


def compute_fingerprint(path: Path) -> dict:
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    with Image.open(path) as im:
        width, height = im.size
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.tobytes())
        bits = sum(
            (1 << (r * 8 + c))
            for r in range(8)
            for c in range(8)
            if px[r * 9 + c] > px[r * 9 + c + 1]
        )
        dhash = f"{bits:016x}"
    return {"sha256": sha256, "dhash": dhash, "width": width, "height": height, "bytes": len(raw)}


def dhash_distance(a: str, b: str) -> int:
    return (int(a, 16) ^ int(b, 16)).bit_count()


def load_registry_entries(db_path: Path = ENGINE_DB, exclude: set[Path] | None = None) -> dict[str, dict]:
    excluded = {p.resolve() for p in (exclude or set())}
    entries: dict[str, dict] = {
        k: {"dhash": v, "sha256": "", "source": "snapshot"}
        for k, v in KNOWN_REGISTRY_DHASHES.items()
    }
    covers_dir = ROOT / "covers"
    if covers_dir.is_dir():
        for png in sorted(covers_dir.glob("*.png")):
            if png.resolve() in excluded:
                continue
            fp = compute_fingerprint(png)
            entries[f"repo_cover:{png.name}"] = {
                "dhash": fp["dhash"],
                "sha256": fp["sha256"],
                "source": "repo_cover",
            }
    if db_path.is_file():
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            for reg_key in ("factory_cover_registry", "books_cover_registry"):
                row = con.execute("SELECT value FROM settings WHERE key=?", (reg_key,)).fetchone()
                if not row or not row[0]:
                    continue
                data = json.loads(row[0])
                if isinstance(data, dict):
                    for slug, meta in data.items():
                        if not isinstance(meta, dict):
                            continue
                        entries[f"{reg_key}:{slug}"] = {
                            "dhash": str(meta.get("dhash") or ""),
                            "sha256": str(meta.get("sha256") or ""),
                            "source": reg_key,
                        }
        finally:
            con.close()
    return entries


def check_uniqueness(fp: dict, entries: dict[str, dict] | None = None) -> tuple[bool, int, list[str]]:
    reg = entries if entries is not None else load_registry_entries()
    problems: list[str] = []
    min_dist = 64
    for key, other in reg.items():
        if other.get("sha256") and other["sha256"].lower() == fp["sha256"].lower():
            problems.append(f"exact sha256 match against {key}")
        other_dh = str(other.get("dhash") or "").strip()
        if other_dh:
            dist = dhash_distance(fp["dhash"], other_dh)
            if dist < min_dist:
                min_dist = dist
            if dist <= DHASH_MIN_DISTANCE:
                problems.append(f"dHash distance {dist} <= {DHASH_MIN_DISTANCE} against {key}")
    return (not problems), min_dist, problems


def _playwright_render(html_text: str, out_path: Path, tmp_dir: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    html_file = tmp_dir / f"{out_path.stem}.html"
    html_file.write_text(html_text, encoding="utf-8")
    pw_modules = Path.home() / ".pw" / "node_modules"
    env = dict(os.environ)
    if pw_modules.is_dir():
        env["NODE_PATH"] = str(pw_modules)
    node_script = f"""
const {{ chromium }} = require('playwright');
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
  try {{
    const ctx = await browser.newContext({{
      viewport: {{ width: 1000, height: 1000 }},
      deviceScaleFactor: 2
    }});
    const page = await ctx.newPage();
    await page.goto('file://{html_file.as_posix()}', {{ waitUntil: 'load', timeout: 30000 }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    const geometry = await page.evaluate(() => {{
      const doc = document.documentElement;
      const bad = [];
      for (const el of document.querySelectorAll('.canvas *')) {{
        if (el.children.length > 0) continue;
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) continue;
        if (r.left < -0.5 || r.top < -0.5 || r.right > 1000.5 || r.bottom > 1000.5) {{
          bad.push({{ tag: el.tagName, cls: el.className, text: (el.textContent || '').slice(0, 40), rect: [r.left, r.top, r.right, r.bottom] }});
        }}
      }}
      return {{ scrollWidth: doc.scrollWidth, scrollHeight: doc.scrollHeight, overflow: bad }};
    }});
    if (geometry.scrollWidth > 1000 || geometry.scrollHeight > 1000 || geometry.overflow.length) {{
      throw new Error('DOM geometry overflow: ' + JSON.stringify(geometry));
    }}
    await page.screenshot({{ path: '{out_path.as_posix()}', fullPage: false }});
    await ctx.close();
  }} finally {{
    await browser.close();
  }}
}})();
"""
    subprocess.run(["node", "-e", node_script], check=True, env=env)


def render_pair() -> dict:
    """Render both 2000x2000 V2 artworks, verify uniqueness and return their fingerprints."""
    tmp_base = Path(os.environ.get("TMPDIR") or tempfile.gettempdir())
    with tempfile.TemporaryDirectory(dir=tmp_base) as td:
        tmp_dir = Path(td)
        _playwright_render(render_hero_html(), HERO_PATH, tmp_dir)
        _playwright_render(render_preview_html(), PREVIEW_PATH, tmp_dir)
    hero_fp = compute_fingerprint(HERO_PATH)
    preview_fp = compute_fingerprint(PREVIEW_PATH)
    for fp, path in ((hero_fp, HERO_PATH), (preview_fp, PREVIEW_PATH)):
        if (fp["width"], fp["height"]) != (COVER_SIZE, COVER_SIZE):
            raise RuntimeError(f"{path.name} rendered at {fp['width']}x{fp['height']}, expected {COVER_SIZE}x{COVER_SIZE}")
        ok, _min_dist, problems = check_uniqueness(fp, load_registry_entries(exclude={HERO_PATH, PREVIEW_PATH}))
        if not ok:
            raise RuntimeError(f"{path.name} failed uniqueness: {'; '.join(problems)}")
    pair_distance = dhash_distance(hero_fp["dhash"], preview_fp["dhash"])
    if pair_distance <= DHASH_MIN_DISTANCE:
        raise RuntimeError(f"hero and preview are too similar (dHash distance {pair_distance})")
    return {
        "hero": {**hero_fp, "dhashDistanceFromPreview": pair_distance},
        "preview": {**preview_fp, "dhashDistanceFromPreview": pair_distance},
    }


def write_manifest(info: dict) -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "productId": PRODUCT_ID,
        "slug": SLUG,
        "title": PRODUCT_TITLE,
        "listingUrl": LISTING_URL,
        "artworkVersion": "V2 district_rental_yield 2.0",
        "hero": {
            "path": str(HERO_PATH.relative_to(ROOT)),
            "publicUrl": HERO_PUBLIC_URL,
            "width": info["hero"]["width"],
            "height": info["hero"]["height"],
            "bytes": info["hero"]["bytes"],
            "sha256": info["hero"]["sha256"],
            "dhash": info["hero"]["dhash"],
        },
        "preview": {
            "path": str(PREVIEW_PATH.relative_to(ROOT)),
            "publicUrl": PREVIEW_PUBLIC_URL,
            "width": info["preview"]["width"],
            "height": info["preview"]["height"],
            "bytes": info["preview"]["bytes"],
            "sha256": info["preview"]["sha256"],
            "dhash": info["preview"]["dhash"],
        },
        "pairDhashDistance": info["hero"]["dhashDistanceFromPreview"],
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    MANIFEST_PATH.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def update_config_assets(info: dict) -> None:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    cfg["coverAssetUrls"] = [HERO_PUBLIC_URL, PREVIEW_PUBLIC_URL]
    cfg["coverAssets"] = [
        {
            "role": "hero",
            "url": HERO_PUBLIC_URL,
            "path": str(HERO_PATH.relative_to(ROOT)),
            "sha256": info["hero"]["sha256"],
            "width": info["hero"]["width"],
            "height": info["hero"]["height"],
        },
        {
            "role": "preview",
            "url": PREVIEW_PUBLIC_URL,
            "path": str(PREVIEW_PATH.relative_to(ROOT)),
            "sha256": info["preview"]["sha256"],
            "width": info["preview"]["width"],
            "height": info["preview"]["height"],
        },
    ]
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def css_class_coverage(html_text: str) -> tuple[set[str], set[str], list[str]]:
    """Return (used classes, defined classes, used classes with no CSS rule)."""
    style_match = re.search(r"<style>(.*?)</style>", html_text, re.S)
    style = style_match.group(1) if style_match else ""
    used: set[str] = set()
    for match in re.finditer(r'class="([^"]+)"', html_text):
        used.update(part for part in match.group(1).split() if part and not part.startswith("__"))
    defined = set(re.findall(r"\.([A-Za-z_][\w-]*)", style))
    return used, defined, sorted(used - defined)


def _truth_problems() -> list[str]:
    problems: list[str] = []
    for label, html_text in (("hero", render_hero_html()), ("preview", render_preview_html())):
        text = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text)).strip())
        lowered = text.lower()
        for needle in (
            PRODUCT_TITLE,
            "annual_rent",
            "gross_yield_pct",
            "included",
            "invalid_or_zero_purchase_price",
            "incomparable_currency",
            "missing_or_unsupported_rent_interval",
            "monthly",
            "annual",
            "5%",
            "SYN-A",
            "SYN-B",
            "SYN-C",
            "SYN-D",
            "SYN-E",
            "District-01",
            "EUR",
            "USD",
            "6 files",
            *V2_NODE_NAMES,
            *V2_CSV_COLUMNS,
            *V2_MANIFEST_FILES,
        ):
            if needle.lower() not in lowered:
                problems.append(f"{label} artwork is missing {needle!r}")
        for forbidden in FORBIDDEN_ARTWORK_TEXT:
            if forbidden in lowered:
                problems.append(f"{label} artwork contains stale claim {forbidden!r}")
        if re.search(r"\bapi\b", lowered):
            problems.append(f"{label} artwork mentions API")
        if re.search(r">\s*0[1-4]\s*<", html_text):
            problems.append(f"{label} artwork contains decorative 01-04 numbering")
        used, _defined, missing = css_class_coverage(html_text)
        if missing:
            problems.append(f"{label} artwork uses classes without CSS rules: {missing}")
        if len(re.findall(r'class="arrow"', html_text)) != 2:
            problems.append(f"{label} artwork does not join its three workflow nodes with two arrows")
        if "·" in text:
            problems.append(f"{label} artwork uses middle-dot meta chrome")
        if "linear-gradient" in html_text or 'class="crop' in html_text:
            problems.append(f"{label} artwork uses graph-paper or crop-mark chrome")
        if re.search(r'<span class="status [^"]*">(?:included|invalid_or_zero_purchase_price|incomparable_currency|missing_or_unsupported_rent_interval)</span>', html_text):
            problems.append(f"{label} artwork renders a raw snake_case status pill")
        for human in ("Included", "Excluded"):
            if f'>{human}</span>' not in html_text:
                problems.append(f"{label} artwork is missing the human status label {human!r}")
    return problems


def verify() -> dict:
    problems = list(_truth_problems())
    for label, path in (("hero", HERO_PATH), ("preview", PREVIEW_PATH)):
        if not path.is_file():
            problems.append(f"missing {label} artwork {path.relative_to(ROOT)}")
            continue
        fp = compute_fingerprint(path)
        if (fp["width"], fp["height"]) != (COVER_SIZE, COVER_SIZE):
            problems.append(f"{label} artwork is {fp['width']}x{fp['height']}, expected {COVER_SIZE}x{COVER_SIZE}")
        if fp["bytes"] < 20_000:
            problems.append(f"{label} artwork is only {fp['bytes']} bytes")
        ok, _min_dist, unique_problems = check_uniqueness(fp, load_registry_entries(exclude={HERO_PATH, PREVIEW_PATH}))
        if not ok:
            problems.extend(f"{label}: {p}" for p in unique_problems)
    hero_fp = compute_fingerprint(HERO_PATH) if HERO_PATH.is_file() else None
    preview_fp = compute_fingerprint(PREVIEW_PATH) if PREVIEW_PATH.is_file() else None
    if hero_fp and preview_fp:
        dist = dhash_distance(hero_fp["dhash"], preview_fp["dhash"])
        if dist <= DHASH_MIN_DISTANCE:
            problems.append(f"hero and preview are too similar (dHash distance {dist})")
    if MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for label, fp in (("hero", hero_fp), ("preview", preview_fp)):
            if not fp:
                continue
            entry = manifest.get(label) or {}
            if entry.get("sha256") != fp["sha256"] or entry.get("dhash") != fp["dhash"]:
                problems.append(f"manifest {label} fingerprint does not match committed artwork")
            if entry.get("publicUrl") != (HERO_PUBLIC_URL if label == "hero" else PREVIEW_PUBLIC_URL):
                problems.append(f"manifest {label} publicUrl is wrong")
    else:
        problems.append("missing cover manifest")
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    configured = {a.get("role"): a for a in cfg.get("coverAssets") or []}
    for label, fp, url in (("hero", hero_fp, HERO_PUBLIC_URL), ("preview", preview_fp, PREVIEW_PUBLIC_URL)):
        if not fp:
            continue
        entry = configured.get(label) or {}
        if entry.get("sha256") != fp["sha256"] or entry.get("url") != url:
            problems.append(f"config coverAssets {label} does not match committed artwork")
    return {
        "ok": not problems,
        "hero": {k: v for k, v in (hero_fp or {}).items() if k != "rgb"},
        "preview": {k: v for k, v in (preview_fp or {}).items() if k != "rgb"},
        "problems": problems,
    }


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token at {TOKEN_FILE}")


def upload_cover_api(cover_url: str) -> dict:
    tok = token()
    data = urllib.parse.urlencode({"access_token": tok, "url": cover_url}).encode()
    req = urllib.request.Request(
        f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}/covers",
        data=data,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def publish_factory_assets() -> dict:
    if not FACTORY_PUBLIC_DIR.is_dir():
        raise SystemExit(f"engine factory asset directory missing: {FACTORY_PUBLIC_DIR}")
    out = {}
    for label, src, name in (("hero", HERO_PATH, HERO_PUBLIC_NAME), ("preview", PREVIEW_PATH, PREVIEW_PUBLIC_NAME)):
        if not src.is_file():
            raise SystemExit(f"missing artwork {src}; run --render first")
        dest = FACTORY_PUBLIC_DIR / name
        dest.write_bytes(src.read_bytes())
        out[label] = {"src": str(src), "dest": str(dest), "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()}
    return out


def check_live() -> dict:
    problems: list[str] = []
    checked = []
    for label, url, path in (
        ("hero", HERO_PUBLIC_URL, HERO_PATH),
        ("preview", PREVIEW_PUBLIC_URL, PREVIEW_PATH),
    ):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ie-cover-check/1.0)", "X-IE-Probe": "1"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            ctype = r.headers.get("Content-Type", "")
        expected_sha = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
        actual_sha = hashlib.sha256(body).hexdigest()
        checked.append({"role": label, "url": url, "contentType": ctype, "sha256": actual_sha})
        if not ctype.lower().startswith("image/"):
            problems.append(f"{label} live asset is {ctype!r}, expected image")
        if actual_sha != expected_sha:
            problems.append(f"{label} live asset sha256 {actual_sha} does not match committed artwork {expected_sha}")
    return {"ok": not problems, "assets": checked, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--render", action="store_true", help="Render both 2000x2000 V2 PNGs and update manifest/config")
    ap.add_argument("--verify", action="store_true", help="Verify committed PNGs, truth copy, manifest and config")
    ap.add_argument("--check", action="store_true", help="Verify the live asset URLs serve the committed artwork")
    ap.add_argument("--publish-factory", action="store_true", help="Copy the committed PNGs into the engine public factory directory")
    ap.add_argument("--upload", action="store_true", help="Upload cover URL via Gumroad API")
    ap.add_argument("--cover-url", default=HERO_PUBLIC_URL, help="Public HTTPS URL for --upload")
    args = ap.parse_args(argv)

    if args.render:
        info = render_pair()
        write_manifest(info)
        update_config_assets(info)
        print(json.dumps(info, indent=2))
        return 0
    if args.verify:
        res = verify()
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    if args.publish_factory:
        res = publish_factory_assets()
        print(json.dumps(res, indent=2))
        return 0
    if args.upload:
        res = upload_cover_api(args.cover_url)
        print(json.dumps(res, indent=2))
        return 0 if res.get("success") else 1
    if args.check:
        res = check_live()
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
