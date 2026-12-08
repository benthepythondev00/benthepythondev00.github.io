#!/usr/bin/env python3
"""Build, verify, and upload the unique Gumroad cover for Cellwork Wedding Budget & Planning Suite.

Product: Cellwork — Wedding Budget & Planning Suite (Excel + Google Sheets + PDF)
Gumroad ID: 65w8VoIqle6-zyDntX0gGA==
Live URL:   https://benthepythondev.gumroad.com/l/cellwork-wedding-suite

Commands:
  python3 scripts/build_cellwork_wedding_cover.py --render   # render 1280x720 PNG + check uniqueness
  python3 scripts/build_cellwork_wedding_cover.py --verify   # verify PNG exists and passes SHA-256 / dHash checks
  python3 scripts/build_cellwork_wedding_cover.py --check    # read-only check of live Gumroad og:image
  python3 scripts/build_cellwork_wedding_cover.py --upload --cover-url https://...
"""

from __future__ import annotations

import argparse
import hashlib
import html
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
from typing import Any

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
COVER_PATH = REPO_ROOT / "covers" / "cellwork-wedding-suite.png"
MANIFEST_PATH = REPO_ROOT / "data" / "gumroad-covers" / "cellwork-wedding-suite.json"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

API = "https://api.gumroad.com/v2"
PRODUCT_ID = "65w8VoIqle6-zyDntX0gGA=="
EXTERNAL_ID = f"gumroad:{PRODUCT_ID}"
LISTING_URL = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
PRODUCT_TITLE = "Cellwork — Wedding Budget & Planning Suite (Excel + Google Sheets + PDF)"
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/cellwork-wedding-suite.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_MIN_DISTANCE = 10
DHASH_SOFT_DISTANCE = 16
RGB_MAD_MIN = 18.0
PLACEHOLDER_RE = re.compile(r"assets\.gumroad\.com/images/opengraph_image\.png", re.IGNORECASE)

# Snapshot of known registry dHashes (from factory_cover_registry, books_cover_registry, and sibling Cellwork covers
# as of 2026-12-08) so offline/CI tests enforce dHash distance > 10 even without access to /opt/income-engine/data/income.db.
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

# Exact verified numbers from Cellwork's live Wedding Budget Calculator (Total $25,000, 120 guests, 10% reserve = $2,500,
# Allocatable = $22,500; sum of rows = $22,500 / 100.0%).
BUDGET_ROWS: list[dict[str, Any]] = [
    {"category": "Venue & Catering", "share": 45.0, "amount": 10125, "status": "Deposit Paid", "tone": "sage"},
    {"category": "Photography & Video", "share": 12.1, "amount": 2723, "status": "Contract Signed", "tone": "sage"},
    {"category": "Florals & Decor", "share": 9.9, "amount": 2228, "status": "2 Bids Open", "tone": "gold"},
    {"category": "Attire & Beauty", "share": 8.3, "amount": 1856, "status": "Scheduled", "tone": "stone"},
    {"category": "Music & Entertainment", "share": 8.3, "amount": 1856, "status": "Quote Locked", "tone": "sage"},
    {"category": "Print, Ceremony & Misc", "share": 16.4, "amount": 3712, "status": "On Track", "tone": "stone"},
]


def render_cover_html() -> str:
    """Return self-contained 1280x720 HTML/CSS for the Cellwork Wedding Budget & Planning Suite cover."""
    rows_html = []
    for idx, row in enumerate(BUDGET_ROWS, start=1):
        rows_html.append(
            f"""            <tr>
              <td class="row-idx">{idx}</td>
              <td><strong>{html.escape(row['category'])}</strong></td>
              <td class="num mono">{row['share']:.1f}%</td>
              <td class="num mono">${row['amount']:,}</td>
              <td><span class="tag tag-{row['tone']}">{html.escape(row['status'])}</span></td>
            </tr>"""
        )
    ledger_rows = "\n".join(rows_html)
    allocatable_total = sum(r["amount"] for r in BUDGET_ROWS)
    share_total = sum(r["share"] for r in BUDGET_ROWS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500;600&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet" />
<style>
  :root {{
    --claret: #3B1D27;
    --claret-deep: #29121A;
    --claret-line: #5A3140;
    --linen: #F2EEE7;
    --paper: #FFFFFF;
    --paper-soft: #FAF8F4;
    --ink: #22171A;
    --ink-muted: #5F5055;
    --ivory: #FCF9F4;
    --ivory-muted: #DFCCD2;
    --champagne: #DFB472;
    --champagne-soft: #F7ECDA;
    --champagne-ink: #6D4912;
    --sage: #2D644E;
    --sage-soft: #E4F0EA;
    --sage-ink: #1D4A38;
    --stone-soft: #EFEAE4;
    --stone-ink: #4A3D41;
    --grid: #E2DBD2;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  html, body {{
    width: 1280px;
    height: 720px;
    overflow: hidden;
    background: var(--linen);
    font-family: 'DM Sans', 'Liberation Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
  }}

  /* Inverted composition: light workspace left (768px), deep claret editorial right (512px) */
  .frame {{
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 768px 512px;
  }}

  /* Left workspace: live spreadsheet + companion A4 binder strip */
  .workspace {{
    background: var(--linen);
    padding: 22px 30px 22px 32px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }}

  .sheet-window {{
    background: var(--paper);
    border: 1px solid #D5CCC1;
    border-radius: 6px;
    box-shadow: 0 14px 30px rgba(59, 29, 39, 0.10);
    overflow: hidden;
  }}

  .sheet-topbar {{
    background: var(--claret-deep);
    color: var(--ivory);
    padding: 8px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .sheet-file {{
    display: flex;
    align-items: center;
    gap: 9px;
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: -0.01em;
  }}

  .sheet-icon {{
    width: 18px;
    height: 18px;
    background: var(--sage);
    border-radius: 3px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 700;
    color: #FFFFFF;
  }}

  .sheet-dims {{
    font-size: 11.5px;
    color: var(--ivory-muted);
    font-weight: 500;
  }}

  .formula-bar {{
    background: var(--paper-soft);
    border-bottom: 1px solid var(--grid);
    padding: 5px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-family: 'IBM Plex Mono', 'Liberation Mono', monospace;
    font-size: 11.5px;
  }}

  .cell-ref {{
    color: var(--ink);
    font-weight: 600;
    padding: 1px 7px;
    background: #FFFFFF;
    border: 1px solid var(--grid);
    border-radius: 3px;
  }}

  .fx-label {{
    color: var(--ink-muted);
    font-style: italic;
    font-family: Georgia, serif;
    font-size: 13px;
  }}

  .fx-code {{
    color: var(--claret);
    font-weight: 500;
  }}

  .kpi-strip {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    border-bottom: 1px solid var(--grid);
    background: #FDFCFA;
  }}

  .kpi-cell {{
    padding: 10px 15px;
    border-right: 1px solid var(--grid);
  }}

  .kpi-cell:last-child {{
    border-right: none;
  }}

  .kpi-label {{
    font-size: 11.5px;
    color: var(--ink-muted);
    font-weight: 500;
    margin-bottom: 3px;
  }}

  .kpi-num {{
    font-size: 23px;
    font-weight: 700;
    color: var(--ink);
    letter-spacing: -0.025em;
    font-variant-numeric: tabular-nums;
    line-height: 1.1;
  }}

  .kpi-num.accent {{
    color: var(--sage);
  }}

  .kpi-note {{
    margin-top: 2px;
    font-size: 11px;
    color: var(--ink-muted);
  }}

  table.ledger {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
    font-variant-numeric: tabular-nums;
  }}

  table.ledger th {{
    background: #F4EFE8;
    color: var(--ink-muted);
    font-weight: 600;
    text-align: left;
    padding: 5px 11px;
    border-bottom: 1px solid var(--grid);
    border-right: 1px solid var(--grid);
    font-size: 11px;
  }}

  table.ledger th.num,
  table.ledger td.num {{
    text-align: right;
  }}

  table.ledger td {{
    padding: 5.5px 11px;
    border-bottom: 1px solid var(--grid);
    border-right: 1px solid var(--grid);
    color: var(--ink);
  }}

  table.ledger td.row-idx {{
    background: #FAF7F2;
    color: var(--ink-muted);
    text-align: center;
    width: 28px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10.5px;
  }}

  table.ledger td.mono {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
  }}

  table.ledger tr.total-row td {{
    background: #F7F3EC;
    font-weight: 700;
    color: var(--claret);
  }}

  .tag {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 3px;
    font-size: 10.5px;
    font-weight: 600;
  }}

  .tag-sage {{
    background: var(--sage-soft);
    color: var(--sage-ink);
  }}

  .tag-gold {{
    background: var(--champagne-soft);
    color: var(--champagne-ink);
  }}

  .tag-stone {{
    background: var(--stone-soft);
    color: var(--stone-ink);
  }}

  /* Stacked proportional budget allocation bar inside sheet */
  .alloc-panel {{
    padding: 10px 15px 10px 15px;
    background: #FFFFFF;
    border-bottom: 1px solid var(--grid);
  }}

  .alloc-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 7px;
  }}

  .alloc-title {{
    font-size: 12px;
    font-weight: 700;
    color: var(--ink);
  }}

  .alloc-sub {{
    font-size: 11px;
    color: var(--ink-muted);
    font-family: 'IBM Plex Mono', monospace;
  }}

  .alloc-bar {{
    width: 100%;
    height: 12px;
    display: flex;
    border-radius: 3px;
    overflow: hidden;
    gap: 2px;
    background: #FFFFFF;
  }}

  .seg-venue {{ width: 40.5%; background: #3B1D27; }}
  .seg-photo {{ width: 10.9%; background: #7D4456; }}
  .seg-floral {{ width: 8.9%; background: #2D644E; }}
  .seg-attire {{ width: 14.9%; background: #C2914C; }}
  .seg-misc {{ width: 14.8%; background: #9B8D86; }}
  .seg-reserve {{ width: 10.0%; background: #DFB472; }}

  .alloc-legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 7px;
    font-size: 10.5px;
    color: var(--ink-muted);
  }}

  .leg {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }}

  .dot {{
    width: 8px;
    height: 8px;
    border-radius: 2px;
    display: inline-block;
  }}

  .tabs-bar {{
    background: #EFE9E0;
    padding: 5px 10px 0 10px;
    display: flex;
    gap: 4px;
    align-items: flex-end;
    font-size: 10.5px;
  }}

  .tab {{
    padding: 4.5px 9px;
    color: var(--ink-muted);
    font-weight: 500;
    border-radius: 3px 3px 0 0;
  }}

  .tab.active {{
    background: #FFFFFF;
    color: var(--claret);
    font-weight: 700;
    border: 1px solid var(--grid);
    border-bottom: 2px solid var(--claret);
    margin-bottom: -1px;
  }}

  /* Bottom companion strip (clean non-overlapping two-column grid) */
  .companion-strip {{
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 12px;
  }}

  .binder-box {{
    background: #FFFDF9;
    border: 1px solid #D5CCC1;
    border-radius: 6px;
    padding: 12px 15px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .binder-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }}

  .binder-title {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 15.5px;
    font-weight: 700;
    color: var(--ink);
  }}

  .binder-meta {{
    font-size: 11px;
    font-weight: 600;
    color: var(--champagne-ink);
    background: var(--champagne-soft);
    padding: 2.5px 7px;
    border-radius: 3px;
  }}

  .binder-list {{
    display: flex;
    flex-direction: column;
    gap: 5.5px;
    font-size: 11.5px;
    color: var(--ink-muted);
  }}

  .binder-item {{
    display: flex;
    align-items: center;
    gap: 8px;
  }}

  .chk {{
    width: 13px;
    height: 13px;
    border: 1.5px solid var(--sage);
    border-radius: 2px;
    background: var(--sage-soft);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}

  .rsvp-box {{
    background: #FAF7F2;
    border: 1px solid #D5CCC1;
    border-radius: 6px;
    padding: 12px 15px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .rsvp-head {{
    font-size: 13px;
    font-weight: 700;
    color: var(--claret);
    margin-bottom: 8px;
  }}

  .rsvp-rows {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 11.5px;
  }}

  .rsvp-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding-bottom: 4px;
    border-bottom: 1px solid #E8E0D6;
  }}

  .rsvp-row:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}

  .rsvp-k {{
    color: var(--ink-muted);
  }}

  .rsvp-v {{
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 600;
    color: var(--ink);
    font-size: 11px;
  }}

  /* Right editorial panel: deep botanical claret */
  .editorial {{
    background: var(--claret);
    color: var(--ivory);
    padding: 40px 42px 38px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}

  .brand-mark {{
    width: 30px;
    height: 30px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px;
  }}

  .brand-mark span {{
    background: var(--ivory);
    border-radius: 2px;
  }}

  .brand-mark span.accent {{
    background: var(--champagne);
  }}

  .brand-name {{
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ivory);
  }}

  .hero-copy {{
    margin-top: 2px;
  }}

  h1 {{
    font-family: 'Playfair Display', 'Liberation Serif', Georgia, serif;
    font-size: 52px;
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.025em;
    color: var(--ivory);
    margin-bottom: 18px;
  }}

  .subtitle {{
    font-size: 18px;
    line-height: 1.46;
    color: var(--ivory-muted);
    max-width: 410px;
    font-weight: 400;
  }}

  .specs {{
    border-top: 1px solid var(--claret-line);
    padding-top: 20px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}

  .format-row {{
    display: flex;
    gap: 10px;
  }}

  .format-chip {{
    background: var(--claret-deep);
    border: 1px solid var(--claret-line);
    color: var(--ivory);
    font-size: 13.5px;
    font-weight: 600;
    padding: 7.5px 12px;
    border-radius: 4px;
    letter-spacing: -0.01em;
  }}

  .meta-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    align-items: end;
  }}

  .price-val {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 44px;
    font-weight: 700;
    line-height: 1;
    color: var(--champagne);
    font-variant-numeric: lining-nums tabular-nums;
  }}

  .meta-val {{
    font-size: 24px;
    font-weight: 700;
    line-height: 1.15;
    color: var(--ivory);
    letter-spacing: -0.02em;
  }}

  .meta-sub {{
    margin-top: 6px;
    font-size: 13.5px;
    color: var(--ivory-muted);
    line-height: 1.35;
  }}
</style>
</head>
<body>
  <div class="frame">
    <main class="workspace">
      <section class="sheet-window" data-ui="spreadsheet">
        <div class="sheet-topbar">
          <div class="sheet-file">
            <span class="sheet-icon">X</span>
            <span>Cellwork_Wedding_Budget_Suite.xlsx</span>
          </div>
          <div class="sheet-dims">14 Linked Tabs &nbsp;|&nbsp; True-Cost Engine</div>
        </div>

        <div class="formula-bar">
          <span class="cell-ref">D4</span>
          <span class="fx-label">fx</span>
          <span class="fx-code">=($B$2-$B$3)*C4</span>
        </div>

        <div class="kpi-strip">
          <div class="kpi-cell">
            <div class="kpi-label">Total Wedding Budget</div>
            <div class="kpi-num">$25,000</div>
            <div class="kpi-note">120 guests &middot; $208 / guest</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Contingency Reserve</div>
            <div class="kpi-num accent">$2,500</div>
            <div class="kpi-note">10% protected first</div>
          </div>
          <div class="kpi-cell">
            <div class="kpi-label">Allocatable Budget</div>
            <div class="kpi-num">${allocatable_total:,}</div>
            <div class="kpi-note">Across 8 weighted lines</div>
          </div>
        </div>

        <table class="ledger">
          <thead>
            <tr>
              <th></th>
              <th>Budget Category</th>
              <th class="num">Share</th>
              <th class="num">Cap ($)</th>
              <th>Vendor Status</th>
            </tr>
          </thead>
          <tbody>
{ledger_rows}
            <tr class="total-row">
              <td class="row-idx">&Sigma;</td>
              <td>Allocatable Total (+ $2,500 Reserve)</td>
              <td class="num mono">{share_total:.1f}%</td>
              <td class="num mono">${allocatable_total:,}</td>
              <td>$25,000 Balanced</td>
            </tr>
          </tbody>
        </table>

        <div class="alloc-panel">
          <div class="alloc-head">
            <span class="alloc-title">Budget Allocation Breakdown ($25,000 Total)</span>
            <span class="alloc-sub">45% Venue &middot; 10% Reserve Locked</span>
          </div>
          <div class="alloc-bar" aria-label="Proportional wedding budget split">
            <span class="seg-venue"></span>
            <span class="seg-photo"></span>
            <span class="seg-floral"></span>
            <span class="seg-attire"></span>
            <span class="seg-misc"></span>
            <span class="seg-reserve"></span>
          </div>
          <div class="alloc-legend">
            <span class="leg"><span class="dot" style="background:#3B1D27"></span>Venue 40.5%</span>
            <span class="leg"><span class="dot" style="background:#7D4456"></span>Photo 10.9%</span>
            <span class="leg"><span class="dot" style="background:#2D644E"></span>Florals 8.9%</span>
            <span class="leg"><span class="dot" style="background:#C2914C"></span>Attire &amp; Music 14.9%</span>
            <span class="leg"><span class="dot" style="background:#9B8D86"></span>Print &amp; Misc 14.8%</span>
            <span class="leg"><span class="dot" style="background:#DFB472"></span>Reserve 10%</span>
          </div>
        </div>

        <div class="tabs-bar">
          <div class="tab active">Budget Master</div>
          <div class="tab">Vendor Bids</div>
          <div class="tab">Payment Calendar</div>
          <div class="tab">Guest RSVPs</div>
          <div class="tab">Seating Chart</div>
          <div class="tab">12-Mo Timeline</div>
        </div>
      </section>

      <div class="companion-strip">
        <aside class="binder-box">
          <div class="binder-head">
            <span class="binder-title">Printable A4 Planning Binder</span>
            <span class="binder-meta">100 Pages</span>
          </div>
          <div class="binder-list">
            <div class="binder-item">
              <span class="chk"><svg width="9" height="9" viewBox="0 0 10 10"><path d="M1.5 5.2 L4 7.7 L8.5 2.3" fill="none" stroke="#1D4A38" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
              <span>Venue Walk-Through &amp; Vendor Bid Sheets</span>
            </div>
            <div class="binder-item">
              <span class="chk"><svg width="9" height="9" viewBox="0 0 10 10"><path d="M1.5 5.2 L4 7.7 L8.5 2.3" fill="none" stroke="#1D4A38" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
              <span>Deposit Due Calendar &amp; Tipping Worksheet</span>
            </div>
            <div class="binder-item">
              <span class="chk"><svg width="9" height="9" viewBox="0 0 10 10"><path d="M1.5 5.2 L4 7.7 L8.5 2.3" fill="none" stroke="#1D4A38" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
              <span>Seating Chart &amp; RSVP Meal Tracker</span>
            </div>
          </div>
        </aside>

        <aside class="rsvp-box">
          <div class="rsvp-head">Included Suite Parity</div>
          <div class="rsvp-rows">
            <div class="rsvp-row">
              <span class="rsvp-k">Linked Workbook Tabs</span>
              <span class="rsvp-v">14 Tabs</span>
            </div>
            <div class="rsvp-row">
              <span class="rsvp-k">Per-Guest Cost Math</span>
              <span class="rsvp-v">$208 / guest</span>
            </div>
            <div class="rsvp-row">
              <span class="rsvp-k">Offline + Cloud Files</span>
              <span class="rsvp-v">.xlsx + Sheets</span>
            </div>
          </div>
        </aside>
      </div>
    </main>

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
        <h1>Wedding Budget<br />&amp; Planning Suite</h1>
        <p class="subtitle">
          14 linked spreadsheet tabs and a 100-page printable A4 binder for true-cost budgets, vendor bids, RSVPs, and seating charts.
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
            <div class="price-val">$39</div>
            <div class="meta-sub">One-time purchase<br />No subscription</div>
          </div>
          <div>
            <div class="meta-val">EN + DE</div>
            <div class="meta-sub">English &amp; German<br />Instant ZIP download</div>
          </div>
        </div>
      </div>
    </aside>
  </div>
</body>
</html>
"""


def compute_fingerprint(path: Path) -> dict[str, Any]:
    """Compute SHA-256, 64-bit dHash, and 16x16 RGB fingerprint matching books.py & revenue_readiness.py."""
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


def rgb_mad(a: list[int] | None, b: list[int] | None) -> float | None:
    if not a or not b or len(a) != len(b):
        return None
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def load_registry_entries(db_path: Path = ENGINE_DB) -> dict[str, dict[str, Any]]:
    """Load existing entries from factory_cover_registry and books_cover_registry (read-only), merged with snapshot."""
    entries: dict[str, dict[str, Any]] = {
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


def check_uniqueness(
    fp: dict[str, Any], entries: dict[str, dict[str, Any]] | None = None
) -> tuple[bool, int, list[str]]:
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
            elif dist <= DHASH_SOFT_DISTANCE:
                mad = rgb_mad(fp.get("rgb"), other.get("rgb"))
                if mad is not None and mad < RGB_MAD_MIN:
                    problems.append(
                        f"soft dHash {dist} <= {DHASH_SOFT_DISTANCE} & RGB MAD {mad:.1f} < {RGB_MAD_MIN} against {key}"
                    )
    return (not problems), min_dist, problems


def render_cover(out_path: Path = COVER_PATH) -> dict[str, Any]:
    """Render the 1280x720 cover via Playwright (2x supersampled) and downsample to crisp 1280x720 PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "cellwork_wedding_cover"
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
        return html.unescape(m.group(1).strip())
    m2 = re.search(
        r'<meta\s+[^>]*content=["\']([^"\']+)["\'][^>]*property=["\']og:image["\']',
        html_text,
        re.IGNORECASE,
    )
    return html.unescape(m2.group(1).strip()) if m2 else ""


def is_placeholder_og_image(url: str) -> bool:
    return (not url) or bool(PLACEHOLDER_RE.search(url))


def check_live() -> dict[str, Any]:
    req = urllib.request.Request(LISTING_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        status = r.status
        body = r.read().decode("utf-8", "ignore")
    og = extract_og_image(body)
    ok = status == 200 and not is_placeholder_og_image(og)
    return {"url": LISTING_URL, "http_status": status, "og_image": og, "ok": ok}


def upload_cover_api(cover_url: str) -> dict[str, Any]:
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


def write_manifest(fp: dict[str, Any], min_dist: int, live_og: str = "") -> None:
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
        print(
            json.dumps(
                {
                    "ok": ok,
                    "width": fp["width"],
                    "height": fp["height"],
                    "sha256": fp["sha256"],
                    "dhash": fp["dhash"],
                    "min_dhash_distance": min_dist,
                    "problems": problems,
                },
                indent=2,
            )
        )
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
