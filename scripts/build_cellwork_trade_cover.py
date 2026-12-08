#!/usr/bin/env python3
"""Generate, verify, and attach the unique Gumroad cover for Cellwork Trade Bookkeeping Suite.

Product: Cellwork — Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF)
Product ID: D68dp6QdXhRmq6cTPsKCIQ==
Listing URL: https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite
Public Cover URL: https://benthepythondev00.github.io/covers/cellwork-trade-bookkeeping-suite.png

Usage:
  python3 scripts/build_cellwork_trade_cover.py              # render PNG + verify uniqueness
  python3 scripts/build_cellwork_trade_cover.py --check      # verify local PNG + live og:image (read-only)
  python3 scripts/build_cellwork_trade_cover.py --attach     # attach public cover URL via Gumroad API + verify live og:image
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
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
COVER_PATH = REPO_ROOT / "covers" / "cellwork-trade-bookkeeping-suite.png"
PUBLIC_COVER_URL = "https://benthepythondev00.github.io/covers/cellwork-trade-bookkeeping-suite.png"
PRODUCT_ID = "D68dp6QdXhRmq6cTPsKCIQ=="
PRODUCT_SLUG = f"gumroad:{PRODUCT_ID}"
PRODUCT_TITLE = "Cellwork — Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF)"
LISTING_URL = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
GUMROAD_API = "https://api.gumroad.com/v2"
TOKEN_FILE = Path.home() / ".secrets" / "gumroad-token.txt"
ENGINE_DB = Path("/opt/income-engine/data/income.db")

COVER_WIDTH = 1280
COVER_HEIGHT = 720
DHASH_HARD_MAX = 10
DHASH_SOFT_MAX = 16
RGB_MAD_MAX = 18.0

GUMROAD_PLACEHOLDER_RE = re.compile(
    r"(?:assets\.gumroad\.com/images/opengraph_image|gumroad\.com/assets/)",
    re.IGNORECASE,
)

# Real contractor job-costing ledger rows (Job #1042 matches the live Cellwork calculator example).
JOB_ROWS: list[dict[str, Any]] = [
    {"id": "#1042", "job": "Kitchen Panel & Rewire", "quote": 4800, "materials": 1350, "hours": 24, "rate": 65, "oh_pct": 12},
    {"id": "#1043", "job": "Boiler Swap & Flue", "quote": 6250, "materials": 2140, "hours": 22, "rate": 65, "oh_pct": 12},
    {"id": "#1044", "job": "Roof Flashing & Gutter", "quote": 3420, "materials": 890, "hours": 20, "rate": 65, "oh_pct": 12},
    {"id": "#1045", "job": "Commercial Pipe Fit-Out", "quote": 9600, "materials": 3080, "hours": 39, "rate": 65, "oh_pct": 12},
    {"id": "#1046", "job": "Bath Tile & Waterproof", "quote": 5180, "materials": 1420, "hours": 27, "rate": 65, "oh_pct": 12},
]


def compute_ledger(rows: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Compute exact per-job and monthly totals so every figure on the cover is mathematically verified."""
    src = rows if rows is not None else JOB_ROWS
    computed: list[dict[str, Any]] = []
    tot_quote = tot_mat = tot_labor = tot_oh = tot_cost = tot_profit = tot_hours = 0
    for r in src:
        labor = int(r["hours"]) * int(r["rate"])
        direct = int(r["materials"]) + labor
        overhead = round(direct * int(r["oh_pct"]) / 100)
        total_cost = direct + overhead
        profit = int(r["quote"]) - total_cost
        margin = round((profit / int(r["quote"])) * 100, 1)
        computed.append({
            **r,
            "labor": labor,
            "overhead": overhead,
            "total_cost": total_cost,
            "profit": profit,
            "margin": margin,
        })
        tot_quote += int(r["quote"])
        tot_mat += int(r["materials"])
        tot_labor += labor
        tot_oh += overhead
        tot_cost += total_cost
        tot_profit += profit
        tot_hours += int(r["hours"])

    total_margin = round((tot_profit / tot_quote) * 100, 1) if tot_quote else 0.0
    vat_reserve = round(tot_quote * 0.19)
    return {
        "rows": computed,
        "tot_quote": tot_quote,
        "tot_mat": tot_mat,
        "tot_labor": tot_labor,
        "tot_oh": tot_oh,
        "tot_cost": tot_cost,
        "tot_profit": tot_profit,
        "tot_hours": tot_hours,
        "total_margin": total_margin,
        "vat_reserve": vat_reserve,
    }


def build_cover_html() -> str:
    """Return the self-contained 1280x720 HTML document for the Cellwork Trade Bookkeeping cover."""
    ledger = compute_ledger()
    rows_html = []
    for idx, r in enumerate(ledger["rows"]):
        active_cls = " is-active" if idx == 0 else ""
        margin_cls = " margin-strong" if r["margin"] >= 32.0 else " margin-watch"
        rows_html.append(
            f"""<tr class="{active_cls.strip()}">
              <td class="col-id">{html.escape(r['id'])}</td>
              <td class="col-job">{html.escape(r['job'])}</td>
              <td class="num">${r['quote']:,}</td>
              <td class="num">${r['materials']:,}</td>
              <td class="num">${r['labor']:,}</td>
              <td class="num">${r['overhead']:,}</td>
              <td class="num col-profit">${r['profit']:,}</td>
              <td class="num"><span class="margin-cell{margin_cls}">{r['margin']:.1f}%</span></td>
            </tr>"""
        )

    rows_block = "\n".join(rows_html)
    first = ledger["rows"][0]
    target_35 = round(first["total_cost"] / 0.65)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1280, initial-scale=1" />
<title>Cellwork — Small Business &amp; Trade Bookkeeping Suite</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  :root {{
    --ground-dark: #0E1F28;
    --ground-dark-2: #142B37;
    --paper: #F7F9FA;
    --paper-pure: #FFFFFF;
    --paper-tint: #ECF2F5;
    --paper-active: #FEF7EA;
    --ink-light: #F4F7F9;
    --ink-light-muted: #9DB4C0;
    --ink-dark: #10242F;
    --ink-dark-muted: #526A77;
    --accent: #D98218;
    --accent-deep: #B6670C;
    --positive-ink: #146334;
    --positive-bg: #E5F4EB;
    --watch-ink: #8E5108;
    --watch-bg: #FDF2DF;
    --grid-line: #D5E0E6;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  html, body {{
    width: 1280px;
    height: 720px;
    overflow: hidden;
    background: var(--ground-dark);
    font-family: "Plus Jakarta Sans", "Liberation Sans", "DejaVu Sans", sans-serif;
    color: var(--ink-light);
    -webkit-font-smoothing: antialiased;
  }}

  .canvas {{
    width: 1280px;
    height: 720px;
    display: grid;
    grid-template-columns: 484px 796px;
    position: relative;
    background: var(--ground-dark);
  }}

  /* Subtle architectural drafting-table dot ticks on the dark slate panel */
  .left-panel {{
    padding: 44px 36px 40px 48px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    position: relative;
    background-color: var(--ground-dark);
    background-image: radial-gradient(rgba(244, 247, 249, 0.08) 1px, transparent 1px);
    background-size: 24px 24px;
    z-index: 2;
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
    gap: 3px;
    padding: 3px;
    background: var(--ground-dark-2);
    border-radius: 4px;
  }}

  .brand-mark span {{
    display: block;
    background: var(--ink-light);
    border-radius: 1.5px;
  }}

  .brand-mark span:last-child {{
    background: var(--accent);
  }}

  .brand-name {{
    font-size: 21px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ink-light);
  }}

  .headline-block {{
    margin-top: 8px;
  }}

  .accent-bar {{
    width: 52px;
    height: 5px;
    background: var(--accent);
    margin-bottom: 22px;
  }}

  h1 {{
    font-size: 44px;
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.03em;
    color: var(--ink-light);
    margin-bottom: 18px;
  }}

  .subtitle {{
    font-size: 17.5px;
    line-height: 1.52;
    color: var(--ink-light-muted);
    font-weight: 400;
    max-width: 386px;
  }}

  .spec-strip {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
    padding-top: 22px;
    border-top: 2px solid var(--ground-dark-2);
  }}

  .spec-item {{
    background: var(--ground-dark-2);
    padding: 13px 12px;
    border-radius: 4px;
  }}

  .spec-val {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 18px;
    font-weight: 700;
    color: var(--ink-light);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    margin-bottom: 4px;
  }}

  .spec-val.is-accent {{
    color: var(--accent);
  }}

  .spec-lbl {{
    font-size: 11.5px;
    color: var(--ink-light-muted);
    font-weight: 500;
    line-height: 1.25;
    white-space: nowrap;
  }}

  .format-line {{
    margin-top: 14px;
    font-size: 13.5px;
    font-weight: 600;
    color: var(--ink-light);
    letter-spacing: -0.01em;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .format-lang {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 13px;
    font-weight: 700;
    color: var(--accent);
  }}

  /* Right Stage: Real Spreadsheet Workbook + 100-Page Printable A4 Logbook */
  .right-stage {{
    position: relative;
    background: var(--paper-tint);
    padding: 26px 26px 24px 28px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
    overflow: hidden;
  }}

  .workbook {{
    width: 100%;
    background: var(--paper-pure);
    border-radius: 7px;
    box-shadow: -8px 14px 32px rgba(8, 22, 30, 0.16);
    border: 1px solid #C2D2DB;
    overflow: hidden;
    position: relative;
    z-index: 2;
  }}

  .wb-titlebar {{
    background: var(--ground-dark-2);
    color: var(--ink-light);
    padding: 10px 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 600;
  }}

  .wb-file {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 12px;
    color: var(--ink-light);
  }}

  .wb-status {{
    font-size: 11.5px;
    color: #9DD1B2;
    font-weight: 600;
  }}

  .formula-bar {{
    background: var(--paper);
    border-bottom: 1px solid var(--grid-line);
    padding: 8px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 12px;
  }}

  .formula-left {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}

  .cell-ref {{
    background: var(--paper-pure);
    border: 1px solid var(--grid-line);
    padding: 2px 8px;
    border-radius: 3px;
    color: var(--ink-dark);
    font-weight: 700;
  }}

  .fx-tag {{
    color: var(--accent-deep);
    font-weight: 700;
    font-style: italic;
  }}

  .fx-expr {{
    color: var(--ink-dark);
    font-weight: 600;
  }}

  .fx-note {{
    font-family: "Plus Jakarta Sans", "Liberation Sans", sans-serif;
    font-size: 11.5px;
    color: var(--ink-dark-muted);
    font-weight: 600;
  }}

  .sheet-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
    color: var(--ink-dark);
    font-variant-numeric: tabular-nums;
  }}

  .sheet-table thead th {{
    background: #F1F5F8;
    color: var(--ink-dark-muted);
    font-weight: 700;
    font-size: 11px;
    text-align: left;
    padding: 8.5px 8px;
    border-bottom: 1.5px solid #BFCFD8;
    border-right: 1px solid var(--grid-line);
    white-space: nowrap;
  }}

  .sheet-table thead th:last-child,
  .sheet-table tbody td:last-child,
  .sheet-table tfoot td:last-child {{
    border-right: none;
    padding-right: 12px;
  }}

  .sheet-table thead th:first-child,
  .sheet-table tbody td:first-child,
  .sheet-table tfoot td:first-child {{
    padding-left: 12px;
  }}

  .sheet-table thead th.num {{
    text-align: right;
  }}

  .sheet-table tbody td {{
    padding: 8.5px 8px;
    border-bottom: 1px solid var(--grid-line);
    border-right: 1px solid #E3EBF0;
    font-weight: 500;
    white-space: nowrap;
  }}

  .sheet-table tbody tr:nth-child(even) {{
    background: #FAFCFD;
  }}

  .sheet-table tbody tr.is-active {{
    background: var(--paper-active);
    box-shadow: inset 3px 0 0 var(--accent);
  }}

  .col-id {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 11.5px;
    color: var(--ink-dark-muted);
    font-weight: 600;
  }}

  .col-job {{
    font-weight: 700;
    color: var(--ink-dark);
  }}

  .num {{
    text-align: right;
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 12px;
  }}

  .col-profit {{
    font-weight: 700;
    color: var(--ink-dark);
  }}

  .margin-cell {{
    display: inline-block;
    padding: 2px 6px;
    border-radius: 3px;
    font-weight: 700;
    font-size: 11.5px;
  }}

  .margin-strong {{
    background: var(--positive-bg);
    color: var(--positive-ink);
  }}

  .margin-watch {{
    background: var(--watch-bg);
    color: var(--watch-ink);
  }}

  .sheet-table tfoot td {{
    background: #E8EFF3;
    padding: 9.5px 8px;
    font-weight: 800;
    border-top: 2px solid #9FB3BE;
    color: var(--ink-dark);
    font-size: 12px;
  }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    background: var(--paper);
    border-top: 1px solid var(--grid-line);
  }}

  .kpi-box {{
    padding: 12px 13px;
    border-right: 1px solid var(--grid-line);
  }}

  .kpi-box:last-child {{
    border-right: none;
  }}

  .kpi-label {{
    font-size: 11px;
    font-weight: 600;
    color: var(--ink-dark-muted);
    margin-bottom: 3px;
  }}

  .kpi-value {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 19px;
    font-weight: 700;
    color: var(--ink-dark);
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
  }}

  .kpi-value.positive {{
    color: var(--positive-ink);
  }}

  .kpi-sub {{
    font-size: 10.5px;
    color: var(--ink-dark-muted);
    margin-top: 2px;
  }}

  .tab-bar {{
    background: #E2EBF0;
    border-top: 1px solid #C5D4DC;
    display: flex;
    align-items: stretch;
    padding: 0 10px;
    gap: 2px;
  }}

  .sheet-tab {{
    padding: 8px 11px;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ink-dark-muted);
    border-right: 1px solid #CCD8DF;
    white-space: nowrap;
  }}

  .sheet-tab.active {{
    background: var(--paper-pure);
    color: var(--ink-dark);
    font-weight: 700;
    border-top: 3px solid var(--accent);
    margin-top: -1px;
  }}

  /* Bottom strip: ZIP contents card + 100-Page Printable A4 Site Logbook PDF */
  .bottom-cards {{
    display: grid;
    grid-template-columns: 1.08fr 1fr;
    gap: 18px;
    align-items: stretch;
  }}

  .zip-note {{
    background: var(--paper-pure);
    border: 1px solid #C2D2DB;
    border-left: 4px solid var(--accent);
    border-radius: 6px;
    padding: 16px 18px;
    color: var(--ink-dark);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .zip-note-title {{
    font-size: 13.5px;
    font-weight: 800;
    color: var(--ink-dark);
    margin-bottom: 6px;
  }}

  .zip-note-body {{
    font-size: 12.5px;
    line-height: 1.5;
    color: var(--ink-dark-muted);
  }}

  .zip-note-body strong {{
    color: var(--ink-dark);
  }}

  .zip-formats {{
    margin-top: 12px;
    padding-top: 10px;
    border-top: 1px solid #E3EBF0;
    display: flex;
    justify-content: space-between;
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 11.5px;
    font-weight: 600;
    color: var(--ink-dark);
  }}

  .pdf-binder {{
    background: var(--paper-pure);
    border: 1px solid #B7C8D2;
    border-radius: 6px;
    box-shadow: 0 10px 22px rgba(14, 31, 40, 0.12);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}

  .pdf-head {{
    background: var(--ground-dark);
    color: var(--ink-light);
    padding: 10px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}

  .pdf-title {{
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: -0.01em;
  }}

  .pdf-meta {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-size: 11px;
    color: var(--accent);
    font-weight: 600;
  }}

  .pdf-body {{
    padding: 10px 14px 12px;
    color: var(--ink-dark);
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}

  .pdf-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 4.5px 0;
    border-bottom: 1px dashed #CFDCE3;
    font-size: 11.5px;
  }}

  .pdf-row:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}

  .pdf-k {{
    color: var(--ink-dark-muted);
    font-weight: 600;
  }}

  .pdf-v {{
    font-family: "IBM Plex Mono", "DejaVu Sans Mono", monospace;
    font-weight: 700;
    color: var(--ink-dark);
    font-variant-numeric: tabular-nums;
  }}

  .pdf-v.target {{
    color: var(--accent-deep);
  }}
</style>
</head>
<body>
  <div class="canvas">
    <section class="left-panel">
      <div>
        <div class="brand">
          <span class="brand-mark" aria-hidden="true"><span></span><span></span><span></span><span></span></span>
          <span class="brand-name">Cellwork</span>
        </div>

        <div class="headline-block">
          <div class="accent-bar"></div>
          <h1>Small Business &amp;<br />Trade Bookkeeping</h1>
          <p class="subtitle">Job costing, crew labor, VAT reserve, and monthly P&amp;L. Built for offline Excel, Google Sheets, and printable A4 job-site binders.</p>
        </div>
      </div>

      <div>
        <div class="spec-strip">
          <div class="spec-item">
            <div class="spec-val">11 Tabs</div>
            <div class="spec-lbl">Linked formulas</div>
          </div>
          <div class="spec-item">
            <div class="spec-val">100 pp.</div>
            <div class="spec-lbl">Printable A4 PDF</div>
          </div>
          <div class="spec-item">
            <div class="spec-val is-accent">$29</div>
            <div class="spec-lbl">One-time buy</div>
          </div>
        </div>
        <div class="format-line">
          <span>Microsoft Excel (.xlsx) · Google Sheets · PDF</span>
          <span class="format-lang">EN + DE</span>
        </div>
      </div>
    </section>

    <section class="right-stage">
      <div class="workbook" data-ui="workbook">
        <div class="wb-titlebar">
          <span class="wb-file">Cellwork_Trade_Bookkeeping_EN.xlsx</span>
          <span class="wb-status">Offline Excel + Google Sheets Parity</span>
        </div>
        <div class="formula-bar">
          <div class="formula-left">
            <span class="cell-ref">H2</span>
            <span class="fx-tag">fx</span>
            <span class="fx-expr">=(C2-(D2+E2+F2))/C2</span>
          </div>
          <span class="fx-note">Net job margin after 12% shop overhead</span>
        </div>
        <table class="sheet-table">
          <thead>
            <tr>
              <th>Job</th>
              <th>Trade Description</th>
              <th class="num">Quote</th>
              <th class="num">Materials</th>
              <th class="num">Crew</th>
              <th class="num">12% OH</th>
              <th class="num">Net Profit</th>
              <th class="num">Margin</th>
            </tr>
          </thead>
          <tbody>
            {rows_block}
          </tbody>
          <tfoot>
            <tr>
              <td colspan="2">Monthly Totals ({len(ledger['rows'])} Jobs · {ledger['tot_hours']}h)</td>
              <td class="num">${ledger['tot_quote']:,}</td>
              <td class="num">${ledger['tot_mat']:,}</td>
              <td class="num">${ledger['tot_labor']:,}</td>
              <td class="num">${ledger['tot_oh']:,}</td>
              <td class="num">${ledger['tot_profit']:,}</td>
              <td class="num">{ledger['total_margin']:.1f}%</td>
            </tr>
          </tfoot>
        </table>

        <div class="kpi-row">
          <div class="kpi-box">
            <div class="kpi-label">Monthly Revenue</div>
            <div class="kpi-value">${ledger['tot_quote']:,}</div>
            <div class="kpi-sub">5 invoiced jobs</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">Total Job Cost</div>
            <div class="kpi-value">${ledger['tot_cost']:,}</div>
            <div class="kpi-sub">Materials + crew + OH</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">Net Profit</div>
            <div class="kpi-value positive">${ledger['tot_profit']:,}</div>
            <div class="kpi-sub">{ledger['total_margin']:.1f}% net margin</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">VAT Reserve (19%)</div>
            <div class="kpi-value">${ledger['vat_reserve']:,}</div>
            <div class="kpi-sub">Tax set-aside ledger</div>
          </div>
        </div>

        <div class="tab-bar">
          <div class="sheet-tab active">Job Costing</div>
          <div class="sheet-tab">Estimate Calc</div>
          <div class="sheet-tab">Monthly P&amp;L</div>
          <div class="sheet-tab">VAT Reserve</div>
          <div class="sheet-tab">Crew Timesheet</div>
          <div class="sheet-tab">Invoices</div>
        </div>
      </div>

      <div class="bottom-cards">
        <div class="zip-note">
          <div>
            <div class="zip-note-title">Included in Instant ZIP Download</div>
            <div class="zip-note-body">
              <strong>Native .xlsx</strong> for offline job-site pricing, <strong>Google Sheets</strong> import with parity formulas, and a <strong>100-page printable A4 logbook PDF</strong>.
            </div>
          </div>
          <div class="zip-formats">
            <span>English &amp; German Editions</span>
            <span>No Subscription</span>
          </div>
        </div>

        <div class="pdf-binder">
          <div class="pdf-head">
            <span class="pdf-title">Printable Site Logbook PDF</span>
            <span class="pdf-meta">A4 · 100 pp</span>
          </div>
          <div class="pdf-body">
            <div class="pdf-row">
              <span class="pdf-k">Active Job</span>
              <span class="pdf-v">{html.escape(first['id'])} · Kitchen Rewire</span>
            </div>
            <div class="pdf-row">
              <span class="pdf-k">Direct + 12% OH Cost</span>
              <span class="pdf-v">${first['total_cost']:,}</span>
            </div>
            <div class="pdf-row">
              <span class="pdf-k">Net Profit @ ${first['quote']:,}</span>
              <span class="pdf-v">${first['profit']:,} ({first['margin']:.1f}%)</span>
            </div>
            <div class="pdf-row">
              <span class="pdf-k">Quote for 35% Margin</span>
              <span class="pdf-v target">${target_35:,}</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</body>
</html>
"""


def image_fingerprint(path: Path) -> dict[str, Any]:
    """Compute SHA-256, 64-bit perceptual dHash, and 16x16 RGB vector matching books._image_fingerprint."""
    from PIL import Image

    p = Path(path)
    raw = p.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    with Image.open(p) as im:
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
        "sha256": sha,
        "dhash": dhash,
        "rgb": rgb,
        "width": width,
        "height": height,
    }


def dhash_distance(a: str | None, b: str | None) -> int | None:
    if not a or not b:
        return None
    try:
        return (int(str(a), 16) ^ int(str(b), 16)).bit_count()
    except ValueError:
        return None


def rgb_mad(a: list[int] | None, b: list[int] | None) -> float | None:
    if not a or not b or len(a) != len(b):
        return None
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def check_uniqueness(
    fp: dict[str, Any],
    registries: dict[str, dict[str, Any]],
    *,
    own_slug: str = PRODUCT_SLUG,
) -> tuple[bool, list[str], int]:
    """Verify cover uniqueness across factory_cover_registry and books_cover_registry."""
    collisions: list[str] = []
    min_dist = 64
    for reg_name, entries in registries.items():
        if not isinstance(entries, dict):
            continue
        for slug, meta in entries.items():
            if slug == own_slug or not isinstance(meta, dict):
                continue
            other_sha = str(meta.get("sha256") or "").strip().lower()
            if fp.get("sha256") and other_sha and fp["sha256"].lower() == other_sha:
                collisions.append(f"{reg_name}/{slug}: exact sha256 match")
            dist = dhash_distance(fp.get("dhash"), meta.get("dhash"))
            if dist is not None:
                min_dist = min(min_dist, dist)
                if dist <= DHASH_HARD_MAX:
                    collisions.append(f"{reg_name}/{slug}: dHash distance {dist} <= {DHASH_HARD_MAX}")
                elif dist <= DHASH_SOFT_MAX:
                    mad = rgb_mad(fp.get("rgb"), meta.get("rgb"))
                    if mad is not None and mad < RGB_MAD_MAX:
                        collisions.append(
                            f"{reg_name}/{slug}: soft dHash {dist} <= {DHASH_SOFT_MAX} & RGB MAD {mad:.1f} < {RGB_MAD_MAX}"
                        )
    return (len(collisions) == 0), collisions, min_dist


def load_engine_registries(db_path: Path = ENGINE_DB) -> dict[str, dict[str, Any]]:
    """Read factory_cover_registry and books_cover_registry from engine SQLite (read-only)."""
    out: dict[str, dict[str, Any]] = {}
    if not db_path.is_file():
        return out
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        for key in ("factory_cover_registry", "books_cover_registry"):
            row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            out[key] = json.loads(row[0]) if row and row[0] else {}
    finally:
        conn.close()
    return out


def extract_og_image(page_html: str) -> str:
    """Extract og:image content URL from HTML metadata."""
    patterns = [
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
    ]
    for pat in patterns:
        m = re.search(pat, page_html or "", re.IGNORECASE)
        if m:
            return html.unescape(m.group(1).strip())
    return ""


def is_placeholder_og_image(url: str) -> bool:
    return (not url) or bool(GUMROAD_PLACEHOLDER_RE.search(url))


def render_cover(out_path: Path = COVER_PATH) -> Path:
    """Render the 1280x720 cover PNG via headless Chromium in Playwright (~/.pw)."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html_src = build_cover_html()
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_src)
        tmp_html = Path(tmp.name)

    pw_node_modules = str(Path.home() / ".pw" / "node_modules")
    node_script = """
const { chromium } = require("playwright");
const htmlPath = process.argv[1];
const outPath = process.argv[2];
(async () => {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.goto("file://" + htmlPath, { waitUntil: "networkidle", timeout: 25000 }).catch(() => {});
  await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
  await page.waitForTimeout(400);
  await page.screenshot({ path: outPath, type: "png", clip: { x: 0, y: 0, width: 1280, height: 720 } });
  await browser.close();
})();
"""
    env = dict(os.environ)
    env["NODE_PATH"] = pw_node_modules
    try:
        subprocess.run(
            ["node", "-e", node_script, str(tmp_html), str(out_path)],
            env=env,
            check=True,
            timeout=60,
        )
    finally:
        tmp_html.unlink(missing_ok=True)
    return out_path


def load_gumroad_token() -> str:
    tok = os.environ.get("GUMROAD_TOKEN", "").strip()
    if tok:
        return tok
    if TOKEN_FILE.is_file():
        return TOKEN_FILE.read_text(encoding="utf-8").strip()
    raise RuntimeError(f"No Gumroad token found in GUMROAD_TOKEN or {TOKEN_FILE}")


def attach_cover_api(cover_url: str = PUBLIC_COVER_URL) -> dict[str, Any]:
    """Attach the public cover URL to the live Gumroad product via Gumroad v2 API."""
    tok = load_gumroad_token()
    data = urllib.parse.urlencode({"access_token": tok, "url": cover_url}).encode()
    req = urllib.request.Request(
        f"{GUMROAD_API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}/covers",
        data=data,
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def fetch_live_og_image(url: str = LISTING_URL) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "CellworkCoverCheck/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
    return extract_og_image(body)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify local cover uniqueness and live og:image")
    ap.add_argument("--attach", action="store_true", help="Attach public cover URL via Gumroad API and verify og:image")
    ap.add_argument("--cover-url", default=PUBLIC_COVER_URL, help="Public HTTPS cover URL to attach")
    args = ap.parse_args(argv)

    if not args.check and not args.attach:
        render_cover(COVER_PATH)

    if not COVER_PATH.is_file():
        print(json.dumps({"ok": False, "error": f"missing {COVER_PATH}"}))
        return 1

    fp = image_fingerprint(COVER_PATH)
    regs = load_engine_registries()
    unique_ok, collisions, min_dist = check_uniqueness(fp, regs)
    summary = {
        "coverPath": str(COVER_PATH),
        "dimensions": f"{fp['width']}x{fp['height']}",
        "sha256": fp["sha256"],
        "dhash": fp["dhash"],
        "unique": unique_ok,
        "minDhashDistance": min_dist,
        "collisions": collisions,
        "registriesChecked": {k: len(v) for k, v in regs.items()},
    }

    if not unique_ok:
        print(json.dumps({"ok": False, **summary}, indent=2))
        return 1

    if args.attach:
        att = attach_cover_api(args.cover_url)
        og = fetch_live_og_image()
        ok = bool(att.get("success")) and not is_placeholder_og_image(og)
        print(json.dumps({"ok": ok, "attach": att, "liveOgImage": og, **summary}, indent=2))
        return 0 if ok else 1

    if args.check:
        og = fetch_live_og_image()
        ok = unique_ok and not is_placeholder_og_image(og)
        print(json.dumps({"ok": ok, "liveOgImage": og, **summary}, indent=2))
        return 0 if ok else 1

    print(json.dumps({"ok": True, **summary}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
