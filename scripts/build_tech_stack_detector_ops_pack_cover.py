#!/usr/bin/env python3
"""Build, verify, and publish the V2 cover and workflow preview for Tech Stack Detector Ops Pack.

The old factory artwork showed the V1 change-review kit (metric_value/captured_at columns,
Sample observations -> Flag material changes nodes, a 5-file manifest and a 60-day guarantee
claim). These two 2000x2000 PNGs show only the delivered V2 two-scan confirmation workflow:
the three real nodes, the five CSV columns, the six-file V2 manifest and the two verified
sample outcomes.

  python3 scripts/build_tech_stack_detector_ops_pack_cover.py --render
  python3 scripts/build_tech_stack_detector_ops_pack_cover.py --verify
  python3 scripts/build_tech_stack_detector_ops_pack_cover.py --check
  python3 scripts/build_tech_stack_detector_ops_pack_cover.py --publish-factory
  python3 scripts/build_tech_stack_detector_ops_pack_cover.py --upload --cover-url https://...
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
SLUG = "tech-stack-detector-ops-pack"
PRODUCT_TITLE = "Tech Stack Detector Ops Pack"
HERO_PATH = ROOT / "covers" / f"{SLUG}.png"
PREVIEW_PATH = ROOT / "covers" / f"{SLUG}-preview.png"
MANIFEST_PATH = ROOT / "data" / "gumroad-covers" / f"{SLUG}.json"
CONFIG_PATH = ROOT / "config" / f"{SLUG}.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")
FACTORY_PUBLIC_DIR = Path("/opt/income-engine/data/public/factory")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "pj9WoWnfkHYVgejhblFOqA=="
LISTING_URL = "https://benthepythondev.gumroad.com/l/ntqopa"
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

V2_NODE_NAMES = ("Run example", "Sample domain tech scans", "Confirm added dependencies across 2 scans")
V2_CSV_COLUMNS = ("domain", "technology", "timestamp", "confidence", "scan_status")
V2_MANIFEST_FILES = (
    "PLAYBOOK.md",
    "NOTION_TEMPLATE.md",
    f"{SLUG}_workflow_v2.json",
    f"{SLUG}_sample_600.csv",
    f"{SLUG}_expected_output.json",
    f"{SLUG}_calculator.csv",
)
SAMPLE_INPUT_ROWS = (
    ("example.test", "React", "2026-12-17 09:00", "0.95", "complete"),
    ("example.test", "Stripe", "2026-12-19 09:00", "0.92", "complete"),
    ("example.test", "Hotjar", "2026-12-19 09:00", "0.85", "complete"),
)
SAMPLE_OUTPUT_ROWS = (
    ("example.test", "Hotjar", "unconfirmed_change", "1", "1"),
    ("example.test", "Stripe", "confirmed_added", "2", "1"),
)

# Copy that must never appear on the refreshed V2 artwork.
FORBIDDEN_ARTWORK_TEXT = (
    "60-day",
    "60 day",
    "guarantee",
    "metric_value",
    "entity_name",
    "captured_at",
    "sample observations",
    "flag material changes",
    "5 files",
    "5-file",
    "obs-2041",
    "webhook",
    "cron",
    "scheduled",
    "auto-synced",
    "ready-to-deploy",
    "http data",
    "google sheets",
)


def _hero_html() -> str:
    output_rows = "".join(
        f'<div class="trow grid-row">'
        f'<div class="cell mono">{domain}</div>'
        f'<div class="cell mono strong">{tech}</div>'
        f'<div class="cell"><span class="status {event}">{event}</span></div>'
        f'<div class="cell mono">{scans}</div>'
        f'<div class="cell mono">{failed}</div>'
        f'</div>'
        for domain, tech, event, scans, failed in SAMPLE_OUTPUT_ROWS
    )
    nodes = "".join(
        f'<div class="node"><div class="node-name">{name}</div><div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    )
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    input_head = "".join(f"<div>{name}</div>" for name in V2_CSV_COLUMNS)
    preview_rows = "".join(
        '<div class="input-row input-grid">' + "".join(f'<div class="mono">{value}</div>' for value in row) + "</div>"
        for row in SAMPLE_INPUT_ROWS
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {{
    --bg: #0A1310;
    --panel: #101E19;
    --panel-2: #152922;
    --edge: #234238;
    --edge-2: #315C4D;
    --ink: #ECF5F0;
    --ink-2: #C3D6CD;
    --muted: #8EA89C;
    --mint: #46E0A0;
    --mint-soft: #103A2C;
    --amber: #F2C15C;
    --amber-soft: #3B3012;
    --red: #FF8F82;
    --red-soft: #41201B;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--bg); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 34px 42px 24px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(110,190,160,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(110,190,160,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--bg); }}
  .crop {{ position: absolute; width: 24px; height: 24px; border-color: var(--muted); opacity: .55; }}
  .crop.tl {{ top: 12px; left: 12px; border-top: 2px solid; border-left: 2px solid; }}
  .crop.tr {{ top: 12px; right: 12px; border-top: 2px solid; border-right: 2px solid; }}
  .crop.bl {{ bottom: 12px; left: 12px; border-bottom: 2px solid; border-left: 2px solid; }}
  .crop.br {{ bottom: 12px; right: 12px; border-bottom: 2px solid; border-right: 2px solid; }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; }}
  .eyebrow {{ display: flex; align-items: center; gap: 9px; font-size: 12px; font-weight: 700; letter-spacing: .02em; color: var(--ink); }}
  .mark {{ width: 11px; height: 11px; background: var(--mint); display: inline-block; }}
  .vtag {{ font-size: 10px; font-weight: 700; color: var(--mint); border: 1px solid var(--edge-2); padding: 3px 7px; border-radius: 2px; }}
  .top-right {{ display: flex; align-items: center; gap: 12px; }}
  .meta-note {{ font-size: 10.5px; color: var(--muted); }}
  .price {{ background: var(--mint); color: #06251A; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }}
  .hero {{ display: flex; gap: 22px; align-items: flex-start; margin-top: 15px; }}
  .hero-copy {{ flex: 1; min-width: 0; }}
  h1 {{ font-size: 42px; line-height: 1.0; letter-spacing: -1.2px; font-weight: 800; color: var(--ink); }}
  .sub {{ margin-top: 10px; font-size: 14px; line-height: 1.36; color: var(--ink-2); max-width: 590px; }}
  .sub strong {{ font-weight: 700; color: var(--ink); }}
  .proof {{ width: 270px; flex-shrink: 0; background: var(--panel); border: 1px solid var(--edge-2); border-radius: 3px; padding: 11px 13px 10px; }}
  .proof-head {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 10px; font-weight: 700; color: var(--ink); }}
  .proof-head span {{ font-weight: 400; color: var(--muted); }}
  .scan {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 6px 0; border-top: 1px solid var(--edge); font-size: 9.5px; color: var(--ink-2); }}
  .scan:first-of-type {{ border-top: 0; margin-top: 5px; }}
  .scan b {{ color: var(--ink); font-weight: 700; }}
  .pill {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 8.5px; font-weight: 700; padding: 2px 5px; border: 1px solid; border-radius: 2px; }}
  .pill.ok {{ color: var(--mint); background: var(--mint-soft); border-color: #2A7A5C; }}
  .pill.bad {{ color: var(--red); background: var(--red-soft); border-color: #844037; }}
  .proof-foot {{ display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--edge); margin-top: 4px; padding-top: 7px; font-size: 9.5px; color: var(--muted); }}
  .proof-foot b {{ color: var(--mint); }}
  .table-card {{ margin-top: 14px; background: var(--panel); border: 1px solid var(--edge-2); border-radius: 3px; padding: 11px 15px 9px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }}
  .section-head h2 {{ font-size: 13.5px; font-weight: 800; color: var(--ink); }}
  .section-head span {{ font-size: 9.5px; color: var(--muted); }}
  .grid-row {{ display: grid; grid-template-columns: 1.5fr 1fr 1.8fr .85fr .9fr; align-items: center; column-gap: 10px; }}
  .thead {{ border-top: 1px solid var(--edge-2); border-bottom: 1px solid var(--edge); background: var(--panel-2); padding: 6px 8px; font-size: 9.5px; font-weight: 700; color: var(--ink-2); }}
  .trow {{ border-bottom: 1px solid var(--edge); padding: 9px 8px; min-height: 48px; }}
  .trow:last-child {{ border-bottom: 0; }}
  .cell {{ font-size: 11.5px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 700; color: var(--ink); }}
  .status {{ display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 9.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }}
  .status.confirmed_added {{ color: var(--mint); background: var(--mint-soft); border-color: #2A7A5C; }}
  .status.unconfirmed_change {{ color: var(--amber); background: var(--amber-soft); border-color: #806628; }}
  .workflow {{ margin-top: 14px; }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: var(--panel); border: 1px solid var(--edge-2); border-radius: 3px; padding: 9px 11px; flex: 1; min-width: 0; }}
  .node:nth-child(3) {{ flex: 1.55; }}
  .node-name {{ font-size: 12.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 8.5px; color: var(--mint); margin-top: 4px; }}
  .arrow {{ width: 22px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 3px; right: 4px; height: 1.5px; background: var(--mint); }}
  .arrow::after {{ content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--mint); }}
  .manifest {{ margin-top: 13px; }}
  .files {{ display: grid; grid-template-columns: 1fr 1fr; gap: 4px 22px; border-top: 1px solid var(--edge-2); padding-top: 7px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bottom {{ display: grid; grid-template-columns: 1.05fr .95fr; gap: 15px; margin-top: 13px; }}
  .inputs {{ background: var(--panel); border: 1px solid var(--edge-2); border-radius: 3px; padding: 10px 12px 9px; }}
  .input-grid {{ display: grid; grid-template-columns: 1.4fr 1.05fr 1.55fr .75fr 1fr; column-gap: 6px; align-items: center; }}
  .input-head {{ border-top: 1px solid var(--edge-2); border-bottom: 1px solid var(--edge); background: var(--panel-2); padding: 5px 5px; font-size: 8.5px; font-weight: 700; color: var(--ink-2); }}
  .input-row {{ border-bottom: 1px solid var(--edge); padding: 6px 5px; font-size: 8.7px; color: var(--ink-2); }}
  .input-row:last-child {{ border-bottom: 0; }}
  .rules {{ background: #0F241F; border: 1px solid var(--edge-2); border-radius: 3px; padding: 10px 13px 9px; }}
  .rule {{ display: flex; gap: 7px; align-items: flex-start; padding: 5px 0; border-top: 1px solid var(--edge); }}
  .rule.first {{ border-top: 0; }}
  .rule b {{ width: 66px; flex-shrink: 0; font-size: 9px; color: var(--mint); }}
  .rule span {{ font-size: 8.9px; line-height: 1.34; color: var(--ink-2); }}
  .footer {{ margin-top: auto; border-top: 1px solid var(--edge); padding-top: 9px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.5px; color: var(--muted); }}
  .footer .url {{ font-size: 9.5px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div class="eyebrow"><span class="mark"></span><span>Offline domain workflow &amp; data spec</span><span class="vtag">V2.0</span></div>
    <div class="top-right"><span class="meta-note">600 synthetic rows · 3-node workflow</span><span class="price">$99 one-time</span></div>
  </div>
  <div class="hero">
    <div class="hero-copy">
      <h1>Tech Stack Detector<br />Ops Pack</h1>
      <p class="sub">Offline n8n workflow that confirms a newly detected dependency only after <strong>two complete high-confidence scans</strong> and ignores failed scans. Bring your own scan rows; no live scanner included.</p>
    </div>
    <div class="proof">
      <div class="proof-head">Two-scan confirmation <span>example.test</span></div>
      <div class="scan"><span>2026-12-17</span><b class="mono">React baseline</b><span class="pill ok">complete</span></div>
      <div class="scan"><span>2026-12-18</span><b class="mono">failed scan</b><span class="pill bad">ignored</span></div>
      <div class="scan"><span>2026-12-19</span><b class="mono">Stripe + Hotjar</b><span class="pill ok">complete</span></div>
      <div class="scan"><span>2026-12-20</span><b class="mono">Stripe again</b><span class="pill ok">complete</span></div>
      <div class="proof-foot"><span>Stripe result</span><b class="mono">confirmed_added · 2 scans</b></div>
    </div>
  </div>
  <div class="table-card">
    <div class="section-head"><h2>Verified sample output</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>Domain</div><div>Technology</div><div>event_type</div><div>confirming_scans</div><div>failed_scans_ignored</div></div>
    {output_rows}
  </div>
  <div class="workflow">
    <div class="section-head"><h2>Workflow nodes</h2><span>manual trigger · no credentials or network calls</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="manifest">
    <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>inside V2-{SLUG}.zip</span></div>
    <div class="files">{manifest}</div>
  </div>
  <div class="bottom">
    <div class="inputs">
      <div class="section-head"><h2>Sample CSV input rows</h2><span>600 synthetic rows</span></div>
      <div class="input-grid input-head">{input_head}</div>
      {preview_rows}
    </div>
    <div class="rules">
      <div class="section-head"><h2>Verified rules</h2><span>from workflow_v2.json</span></div>
      <div class="rule first"><b>Confidence</b><span>Ignores failed scans (`scan_status != 'complete'`) and detections below 0.7 confidence.</span></div>
      <div class="rule"><b>Two scans</b><span>confirmed_added only after two consecutive complete scans after baseline; single-scan additions stay unconfirmed_change.</span></div>
      <div class="rule"><b>Offline only</b><span>All domains and scan records are synthetic. No live web scanner or crawler is included.</span></div>
    </div>
  </div>
  <div class="footer">
    <span>Offline manual-trigger workflow · all domains synthetic · no live scanner included</span>
    <span class="url mono">benthepythondev.gumroad.com/l/ntqopa</span>
  </div>
</div>
</body>
</html>"""


def _preview_html() -> str:
    output_rows = "".join(
        f'<div class="trow grid-row">'
        f'<div class="cell mono">{domain}</div>'
        f'<div class="cell mono strong">{tech}</div>'
        f'<div class="cell"><span class="status {event}">{event}</span></div>'
        f'<div class="cell mono">{scans}</div>'
        f'<div class="cell mono">{failed}</div>'
        f'</div>'
        for domain, tech, event, scans, failed in SAMPLE_OUTPUT_ROWS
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
    --paper: #F5F2E9;
    --paper-2: #E8E2D3;
    --ink: #17241E;
    --ink-2: #39483F;
    --muted: #6C7A71;
    --line: #C9C2B0;
    --green: #0E5F43;
    --green-soft: #E1F0E9;
    --green-line: #8EC0AA;
    --amber: #7E5300;
    --amber-soft: #FBEDD0;
    --amber-line: #DCBC78;
    --dark: #12251D;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--paper); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 38px 42px 26px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(23,36,30,0.05) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(23,36,30,0.05) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--paper); }}
  .crop {{ position: absolute; width: 24px; height: 24px; border-color: var(--ink); opacity: .5; }}
  .crop.tl {{ top: 13px; left: 13px; border-top: 2px solid; border-left: 2px solid; }}
  .crop.tr {{ top: 13px; right: 13px; border-top: 2px solid; border-right: 2px solid; }}
  .crop.bl {{ bottom: 13px; left: 13px; border-bottom: 2px solid; border-left: 2px solid; }}
  .crop.br {{ bottom: 13px; right: 13px; border-bottom: 2px solid; border-right: 2px solid; }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 18px; }}
  .kicker {{ font-size: 12px; font-weight: 700; color: var(--green); letter-spacing: .01em; }}
  h1 {{ font-size: 42px; line-height: 1.0; letter-spacing: -1.2px; font-weight: 800; margin-top: 7px; }}
  .sub {{ margin-top: 9px; font-size: 13.5px; line-height: 1.35; color: var(--ink-2); max-width: 640px; }}
  .top-right {{ display: flex; flex-direction: column; align-items: flex-end; gap: 8px; flex-shrink: 0; }}
  .price {{ background: var(--dark); color: #FFFFFF; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }}
  .vtag {{ font-size: 10px; font-weight: 700; color: var(--green); border: 1px solid var(--line); padding: 4px 8px; border-radius: 2px; }}
  .panel {{ margin-top: 17px; background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 13px 15px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 9px; }}
  .section-head h2 {{ font-size: 14px; font-weight: 800; color: var(--ink); }}
  .section-head span {{ font-size: 10px; color: var(--muted); }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: var(--green-soft); border: 1px solid var(--green-line); border-radius: 3px; padding: 12px 13px; flex: 1; min-width: 0; }}
  .node:nth-child(3) {{ flex: 1.35; }}
  .node-name {{ font-size: 13px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 9px; color: var(--green); margin-top: 5px; }}
  .arrow {{ width: 22px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 3px; right: 4px; height: 1.5px; background: var(--ink); }}
  .arrow::after {{ content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--ink); }}
  .grid-row {{ display: grid; grid-template-columns: 1.5fr 1fr 1.9fr .9fr .95fr; align-items: center; column-gap: 9px; }}
  .thead {{ border-top: 1px solid var(--ink); border-bottom: 1px solid var(--line); background: var(--paper-2); padding: 6px 8px; font-size: 9.5px; font-weight: 700; color: var(--ink-2); }}
  .trow {{ border-bottom: 1px solid var(--line); padding: 10px 8px; min-height: 50px; }}
  .trow:last-child {{ border-bottom: 0; }}
  .cell {{ font-size: 11.5px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 700; color: var(--ink); }}
  .status {{ display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 9.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }}
  .status.confirmed_added {{ color: var(--green); background: var(--green-soft); border-color: var(--green-line); }}
  .status.unconfirmed_change {{ color: var(--amber); background: var(--amber-soft); border-color: var(--amber-line); }}
  .bottom {{ display: grid; grid-template-columns: 1fr 1.05fr; gap: 15px; margin-top: 17px; }}
  .bottom .panel {{ margin-top: 0; display: flex; flex-direction: column; }}
  .cols {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }}
  .col {{ font-size: 9.5px; color: var(--green); background: var(--green-soft); border: 1px solid var(--green-line); padding: 4px 7px; border-radius: 2px; white-space: nowrap; }}
  .files {{ display: flex; flex-direction: column; gap: 6px; margin-top: 2px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .note {{ margin-top: 10px; font-size: 9.4px; line-height: 1.4; color: var(--muted); }}
  .rules-panel {{ margin-top: 17px; }}
  .rules-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
  .rule-title {{ font-size: 11.5px; font-weight: 700; color: var(--ink); margin-bottom: 4px; }}
  .rule-text {{ font-size: 9.6px; line-height: 1.42; color: var(--ink-2); }}
  .footer {{ margin-top: auto; border-top: 1px solid var(--line); padding-top: 10px; display: flex; justify-content: space-between; align-items: baseline; font-size: 10px; color: var(--muted); }}
  .footer .url {{ font-size: 10px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div>
      <div class="kicker">Tech Stack Detector Ops Pack</div>
      <h1>Two-Scan Tech Stack Confirmation</h1>
      <p class="sub">Offline n8n workflow on 600 synthetic domain scan rows: confirms a newly detected dependency only after two complete high-confidence scans and ignores failed scans.</p>
    </div>
    <div class="top-right"><span class="price">$99 one-time</span><span class="vtag">V2.0 · offline manual trigger</span></div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Workflow · 3 nodes</h2><span>runs without credentials or network access</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Verified sample output · 2 results</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>Domain</div><div>Technology</div><div>event_type</div><div>confirming_scans</div><div>failed_scans_ignored</div></div>
    {output_rows}
  </div>
  <div class="bottom">
    <div class="panel">
      <div class="section-head"><h2>CSV input columns</h2><span>600 synthetic rows</span></div>
      <div class="cols">{columns}</div>
      <div class="note">Columns: domain, technology, timestamp, confidence, scan_status. Failed scans carry empty technology and confidence 0.</div>
    </div>
    <div class="panel">
      <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>plus original archive for reference</span></div>
      <div class="files">{manifest}</div>
      <div class="note">No live web scanner, crawler or vendor integration is included. All domains and scan records are synthetic.</div>
    </div>
  </div>
  <div class="panel rules-panel">
    <div class="section-head"><h2>Rule behavior</h2><span>offline code nodes · no credentials or network calls</span></div>
    <div class="rules-grid">
      <div><div class="rule-title">Ignore failed scans</div><div class="rule-text">Rows where scan_status != complete are excluded from comparisons and counted in failed_scans_ignored.</div></div>
      <div><div class="rule-title">Confidence floor 0.7</div><div class="rule-text">Detections below 0.7 confidence are ignored in both baseline and later scans.</div></div>
      <div><div class="rule-title">Two scans to confirm</div><div class="rule-text">confirmed_added requires the dependency in the last two complete scans after baseline; one scan stays unconfirmed_change.</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Manual trigger · no credentials or network calls · all domains synthetic</span>
    <span class="url mono">benthepythondev.gumroad.com/l/ntqopa</span>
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
        "artworkVersion": "V2 tech_stack_two_scan_confirm 2.0",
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
            "Hotjar",
            "Stripe",
            "unconfirmed_change",
            "confirmed_added",
            "0.7",
            "one-time",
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
