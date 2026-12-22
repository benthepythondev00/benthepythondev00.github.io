#!/usr/bin/env python3
"""Build, verify, and publish the V2 cover and workflow preview for APEC Jobs Ops Pack.

The live V1 factory artwork and Gumroad cover showed the legacy change-review kit (scheduled
cron trigger, live HTTP data pull, auto-synced table rows, verified CSV rows, a 60-day
guarantee and the old `apec-jobs-ops_workflow.json` node names). These two 2000x2000 PNGs show
only the delivered V2 French executive vacancy diff: the three real nodes, the seven CSV
columns, the 6-file V2 manifest and the three verified sample outcomes.

  python3 scripts/build_apec_jobs_ops_pack_cover.py --render
  python3 scripts/build_apec_jobs_ops_pack_cover.py --verify
  python3 scripts/build_apec_jobs_ops_pack_cover.py --check
  python3 scripts/build_apec_jobs_ops_pack_cover.py --publish-factory
  python3 scripts/build_apec_jobs_ops_pack_cover.py --upload --cover-url https://...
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
SLUG = "apec-jobs-ops-pack"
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
HERO_PUBLIC_URL = "https://raw.githubusercontent.com/benthepythondev00/benthepythondev00.github.io/5d01dad98a03fb783d9023633b89e79e9035812e/covers/apec-jobs-ops-pack.png"
PREVIEW_PUBLIC_URL = "https://raw.githubusercontent.com/benthepythondev00/benthepythondev00.github.io/5d01dad98a03fb783d9023633b89e79e9035812e/covers/apec-jobs-ops-pack-preview.png"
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
    ("APEC-101", "FR-Ile-de-France", "CDI", "2026-12-10 to 2026-12-19", "repost", "same job_id, later posted_date"),
    ("APEC-102", "FR-Auvergne-Rhone-Alpes", "CDI", "2026-12-11 to closed", "closed_role", "open before, closed or absent now"),
    ("APEC-103", "FR-Nouvelle-Aquitaine", "CDI", "new 2026-12-19", "new_role", "new open job_id in latest snapshot"),
)

# Copy that must never appear on the refreshed V2 artwork.
FORBIDDEN_ARTWORK_TEXT = (
    "60-day",
    "60 day",
    "guarantee",
    "cron",
    "live http",
    "auto-synced",
    "synced table",
    "verified csv",
    "automation pipeline",
    "daily sync",
    "flag material changes",
    "sample observations",
    "apec-jobs-ops_workflow.json",
    "500-row jobs csv",
    "entity_name",
    "metric_value",
    "captured_at",
    "5 files",
    "5-file",
    "scheduled",
)


def _hero_template() -> str:
    rows = []
    for job_id, region, contract, dates, status, reason in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{job_id}</div>'
            f'<div class="cell">{region}</div>'
            f'<div class="cell mono">{contract}</div>'
            f'<div class="cell mono">{dates}</div>'
            f'<div class="cell result"><span class="status {status}">{status}</span>'
            f'<span class="reason">{reason}</span></div>'
            f'</div>'
        )
    nodes = "".join(
        f'<div class="node"><div class="node-name">{html_lib.escape(name)}</div>'
        f'<div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    )
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    input_head = "".join(f"<div>{name}</div>" for name in V2_CSV_COLUMNS)
    input_rows = "".join(
        '<div class="input-row input-grid">'
        + "".join(f'<div class="mono">{html_lib.escape(str(value))}</div>' for value in (row[name] for name in V2_CSV_COLUMNS))
        + "</div>"
        for row in SAMPLE_INPUT_ROWS
    )
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {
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
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1000px; height: 1000px; overflow: hidden; background: var(--paper); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }
  .canvas { position: relative; width: 1000px; height: 1000px; padding: 36px 44px 24px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(13,20,26,0.045) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(13,20,26,0.045) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--paper); }
  .crop { position: absolute; width: 24px; height: 24px; border-color: var(--ink); opacity: .5; }
  .crop.tl { top: 14px; left: 14px; border-top: 2px solid; border-left: 2px solid; }
  .crop.tr { top: 14px; right: 14px; border-top: 2px solid; border-right: 2px solid; }
  .crop.bl { bottom: 14px; left: 14px; border-bottom: 2px solid; border-left: 2px solid; }
  .crop.br { bottom: 14px; right: 14px; border-bottom: 2px solid; border-right: 2px solid; }
  .mono { font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }
  .topbar { display: flex; align-items: center; justify-content: space-between; }
  .eyebrow { display: flex; align-items: center; gap: 9px; font-size: 12.5px; font-weight: 700; letter-spacing: .01em; color: var(--ink); }
  .mark { width: 11px; height: 11px; background: var(--blue); display: inline-block; }
  .vtag { font-size: 10.5px; font-weight: 700; color: var(--blue); background: var(--blue-soft); border: 1px solid #A9C9EE; padding: 3px 7px; border-radius: 2px; }
  .top-right { display: flex; align-items: center; gap: 12px; }
  .meta-note { font-size: 10.5px; color: var(--muted); }
  .price { background: var(--ink); color: #FFFFFF; font-size: 12px; font-weight: 700; padding: 6px 11px; border-radius: 2px; }
  .hero { display: flex; gap: 24px; align-items: flex-start; margin-top: 15px; }
  .hero-copy { flex: 1; min-width: 0; }
  h1 { font-size: 46px; line-height: .98; letter-spacing: -1.4px; font-weight: 800; color: var(--ink); }
  .sub { margin-top: 10px; font-size: 14px; line-height: 1.4; color: var(--ink-2); max-width: 580px; }
  .sub strong { font-weight: 700; color: var(--ink); }
  .proof { width: 278px; flex-shrink: 0; background: #FFFFFF; border: 1.5px solid var(--ink); padding: 12px 13px 10px; position: relative; }
  .proof::before, .proof::after { content: ''; position: absolute; width: 14px; height: 14px; border-color: var(--blue); }
  .proof::before { top: -1.5px; left: -1.5px; border-top: 3px solid; border-left: 3px solid; }
  .proof::after { bottom: -1.5px; right: -1.5px; border-bottom: 3px solid; border-right: 3px solid; }
  .proof-head { display: flex; justify-content: space-between; align-items: baseline; font-size: 10.5px; font-weight: 700; }
  .proof-head span { font-weight: 400; color: var(--muted); }
  .snaps { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 11px 0 9px; }
  .snap { border: 1.5px solid var(--ink); background: #F8FAFC; padding: 8px 8px 7px; }
  .snap .d { font-size: 9.5px; color: var(--muted); font-weight: 700; }
  .snap .v { font-size: 15px; font-weight: 800; margin-top: 2px; }
  .snap .t { font-size: 8.5px; color: var(--muted); margin-top: 2px; }
  .events { display: flex; gap: 6px; margin-top: 2px; }
  .ev { flex: 1; text-align: center; border: 1px solid var(--line); background: var(--paper-2); font-size: 8.5px; font-weight: 700; padding: 4px 2px; border-radius: 2px; }
  .ev.repost { color: var(--blue); }
  .ev.closed_role { color: var(--red); }
  .ev.new_role { color: var(--green); }
  .proof-foot { display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: var(--muted); margin-top: 8px; }
  .proof-foot b { color: var(--blue); font-size: 10.5px; }
  .table-card { margin-top: 17px; background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 12px 16px 8px; }
  .card-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }
  .card-head h2 { font-size: 14px; font-weight: 800; letter-spacing: -.1px; }
  .card-head span { font-size: 9.5px; color: var(--muted); }
  .grid-row { display: grid; grid-template-columns: 0.85fr 1.55fr .7fr 1.55fr 2.15fr; align-items: center; column-gap: 10px; }
  .thead { border-top: 1px solid var(--ink); border-bottom: 1px solid var(--line); background: var(--paper-2); padding: 6px 8px; font-size: 9.5px; font-weight: 700; color: var(--ink-2); }
  .trow { border-bottom: 1px solid var(--line); padding: 10px 8px; min-height: 57px; }
  .trow:last-child { border-bottom: 0; }
  .cell { font-size: 11.5px; color: var(--ink-2); }
  .cell.strong { font-weight: 700; color: var(--ink); }
  .result { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }
  .status { display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 10.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }
  .status.repost { color: var(--blue); background: var(--blue-soft); border-color: #A9C9EE; }
  .status.closed_role { color: var(--red); background: var(--red-bg); border-color: var(--red-line); }
  .status.new_role { color: var(--green); background: var(--green-bg); border-color: var(--green-line); }
  .reason { font-size: 8.5px; color: var(--muted); }
  .workflow { margin-top: 15px; }
  .section-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 7px; }
  .section-head h2 { font-size: 13px; font-weight: 800; }
  .section-head span { font-size: 9.5px; color: var(--muted); }
  .nodes { display: flex; align-items: stretch; }
  .node { background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 9px 11px; flex: 1; min-width: 0; }
  .node:nth-child(3) { flex: 1.5; }
  .node-name { font-size: 12.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }
  .node-type { font-size: 8.5px; color: var(--muted); margin-top: 4px; }
  .arrow { width: 22px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }
  .arrow::before { content: ''; position: absolute; left: 3px; right: 4px; height: 1.5px; background: var(--blue); }
  .arrow::after { content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--blue); }
  .manifest { margin-top: 14px; }
  .files { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 22px; border-top: 1px solid var(--ink); padding-top: 8px; }
  .file { font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .bottom { display: grid; grid-template-columns: 1.03fr .97fr; gap: 16px; margin-top: 14px; }
  .inputs { background: #FFFFFF; border: 1.5px solid var(--ink); border-radius: 3px; padding: 11px 13px 10px; }
  .cols { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
  .col { font-size: 8.6px; color: var(--blue); background: var(--blue-soft); border: 1px solid #A9C9EE; padding: 3px 6px; border-radius: 2px; white-space: nowrap; }
  .input-grid { display: grid; grid-template-columns: .85fr 1.28fr .55fr .9fr .55fr .9fr .9fr; column-gap: 4px; align-items: center; }
  .input-head { border-top: 1px solid var(--ink); border-bottom: 1px solid var(--line); background: var(--paper-2); padding: 5px 5px; margin-top: 8px; font-size: 7.5px; font-weight: 700; color: var(--ink-2); }
  .input-row { border-bottom: 1px solid var(--line); padding: 5px 5px; font-size: 7.9px; color: var(--ink-2); }
  .input-row:last-child { border-bottom: 0; }
  .rules { background: var(--ink); color: #DCE5EC; border-radius: 3px; padding: 11px 14px 10px; }
  .rules .section-head h2 { color: #FFFFFF; }
  .rules .section-head span { color: #9FB0BE; }
  .rule { display: flex; gap: 7px; align-items: flex-start; padding: 4px 0; border-top: 1px solid #2B3945; }
  .rule.first { border-top: 0; }
  .rule b { width: 82px; flex-shrink: 0; font-size: 8.8px; color: #7FC8FF; }
  .rule span { font-size: 8.8px; line-height: 1.35; color: #DCE5EC; }
  .footer { margin-top: auto; border-top: 1px solid var(--line); padding-top: 9px; display: flex; justify-content: space-between; align-items: baseline; font-size: 9.5px; color: var(--muted); }
  .footer .url { font-size: 9.5px; color: var(--ink); font-weight: 700; }
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div class="eyebrow"><span class="mark"></span><span>French executive vacancy diff workflow</span><span class="vtag">V2.0</span></div>
    <div class="top-right"><span class="meta-note">__ROWS__ synthetic rows · 3-node workflow</span><span class="price">__PRICE__</span></div>
  </div>
  <div class="hero">
    <div class="hero-copy">
      <h1>APEC Jobs<br />Ops Pack</h1>
      <p class="sub">Offline n8n workflow that filters French executive (<code>cadre</code>) roles, flags new and closed roles, and detects reposts from an <strong>unchanged job_id with a later posted_date</strong> across two dated snapshots.</p>
    </div>
    <div class="proof">
      <div class="proof-head">Snapshot diff <span>two dated captures</span></div>
      <div class="snaps">
        <div class="snap"><div class="d">PRIOR SNAPSHOT</div><div class="v mono">2026-12-18</div><div class="t">open roles</div></div>
        <div class="snap"><div class="d">LATEST SNAPSHOT</div><div class="v mono">2026-12-19</div><div class="t">open + closed</div></div>
      </div>
      <div class="events"><span class="ev repost">repost</span><span class="ev closed_role">closed_role</span><span class="ev new_role">new_role</span></div>
      <div class="proof-foot"><span>Sample output</span><b>3 events</b></div>
    </div>
  </div>
  <div class="table-card">
    <div class="card-head"><h2>Sample output</h2><span class="mono">matches expected_output.json on sample rows</span></div>
    <div class="grid-row thead"><div>Job ID</div><div>Region</div><div>Contract</div><div>Posted date</div><div>Event type &amp; rule</div></div>
    __ROWS_HTML__
  </div>
  <div class="workflow">
    <div class="section-head"><h2>Workflow nodes</h2><span>manual trigger · no credentials or network calls</span></div>
    <div class="nodes">__NODES__</div>
  </div>
  <div class="manifest">
    <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>inside V2-apec-jobs-ops-pack.zip</span></div>
    <div class="files">__MANIFEST__</div>
  </div>
  <div class="bottom">
    <div class="inputs">
      <div class="section-head"><h2>Sample CSV columns</h2><span>sample node rows · __SAMPLE_COUNT__ rows</span></div>
      <div class="cols">__COLUMNS__</div>
      <div class="input-grid input-head">__INPUT_HEAD__</div>
      __INPUT_ROWS__
      <div class="note">Sample node rows span 2026-12-18 and 2026-12-19; APEC-999 (DE-Bavaria) and APEC-998 (non_cadre) are excluded.</div>
    </div>
    <div class="rules">
      <div class="section-head"><h2>Verified rules</h2><span>from workflow_v2.json</span></div>
      <div class="rule first"><b>French regions</b><span>Keeps rows in regions beginning FR- or France.</span></div>
      <div class="rule"><b>Executive levels</b><span>cadre, executive, directeur and manager; other levels are excluded.</span></div>
      <div class="rule"><b>New vs repost</b><span>A new open job_id is new_role; the same job_id with a later posted_date is repost.</span></div>
      <div class="rule"><b>Closed roles</b><span>An open job_id missing from the latest snapshot or marked closed is closed_role.</span></div>
    </div>
  </div>
  <div class="footer">
    <span>Offline manual-trigger workflow · all postings synthetic · no live APEC connection</span>
    <span class="url mono">__URL__</span>
  </div>
</div>
</body>
</html>""".replace("__ROWS__", str(DATASET_ROWS)).replace("__PRICE__", PRICE_LABEL).replace(
        "__ROWS_HTML__", "".join(rows)
    ).replace("__NODES__", nodes).replace("__MANIFEST__", manifest).replace(
        "__COLUMNS__", columns
    ).replace("__INPUT_HEAD__", input_head).replace("__INPUT_ROWS__", input_rows).replace(
        "__SAMPLE_COUNT__", str(len(SAMPLE_INPUT_ROWS))
    ).replace("__URL__", LISTING_URL.removeprefix("https://"))


def _preview_template() -> str:
    rows = []
    for job_id, region, contract, dates, status, reason in TRIAGE_ROWS:
        rows.append(
            f'<div class="trow grid-row">'
            f'<div class="cell mono strong">{job_id}</div>'
            f'<div class="cell">{region}</div>'
            f'<div class="cell mono">{contract}</div>'
            f'<div class="cell mono">{dates}</div>'
            f'<div class="cell result"><span class="status {status}">{status}</span>'
            f'<span class="reason">{reason}</span></div>'
            f'</div>'
        )
    nodes = "".join(
        f'<div class="node"><div class="node-name">{html_lib.escape(name)}</div>'
        f'<div class="node-type mono">{kind}</div></div>'
        for name, kind in zip(V2_NODE_NAMES, ("manualTrigger", "code", "code"))
    )
    manifest = "".join(f'<div class="file mono">{name}</div>' for name in V2_MANIFEST_FILES)
    columns = "".join(f'<span class="col mono">{name}</span>' for name in V2_CSV_COLUMNS)
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  :root {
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
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1000px; height: 1000px; overflow: hidden; background: var(--bg); color: var(--ink); font-family: 'Liberation Sans', 'Nimbus Sans', Arial, sans-serif; -webkit-font-smoothing: antialiased; }
  .canvas { position: relative; width: 1000px; height: 1000px; padding: 38px 44px 26px; display: flex; flex-direction: column; background:
    linear-gradient(to right, rgba(120,170,210,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    linear-gradient(to bottom, rgba(120,170,210,0.075) 1px, transparent 1px) 0 0 / 25px 25px,
    var(--bg); }
  .crop { position: absolute; width: 24px; height: 24px; border-color: var(--muted); opacity: .55; }
  .crop.tl { top: 14px; left: 14px; border-top: 2px solid; border-left: 2px solid; }
  .crop.tr { top: 14px; right: 14px; border-top: 2px solid; border-right: 2px solid; }
  .crop.bl { bottom: 14px; left: 14px; border-bottom: 2px solid; border-left: 2px solid; }
  .crop.br { bottom: 14px; right: 14px; border-bottom: 2px solid; border-right: 2px solid; }
  .mono { font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; }
  .topbar { display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; }
  .kicker { font-size: 12.5px; font-weight: 700; color: var(--cyan); letter-spacing: .01em; }
  h1 { font-size: 44px; line-height: 1.02; letter-spacing: -1.3px; font-weight: 800; margin-top: 7px; }
  .sub { margin-top: 9px; font-size: 13.5px; line-height: 1.35; color: var(--ink-2); max-width: 650px; }
  .top-right { display: flex; flex-direction: column; align-items: flex-end; gap: 8px; flex-shrink: 0; }
  .price { background: var(--cyan); color: #06131C; font-size: 12px; font-weight: 800; padding: 6px 11px; border-radius: 2px; }
  .vtag { font-size: 10px; font-weight: 700; color: var(--cyan); border: 1px solid var(--edge-2); padding: 4px 8px; border-radius: 2px; }
  .panel { margin-top: 17px; background: var(--panel); border: 1px solid var(--edge); border-radius: 3px; padding: 14px 17px; }
  .section-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
  .section-head h2 { font-size: 14px; font-weight: 800; color: var(--ink); }
  .section-head span { font-size: 10px; color: var(--muted); }
  .nodes { display: flex; align-items: stretch; }
  .node { background: var(--panel-2); border: 1px solid var(--edge-2); border-radius: 3px; padding: 13px 14px; flex: 1; min-width: 0; }
  .node:nth-child(3) { flex: 1.55; }
  .node-name { font-size: 13.5px; font-weight: 700; color: var(--ink); line-height: 1.15; }
  .node-type { font-size: 9px; color: var(--cyan); margin-top: 6px; }
  .arrow { width: 24px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; position: relative; }
  .arrow::before { content: ''; position: absolute; left: 3px; right: 5px; height: 1.5px; background: var(--cyan); }
  .arrow::after { content: ''; position: absolute; right: 2px; border-top: 4px solid transparent; border-bottom: 4px solid transparent; border-left: 6px solid var(--cyan); }
  .grid-row { display: grid; grid-template-columns: 0.85fr 1.6fr .72fr 1.55fr 2.14fr; align-items: center; column-gap: 9px; }
  .thead { border-top: 1px solid var(--edge-2); border-bottom: 1px solid var(--edge); padding: 7px 8px; font-size: 9.5px; font-weight: 700; color: var(--muted); }
  .trow { border-bottom: 1px solid var(--edge); padding: 11px 8px; min-height: 57px; }
  .trow:last-child { border-bottom: 0; }
  .cell { font-size: 11.5px; color: var(--ink-2); }
  .cell.strong { font-weight: 700; color: var(--ink); }
  .result { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; }
  .status { display: inline-block; font-family: 'Liberation Mono', 'DejaVu Sans Mono', monospace; font-size: 9.5px; font-weight: 700; padding: 2px 6px; border: 1px solid; border-radius: 2px; white-space: nowrap; }
  .status.repost { color: var(--cyan); background: var(--cyan-soft); border-color: var(--edge-2); }
  .status.closed_role { color: var(--red); background: var(--red-bg); border-color: var(--red-line); }
  .status.new_role { color: var(--green); background: var(--green-bg); border-color: var(--green-line); }
  .reason { font-size: 9px; color: var(--muted); white-space: nowrap; }
  .bottom { display: grid; grid-template-columns: 1fr 1.08fr; gap: 16px; margin-top: 17px; }
  .bottom .panel { margin-top: 0; display: flex; flex-direction: column; }
  .cols { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }
  .col { font-size: 9.5px; color: var(--cyan); background: var(--cyan-soft); border: 1px solid var(--edge-2); padding: 4px 7px; border-radius: 2px; white-space: nowrap; }
  .files { display: flex; flex-direction: column; gap: 6px; margin-top: 2px; }
  .file { font-size: 9.2px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .note { margin-top: 11px; font-size: 9.4px; line-height: 1.4; color: var(--muted); }
  .rules-panel { margin-top: 17px; }
  .rules-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; }
  .rule-title { font-size: 11.5px; font-weight: 700; color: var(--ink); margin-bottom: 4px; }
  .rule-text { font-size: 9.5px; line-height: 1.42; color: var(--ink-2); }
  .footer { margin-top: auto; border-top: 1px solid var(--edge); padding-top: 10px; display: flex; justify-content: space-between; align-items: baseline; font-size: 10px; color: var(--muted); }
  .footer .url { font-size: 10px; color: var(--ink); font-weight: 700; }
</style>
</head>
<body>
<div class="canvas">
  <div class="crop tl"></div><div class="crop tr"></div><div class="crop bl"></div><div class="crop br"></div>
  <div class="topbar">
    <div>
      <div class="kicker">APEC Jobs Ops Pack</div>
      <h1>APEC French Executive Vacancy Diff</h1>
      <p class="sub">Offline n8n workflow on __ROWS__ synthetic vacancy snapshots: filters French executive (cadre) roles, reports new and closed roles, and detects reposts from an unchanged job_id with a later posted_date.</p>
    </div>
    <div class="top-right"><span class="price">__PRICE__</span><span class="vtag">V2.0 · offline manual trigger</span></div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Workflow · 3 nodes</h2><span>runs without credentials or network access</span></div>
    <div class="nodes">__NODES__</div>
  </div>
  <div class="panel">
    <div class="section-head"><h2>Verified sample output · 3 results</h2><span class="mono">matches expected_output.json</span></div>
    <div class="grid-row thead"><div>Job ID</div><div>Region</div><div>Contract</div><div>Posted date</div><div>event_type &amp; rule</div></div>
    __ROWS_HTML__
  </div>
  <div class="bottom">
    <div class="panel">
      <div class="section-head"><h2>CSV input columns</h2><span>__ROWS__ synthetic rows</span></div>
      <div class="cols">__COLUMNS__</div>
      <div class="note">Sample node rows: APEC-101 (repost), APEC-102 (closed_role), APEC-103 (new_role); APEC-999 and APEC-998 are excluded.</div>
    </div>
    <div class="panel">
      <div class="section-head"><h2>V2 ZIP manifest · 6 files</h2><span>plus original archive for reference</span></div>
      <div class="files">__MANIFEST__</div>
      <div class="note">No live APEC scraper, job-board connector, or vendor data feed is included. All job IDs and postings are synthetic.</div>
    </div>
  </div>
  <div class="panel rules-panel">
    <div class="section-head"><h2>Rule behavior</h2><span>offline code nodes · no credentials or network calls</span></div>
    <div class="rules-grid">
      <div><div class="rule-title">French cadre roles</div><div class="rule-text">Keeps FR-* and France regions and executive levels cadre, executive, directeur and manager only.</div></div>
      <div><div class="rule-title">Reposts vs new roles</div><div class="rule-text">Same job_id with a later posted_date becomes repost; a new open job_id becomes new_role.</div></div>
      <div><div class="rule-title">Closed roles</div><div class="rule-text">An open job_id absent from the latest snapshot or marked closed becomes closed_role.</div></div>
    </div>
  </div>
  <div class="footer">
    <span>Manual trigger · no credentials or network calls · all postings synthetic</span>
    <span class="url mono">__URL__</span>
  </div>
</div>
</body>
</html>""".replace("__ROWS__", str(DATASET_ROWS)).replace("__PRICE__", PRICE_LABEL).replace(
        "__ROWS_HTML__", "".join(rows)
    ).replace("__NODES__", nodes).replace("__MANIFEST__", manifest).replace(
        "__COLUMNS__", columns
    ).replace("__URL__", LISTING_URL.removeprefix("https://"))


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
        "artworkVersion": "V2 apec_french_executive_jobs 2.0",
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
        text = html_lib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_text)).strip())
        lowered = text.lower()
        for needle in (
            PRODUCT_TITLE,
            "repost",
            "closed_role",
            "new_role",
            "unchanged job_id",
            "posted_date",
            "APEC-999",
            "APEC-998",
            "APEC-103",
            "FR-",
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
