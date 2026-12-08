#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for Cellwork Debt Snowball & Annual Family Finance Suite.

Product: Cellwork — Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF)
Gumroad ID: eBZ100VgyVHTjkLcBioP_w==
Live URL:   https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite

Commands:
  python3 scripts/build_cellwork_debt_snowball_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_cellwork_debt_snowball_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_cellwork_debt_snowball_cover.py --check    # read-only check of live Gumroad og:image & API covers
  python3 scripts/build_cellwork_debt_snowball_cover.py --upload --cover-url https://...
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

REPO_ROOT = Path(__file__).resolve().parent.parent
COVER_PATH = REPO_ROOT / "covers" / "cellwork-debt-snowball-suite.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "cellwork-debt-snowball-suite.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "eBZ100VgyVHTjkLcBioP_w=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
PRODUCT_TITLE = "Cellwork — Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF)"
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/cellwork-debt-snowball-suite.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Snapshot of known registry dHashes (from factory_cover_registry & books_cover_registry as of 2026-12-08)
# so offline/CI unit tests enforce dHash distance > 10 even without access to /opt/income-engine/data/income.db.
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
}


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the Cellwork Debt Snowball Suite cover."""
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
    --spruce: #102D24;
    --spruce-deep: #0B2019;
    --spruce-border: #214B3D;
    --canvas: #F2F3EE;
    --paper: #FFFFFF;
    --paper-tint: #F8F9F5;
    --ink: #0F1E19;
    --ink-muted: #4A5B54;
    --ivory: #F7F8F4;
    --ivory-muted: #B9CCC3;
    --gold: #D49A2A;
    --gold-soft: #F7EBD2;
    --sheet-green: #1A734D;
    --sheet-green-soft: #E3F3EB;
    --grid-line: #DCE2DC;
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
    background: var(--canvas);
    font-family: 'Plus Jakarta Sans', 'Liberation Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
  }

  .frame {
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 516px 764px;
  }

  /* Left editorial panel */
  .editorial {
    background: var(--spruce);
    color: var(--ivory);
    padding: 46px 44px 44px 48px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .brand-mark {
    width: 30px;
    height: 30px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
  }

  .brand-mark span {
    background: var(--ivory);
    border-radius: 2px;
  }

  .brand-mark span.accent {
    background: var(--gold);
  }

  .brand-name {
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ivory);
  }

  .hero-copy {
    margin-top: 8px;
  }

  h1 {
    font-family: 'Fraunces', 'Liberation Serif', Georgia, serif;
    font-size: 56px;
    font-weight: 600;
    line-height: 1.03;
    letter-spacing: -0.03em;
    color: var(--ivory);
    margin-bottom: 22px;
  }

  .subtitle {
    font-size: 19px;
    line-height: 1.48;
    color: var(--ivory-muted);
    max-width: 400px;
    font-weight: 400;
  }

  .specs {
    border-top: 1px solid var(--spruce-border);
    padding-top: 24px;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .format-row {
    display: flex;
    gap: 10px;
  }

  .format-chip {
    background: var(--spruce-deep);
    border: 1px solid var(--spruce-border);
    color: var(--ivory);
    font-size: 14px;
    font-weight: 600;
    padding: 8px 13px;
    border-radius: 4px;
    letter-spacing: -0.01em;
  }

  .meta-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    align-items: end;
  }

  .price-val {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 42px;
    font-weight: 700;
    line-height: 1;
    color: var(--gold);
    font-variant-numeric: tabular-nums;
  }

  .meta-val {
    font-size: 24px;
    font-weight: 700;
    line-height: 1.15;
    color: var(--ivory);
    letter-spacing: -0.02em;
  }

  .meta-sub {
    margin-top: 6px;
    font-size: 14px;
    color: var(--ivory-muted);
    line-height: 1.3;
  }

  /* Right workspace canvas */
  .workspace {
    background: var(--canvas);
    padding: 26px 34px 30px 34px;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
  }

  /* Authentic spreadsheet artifact */
  .sheet-window {
    background: var(--paper);
    border: 1px solid #CFD7D1;
    border-radius: 8px;
    box-shadow: 0 18px 40px rgba(16, 45, 36, 0.11);
    overflow: hidden;
    width: 668px;
    position: relative;
    z-index: 2;
  }

  .sheet-topbar {
    background: #173F32;
    color: var(--ivory);
    padding: 11px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .sheet-file {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }

  .sheet-icon {
    width: 18px;
    height: 18px;
    background: #238659;
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 700;
    color: #FFFFFF;
  }

  .sheet-dims {
    font-size: 12px;
    color: #B9CCC3;
    font-weight: 500;
  }

  .formula-bar {
    background: var(--paper-tint);
    border-bottom: 1px solid var(--grid-line);
    padding: 7px 14px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-family: 'IBM Plex Mono', 'Liberation Mono', monospace;
    font-size: 12px;
  }

  .cell-ref {
    color: var(--ink);
    font-weight: 600;
    padding: 2px 8px;
    background: #FFFFFF;
    border: 1px solid var(--grid-line);
    border-radius: 3px;
  }

  .fx-label {
    color: var(--ink-muted);
    font-style: italic;
    font-family: Georgia, serif;
    font-size: 14px;
  }

  .fx-code {
    color: #164C3A;
    font-weight: 500;
  }

  /* Summary KPI Strip inside sheet */
  .kpi-strip {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    border-bottom: 1px solid var(--grid-line);
    background: #FCFDFB;
  }

  .kpi-cell {
    padding: 15px 18px;
    border-right: 1px solid var(--grid-line);
  }

  .kpi-cell:last-child {
    border-right: none;
  }

  .kpi-label {
    font-size: 12px;
    color: var(--ink-muted);
    font-weight: 500;
    margin-bottom: 5px;
  }

  .kpi-num {
    font-size: 27px;
    font-weight: 700;
    color: var(--ink);
    letter-spacing: -0.025em;
    font-variant-numeric: tabular-nums;
    line-height: 1.1;
  }

  .kpi-num.green {
    color: var(--sheet-green);
  }

  .kpi-note {
    margin-top: 4px;
    font-size: 11.5px;
    color: var(--ink-muted);
  }

  /* Real spreadsheet table */
  table.ledger {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
    font-variant-numeric: tabular-nums;
  }

  table.ledger th {
    background: #EFF3EF;
    color: var(--ink-muted);
    font-weight: 600;
    text-align: left;
    padding: 7px 12px;
    border-bottom: 1px solid var(--grid-line);
    border-right: 1px solid var(--grid-line);
    font-size: 11.5px;
  }

  table.ledger th.num,
  table.ledger td.num {
    text-align: right;
  }

  table.ledger td {
    padding: 9px 12px;
    border-bottom: 1px solid var(--grid-line);
    border-right: 1px solid var(--grid-line);
    color: var(--ink);
  }

  table.ledger td.row-idx {
    background: #F6F8F6;
    color: var(--ink-muted);
    text-align: center;
    width: 30px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
  }

  table.ledger td.mono {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
  }

  table.ledger tr.total-row td {
    background: #F4F7F4;
    font-weight: 700;
    color: var(--spruce);
  }

  .status-pill {
    display: inline-block;
    padding: 3px 8px;
    border-radius: 3px;
    font-size: 11.5px;
    font-weight: 600;
  }

  .status-done {
    background: var(--sheet-green-soft);
    color: #115739;
  }

  .status-roll {
    background: var(--gold-soft);
    color: #825709;
  }

  .status-final {
    background: #E7EEEC;
    color: var(--spruce);
  }

  /* Chart panel inside sheet */
  .chart-panel {
    padding: 16px 18px 14px 18px;
    background: #FFFFFF;
    border-bottom: 1px solid var(--grid-line);
  }

  .chart-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 10px;
  }

  .chart-title {
    font-size: 13px;
    font-weight: 700;
    color: var(--ink);
  }

  .chart-legend {
    display: flex;
    gap: 16px;
    font-size: 11.5px;
    color: var(--ink-muted);
  }

  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }

  .swatch-solid {
    width: 14px;
    height: 3px;
    background: var(--sheet-green);
    display: inline-block;
  }

  .swatch-dashed {
    width: 14px;
    height: 0;
    border-top: 2px dashed #8F9E97;
    display: inline-block;
  }

  /* Bottom sheet tabs */
  .tabs-bar {
    background: #EAEFEA;
    padding: 6px 10px 0 10px;
    display: flex;
    gap: 4px;
    align-items: flex-end;
    font-size: 11.5px;
  }

  .tab {
    padding: 6px 11px;
    color: var(--ink-muted);
    font-weight: 500;
    border-radius: 4px 4px 0 0;
  }

  .tab.active {
    background: #FFFFFF;
    color: var(--spruce);
    font-weight: 700;
    border: 1px solid var(--grid-line);
    border-bottom: 2px solid var(--sheet-green);
    margin-bottom: -1px;
  }

  /* Printable A4 Workbook Card tucked cleanly at bottom-right */
  .pdf-workbook {
    position: absolute;
    right: 22px;
    bottom: 20px;
    width: 266px;
    background: #FFFDF8;
    border: 1px solid #D8D3C6;
    border-left: 6px solid var(--gold);
    border-radius: 5px;
    padding: 13px 16px 14px 15px;
    box-shadow: 0 16px 32px rgba(16, 45, 36, 0.16);
    z-index: 3;
  }

  .pdf-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }

  .pdf-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 15px;
    font-weight: 700;
    color: var(--ink);
    white-space: nowrap;
  }

  .pdf-badge {
    font-size: 11px;
    font-weight: 700;
    color: #7D5308;
    background: var(--gold-soft);
    padding: 3px 7px;
    border-radius: 3px;
    white-space: nowrap;
    flex-shrink: 0;
  }

  .pdf-lines {
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 11.5px;
    color: var(--ink-muted);
  }

  .pdf-row {
    display: flex;
    align-items: center;
    gap: 8px;
    padding-bottom: 5px;
    border-bottom: 1px solid #ECE7DA;
  }

  .pdf-row:last-child {
    border-bottom: none;
    padding-bottom: 0;
  }

  .chk {
    width: 14px;
    height: 14px;
    border: 1.5px solid var(--sheet-green);
    border-radius: 2px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    background: var(--sheet-green-soft);
  }

  .chk.open {
    border-color: #9E9889;
    background: transparent;
  }
</style>
</head>
<body>
  <div class="frame">
    <aside class="editorial">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">
          <span></span>
          <span class="accent"></span>
          <span></span>
          <span></span>
        </div>
        <div class="brand-name">Cellwork</div>
      </div>

      <div class="hero-copy">
        <h1>Debt Snowball &amp;<br />Family Finance</h1>
        <p class="subtitle">
          12 linked spreadsheet tabs and a 100-page printable A4 workbook to map every household debt to zero.
        </p>
      </div>

      <div class="specs">
        <div class="format-row">
          <span class="format-chip">Excel (.xlsx)</span>
          <span class="format-chip">Google Sheets</span>
          <span class="format-chip">100p A4 PDF</span>
        </div>
        <div class="meta-grid">
          <div>
            <div class="price-val">$29</div>
            <div class="meta-sub">One-time purchase<br />No annual subscription</div>
          </div>
          <div>
            <div class="meta-val">EN + DE</div>
            <div class="meta-sub">Tracks up to 25 debts<br />Snowball vs. Avalanche</div>
          </div>
        </div>
      </div>
    </aside>

    <main class="workspace">
      <section class="sheet-window" data-ui="spreadsheet">
        <div class="sheet-topbar">
          <div class="sheet-file">
            <span class="sheet-icon">X</span>
            <span>Cellwork_Debt_Snowball_Suite.xlsx</span>
          </div>
          <div class="sheet-dims">12 Linked Tabs &nbsp;|&nbsp; Auto Rollover</div>
        </div>

        <div class="formula-bar">
          <span class="cell-ref">E4</span>
          <span class="fx-label">fx</span>
          <span class="fx-code">=IF(B4&gt;0, MIN(B4, D4+$G$2+SUM($D$2:D3)), 0)</span>
        </div>

        <div class="kpi-strip">
          <div class="kpi-cell">
            <div class="kpi-label">Household Debt</div>
            <div class="kpi-num">$16,100</div>
            <div class="kpi-note">3 active accounts of 25</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Debt-Free Timeline</div>
            <div class="kpi-num green">27 mo</div>
            <div class="kpi-note">With +$250/mo rollover</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Interest Saved</div>
            <div class="kpi-num">$2,793</div>
            <div class="kpi-note">vs. minimum payments</div>
          </div>
        </div>

        <table class="ledger">
          <thead>
            <tr>
              <th></th>
              <th>Account</th>
              <th class="num">Balance</th>
              <th class="num">APR</th>
              <th class="num">Rollover / mo</th>
              <th>Milestone</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="row-idx">1</td>
              <td><strong>Credit Card A</strong></td>
              <td class="num mono">$2,400</td>
              <td class="num mono">21.9%</td>
              <td class="num mono">$325</td>
              <td><span class="status-pill status-done">Cleared Mo 8</span></td>
            </tr>
            <tr>
              <td class="row-idx">2</td>
              <td><strong>Credit Card B</strong></td>
              <td class="num mono">$5,200</td>
              <td class="num mono">18.4%</td>
              <td class="num mono">$465</td>
              <td><span class="status-pill status-roll">Cleared Mo 19</span></td>
            </tr>
            <tr>
              <td class="row-idx">3</td>
              <td><strong>Auto Loan</strong></td>
              <td class="num mono">$8,500</td>
              <td class="num mono">6.9%</td>
              <td class="num mono">$685</td>
              <td><span class="status-pill status-final">Cleared Mo 27</span></td>
            </tr>
            <tr class="total-row">
              <td class="row-idx">Σ</td>
              <td>Snowball Cascade</td>
              <td class="num mono">$16,100</td>
              <td class="num mono">12.9% avg</td>
              <td class="num mono">$685 max</td>
              <td>Balance $0</td>
            </tr>
          </tbody>
        </table>

        <div class="chart-panel">
          <div class="chart-header">
            <span class="chart-title">Remaining Principal Curve ($16,100 to $0)</span>
            <span class="chart-legend">
              <span class="legend-item"><span class="swatch-solid"></span>Snowball (+$250/mo)</span>
              <span class="legend-item"><span class="swatch-dashed"></span>Minimums only</span>
            </span>
          </div>
          <svg viewBox="0 0 620 144" width="620" height="144" role="img" aria-label="Debt balance payoff chart">
            <!-- Horizontal guide lines -->
            <line x1="42" y1="16" x2="606" y2="16" stroke="#E8EDE8" stroke-width="1" />
            <line x1="42" y1="54" x2="606" y2="54" stroke="#E8EDE8" stroke-width="1" />
            <line x1="42" y1="92" x2="606" y2="92" stroke="#E8EDE8" stroke-width="1" />
            <line x1="42" y1="124" x2="606" y2="124" stroke="#CFD7D1" stroke-width="1.2" />

            <!-- Y axis labels -->
            <text x="34" y="20" text-anchor="end" font-size="10.5" fill="#63746D" font-family="IBM Plex Mono, monospace">$16k</text>
            <text x="34" y="58" text-anchor="end" font-size="10.5" fill="#63746D" font-family="IBM Plex Mono, monospace">$10k</text>
            <text x="34" y="96" text-anchor="end" font-size="10.5" fill="#63746D" font-family="IBM Plex Mono, monospace">$4k</text>
            <text x="34" y="128" text-anchor="end" font-size="10.5" fill="#63746D" font-family="IBM Plex Mono, monospace">$0</text>

            <!-- Minimums-only trajectory -->
            <path d="M 42 16 C 190 26, 360 44, 598 78" fill="none" stroke="#8F9E97" stroke-width="2" stroke-dasharray="5 5" />

            <!-- Snowball shaded fill -->
            <path d="M 42 16 L 146 42 L 266 78 L 352 124 L 42 124 Z" fill="#E3F3EB" opacity="0.72" />

            <!-- Snowball cascade curve -->
            <path d="M 42 16 L 146 42 L 266 78 L 352 124" fill="none" stroke="#1A734D" stroke-width="3.2" stroke-linejoin="round" />

            <!-- Milestone nodes -->
            <circle cx="146" cy="42" r="5" fill="#FFFFFF" stroke="#1A734D" stroke-width="2.5" />
            <circle cx="266" cy="78" r="5" fill="#FFFFFF" stroke="#D49A2A" stroke-width="2.5" />
            <circle cx="352" cy="124" r="5.5" fill="#102D24" stroke="#D49A2A" stroke-width="2.5" />

            <!-- Milestone labels positioned with clean whitespace and zero line overlap -->
            <text x="142" y="64" text-anchor="middle" font-size="10.5" font-weight="600" fill="#102D24" font-family="Plus Jakarta Sans, sans-serif">Mo 8: Card A $0</text>
            <text x="234" y="100" text-anchor="middle" font-size="10.5" font-weight="600" fill="#825709" font-family="Plus Jakarta Sans, sans-serif">Mo 19: Card B $0</text>
            <rect x="364" y="107" width="114" height="22" rx="3" fill="#102D24" />
            <text x="421" y="122" text-anchor="middle" font-size="11" font-weight="700" fill="#F7F8F4" font-family="Plus Jakarta Sans, sans-serif">Mo 27: Debt-Free</text>
          </svg>
        </div>

        <div class="tabs-bar">
          <div class="tab active">Snowball Schedule</div>
          <div class="tab">Debt Inventory</div>
          <div class="tab">Avalanche</div>
          <div class="tab">Cash Flow</div>
        </div>
      </section>

      <aside class="pdf-workbook">
        <div class="pdf-head">
          <span class="pdf-title">A4 Print Workbook</span>
          <span class="pdf-badge">100 Pages</span>
        </div>
        <div class="pdf-lines">
          <div class="pdf-row">
            <span class="chk"><svg width="9" height="9" viewBox="0 0 10 10"><path d="M1.5 5.2 L4 7.7 L8.5 2.3" fill="none" stroke="#115739" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
            <span>12-Month Budget Ledgers</span>
          </div>
          <div class="pdf-row">
            <span class="chk"><svg width="9" height="9" viewBox="0 0 10 10"><path d="M1.5 5.2 L4 7.7 L8.5 2.3" fill="none" stroke="#115739" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
            <span>Debt Milestone Checklists</span>
          </div>
          <div class="pdf-row">
            <span class="chk open"></span>
            <span>Sinking &amp; Emergency Trackers</span>
          </div>
        </div>
      </aside>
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
    """Load existing entries from factory_cover_registry and books_cover_registry (read-only), merged with snapshot."""
    entries: dict[str, dict] = {
        k: {"dhash": v, "sha256": "", "source": "snapshot"}
        for k, v in KNOWN_REGISTRY_DHASHES.items()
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
    """Verify cover is distinct in SHA-256 and 64-bit dHash distance > 10 against all registry entries."""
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
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "cellwork_cover_build"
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
        return m.group(1).strip()
    m2 = re.search(
        r'<meta\s+[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']',
        html_text,
        re.IGNORECASE,
    )
    return m2.group(1).strip() if m2 else ""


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
