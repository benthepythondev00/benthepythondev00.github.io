#!/usr/bin/env python3
"""Build, verify, and publish the V2 cover and workflow preview for Instant-Preview AI Pet Portrait Studio Ops Pack.

The old factory artwork showed the V1 change-review kit (webhook/API node names, `id/entity_name`
columns, a 5-file manifest and a 60-day guarantee claim). These two 2000x2000 PNGs show only the
delivered V2 print-readiness workflow: the three real nodes, the seven CSV columns, the 6-file V2
manifest and the three verified sample triage outcomes.

  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack_cover.py --render
  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack_cover.py --verify
  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack_cover.py --check
  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack_cover.py --publish-factory
  python3 scripts/build_instant_preview_ai_pet_portrait_studio_ops_pack_cover.py --upload --cover-url https://...
"""

from __future__ import annotations

import argparse
import hashlib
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
SLUG = "instant-preview-ai-pet-portrait-studio-ops-pack"
PRODUCT_TITLE = "Instant-Preview AI Pet Portrait Studio Ops Pack"
HERO_PATH = ROOT / "covers" / f"{SLUG}.png"
PREVIEW_PATH = ROOT / "covers" / f"{SLUG}-preview.png"
MANIFEST_PATH = ROOT / "data" / "gumroad-covers" / f"{SLUG}.json"
CONFIG_PATH = ROOT / "config" / f"{SLUG}.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")
FACTORY_PUBLIC_DIR = Path("/opt/income-engine/data/public/factory")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "if8eYdLQLsGjc35wwH68dQ=="
LISTING_URL = "https://benthepythondev.gumroad.com/l/lnempj"
HERO_PUBLIC_NAME = f"bundle-{SLUG}-hero.png"
PREVIEW_PUBLIC_NAME = f"bundle-{SLUG}-preview.png"
HERO_PUBLIC_URL = f"https://income.146-59-68-85.nip.io/factory-assets/{HERO_PUBLIC_NAME}"
PREVIEW_PUBLIC_URL = f"https://income.146-59-68-85.nip.io/factory-assets/{PREVIEW_PUBLIC_NAME}"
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

V2_NODE_NAMES = ("Run example", "Sample print orders", "Check pixel dimensions & print PPI")
V2_CSV_COLUMNS = (
    "order_id",
    "image_present",
    "image_width_px",
    "image_height_px",
    "print_width_in",
    "print_height_in",
    "min_ppi",
)
V2_MANIFEST_FILES = (
    "PLAYBOOK.md",
    "NOTION_TEMPLATE.md",
    "instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json",
    "instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv",
    "instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json",
    "instant-preview-ai-pet-portrait-studio-ops-pack_calculator.csv",
)
TRIAGE_ROWS = (
    ("ORD-1001", "2400 × 3000 px", "8 × 10 in", "300 PPI", "300", "print_ready", "meets_dimension_threshold"),
    ("ORD-1002", "800 × 1000 px", "8 × 10 in", "100 PPI", "300", "insufficient_resolution", "below_minimum_ppi"),
    ("ORD-1003", "no image", "8 × 10 in", "—", "300", "manual_review", "absent_image"),
)
SAMPLE_INPUT_ROWS = (
    ("ORD-1001", "True", "2400", "3000", "8", "10", "300"),
    ("ORD-1002", "True", "800", "1000", "8", "10", "300"),
    ("ORD-1003", "False", "—", "—", "8", "10", "300"),
)

# Copy that must never appear on the refreshed V2 artwork.
FORBIDDEN_ARTWORK_TEXT = (
    "60-day",
    "60 day",
    "guarantee",
    "webhook",
    "event sync",
    "api flow",
    "events csv",
    "notion eng hub",
    "instant_workflow.json",
    "sample observations",
    "flag material changes",
    "entity_name",
    "metric_value",
    "captured_at",
    "5 files",
    "5-file",
    "450-row events",
)


def _hero_html() -> str:
    rows = []
    for order_id, pixels, print_size, ppi, min_ppi, status, reason in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{order_id}</div>'
            f'<div class="cell mono">{pixels}</div>'
            f'<div class="cell mono">{print_size}</div>'
            f'<div class="cell mono strong">{ppi}</div>'
            f'<div class="cell mono">{min_ppi}</div>'
            f'<div class="cell result"><span class="status {status}">{status}</span>'
            f'<span class="reason mono">{reason}</span></div>'
            f'</div>'
        )
    nodes = "".join(
        f'<div class="node"><div class="node-name">{name}</div><div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    )
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    input_head = "".join(f"<div>{name}</div>" for name in V2_CSV_COLUMNS)
    input_rows = "".join(
        '<div class="input-row input-grid">' + "".join(f'<div class="mono">{value}</div>' for value in row) + "</div>"
        for row in SAMPLE_INPUT_ROWS
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {{
    --paper: #F1F4F6;
    --paper-2: #E4E9ED;
    --ink: #0D141A;
    --ink-2: #2B3741;
    --muted: #5B6A77;
    --line: #C6D0D8;
    --blue: #0A5BC4;
    --blue-soft: #E6F0FC;
    --green: #0D6B45;
    --green-bg: #E2F2E9;
    --green-line: #8EC6A8;
    --red: #A42318;
    --red-bg: #FBE9E6;
    --red-line: #E0A39B;
    --amber: #7A4B00;
    --amber-bg: #FFF1D5;
    --amber-line: #E3C06F;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--paper); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 38px 44px 26px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(13,20,26,0.045) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(13,20,26,0.045) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--paper); }}
  .crop {{ position: absolute; width: 24px; height: 24px; border-color: var(--ink); opacity: .5; }}
  .crop.tl {{ top: 14px; left: 14px; border-top: 2px solid; border-left: 2px solid; }}
  .crop.tr {{ top: 14px; right: 14px; border-top: 2px solid; border-right: 2px solid; }}
  .crop.bl {{ bottom: 14px; left: 14px; border-bottom: 2px solid; border-left: 2px solid; }}
  .crop.br {{ bottom: 14px; right: 14px; border-bottom: 2px solid; border-right: 2px solid; }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; align-items: center; justify-content: space-between; }}
  .eyebrow {{ display: flex; align-items: center; gap: 9px; font-size: 12.5px; font-weight: 700; letter-spacing: .01em; color: var(--ink); }}
  .mark {{ width: 11px; height: 11px; background: var(--blue); display: inline-block; }}
  .vtag {{ font-size: 10.5px; font-weight: 700; color: var(--blue); background: var(--blue-soft); border: 1px solid #A9C9EE; padding: 3px 7px; border-radius: 2px; }}
  .top-right {{ display: flex; align-items: center; gap: 12px; }}
  .meta-note {{ font-size: 10.5px; color: var(--muted); }}
  .price {{ background: var(--ink); color: #FFFFFF; font-size: 12px; font-weight: 700; padding: 6px 11px; border-radius: 2px; }}
  .hero {{ display: flex; gap: 24px; align-items: flex-start; margin-top: 17px; }}
  .hero-copy {{ flex: 1; min-width: 0; }}
  h1 {{ font-size: 45px; line-height: .98; letter-spacing: -1.4px; font-weight: 800; color: var(--ink); }}
  .sub {{ margin-top: 11px; font-size: 14.5px; line-height: 1.38; color: var(--ink-2); max-width: 565px; }}
  .sub strong {{ font-weight: 700; color: var(--ink); }}
  .proof {{ width: 272px; flex-shrink: 0; background: #FFFFFF; border: 1.5px solid var(--ink); padding: 12px 13px 11px; position: relative; }}
  .proof::before, .proof::after {{ content: ''; position: absolute; width: 14px; height: 14px; border-color: var(--blue); }}
  .proof::before {{ top: -1.5px; left: -1.5px; border-top: 3px solid; border-left: 3px solid; }}
  .proof::after {{ bottom: -1.5px; right: -1.5px; border-bottom: 3px solid; border-right: 3px solid; }}
  .proof-head {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 10.5px; font-weight: 700; }}
  .proof-head span {{ font-weight: 400; color: var(--muted); }}
  .paper {{ position: relative; margin: 11px 2px 10px; height: 106px; border: 1.5px solid var(--ink); background:
    linear-gradient(to right, rgba(10,91,196,.16) 1px, transparent 1px) 0 0 / 16.667% 100%,
    linear-gradient(to bottom, rgba(10,91,196,.16) 1px, transparent 1px) 0 0 / 100% 25%,
    #F8FAFC; }}
  .paper .inner {{ position: absolute; inset: 13px 20px; border: 1px dashed var(--blue); }}
  .paper .dim {{ position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); background: #FFFFFF; border: 1px solid var(--line); padding: 3px 6px; font-size: 9.5px; font-weight: 700; white-space: nowrap; }}
  .ruler-top {{ position: absolute; top: 3px; left: 20px; right: 20px; height: 6px; background: repeating-linear-gradient(to right, var(--ink) 0, var(--ink) 1px, transparent 1px, transparent 8.333%); opacity: .45; }}
  .ruler-left {{ position: absolute; left: 3px; top: 13px; bottom: 13px; width: 6px; background: repeating-linear-gradient(to bottom, var(--ink) 0, var(--ink) 1px, transparent 1px, transparent 12.5%); opacity: .45; }}
  .proof-foot {{ display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: var(--muted); }}
  .proof-foot b {{ color: var(--green); font-size: 10.5px; }}
  .table-card {{ margin-top: 19px; background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 13px 16px 10px; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }}
  .card-head h2 {{ font-size: 14px; font-weight: 800; letter-spacing: -.1px; }}
  .card-head span {{ font-size: 9.5px; color: var(--muted); }}
  .grid-row {{ display: grid; grid-template-columns: 1.05fr 1.95fr 1.15fr 1.05fr .82fr 2.22fr; align-items: center; column-gap: 10px; }}
  .thead {{ border-top: 1px solid var(--ink); border-bottom: 1px solid var(--line); background: var(--paper-2); padding: 6px 8px; font-size: 9.5px; font-weight: 700; color: var(--ink-2); }}
  .trow {{ border-bottom: 1px solid var(--line); padding: 10px 8px; min-height: 60px; }}
  .trow:last-child {{ border-bottom: 0; }}
  .cell {{ font-size: 12px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 700; color: var(--ink); }}
  .result {{ display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }}
  .status {{ display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 10.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }}
  .status.print_ready {{ color: var(--green); background: var(--green-bg); border-color: var(--green-line); }}
  .status.insufficient_resolution {{ color: var(--red); background: var(--red-bg); border-color: var(--red-line); }}
  .status.manual_review {{ color: var(--amber); background: var(--amber-bg); border-color: var(--amber-line); }}
  .reason {{ font-size: 8.5px; color: var(--muted); white-space: nowrap; }}
  .workflow {{ margin-top: 18px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }}
  .section-head h2 {{ font-size: 13px; font-weight: 800; }}
  .section-head span {{ font-size: 9.5px; color: var(--muted); }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 9px 11px; flex: 1; min-width: 0; }}
  .node:nth-child(3) {{ flex: 1.35; }}
  .node-name {{ font-size: 12.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 8.5px; color: var(--muted); margin-top: 4px; }}
  .arrow {{ width: 22px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 3px; right: 4px; height: 1.5px; background: var(--blue); }}
  .arrow::after {{ content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--blue); }}
  .manifest {{ margin-top: 17px; }}
  .files {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 22px; border-top: 1px solid var(--ink); padding-top: 8px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bottom {{ display: grid; grid-template-columns: 1.02fr .98fr; gap: 16px; margin-top: 17px; }}
  .inputs {{ background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 11px 13px 10px; }}
  .input-grid {{ display: grid; grid-template-columns: .9fr 1.05fr 1.15fr 1.2fr 1.1fr 1.15fr .72fr; column-gap: 5px; align-items: center; }}
  .input-head {{ border-top: 1px solid var(--ink); border-bottom: 1px solid var(--line); background: var(--paper-2); padding: 5px 5px; font-size: 8px; font-weight: 700; color: var(--ink-2); }}
  .input-row {{ border-bottom: 1px solid var(--line); padding: 6px 5px; font-size: 8.7px; color: var(--ink-2); }}
  .input-row:last-child {{ border-bottom: 0; }}
  .rules {{ background: var(--ink); color: #DCE5EC; border-radius: 3px; padding: 11px 14px 10px; }}
  .rules .section-head h2 {{ color: #FFFFFF; }}
  .rules .section-head span {{ color: #9FB0BE; }}
  .rule {{ display: flex; gap: 7px; align-items: flex-start; padding: 5px 0; border-top: 1px solid #2B3945; }}
  .rule.first {{ border-top: 0; }}
  .rule b {{ width: 76px; flex-shrink: 0; font-size: 9.2px; color: #7FC8FF; }}
  .rule span {{ font-size: 9px; line-height: 1.35; color: #DCE5EC; }}
  .footer {{ margin-top: auto; border-top: 1px solid var(--line); padding-top: 10px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.5px; color: var(--muted); }}
  .footer .url {{ font-size: 9.5px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div class="eyebrow"><span class="mark"></span><span>Print resolution readiness workflow</span><span class="vtag">V2.0</span></div>
    <div class="top-right"><span class="meta-note">450 synthetic rows · 3-node workflow</span><span class="price">$79 one-time</span></div>
  </div>
  <div class="hero">
    <div class="hero-copy">
      <h1>Instant-Preview AI Pet<br />Portrait Studio Ops Pack</h1>
      <p class="sub">Offline n8n triage that checks order image pixels against print size and target PPI <strong>before an order reaches the printer</strong>. Pixel dimensions only; no visual or print quality inferred.</p>
    </div>
    <div class="proof">
      <div class="proof-head">Print size check <span>8 × 10 in</span></div>
      <div class="paper">
        <div class="ruler-top"></div><div class="ruler-left"></div>
        <div class="inner"></div>
        <div class="dim mono">2400 × 3000 px = 300 PPI</div>
      </div>
      <div class="proof-foot"><span>Target minimum</span><b>300 PPI</b></div>
    </div>
  </div>
  <div class="table-card">
    <div class="card-head"><h2>Triage output</h2><span class="mono">sample rows from workflow_v2.json</span></div>
    <div class="grid-row thead"><div>Order</div><div>Image pixels</div><div>Print size</div><div>Effective PPI</div><div>Min PPI</div><div>Result</div></div>
    {''.join(rows)}
  </div>
  <div class="workflow">
    <div class="section-head"><h2>Workflow nodes</h2><span>manual trigger · no credentials or network calls</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="manifest">
    <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>inside V2-instant-preview-ai-pet-portrait-studio-ops-pack.zip</span></div>
    <div class="files">{manifest}</div>
  </div>
  <div class="bottom">
    <div class="inputs">
      <div class="section-head"><h2>Sample CSV input rows</h2><span>450 synthetic rows</span></div>
      <div class="input-grid input-head">{input_head}</div>
      {input_rows}
    </div>
    <div class="rules">
      <div class="section-head"><h2>Verified rules</h2><span>from workflow_v2.json</span></div>
      <div class="rule first"><b>300 PPI check</b><span>2400 × 3000 px at 8 × 10 in passes at 300 PPI; 800 × 1000 px at 100 PPI fails.</span></div>
      <div class="rule"><b>Absent data</b><span>No image or missing pixel dimensions routes to manual_review (absent_image), never print_ready.</span></div>
      <div class="rule"><b>Pixel only</b><span>Checks dimensions against print size only; no blur, lighting, profile or visual quality scoring.</span></div>
    </div>
  </div>
  <div class="footer">
    <span>Offline manual-trigger workflow · all orders synthetic · no vendor integration</span>
    <span class="url mono">benthepythondev.gumroad.com/l/lnempj</span>
  </div>
</div>
</body>
</html>"""


def _preview_html() -> str:
    rows = []
    for order_id, pixels, print_size, ppi, min_ppi, status, reason in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{order_id}</div>'
            f'<div class="cell mono">{pixels}</div>'
            f'<div class="cell mono">{print_size}</div>'
            f'<div class="cell mono strong">{ppi} / {min_ppi}</div>'
            f'<div class="cell result"><span class="status {status}">{status}</span></div>'
            f'<div class="cell mono reason">{reason}</div>'
            f'</div>'
        )
    nodes = "".join(
        f'<div class="node"><div class="node-name">{name}</div><div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    )
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {{
    --bg: #0E151B;
    --panel: #141D25;
    --panel-2: #1A2630;
    --edge: #2B3C4B;
    --edge-2: #3B5367;
    --ink: #E9EFF5;
    --ink-2: #C3D0DB;
    --muted: #8FA2B4;
    --cyan: #4CC2FF;
    --cyan-soft: #11344A;
    --green: #5BD69B;
    --green-bg: #123B2A;
    --green-line: #2E7D57;
    --red: #FF9081;
    --red-bg: #431C17;
    --red-line: #8E4037;
    --amber: #F2C15C;
    --amber-bg: #3D3012;
    --amber-line: #806628;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--bg); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 40px 44px 28px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(120,170,210,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(120,170,210,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--bg); }}
  .crop {{ position: absolute; width: 24px; height: 24px; border-color: var(--muted); opacity: .55; }}
  .crop.tl {{ top: 14px; left: 14px; border-top: 2px solid; border-left: 2px solid; }}
  .crop.tr {{ top: 14px; right: 14px; border-top: 2px solid; border-right: 2px solid; }}
  .crop.bl {{ bottom: 14px; left: 14px; border-bottom: 2px solid; border-left: 2px solid; }}
  .crop.br {{ bottom: 14px; right: 14px; border-bottom: 2px solid; border-right: 2px solid; }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; }}
  .kicker {{ font-size: 12.5px; font-weight: 700; color: var(--cyan); letter-spacing: .01em; }}
  h1 {{ font-size: 44px; line-height: 1.02; letter-spacing: -1.3px; font-weight: 800; margin-top: 7px; }}
  .sub {{ margin-top: 9px; font-size: 13.5px; line-height: 1.35; color: var(--ink-2); max-width: 640px; }}
  .top-right {{ display: flex; flex-direction: column; align-items: flex-end; gap: 8px; flex-shrink: 0; }}
  .price {{ background: var(--cyan); color: #06131C; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }}
  .vtag {{ font-size: 10px; font-weight: 700; color: var(--cyan); border: 1px solid var(--edge-2); padding: 4px 8px; border-radius: 2px; }}
  .panel {{ margin-top: 18px; background: var(--panel); border: 1px solid var(--edge); border-radius: 3px; padding: 15px 17px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }}
  .section-head h2 {{ font-size: 14px; font-weight: 800; color: var(--ink); }}
  .section-head span {{ font-size: 10px; color: var(--muted); }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: var(--panel-2); border: 1px solid var(--edge-2); border-radius: 3px; padding: 13px 14px; flex: 1; min-width: 0; }}
  .node:nth-child(3) {{ flex: 1.4; }}
  .node-name {{ font-size: 13.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 9px; color: var(--cyan); margin-top: 6px; }}
  .arrow {{ width: 24px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 3px; right: 5px; height: 1.5px; background: var(--cyan); }}
  .arrow::after {{ content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--cyan); }}
  .grid-row {{ display: grid; grid-template-columns: 1.02fr 1.85fr 1.05fr 1.2fr 2.05fr 1.9fr; align-items: center; column-gap: 9px; }}
  .thead {{ border-top: 1px solid var(--edge-2); border-bottom: 1px solid var(--edge); padding: 7px 8px; font-size: 9.5px; font-weight: 700; color: var(--muted); }}
  .trow {{ border-bottom: 1px solid var(--edge); padding: 12px 8px; min-height: 58px; }}
  .trow:last-child {{ border-bottom: 0; }}
  .cell {{ font-size: 11.5px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 700; color: var(--ink); }}
  .status {{ display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 9.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }}
  .status.print_ready {{ color: var(--green); background: var(--green-bg); border-color: var(--green-line); }}
  .status.insufficient_resolution {{ color: var(--red); background: var(--red-bg); border-color: var(--red-line); }}
  .status.manual_review {{ color: var(--amber); background: var(--amber-bg); border-color: var(--amber-line); }}
  .reason {{ font-size: 9.2px; color: var(--muted); white-space: nowrap; }}
  .bottom {{ display: grid; grid-template-columns: 1fr 1.08fr; gap: 16px; margin-top: 18px; }}
  .bottom .panel {{ margin-top: 0; display: flex; flex-direction: column; }}
  .cols {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }}
  .col {{ font-size: 9.5px; color: var(--cyan); background: var(--cyan-soft); border: 1px solid var(--edge-2); padding: 4px 7px; border-radius: 2px; white-space: nowrap; }}
  .files {{ display: flex; flex-direction: column; gap: 6px; margin-top: 2px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .note {{ margin-top: 12px; font-size: 9.4px; line-height: 1.4; color: var(--muted); }}
  .rules-panel {{ margin-top: 18px; }}
  .rules-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
  .rule-title {{ font-size: 11.5px; font-weight: 700; color: var(--ink); margin-bottom: 4px; }}
  .rule-text {{ font-size: 9.6px; line-height: 1.42; color: var(--ink-2); }}
  .footer {{ margin-top: auto; border-top: 1px solid var(--edge); padding-top: 10px; display: flex; justify-content: space-between; align-items: baseline; font-size: 10px; color: var(--muted); }}
  .footer .url {{ font-size: 10px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div>
      <div class="kicker">Instant-Preview AI Pet Portrait Studio Ops Pack</div>
      <h1>Print Resolution Readiness Check</h1>
      <p class="sub">Offline n8n workflow on 450 synthetic print orders: evaluates image dimensions against print size and target PPI. Pixel dimensions only; no visual or print quality inferred.</p>
    </div>
    <div class="top-right"><span class="price">$79 one-time</span><span class="vtag">V2.0 · offline manual trigger</span></div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Workflow · 3 nodes</h2><span>runs without credentials or network access</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Verified sample output · 3 results</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>Order</div><div>Image pixels</div><div>Print size</div><div>Effective / min PPI</div><div>print_status</div><div>reason</div></div>
    {''.join(rows)}
  </div>
  <div class="bottom">
    <div class="panel">
      <div class="section-head"><h2>CSV input columns</h2><span>450 synthetic rows</span></div>
      <div class="cols">{columns}</div>
      <div class="note">Sample rows: ORD-1001 (2400 × 3000 px, 300 PPI), ORD-1002 (800 × 1000 px, 100 PPI), ORD-1003 (no image).</div>
    </div>
    <div class="panel">
      <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>plus original archive for reference</span></div>
      <div class="files">{manifest}</div>
      <div class="note">No AI image generator, print-fulfillment service, or visual quality inspection model is included. All orders are synthetic.</div>
    </div>
  </div>
  <div class="panel rules-panel">
    <div class="section-head"><h2>Rule behavior</h2><span>offline code nodes · no credentials or network calls</span></div>
    <div class="rules-grid">
      <div><div class="rule-title">Orientation-aware PPI</div><div class="rule-text">Compares 2400 × 3000 px against 8 × 10 in and 10 × 8 in; 300 PPI passes the 300 minimum.</div></div>
      <div><div class="rule-title">Below threshold</div><div class="rule-text">800 × 1000 px at 8 × 10 in is 100 PPI and returns insufficient_resolution.</div></div>
      <div><div class="rule-title">Missing image data</div><div class="rule-text">No image or missing pixel dimensions returns manual_review (absent_image), never print_ready.</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Manual trigger · no credentials or network calls · all orders synthetic</span>
    <span class="url mono">benthepythondev.gumroad.com/l/lnempj</span>
  </div>
</div>
</body>
</html>"""


def render_hero_html() -> str:
    return _hero_html()


def render_preview_html() -> str:
    return _preview_html()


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
        ok, min_dist, problems = check_uniqueness(fp, load_registry_entries(exclude={HERO_PATH, PREVIEW_PATH}))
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
        "artworkVersion": "V2 pet_portrait_print_readiness 2.0",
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


def _truth_problems() -> list[str]:
    problems: list[str] = []
    for label, html_text in (("hero", render_hero_html()), ("preview", render_preview_html())):
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text)).strip()
        lowered = text.lower()
        for needle in (
            PRODUCT_TITLE,
            "2400 × 3000",
            "800 × 1000",
            "300 PPI",
            "100 PPI",
            "print_ready",
            "insufficient_resolution",
            "manual_review",
            "meets_dimension_threshold",
            "below_minimum_ppi",
            "absent_image",
            *V2_NODE_NAMES,
            *V2_CSV_COLUMNS,
            *V2_MANIFEST_FILES,
            "6 files",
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
    ap.add_argument("--check", action="store_true", help="Verify the live factory-assets URLs serve the committed artwork")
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
