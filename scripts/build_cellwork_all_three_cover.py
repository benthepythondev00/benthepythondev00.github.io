#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for Cellwork Complete 3-Suite Collection.

Product: Cellwork — Complete Cellwork 3-Suite Collection (Excel + Google Sheets + PDF)
Gumroad ID: O9DywgJVvQH1q8aaanp02A==
Live URL:   https://benthepythondev.gumroad.com/l/cellwork-all-three-suite

Commands:
  python3 scripts/build_cellwork_all_three_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_cellwork_all_three_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_cellwork_all_three_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_cellwork_all_three_cover.py --upload --cover-url https://...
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

REPO_ROOT = Path(__file__).resolve().parent.parent
COVER_PATH = REPO_ROOT / "covers" / "cellwork-all-three-suite.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "cellwork-all-three-suite.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "O9DywgJVvQH1q8aaanp02A=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
PRODUCT_TITLE = "Cellwork — Complete Cellwork 3-Suite Collection (Excel + Google Sheets + PDF)"
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/cellwork-all-three-suite.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Offline snapshot of all known covers across factory_cover_registry, books_cover_registry,
# and sibling repo covers so CI / unit tests strictly enforce dHash distance > 10 even without engine DB access.
KNOWN_REGISTRY_DHASHES: dict[str, str] = {
    "saas-airbnb-search-saas": "5181353704313168",
    "saas-aliexpress-product-saas": "5189343701313128",
    "saas-amazon-bestsellers-saas": "5181343701333138",
    "bundle-agency-client-reporting-pack-hero": "3d31001113714575",
    "bundle-b2b-lead-enrichment-ops-pack-hero": "494994d7d1912121",
    "bundle-ecom-catalog-pricing-pack-hero": "1ca2e6d2da0cd692",
    "bundle-proptech-deal-ops-pack-hero": "3d11003191317169",
    "bundle-proptech-deal-ops-pack-preview": "c2c8d191b9255151",
    "bundle-ecom-catalog-pricing-pack-preview": "535500415911786e",
    "bundle-b2b-lead-enrichment-ops-pack-preview": "8cc4843632a6a6a6",
    "bundle-agency-client-reporting-pack-preview": "58595859595a595b",
    "large-print-maze-books-for-seniors-8-5x1": "d4ea26d4b4ca9a29",
    "senior-book-1-easy-gumroad": "3b49612317192b4d",
    "large-print-maze-books-for-seniors-8-5x1--senior-book": "3b49612317192b4d",
    "large-print-maze-books-for-seniors-8-5x1--senior-medium": "1b1b195d35532bcc",
    "bold-easy-large-print-vector-mandala-col": "8ee0f0cce071c4c4",
    "gumroad:D68dp6QdXhRmq6cTPsKCIQ==": "9272721292a2d273",
    "gumroad:eBZ100VgyVHTjkLcBioP_w==": "533292d2d2525313",
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the Cellwork Complete 3-Suite Collection cover."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<style>
  :root {
    --paper: #FAFBF9;
    --paper-tint: #F1F4F1;
    --paper-rule: #D9E0DC;
    --ink: #101D26;
    --ink-soft: #43535E;
    --ink-faint: #677681;
    --brass: #9A6612;
    --brass-bright: #DFAC4D;
    --stage: #14222D;
    --stage-deep: #0E1922;
    --stage-rule: #233847;
    --sheet-bg: #FFFFFF;
    --sheet-alt: #F7F9F8;
    --sheet-rule: #E2E7E4;
    --claret: #6B2D3D;
    --claret-tint: #F6ECEF;
    --spruce: #1B4D3E;
    --spruce-tint: #E6F2EC;
    --steel: #254866;
    --steel-tint: #E9F0F6;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }

  html, body {
    width: 1280px;
    height: 720px;
    overflow: hidden;
    background: var(--stage);
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
  }

  .canvas {
    width: 1280px;
    height: 720px;
    display: flex;
    flex-direction: column;
  }

  /* Top bright archival masthead (light-top polarity for strong visual & dHash distinction) */
  .masthead {
    height: 214px;
    background: var(--paper);
    padding: 26px 44px 22px 44px;
    display: grid;
    grid-template-columns: 736px 456px;
    align-items: center;
    gap: 0;
    border-bottom: 2px solid var(--brass-bright);
  }

  .mast-left {
    padding-right: 36px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .brand-row {
    display: flex;
    align-items: center;
    gap: 11px;
  }

  .brand-mark {
    width: 24px;
    height: 24px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3px;
  }

  .brand-mark span {
    background: var(--ink);
    border-radius: 2px;
  }

  .brand-mark span.gold {
    background: var(--brass);
  }

  .brand-name {
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink);
  }

  .brand-sep {
    width: 1px;
    height: 15px;
    background: var(--paper-rule);
    margin: 0 2px;
  }

  .brand-formats {
    font-size: 14px;
    font-weight: 600;
    color: var(--ink-soft);
  }

  h1 {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 47px;
    line-height: 1.03;
    letter-spacing: -0.03em;
    font-weight: 700;
    color: var(--ink);
  }

  .lead {
    font-size: 16.5px;
    line-height: 1.42;
    color: var(--ink-soft);
    max-width: 685px;
  }

  /* Right collection ledger spec matrix */
  .spec-matrix {
    display: grid;
    grid-template-columns: 1fr 1fr;
    border-left: 1px solid var(--paper-rule);
    padding-left: 30px;
    row-gap: 18px;
    column-gap: 24px;
  }

  .spec-cell {
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .spec-val {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 32px;
    line-height: 1.0;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  .spec-val.price {
    color: var(--brass);
  }

  .spec-sub {
    font-size: 12.5px;
    line-height: 1.32;
    color: var(--ink-soft);
    font-weight: 500;
  }

  /* Deep slate exhibition stage housing the 3 real workbook artifacts */
  .stage {
    flex: 1;
    background: var(--stage);
    padding: 16px 34px 0 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }

  .triptych {
    display: grid;
    grid-template-columns: 374px 432px 374px;
    gap: 16px;
    align-items: end;
    height: 448px;
  }

  .workbook {
    background: var(--sheet-bg);
    border-radius: 8px 8px 0 0;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    box-shadow: 0 18px 36px rgba(6, 12, 18, 0.36);
  }

  .workbook.side {
    height: 422px;
  }

  .workbook.center {
    height: 444px;
  }

  .wb-bar {
    padding: 12px 15px;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }

  .wb-bar.claret { background: var(--claret); }
  .wb-bar.spruce { background: var(--spruce); }
  .wb-bar.steel  { background: var(--steel); }

  .wb-title-wrap {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .wb-name {
    font-size: 14.5px;
    font-weight: 700;
    letter-spacing: -0.015em;
    color: #FFFFFF;
  }

  .wb-file {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10.5px;
    color: rgba(255, 255, 255, 0.78);
  }

  .wb-count {
    font-size: 11.5px;
    font-weight: 700;
    color: #FFFFFF;
    background: rgba(255, 255, 255, 0.16);
    padding: 4px 8px;
    border-radius: 3px;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
  }

  /* Formula bar for authentic spreadsheet look */
  .formula-bar {
    background: var(--sheet-alt);
    border-bottom: 1px solid var(--sheet-rule);
    padding: 7px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    color: var(--ink-soft);
  }

  .cell-ref {
    background: #FFFFFF;
    border: 1px solid var(--sheet-rule);
    border-radius: 3px;
    padding: 2px 6px;
    font-weight: 600;
    color: var(--ink);
  }

  .fx-glyph {
    font-style: italic;
    font-family: Georgia, serif;
    font-weight: 700;
    font-size: 12.5px;
    color: var(--spruce);
  }

  .wb-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 11px 14px 10px 14px;
  }

  /* KPI strips inside workbooks */
  .kpi-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    background: var(--sheet-alt);
    border: 1px solid var(--sheet-rule);
    border-radius: 5px;
    overflow: hidden;
    margin-bottom: 9px;
  }

  .kpi-item {
    padding: 7px 10px;
    border-right: 1px solid var(--sheet-rule);
  }

  .kpi-item:last-child {
    border-right: none;
  }

  .kpi-lbl {
    font-size: 10px;
    font-weight: 600;
    color: var(--ink-faint);
    margin-bottom: 2px;
  }

  .kpi-num {
    font-size: 15px;
    font-weight: 700;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
  }

  .kpi-num.green { color: var(--spruce); }
  .kpi-num.claret { color: var(--claret); }
  .kpi-num.steel { color: var(--steel); }

  /* Crisp spreadsheet tables */
  table.ledger {
    width: 100%;
    border-collapse: collapse;
    font-size: 11.5px;
  }

  table.ledger th {
    text-align: left;
    font-size: 10px;
    font-weight: 700;
    color: var(--ink-faint);
    padding: 5px 6px;
    border-bottom: 1px solid var(--sheet-rule);
    background: var(--sheet-alt);
  }

  table.ledger td {
    padding: 5.5px 6px;
    border-bottom: 1px solid #EDF1EE;
    color: var(--ink);
    vertical-align: middle;
  }

  table.ledger th.num,
  table.ledger td.num {
    text-align: right;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-variant-numeric: tabular-nums;
  }

  table.ledger tr.total td {
    background: var(--sheet-alt);
    border-top: 1px solid var(--paper-rule);
    border-bottom: none;
    font-weight: 700;
    padding-top: 7px;
    padding-bottom: 7px;
  }

  .tag-ok {
    display: inline-block;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 10px;
    font-weight: 700;
    background: var(--spruce-tint);
    color: var(--spruce);
  }

  .tag-warm {
    display: inline-block;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 10px;
    font-weight: 700;
    background: var(--claret-tint);
    color: var(--claret);
  }

  .tag-steel {
    display: inline-block;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 10px;
    font-weight: 700;
    background: var(--steel-tint);
    color: var(--steel);
  }

  /* Visual bars & mini payoff chart inside side workbooks */
  .alloc-block {
    margin-top: 8px;
    background: var(--sheet-alt);
    border: 1px solid var(--sheet-rule);
    border-radius: 5px;
    padding: 9px 10px;
  }

  .alloc-head {
    display: flex;
    justify-content: space-between;
    font-size: 10.5px;
    font-weight: 600;
    color: var(--ink-soft);
    margin-bottom: 6px;
  }

  .bar-track {
    height: 10px;
    background: #E4EAE6;
    border-radius: 3px;
    overflow: hidden;
    display: flex;
  }

  .bar-seg-1 { width: 64.5%; background: var(--claret); }
  .bar-seg-2 { width: 15.5%; background: #A45467; }
  .bar-seg-3 { width: 13.2%; background: var(--brass-bright); }

  .alloc-foot {
    display: flex;
    justify-content: space-between;
    font-size: 10px;
    color: var(--ink-faint);
    margin-top: 6px;
  }

  .curve-box {
    margin-top: 8px;
    background: var(--sheet-alt);
    border: 1px solid var(--sheet-rule);
    border-radius: 5px;
    padding: 8px 10px 6px 10px;
  }

  .curve-head {
    display: flex;
    justify-content: space-between;
    font-size: 10.5px;
    font-weight: 600;
    color: var(--ink-soft);
    margin-bottom: 3px;
  }

  /* Printable A4 companion strip inside Center workbook */
  .pdf-strip {
    margin-top: 10px;
    background: #F4F7F5;
    border: 1px solid #D5E1DA;
    border-radius: 5px;
    padding: 9px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .pdf-strip-left {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .pdf-strip-title {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink);
  }

  .pdf-strip-sub {
    font-size: 10.5px;
    color: var(--ink-soft);
  }

  .pdf-strip-badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    color: var(--spruce);
    background: var(--spruce-tint);
    padding: 4px 8px;
    border-radius: 3px;
    white-space: nowrap;
  }

  /* Worksheet bottom tab strips */
  .sheet-tabs {
    display: flex;
    gap: 3px;
    background: #EAEEEC;
    border-top: 1px solid var(--sheet-rule);
    padding: 5px 10px 0 10px;
  }

  .s-tab {
    font-size: 10px;
    font-weight: 600;
    color: var(--ink-faint);
    padding: 5px 8px 6px 8px;
    border-radius: 4px 4px 0 0;
    white-space: nowrap;
  }

  .s-tab.active-claret {
    background: #FFFFFF;
    color: var(--claret);
    border-top: 2px solid var(--claret);
  }

  .s-tab.active-spruce {
    background: #FFFFFF;
    color: var(--spruce);
    border-top: 2px solid var(--spruce);
  }

  .s-tab.active-steel {
    background: #FFFFFF;
    color: var(--steel);
    border-top: 2px solid var(--steel);
  }

  /* Bottom archival colophon strip */
  .colophon {
    height: 42px;
    margin: 0 -34px;
    padding: 0 44px;
    background: var(--stage-deep);
    border-top: 1px solid var(--stage-rule);
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    color: #C7D4DC;
  }

  .colophon-left {
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .colophon strong {
    color: #FFFFFF;
    font-weight: 600;
  }

  .colophon-right {
    color: var(--brass-bright);
    font-weight: 600;
  }
</style>
</head>
<body>
  <div class="canvas">
    <header class="masthead">
      <div class="mast-left">
        <div class="brand-row">
          <div class="brand-mark" aria-hidden="true">
            <span></span><span class="gold"></span>
            <span></span><span></span>
          </div>
          <span class="brand-name">Cellwork</span>
          <span class="brand-sep"></span>
          <span class="brand-formats">Excel (.xlsx) + Google Sheets + Printable A4 PDF</span>
        </div>
        <h1>Complete 3-Suite Collection</h1>
        <p class="lead">
          Wedding Budget &amp; Planning, Small Business &amp; Trade Bookkeeping, and Debt Snowball &amp; Annual Family Finance in one instant ZIP download.
        </p>
      </div>

      <div class="spec-matrix">
        <div class="spec-cell">
          <div class="spec-val price">$79</div>
          <div class="spec-sub">One-time, no subscription</div>
        </div>
        <div class="spec-cell">
          <div class="spec-val">37 Tabs</div>
          <div class="spec-sub">14 Wedding, 11 Trade, 12 Debt</div>
        </div>
        <div class="spec-cell">
          <div class="spec-val">300 Pages</div>
          <div class="spec-sub">Three 100-page A4 PDFs</div>
        </div>
        <div class="spec-cell">
          <div class="spec-val">EN + DE</div>
          <div class="spec-sub">English &amp; German editions</div>
        </div>
      </div>
    </header>

    <main class="stage">
      <div class="triptych">
        <!-- Suite 1: Wedding Budget & Planning (14 tabs, 100p A4 PDF) -->
        <section class="workbook side">
          <div class="wb-bar claret">
            <div class="wb-title-wrap">
              <span class="wb-name">Wedding Budget &amp; Planning</span>
              <span class="wb-file">Cellwork_Wedding_Suite.xlsx</span>
            </div>
            <span class="wb-count">14 Tabs</span>
          </div>

          <div class="wb-body">
            <div>
              <div class="kpi-strip">
                <div class="kpi-item">
                  <div class="kpi-lbl">Budget Cap</div>
                  <div class="kpi-num">$22,000</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">Allocated</div>
                  <div class="kpi-num claret">$20,500</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">Remaining</div>
                  <div class="kpi-num green">$1,500</div>
                </div>
              </div>

              <table class="ledger">
                <thead>
                  <tr>
                    <th>Vendor Category</th>
                    <th class="num">Actual</th>
                    <th class="num">Variance</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>Venue &amp; Catering</strong></td>
                    <td class="num">$14,200</td>
                    <td class="num"><span class="tag-ok">-$800</span></td>
                  </tr>
                  <tr>
                    <td><strong>Photography</strong></td>
                    <td class="num">$3,400</td>
                    <td class="num"><span class="tag-ok">-$100</span></td>
                  </tr>
                  <tr>
                    <td><strong>Florals &amp; Music</strong></td>
                    <td class="num">$2,900</td>
                    <td class="num"><span class="tag-ok">-$600</span></td>
                  </tr>
                  <tr class="total">
                    <td>Suite Total</td>
                    <td class="num">$20,500</td>
                    <td class="num">93.2%</td>
                  </tr>
                </tbody>
              </table>

              <div class="alloc-block">
                <div class="alloc-head">
                  <span>Budget Allocation + 100p A4 Print Binder</span>
                  <span>118 Guests</span>
                </div>
                <div class="bar-track">
                  <div class="bar-seg-1"></div>
                  <div class="bar-seg-2"></div>
                  <div class="bar-seg-3"></div>
                </div>
                <div class="alloc-foot">
                  <span>Venue 65%</span>
                  <span>Photo 15%</span>
                  <span>Florals 13%</span>
                  <span>Reserve 7%</span>
                </div>
              </div>
            </div>
          </div>

          <div class="sheet-tabs">
            <span class="s-tab active-claret">Budget</span>
            <span class="s-tab">Guest List</span>
            <span class="s-tab">Seating</span>
            <span class="s-tab">12-Mo Plan</span>
          </div>
        </section>

        <!-- Suite 2 (Center Focal): Small Business & Trade Bookkeeping (11 tabs, 100p A4 PDF) -->
        <section class="workbook center">
          <div class="wb-bar spruce">
            <div class="wb-title-wrap">
              <span class="wb-name">Small Business &amp; Trade Bookkeeping</span>
              <span class="wb-file">Cellwork_Trade_Bookkeeping.xlsx</span>
            </div>
            <span class="wb-count">11 Tabs</span>
          </div>

          <div class="formula-bar">
            <span class="cell-ref">D5</span>
            <span class="fx-glyph">fx</span>
            <span>=SUM(C2:C4)*0.329</span>
          </div>

          <div class="wb-body">
            <div>
              <div class="kpi-strip">
                <div class="kpi-item">
                  <div class="kpi-lbl">Invoiced Jobs</div>
                  <div class="kpi-num">$14,470</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">Net Profit</div>
                  <div class="kpi-num green">$4,759</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">VAT Reserve</div>
                  <div class="kpi-num">$2,749</div>
                </div>
              </div>

              <table class="ledger">
                <thead>
                  <tr>
                    <th>Job</th>
                    <th>Scope</th>
                    <th class="num">Quote</th>
                    <th class="num">Margin</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="num" style="text-align:left;">#1042</td>
                    <td><strong>Kitchen Rewire</strong></td>
                    <td class="num">$4,800</td>
                    <td class="num"><span class="tag-ok">32.1%</span></td>
                  </tr>
                  <tr>
                    <td class="num" style="text-align:left;">#1043</td>
                    <td><strong>Boiler Swap &amp; Flue</strong></td>
                    <td class="num">$6,250</td>
                    <td class="num"><span class="tag-ok">36.0%</span></td>
                  </tr>
                  <tr>
                    <td class="num" style="text-align:left;">#1044</td>
                    <td><strong>Roof Flashing</strong></td>
                    <td class="num">$3,420</td>
                    <td class="num"><span class="tag-warm">28.3%</span></td>
                  </tr>
                  <tr class="total">
                    <td>Σ</td>
                    <td>3 Active Jobs</td>
                    <td class="num">$14,470</td>
                    <td class="num">32.9%</td>
                  </tr>
                </tbody>
              </table>

              <div class="pdf-strip">
                <div class="pdf-strip-left">
                  <span class="pdf-strip-title">All 3 Printable A4 Workbooks Included</span>
                  <span class="pdf-strip-sub">Wedding, Trade Logbook &amp; Family Finance on paper</span>
                </div>
                <span class="pdf-strip-badge">300 A4 pp.</span>
              </div>
            </div>
          </div>

          <div class="sheet-tabs">
            <span class="s-tab active-spruce">Job Costing</span>
            <span class="s-tab">Monthly P&amp;L</span>
            <span class="s-tab">VAT Reserve</span>
            <span class="s-tab">Timesheet</span>
          </div>
        </section>

        <!-- Suite 3: Debt Snowball & Annual Family Finance (12 tabs, 100p A4 PDF) -->
        <section class="workbook side">
          <div class="wb-bar steel">
            <div class="wb-title-wrap">
              <span class="wb-name">Debt Snowball &amp; Family Finance</span>
              <span class="wb-file">Cellwork_Debt_Snowball.xlsx</span>
            </div>
            <span class="wb-count">12 Tabs</span>
          </div>

          <div class="wb-body">
            <div>
              <div class="kpi-strip">
                <div class="kpi-item">
                  <div class="kpi-lbl">Total Debt</div>
                  <div class="kpi-num">$16,100</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">Debt-Free</div>
                  <div class="kpi-num steel">27 mo</div>
                </div>
                <div class="kpi-item">
                  <div class="kpi-lbl">Saved</div>
                  <div class="kpi-num green">$2,793</div>
                </div>
              </div>

              <table class="ledger">
                <thead>
                  <tr>
                    <th>Account</th>
                    <th class="num">Balance</th>
                    <th class="num">Payoff</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><strong>Credit Card A</strong></td>
                    <td class="num">$2,400</td>
                    <td class="num"><span class="tag-ok">Mo 8</span></td>
                  </tr>
                  <tr>
                    <td><strong>Credit Card B</strong></td>
                    <td class="num">$5,200</td>
                    <td class="num"><span class="tag-steel">Mo 19</span></td>
                  </tr>
                  <tr>
                    <td><strong>Auto Loan</strong></td>
                    <td class="num">$8,500</td>
                    <td class="num"><span class="tag-steel">Mo 27</span></td>
                  </tr>
                  <tr class="total">
                    <td>Snowball Total</td>
                    <td class="num">$16,100</td>
                    <td class="num">$0 Bal.</td>
                  </tr>
                </tbody>
              </table>

              <div class="curve-box">
                <div class="curve-head">
                  <span>Snowball vs. Minimums</span>
                  <span>+$250/mo rollover</span>
                </div>
                <svg viewBox="0 0 322 46" width="322" height="46" role="img" aria-label="Debt snowball payoff curve">
                  <line x1="6" y1="8" x2="316" y2="8" stroke="#E2E8E5" stroke-width="1" />
                  <line x1="6" y1="24" x2="316" y2="24" stroke="#E2E8E5" stroke-width="1" />
                  <line x1="6" y1="40" x2="316" y2="40" stroke="#C7D2CC" stroke-width="1" />
                  <path d="M 8 8 C 110 11, 210 15, 312 22" fill="none" stroke="#8A9BA5" stroke-width="1.6" stroke-dasharray="4 4" />
                  <path d="M 8 8 L 88 18 L 166 29 L 222 40 L 8 40 Z" fill="#E9F0F6" opacity="0.85" />
                  <path d="M 8 8 L 88 18 L 166 29 L 222 40" fill="none" stroke="#254866" stroke-width="2.6" stroke-linejoin="round" />
                  <circle cx="88" cy="18" r="3.4" fill="#FFFFFF" stroke="#254866" stroke-width="2" />
                  <circle cx="166" cy="29" r="3.4" fill="#FFFFFF" stroke="#9A6612" stroke-width="2" />
                  <circle cx="222" cy="40" r="3.8" fill="#1B4D3E" stroke="#DFAC4D" stroke-width="1.8" />
                  <text x="231" y="42" font-size="9.5" font-weight="700" fill="#1B4D3E" font-family="Plus Jakarta Sans, sans-serif">Debt-Free Mo 27</text>
                </svg>
              </div>
            </div>
          </div>

          <div class="sheet-tabs">
            <span class="s-tab active-steel">Snowball</span>
            <span class="s-tab">Avalanche</span>
            <span class="s-tab">Cash Flow</span>
            <span class="s-tab">Net Worth</span>
          </div>
        </section>
      </div>

      <footer class="colophon">
        <div class="colophon-left">
          <span><strong>3× Excel (.xlsx)</strong></span>
          <span><strong>3× Google Sheets</strong></span>
          <span><strong>3× 100-Page A4 PDFs</strong></span>
          <span>37 Linked Tabs Total</span>
        </div>
        <div class="colophon-right">Instant ZIP Download — English &amp; German</div>
      </footer>
    </main>
  </div>
</body>
</html>
"""


def compute_fingerprint(path: Path) -> dict:
    """Compute SHA-256, 64-bit dHash, and 16x16 RGB fingerprint matching books.py & factory_core.py."""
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
        rgb = list(im.convert("RGB").resize((16, 16), Image.Resampling.LANCZOS).tobytes())
    return {
        "sha256": sha256,
        "dhash": dhash,
        "rgb": rgb,
        "width": width,
        "height": height,
        "bytes": len(raw),
    }


def dhash_distance(a: str, b: str) -> int:
    return (int(a, 16) ^ int(b, 16)).bit_count()


def load_registry_entries(db_path: Path = ENGINE_DB) -> dict[str, dict]:
    """Load existing entries from factory_cover_registry, books_cover_registry (read-only), sibling covers, and snapshot."""
    entries: dict[str, dict] = {
        k: {"dhash": v, "sha256": "", "source": "snapshot"}
        for k, v in KNOWN_REGISTRY_DHASHES.items()
    }
    covers_dir = REPO_ROOT / "covers"
    if covers_dir.is_dir():
        for png in sorted(covers_dir.glob("*.png")):
            if png.resolve() == COVER_PATH.resolve():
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
                        if slug == EXTERNAL_ID or not isinstance(meta, dict):
                            continue
                        entries[f"{reg_key}:{slug}"] = {
                            "dhash": str(meta.get("dhash") or ""),
                            "sha256": str(meta.get("sha256") or ""),
                            "rgb": meta.get("rgb"),
                            "source": reg_key,
                        }
        finally:
            con.close()
    return entries


def check_uniqueness(fp: dict, entries: dict[str, dict] | None = None) -> tuple[bool, int, list[str]]:
    """Verify cover is distinct in SHA-256 and 64-bit dHash distance > 10 against all registry & sibling entries."""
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


def render_cover(out_path: Path = COVER_PATH) -> dict:
    """Render the 1280x720 cover via Playwright (2x supersampled) and downsample to crisp 1280x720 PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "cellwork_all_three_cover_build"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    html_file = tmp_dir / "cover.html"
    hi_png = tmp_dir / "cover_2x.png"
    html_file.write_text(render_cover_html(), encoding="utf-8")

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
      viewport: {{ width: {COVER_WIDTH}, height: {COVER_HEIGHT} }},
      deviceScaleFactor: 2
    }});
    const page = await ctx.newPage();
    await page.goto('file://{html_file.as_posix()}', {{ waitUntil: 'networkidle', timeout: 30000 }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(300);
    await page.screenshot({{ path: '{hi_png.as_posix()}', fullPage: false }});
    await ctx.close();
  }} finally {{
    await browser.close();
  }}
}})();
"""
    subprocess.run(["node", "-e", node_script], check=True, env=env)

    with Image.open(hi_png) as im:
        resized = im.convert("RGB").resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
        resized.save(out_path, format="PNG", optimize=True)

    fp = compute_fingerprint(out_path)
    ok, min_dist, problems = check_uniqueness(fp)
    if not ok:
        raise RuntimeError("cover failed uniqueness check: " + "; ".join(problems))
    return {**fp, "min_dhash_distance": min_dist}


def token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise SystemExit(f"no Gumroad token at {TOKEN_FILE}")


def extract_og_image(html_text: str) -> str:
    m = re.search(
        r'<meta\s+[^>]*property=["\']og:image["\'][^>]*content=["\']([^"\']+)["\']',
        html_text,
        re.IGNORECASE,
    )
    if m:
        return html_lib.unescape(m.group(1).strip())
    m2 = re.search(
        r'<meta\s+[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']',
        html_text,
        re.IGNORECASE,
    )
    return html_lib.unescape(m2.group(1).strip()) if m2 else ""


def is_placeholder_og_image(url: str) -> bool:
    return (not url) or bool(PLACEHOLDER_RE.search(url))


def check_live() -> dict:
    req = urllib.request.Request(LISTING_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        status = r.status
        body = r.read().decode("utf-8", "ignore")
    og = extract_og_image(body)
    ok = status == 200 and not is_placeholder_og_image(og)
    return {"url": LISTING_URL, "http_status": status, "og_image": og, "ok": ok}


def upload_cover_api(cover_url: str) -> dict:
    tok = token()
    data = urllib.parse.urlencode({"access_token": tok, "url": cover_url}).encode()
    req = urllib.request.Request(
        f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}/covers",
        data=data,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def write_manifest(fp: dict, min_dist: int, live_og: str = "") -> None:
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "productId": PRODUCT_ID,
        "externalId": EXTERNAL_ID,
        "title": PRODUCT_TITLE,
        "listingUrl": LISTING_URL,
        "coverPath": str(COVER_PATH.relative_to(REPO_ROOT)),
        "publicUrl": PUBLIC_COVER_URL,
        "width": fp["width"],
        "height": fp["height"],
        "bytes": fp["bytes"],
        "sha256": fp["sha256"],
        "dhash": fp["dhash"],
        "minDhashDistance": min_dist,
        "liveOgImage": live_og,
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    MANIFEST_PATH.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--render", action="store_true", help="Render cover PNG and verify uniqueness")
    ap.add_argument("--verify", action="store_true", help="Verify existing cover PNG and uniqueness")
    ap.add_argument("--check", action="store_true", help="Verify live Gumroad listing serves non-placeholder og:image")
    ap.add_argument("--upload", action="store_true", help="Upload cover URL via Gumroad API")
    ap.add_argument("--cover-url", default=PUBLIC_COVER_URL, help="Public HTTPS URL for --upload")
    args = ap.parse_args(argv)

    if args.render:
        info = render_cover()
        write_manifest(info, info["min_dhash_distance"])
        print(json.dumps({k: v for k, v in info.items() if k != "rgb"}, indent=2))
        return 0

    if args.verify:
        if not COVER_PATH.is_file():
            print(f"missing cover: {COVER_PATH}", file=sys.stderr)
            return 1
        fp = compute_fingerprint(COVER_PATH)
        ok, min_dist, problems = check_uniqueness(fp)
        print(json.dumps({
            "ok": ok,
            "width": fp["width"],
            "height": fp["height"],
            "sha256": fp["sha256"],
            "dhash": fp["dhash"],
            "min_dhash_distance": min_dist,
            "problems": problems,
        }, indent=2))
        return 0 if ok else 1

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
