#!/usr/bin/env python3
"""Build, verify, and publish the V2 cover and workflow preview for Snapchat Stories Ops Pack.

The old factory artwork showed the V1 change-review kit (Scheduled cron trigger, Live HTTP data
pull, Auto-synced table rows, 400 verified CSV rows, a 60-day guarantee and legacy V1 labels).
These two 2000x2000 PNGs show only the delivered V2 story lifecycle workflow: the three real
nodes, the five CSV columns, the six-file V2 manifest and the two verified sample outcomes.

  python3 scripts/build_snapchat_stories_ops_pack_cover.py --render
  python3 scripts/build_snapchat_stories_ops_pack_cover.py --verify
  python3 scripts/build_snapchat_stories_ops_pack_cover.py --check
  python3 scripts/build_snapchat_stories_ops_pack_cover.py --upload --cover-url https://...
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
SLUG = "snapchat-stories-ops-pack"
PRODUCT_TITLE = "Snapchat Stories Ops Pack"
HERO_PATH = ROOT / "covers" / f"{SLUG}.png"
PREVIEW_PATH = ROOT / "covers" / f"{SLUG}-preview.png"
MANIFEST_PATH = ROOT / "data" / "gumroad-covers" / f"{SLUG}.json"
CONFIG_PATH = ROOT / "config" / f"{SLUG}.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "Y1EzKiWpCCnkh59mIC9qtg=="
LISTING_URL = "https://benthepythondev.gumroad.com/l/plwkgl"
HERO_PUBLIC_URL = f"https://benthepythondev00.github.io/covers/{SLUG}.png"
PREVIEW_PUBLIC_URL = f"https://benthepythondev00.github.io/covers/{SLUG}-preview.png"
COVER_SIZE = 2000
DHASH_MIN_DISTANCE = 10
PRICE_LABEL = "$59 one-time"
DATASET_ROWS = 400
SAMPLE_ROWS = 3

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

V2_NODE_NAMES = ("Run example", "Sample story reads", "Separate new vs expired stories safely")
V2_CSV_COLUMNS = ("story_id", "timestamp", "visibility", "expiry", "read_status")
V2_MANIFEST_FILES = (
    "PLAYBOOK.md",
    "NOTION_TEMPLATE.md",
    f"{SLUG}_workflow_v2.json",
    f"{SLUG}_sample_400.csv",
    f"{SLUG}_expected_output.json",
    f"{SLUG}_calculator.csv",
)
SAMPLE_INPUT_ROWS = (
    ("ST-01", "2026-12-18T10:00:00Z", "public", "2026-12-19T08:00:00Z", "ok"),
    ("", "2026-12-19T09:00:00Z", "public", "", "failed"),
    ("ST-02", "2026-12-19T10:00:00Z", "public", "2026-12-20T10:00:00Z", "ok"),
)
SAMPLE_OUTPUT_ROWS = (
    ("ST-01", "expired_story", "Expired story", "public", "2026-12-19T08:00:00Z", "1"),
    ("ST-02", "new_story", "New story", "public", "2026-12-20T10:00:00Z", "1"),
)

# Copy that must never appear on the refreshed V2 artwork.
FORBIDDEN_ARTWORK_TEXT = (
    "60-day",
    "60 day",
    "guarantee",
    "automation pipeline",
    "scheduled",
    "cron",
    "live http",
    "auto-synced",
    "verified csv rows",
    "ready-to-deploy",
    "daily sync",
    "flag material changes",
    "sample observations",
    "snapchat_workflow.json",
    "n8n social sync",
    "research roi sheet",
    "scraper",
    "scraping connector",
)


def _nodes_html() -> str:
    cards = [
        f'<div class="node"><div class="node-name">{name}</div><div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    ]
    return '<div class="arrow"></div>'.join(cards)


def _output_rows(label_style: bool = True) -> str:
    rows = []
    for story_id, event_key, label, visibility, expiry, failed in SAMPLE_OUTPUT_ROWS:
        if label_style:
            rows.append(
                '<div class="trow grid-row">'
                f'<div class="cell mono strong">{story_id}</div>'
                f'<div class="cell"><span class="status {event_key}">{label}</span>'
                f'<span class="event-key mono">event_type: {event_key}</span></div>'
                f'<div class="cell">{visibility}</div>'
                f'<div class="cell mono">{expiry}</div>'
                f'<div class="cell mono">{failed}</div>'
                '</div>'
            )
        else:
            rows.append(
                '<div class="trow grid-row">'
                f'<div class="cell mono strong">{story_id}</div>'
                f'<div class="cell"><span class="status {event_key}">{label}</span>'
                f'<span class="event-key mono">event_type: {event_key}</span></div>'
                f'<div class="cell">{visibility}</div>'
                f'<div class="cell mono">{expiry}</div>'
                f'<div class="cell mono">{failed}</div>'
                '</div>'
            )
    return "".join(rows)


def _hero_html() -> str:
    output_rows = _output_rows()
    nodes = _nodes_html()
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    input_head = "".join(f"<div>{name}</div>" for name in V2_CSV_COLUMNS)
    input_rows = "".join(
        '<div class="input-row input-grid">'
        + "".join(f'<div class="mono">{html_lib.escape(str(value))}</div>' for value in row)
        + "</div>"
        for row in SAMPLE_INPUT_ROWS
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {{
    --paper: #FFFFFF;
    --paper-2: #F4F1E4;
    --ink: #15140F;
    --ink-2: #3B382D;
    --muted: #6E6A58;
    --line: #DCD6BC;
    --sun: #F7DC1B;
    --sun-soft: #FBF3B8;
    --red: #A62D1E;
    --red-bg: #FCE9E4;
    --green: #0C5E43;
    --green-bg: #E4F1EA;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--paper); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 36px 42px 22px; display: flex; flex-direction: column; background: var(--paper); }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; }}
  .top-left {{ display: flex; align-items: center; gap: 8px; }}
  .price {{ background: var(--ink); color: var(--paper); font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }}
  .vtag {{ font-size: 10.5px; font-weight: 700; color: var(--ink); background: var(--sun); padding: 4px 9px; border-radius: 2px; }}
  .meta-note {{ font-size: 10.5px; color: var(--muted); }}
  .hero {{ display: flex; gap: 26px; align-items: flex-start; margin-top: 16px; }}
  .hero-copy {{ flex: 1; min-width: 0; }}
  h1 {{ font-size: 50px; line-height: .98; letter-spacing: -1.6px; font-weight: 800; color: var(--ink); }}
  .sub {{ margin-top: 12px; font-size: 13.6px; line-height: 1.42; color: var(--ink-2); max-width: 585px; }}
  .sub strong {{ font-weight: 700; color: var(--ink); }}
  .proof {{ width: 286px; flex-shrink: 0; background: var(--paper-2); border-top: 6px solid var(--sun); padding: 12px 13px 11px; }}
  .proof-head {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 10.5px; font-weight: 800; color: var(--ink); }}
  .proof-head span {{ font-weight: 400; color: var(--muted); }}
  .proof-line {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 6px 0; border-top: 1px solid var(--line); font-size: 9.4px; color: var(--ink-2); }}
  .proof-line:first-of-type {{ border-top: 0; margin-top: 4px; }}
  .proof-line b {{ color: var(--ink); font-weight: 700; }}
  .pill {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 8.2px; font-weight: 700; padding: 2px 5px; border-radius: 2px; white-space: nowrap; }}
  .pill.ok {{ color: var(--green); background: var(--green-bg); }}
  .pill.bad {{ color: var(--red); background: var(--red-bg); }}
  .proof-foot {{ display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--line); margin-top: 4px; padding-top: 7px; font-size: 9.4px; color: var(--muted); }}
  .proof-foot b {{ color: var(--ink); }}
  .table-card {{ margin-top: 14px; background: var(--paper); border: 1.5px solid var(--ink); border-radius: 3px; padding: 11px 15px 7px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }}
  .section-head h2 {{ font-size: 13.5px; font-weight: 800; color: var(--ink); }}
  .section-head span {{ font-size: 9.5px; color: var(--muted); }}
  .grid-row {{ display: grid; grid-template-columns: .8fr 2.1fr .7fr 1.55fr 1fr; align-items: center; column-gap: 10px; }}
  .thead {{ background: var(--paper-2); padding: 6px 8px; font-size: 9.3px; font-weight: 700; color: var(--ink-2); }}
  .trow {{ border-top: 1px solid var(--line); padding: 8px 8px; min-height: 52px; }}
  .cell {{ font-size: 11.4px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 800; color: var(--ink); }}
  .status {{ display: inline-block; font-size: 9.8px; font-weight: 800; padding: 2px 7px; border-radius: 2px; white-space: nowrap; margin-right: 5px; }}
  .status.expired_story {{ color: var(--red); background: var(--red-bg); }}
  .status.new_story {{ color: var(--green); background: var(--green-bg); }}
  .event-key {{ font-size: 8.2px; color: var(--muted); white-space: nowrap; }}
  .workflow {{ margin-top: 13px; }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: var(--paper-2); border-left: 4px solid var(--sun); padding: 9px 11px; flex: 1; min-width: 0; }}
  .node:nth-child(3) {{ flex: 1.7; }}
  .node-name {{ font-size: 12.3px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 8.5px; color: var(--muted); margin-top: 4px; }}
  .arrow {{ width: 24px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 4px; right: 5px; height: 2px; background: var(--ink); }}
  .arrow::after {{ content: ''; position: absolute; right: 3px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--ink); }}
  .manifest {{ margin-top: 12px; }}
  .files {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px 22px; padding-top: 2px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .bottom {{ display: grid; grid-template-columns: 1.04fr .96fr; gap: 16px; margin-top: 12px; }}
  .inputs {{ background: var(--paper-2); padding: 10px 12px 9px; }}
  .input-grid {{ display: grid; grid-template-columns: .78fr 1.55fr .65fr 1.55fr .65fr; column-gap: 6px; align-items: center; }}
  .input-head {{ background: var(--paper); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding: 5px 5px; margin-top: 7px; font-size: 8.2px; font-weight: 700; color: var(--ink-2); }}
  .input-row {{ border-bottom: 1px solid var(--line); padding: 5px 5px; font-size: 8.3px; color: var(--ink-2); }}
  .input-row:last-child {{ border-bottom: 0; }}
  .note {{ margin-top: 6px; font-size: 8.8px; line-height: 1.35; color: var(--muted); }}
  .rules {{ background: var(--ink); color: var(--paper-2); padding: 10px 13px 9px; }}
  .rules .section-head h2 {{ color: var(--paper); }}
  .rules .section-head span {{ color: #BDB7A0; }}
  .rule {{ display: flex; gap: 7px; align-items: flex-start; padding: 5px 0; border-top: 1px solid #35332A; }}
  .rule.first {{ border-top: 0; padding-top: 0; }}
  .rule b {{ width: 84px; flex-shrink: 0; font-size: 8.8px; color: var(--sun); }}
  .rule span {{ font-size: 8.8px; line-height: 1.36; color: var(--paper-2); }}
  .footer {{ margin-top: auto; padding-top: 8px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.4px; color: var(--muted); }}
  .footer .url {{ font-size: 9.4px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="topbar">
    <div class="top-left"><span class="price">{PRICE_LABEL}</span><span class="vtag">V2 domain release</span></div>
    <div class="meta-note">{DATASET_ROWS} synthetic rows, 3-node workflow</div>
  </div>
  <div class="hero">
    <div class="hero-copy">
      <h1>Snapchat Stories<br />Ops Pack</h1>
      <p class="sub">Offline n8n story lifecycle diff on {DATASET_ROWS} synthetic rows: separates new stories from stories past recorded expiry while ensuring a <strong>failed read never marks stories expired</strong>.</p>
    </div>
    <div class="proof">
      <div class="proof-head">Story lifecycle diff <span>two ok reads</span></div>
      <div class="proof-line"><span>2026-12-18 10:00Z</span><b class="mono">ST-01 ok</b><span class="pill ok">ok</span></div>
      <div class="proof-line"><span>2026-12-19 09:00Z</span><b class="mono">read failed</b><span class="pill bad">ignored</span></div>
      <div class="proof-line"><span>2026-12-19 10:00Z</span><b class="mono">ST-02 ok</b><span class="pill ok">ok</span></div>
      <div class="proof-foot"><span>Sample output</span><b>2 events</b></div>
    </div>
  </div>
  <div class="table-card">
    <div class="section-head"><h2>Verified sample output</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>story_id</div><div>Event and rule</div><div>visibility</div><div>expiry</div><div>failed_reads_ignored</div></div>
    {output_rows}
  </div>
  <div class="workflow">
    <div class="section-head"><h2>Workflow nodes</h2><span>manual trigger, no credentials or network calls</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="manifest">
    <div class="section-head"><h2>V2 ZIP manifest, 6 files</h2><span>inside V2-{SLUG}.zip</span></div>
    <div class="files">{manifest}</div>
  </div>
  <div class="bottom">
    <div class="inputs">
      <div class="section-head"><h2>Sample CSV input rows</h2><span>{DATASET_ROWS} synthetic rows</span></div>
      <div class="input-grid input-head">{input_head}</div>
      {input_rows}
      <div class="note">The failed read has an empty story_id and read_status=failed; it is ignored and counted in failed_reads_ignored.</div>
    </div>
    <div class="rules">
      <div class="section-head"><h2>Verified rules</h2><span>from workflow_v2.json</span></div>
      <div class="rule first"><b>Failed reads</b><span>Ignores rows where read_status != ok and preserves state if the latest read failed (read_failed_state_preserved).</span></div>
      <div class="rule"><b>Expired stories</b><span>Classifies a prior story absent from the current ok read as expired_story only when expiry &lt;= current timestamp.</span></div>
      <div class="rule"><b>New stories</b><span>A story absent from the prior ok read with expiry &gt; current timestamp becomes new_story.</span></div>
    </div>
  </div>
  <div class="footer">
    <span>Offline manual-trigger workflow. All story IDs and timestamps are synthetic. No live feed or credentials.</span>
    <span class="url mono">{LISTING_URL.removeprefix("https://")}</span>
  </div>
</div>
</body>
</html>"""


def _preview_html() -> str:
    output_rows = _output_rows()
    nodes = _nodes_html()
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {{
    --bg: #14130F;
    --panel: #1D1B14;
    --panel-2: #29261B;
    --ink: #FBF9EF;
    --ink-2: #D9D4BE;
    --muted: #A49E86;
    --sun: #F7DC1B;
    --sun-soft: #40380C;
    --red: #FF9383;
    --red-bg: #43201A;
    --green: #6EDBAA;
    --green-bg: #12382A;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 1000px; height: 1000px; overflow: hidden; background: var(--bg); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }}
  .canvas {{ position: relative; width: 1000px; height: 1000px; padding: 38px 44px 26px; display: flex; flex-direction: column; background: var(--bg); }}
  .mono {{ font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; }}
  .top-left {{ display: flex; align-items: center; gap: 8px; }}
  .price {{ background: var(--sun); color: #1A1704; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }}
  .vtag {{ font-size: 10px; font-weight: 700; color: var(--sun); background: var(--sun-soft); padding: 4px 8px; border-radius: 2px; }}
  .meta-note {{ font-size: 10.5px; color: var(--muted); }}
  .h1 {{ font-size: 47px; line-height: 1.0; letter-spacing: -1.3px; font-weight: 800; margin-top: 16px; }}
  .sub {{ margin-top: 10px; font-size: 13.4px; line-height: 1.4; color: var(--ink-2); max-width: 720px; }}
  .panel {{ margin-top: 16px; background: var(--panel); padding: 13px 16px; border-radius: 2px; }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 9px; }}
  .section-head h2 {{ font-size: 14px; font-weight: 800; color: var(--ink); }}
  .section-head span {{ font-size: 10px; color: var(--muted); }}
  .nodes {{ display: flex; align-items: stretch; }}
  .node {{ background: var(--panel-2); padding: 12px 13px; flex: 1; min-width: 0; border-left: 3px solid var(--sun); }}
  .node:nth-child(3) {{ flex: 1.55; }}
  .node-name {{ font-size: 13px; font-weight: 700; color: var(--ink); line-height: 1.15; }}
  .node-type {{ font-size: 9px; color: var(--sun); margin-top: 6px; }}
  .arrow {{ width: 26px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }}
  .arrow::before {{ content: ''; position: absolute; left: 4px; right: 5px; height: 2px; background: var(--sun); }}
  .arrow::after {{ content: ''; position: absolute; right: 3px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--sun); }}
  .grid-row {{ display: grid; grid-template-columns: .8fr 2.1fr .7fr 1.55fr 1fr; align-items: center; column-gap: 9px; }}
  .thead {{ background: var(--panel-2); padding: 7px 8px; font-size: 9.5px; font-weight: 700; color: var(--muted); }}
  .trow {{ border-bottom: 1px solid #35321F; padding: 10px 8px; min-height: 56px; }}
  .trow:last-child {{ border-bottom: 0; }}
  .cell {{ font-size: 11.4px; color: var(--ink-2); }}
  .cell.strong {{ font-weight: 800; color: var(--ink); }}
  .status {{ display: inline-block; font-size: 9.4px; font-weight: 800; padding: 2px 7px; border-radius: 2px; white-space: nowrap; margin-right: 5px; }}
  .status.expired_story {{ color: var(--red); background: var(--red-bg); }}
  .status.new_story {{ color: var(--green); background: var(--green-bg); }}
  .event-key {{ font-size: 8px; color: var(--muted); white-space: nowrap; }}
  .bottom {{ display: grid; grid-template-columns: 1fr 1.06fr; gap: 16px; margin-top: 16px; }}
  .bottom .panel {{ margin-top: 0; display: flex; flex-direction: column; }}
  .cols {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }}
  .col {{ font-size: 9.5px; color: var(--sun); background: var(--sun-soft); padding: 4px 7px; border-radius: 2px; white-space: nowrap; }}
  .files {{ display: flex; flex-direction: column; gap: 6px; margin-top: 2px; }}
  .file {{ font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .note {{ margin-top: 10px; font-size: 9.4px; line-height: 1.4; color: var(--muted); }}
  .rules-panel {{ margin-top: 16px; }}
  .rules-grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; }}
  .rule-title {{ font-size: 11.5px; font-weight: 700; color: var(--ink); margin-bottom: 4px; }}
  .rule-text {{ font-size: 9.5px; line-height: 1.42; color: var(--ink-2); }}
  .footer {{ margin-top: auto; padding-top: 10px; display: flex; justify-content: space-between; align-items: baseline; font-size: 10px; color: var(--muted); }}
  .footer .url {{ font-size: 10px; color: var(--ink); font-weight: 700; }}
</style>
</head>
<body>
<div class="canvas">
  <div class="topbar">
    <div class="top-left"><span class="price">{PRICE_LABEL}</span><span class="vtag">V2.0 offline manual trigger</span></div>
    <span class="meta-note">{DATASET_ROWS} synthetic rows, 3-node workflow</span>
  </div>
  <div class="h1">Snapchat Stories Ops Pack</div>
  <p class="sub">Story lifecycle diff workflow on {DATASET_ROWS} synthetic rows: classifies prior stories absent from the current ok read as expired_story when expiry is due, reports new_story entries, and ignores failed reads.</p>
  <div class="panel">
    <div class="section-head"><h2>Workflow, 3 nodes</h2><span>Runs without credentials or network access</span></div>
    <div class="nodes">{nodes}</div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Verified sample output, 2 results</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>story_id</div><div>Event and rule</div><div>visibility</div><div>expiry</div><div>failed_reads_ignored</div></div>
    {output_rows}
  </div>
  <div class="bottom">
    <div class="panel">
      <div class="section-head"><h2>CSV input columns</h2><span>{DATASET_ROWS} synthetic rows</span></div>
      <div class="cols">{columns}</div>
      <div class="note">Sample rows: ST-01 expires 2026-12-19T08:00:00Z, a failed read on 2026-12-19T09:00:00Z is ignored, and ST-02 is new on 2026-12-19T10:00:00Z.</div>
    </div>
    <div class="panel">
      <div class="section-head"><h2>V2 ZIP manifest, 6 files</h2><span>Plus original archive for reference</span></div>
      <div class="files">{manifest}</div>
      <div class="note">No account access connector or live feed is included. All story IDs and timestamps are synthetic.</div>
    </div>
  </div>
  <div class="panel rules-panel">
    <div class="section-head"><h2>Rule behavior</h2><span>Offline code nodes, no credentials or network calls</span></div>
    <div class="rules-grid">
      <div><div class="rule-title">Failed reads ignored</div><div class="rule-text">Rows where read_status != ok are excluded and counted in failed_reads_ignored; a failed latest read returns read_failed_state_preserved.</div></div>
      <div><div class="rule-title">Expired vs new</div><div class="rule-text">A prior story absent from the current ok read is expired_story only when expiry &lt;= current timestamp; a newly present unexpired story is new_story.</div></div>
      <div><div class="rule-title">Offline sample</div><div class="rule-text">Manual trigger workflow over {DATASET_ROWS} synthetic rows with five CSV columns and two verified sample outputs.</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Manual trigger, no credentials or network calls. All story IDs and timestamps are synthetic.</span>
    <span class="url mono">{LISTING_URL.removeprefix("https://")}</span>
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
    tmp_base = Path(tempfile.gettempdir())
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
        "artworkVersion": "V2 snapchat_stories_lifecycle 2.0",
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
    used = set()
    for match in re.finditer(r'class="([^"]+)"', html_text):
        used.update(match.group(1).split())
    style = re.search(r"<style>(.*?)</style>", html_text, re.S)
    css = style.group(1) if style else ""
    defined = set(re.findall(r"\.([a-zA-Z][a-zA-Z0-9_-]*)", css))
    missing = sorted(cls for cls in used if cls not in defined)
    return used, defined, missing


def _truth_problems() -> list[str]:
    problems: list[str] = []
    for label, html_text in (("hero", render_hero_html()), ("preview", render_preview_html())):
        text = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text))).strip()
        lowered = text.lower()
        for needle in (
            PRODUCT_TITLE,
            "ST-01",
            "ST-02",
            "expired_story",
            "new_story",
            "Expired story",
            "New story",
            "read_failed_state_preserved",
            "failed_reads_ignored",
            "public",
            "2026-12-19T08:00:00Z",
            "2026-12-20T10:00:00Z",
            "read_status",
            "one-time",
            *V2_NODE_NAMES,
            *V2_CSV_COLUMNS,
            *V2_MANIFEST_FILES,
            "6 files",
            "400 synthetic rows",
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
        if not used:
            problems.append(f"{label} artwork has no classes")
        if missing:
            problems.append(f"{label} artwork uses classes without CSS rules: {missing}")
        if len(re.findall(r'class="arrow"', html_text)) != 2:
            problems.append(f"{label} artwork does not join its three workflow nodes with two arrows")
        if "\u00b7" in text:
            problems.append(f"{label} artwork uses middle-dot meta chrome")
        if "linear-gradient" in html_text or 'class="crop' in html_text:
            problems.append(f"{label} artwork uses graph-paper or crop-mark chrome")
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
    ap.add_argument("--check", action="store_true", help="Verify the live cover URLs serve the committed artwork")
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
