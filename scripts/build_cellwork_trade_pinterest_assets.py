#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, free Excel starter mirror, Markdown twin, and Pinterest Catalog
feeds (CSV, RSS/XML, JSON) for Cellwork Small Business & Trade Bookkeeping Suite
($29 one-time, Gumroad /l/cellwork-trade-bookkeeping-suite).

Generates under packs/cellwork-trade-bookkeeping-suite/:
  - index.html                                 (Owned-domain Product Rich Pin landing page)
  - guide/index.html                           (Owned-domain Article Rich Pin setup guide)
  - cellwork-trade-pl-starter.xlsx             (Ungated free Quarter P&L & Job-Costing starter)
  - pinterest-catalog.csv                      (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                     (Structured catalog manifest + SHA256 + dHashes)
  - pin-job-costing-ledger-2x3.png/.webp       (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-11-tab-workflow-map-2x3.png/.webp
  - pin-3yr-cost-comparison-2x3.png/.webp
And Markdown twin:
  - packs/cellwork-trade-bookkeeping-suite.md

Usage:
  python3 scripts/build_cellwork_trade_pinterest_assets.py --dry-run
  python3 scripts/build_cellwork_trade_pinterest_assets.py --write
  python3 scripts/build_cellwork_trade_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "cellwork-trade-bookkeeping-suite"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"
STARTER_SRC = ROOT / "cellwork" / "trade-bookkeeping" / "cellwork-trade-pl-starter.xlsx"
STARTER_FILENAME = "cellwork-trade-pl-starter.xlsx"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
STARTER_URL = f"{CANONICAL}{STARTER_FILENAME}"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
GUMROAD_BUNDLE_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
GUMROAD_PRODUCT_ID = "D68dp6QdXhRmq6cTPsKCIQ=="
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

PRODUCT_NAME = "Cellwork Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF)"
SHORT_NAME = "Cellwork Trade Bookkeeping Suite"
BRAND = "Cellwork"
PRICE_USD = 29
PRICE_STR = "29.00"
BUNDLE_PRICE_USD = 79
TAB_COUNT = 11
PDF_PAGES = 100

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing Cellwork covers and sibling Pinterest pin dHashes (must keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "cover-cellwork-all-three-suite": "02a4df4d4d4d4d6d",
    "cover-cellwork-debt-snowball-suite": "c8ca4a4b4b494cca",
    "cover-cellwork-trade-bookkeeping-suite": "ce4b4549484e4e49",
    "cover-cellwork-wedding-suite": "ee2d2d2dad8d2d2d",
    "ecom-pin-n8n-shopify-pipeline": "2d2df2dcf2b3caac",
    "ecom-pin-saas-cost-benchmark": "6b738388b0259911",
    "ecom-pin-sku-audit-sheet": "66e19a5355434945",
    "wholesaler-pin-deal-pipeline": "82b0a4ea48888086",
    "wholesaler-pin-roi-comparison": "696d82b29898a646",
    "wholesaler-pin-workflow-architecture": "7b5f4e4f4f4b2d59",
    "snapchat-pin-n8n-change-review-flow": "616d715977638c29",
    "snapchat-pin-story-schema-change-log": "8682b89d919a1a83",
    "snapchat-pin-year1-social-ops-benchmark": "86a28784849a9a03",
    "yahoo-pin-ledger-schema": "b1a69aa223238292",
    "yahoo-pin-n8n-sync-architecture": "514d7d5b4f6d3659",
    "yahoo-pin-year1-cost-benchmark": "a6a62383869a9a23",
}

# Exact worked trade jobs matching covers/cellwork-trade-bookkeeping-suite.png
WORKED_JOBS: list[dict[str, Any]] = [
    {"id": "#1042", "job": "Kitchen Panel & Rewire", "trade": "Electrical", "quote": 4800, "materials": 1350, "hours": 24, "rate": 65, "oh_pct": 12},
    {"id": "#1043", "job": "Boiler Swap & Flue", "trade": "Plumbing & HVAC", "quote": 6250, "materials": 2140, "hours": 22, "rate": 65, "oh_pct": 12},
    {"id": "#1044", "job": "Roof Flashing & Gutter", "trade": "Roofing", "quote": 3420, "materials": 890, "hours": 20, "rate": 65, "oh_pct": 12},
    {"id": "#1045", "job": "Commercial Pipe Fit-Out", "trade": "Mechanical", "quote": 9600, "materials": 3080, "hours": 39, "rate": 65, "oh_pct": 12},
    {"id": "#1046", "job": "Bath Tile & Waterproof", "trade": "Tiling & Finish", "quote": 5180, "materials": 1420, "hours": 27, "rate": 65, "oh_pct": 12},
]

# Quarter P&L worked example matching cellwork-trade-pl-starter.xlsx
QUARTER_PL_ROWS: list[tuple[str, str, str]] = [
    ("Job revenue", "$48,000", "Input cell (example quarter)"),
    ("Other income", "$1,200", "Input cell (callouts, scrap recovery)"),
    ("Total income", "$49,200", "=SUM(B4:B5)"),
    ("Less direct job costs", "$30,600", "Materials $9,600 + subs $4,200 + crew $16,800"),
    ("Gross profit", "$18,600", "=B6-B10 (37.8% gross margin)"),
    ("Less shop overhead (7 lines)", "$6,600", "Van, insurance, tools, shop rent, admin"),
    ("Operating profit", "$12,000", "=B11-B20 (24.4% operating margin)"),
]

SUITE_TABS: list[tuple[str, str, str]] = [
    ("Job Costing", "Per-job materials, crew hours, shop overhead %, net profit and margin %", "Links directly to Estimate Calc & Crew Timesheet"),
    ("Estimate Calculator", "Quote builder with materials markup, labor burden and target-margin check", "Matches quoted figures against finished job actuals"),
    ("Materials Markup", "Supplier cost log, waste buffer and markup multiplier per line item", "Feeds direct material cost into Job Costing"),
    ("Labor Burden", "Hourly wage, payroll tax, insurance and productive hours capacity", "Calculates true crew cost per hour"),
    ("Income Ledger", "Invoice payments, deposits and callout fees by date and trade", "Rolls into Monthly P&L revenue lines"),
    ("Expense Ledger", "Materials receipts, subcontractor bills, fuel, van and shop overhead", "Splits direct job costs from fixed overhead"),
    ("Monthly P&L", "12-month revenue, COGS, gross profit, overhead and operating profit", "Auto-sums from Income and Expense ledgers"),
    ("VAT & Tax Reserve", "Dedicated reserve ledger tracking collected VAT and quarterly set-aside", "Flags cash owed before you spend it"),
    ("Invoices", "Job invoice register with issue date, due date, balance and status", "Tracks paid, open and overdue client bills"),
    ("Receivables", "Aging summary for unpaid balances across 0-30, 31-60 and 60+ days", "Keeps cash flow visible per client"),
    ("Crew Timesheet", "Weekly hours per worker and job ID allocated back to each project", "Drives real labor dollars into Job Costing"),
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "cellwork-trade-pin-01-ledger",
        "stem": "pin-job-costing-ledger-2x3",
        "rich_pin_type": "product",
        "destination": CANONICAL,
        "utm_content": "pin_job_costing_ledger",
        "title": "Trade Job-Costing & Bookkeeping Spreadsheet ($29 Once) | Cellwork",
        "pin_title": "Trade Job-Costing & Bookkeeping Spreadsheet ($29 Once | Excel + Sheets)",
        "description": (
            "Track per-job profit, materials markup, crew hours, 12% shop overhead, monthly P&L, and 19% VAT reserve "
            "across 11 linked tabs. Works offline in Excel & Google Sheets plus a 100-page A4 printable job-site logbook PDF. "
            "Includes a free Quarter P&L Excel starter download and 60-day money-back guarantee."
        ),
        "alt": (
            "Vertical 2:3 Cellwork Trade Bookkeeping spreadsheet preview showing formula bar H2, five worked contractor jobs "
            "totaling $29,250 revenue, $9,695 net profit at 33.1% margin, $5,558 VAT reserve, and $29 one-time price."
        ),
        "caption": "2:3 Product Pin: Live job-costing ledger, formula bar, 5 worked trade jobs, and $29 one-time suite.",
        "custom_label_0": "trade_bookkeeping",
        "custom_label_1": "job_costing_ledger",
    },
    {
        "id": "cellwork-trade-pin-02-workflow",
        "stem": "pin-11-tab-workflow-map-2x3",
        "rich_pin_type": "article",
        "destination": GUIDE_CANONICAL,
        "utm_content": "pin_11_tab_workflow_map",
        "title": "11-Tab Contractor Bookkeeping Flow: Excel, Google Sheets & A4 PDF Guide",
        "pin_title": "How 11 Linked Trade Bookkeeping Tabs Automate Monthly P&L & Tax Reserve",
        "description": (
            "See how contractor estimates, crew timesheets, and materials markup flow automatically into per-job profit, "
            "income and expense ledgers, monthly P&L, and VAT reserve without monthly accounting subscriptions. "
            "Step-by-step Excel and Google Sheets setup guide plus free .xlsx starter."
        ),
        "alt": (
            "Vertical 2:3 dark blueprint workflow map illustrating how 11 linked Cellwork spreadsheet tabs connect "
            "Estimate Calculator, Crew Timesheet, and Materials Markup to Monthly P&L, VAT Reserve, and 100-page A4 PDF."
        ),
        "caption": "2:3 Article Pin: 11-tab linked bookkeeping workflow from job estimate to monthly P&L and VAT reserve.",
        "custom_label_0": "setup_guide",
        "custom_label_1": "11_tab_workflow",
    },
    {
        "id": "cellwork-trade-pin-03-cost",
        "stem": "pin-3yr-cost-comparison-2x3",
        "rich_pin_type": "product",
        "destination": CANONICAL,
        "utm_content": "pin_3yr_cost_comparison",
        "title": "Contractor Bookkeeping 3-Year Cost: $29 Once vs $297-$684 Subscriptions",
        "pin_title": "Contractor Bookkeeping 3-Year Cost: $29 Once vs $297-$684 SaaS Rent",
        "description": (
            "Honest 3-year bookkeeping cost breakdown for trades and solo shops: Cellwork Trade Suite ($29 once) vs "
            "Tiller Money ($297 over 3 years at $99/yr) vs Wave Pro ($570-$684 over 3 years). Own your offline Excel, "
            "Google Sheets, and 100-page printable PDF binder with zero recurring fees."
        ),
        "alt": (
            "Vertical 2:3 editorial cost comparison chart showing Cellwork Trade Suite at $29 once over 3 years versus "
            "Tiller Money at $297 and Wave Pro at $684, with offline Excel, Google Sheets, and A4 PDF feature breakdown."
        ),
        "caption": "2:3 Comparison Pin: Verified 3-year bookkeeping cost ($29 once vs Tiller $297 and Wave Pro $684).",
        "custom_label_0": "cost_comparison",
        "custom_label_1": "zero_subscription",
    },
]

FAQS: list[tuple[str, str]] = [
    (
        "Do I need Microsoft Excel to use the Cellwork Trade Bookkeeping Suite?",
        "No. Both the free Quarter P&L starter and the full 11-tab suite work in Microsoft Excel (.xlsx) and in Google Sheets (free with a Google account). In Google Sheets, choose File, Import, Upload and select the .xlsx workbook to keep every formula intact. The 100-page A4 job-site logbook PDF needs no spreadsheet software at all.",
    ),
    (
        "How does per-job profit margin allocation work inside the workbook?",
        "Each job row pulls direct materials with markup, crew hours times hourly labor rate, and your shop overhead percentage (12% in the worked example). The formula H2 = (C2 - (D2 + E2 + F2)) / C2 computes net profit dollars and margin percent per job while rolling monthly totals into the P&L and VAT reserve tabs.",
    ),
    (
        "What is the difference between the free starter and the paid $29 suite?",
        "The free download on this page gives you a real 3-tab workbook (README, one Quarter P&L, and 3 worked jobs on Job Costing) with no email wall or account required. The $29 suite expands that foundation into 11 linked tabs covering all 12 months, an estimate calculator, materials markup, labor burden, VAT and tax reserve, invoices, receivables, a crew timesheet, and a 100-page printable A4 logbook PDF in both English and German.",
    ),
    (
        "How does Cellwork compare to Wave Pro or Tiller Money over 3 years?",
        "Wave Pro costs $19/month or $190/year ($570 to $684 over 3 years, verified on waveapps.com/pricing) and gives you hosted accounting, bank feeds, and online card payments. Tiller Money costs $99/year ($297 over 3 years, verified on tiller.com) for automated daily bank feeds into Google Sheets and Excel. Cellwork is a $29 one-time file purchase built specifically for offline trade job costing, crew hours, and printable site logs without recurring billing.",
    ),
    (
        "Are both English and German editions included in one purchase?",
        "Yes. One ZIP download on Gumroad delivers the Excel workbook (.xlsx), the Google Sheets import workbook, and the 100-page A4 printable job-site estimate and invoice logbook PDF in both English and German.",
    ),
    (
        "What happens if I break a formula or decide the suite does not fit my trade?",
        "Keep the downloaded ZIP file untouched and work on a duplicate copy so you can always start clean in seconds. If the paid suite does not fit your shop after trying it, Gumroad purchases carry a 60-day money-back guarantee.",
    ),
]


def compute_worked_ledger() -> dict[str, Any]:
    """Compute mathematically exact per-job and monthly totals for all 5 trade jobs."""
    rows: list[dict[str, Any]] = []
    tot_quote = tot_mat = tot_labor = tot_oh = tot_cost = tot_profit = tot_hours = 0
    for r in WORKED_JOBS:
        labor = int(r["hours"]) * int(r["rate"])
        direct = int(r["materials"]) + labor
        overhead = round(direct * int(r["oh_pct"]) / 100)
        total_cost = direct + overhead
        profit = int(r["quote"]) - total_cost
        margin = round((profit / int(r["quote"])) * 100, 1)
        rows.append(
            {
                **r,
                "labor": labor,
                "direct": direct,
                "overhead": overhead,
                "total_cost": total_cost,
                "profit": profit,
                "margin": margin,
            }
        )
        tot_quote += int(r["quote"])
        tot_mat += int(r["materials"])
        tot_labor += labor
        tot_oh += overhead
        tot_cost += total_cost
        tot_profit += profit
        tot_hours += int(r["hours"])
    total_margin = round((tot_profit / tot_quote) * 100, 1)
    vat_reserve = round(tot_quote * 0.19)
    return {
        "rows": rows,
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


def dhash(image_path: Path) -> str:
    """Compute 64-bit difference hash (16 hex chars) for duplicate detection."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
        px = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    bits = []
    for r in range(8):
        for c in range(8):
            bits.append("1" if px[r * 9 + c] > px[r * 9 + c + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pin_utm_url(destination: str, utm_content: str) -> str:
    q = urllib.parse.urlencode(
        {
            "utm_source": "pinterest",
            "utm_medium": "visual_pin",
            "utm_campaign": SLUG,
            "utm_content": utm_content,
        }
    )
    return f"{destination}?{q}"


def _pin_save_button_url(pin: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": _pin_utm_url(pin["destination"], pin["utm_content"]),
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pin_title']} | {pin['description']}"[:480],
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _pin_font_head() -> str:
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800'
        '&family=Space+Grotesk:wght@600;700&display=swap">'
    )


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Light drafting-paper Trade Job-Costing & Formula Ledger Pin."""
    ledger = compute_worked_ledger()
    rows_html = []
    for idx, r in enumerate(ledger["rows"]):
        row_cls = "active-row" if idx == 0 else ""
        m_cls = "m-strong" if r["margin"] >= 32.0 else "m-watch"
        rows_html.append(
            f'<tr class="{row_cls}">'
            f'<td class="mono id-col">{html.escape(r["id"])}</td>'
            f'<td class="job-col"><strong>{html.escape(r["job"])}</strong><span>{html.escape(r["trade"])}</span></td>'
            f'<td class="mono num">${r["quote"]:,}</td>'
            f'<td class="mono num">${r["materials"]:,}</td>'
            f'<td class="mono num">${r["labor"]:,}</td>'
            f'<td class="mono num profit-val">${r["profit"]:,}</td>'
            f'<td class="mono num"><span class="m-tag {m_cls}">{r["margin"]:.1f}%</span></td>'
            f"</tr>"
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F4F6F8; color: #0F1722;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .page {{
    width: 1400px; height: 2100px;
    display: flex; flex-direction: column;
    background: #F4F6F8;
  }}
  .top-band {{
    background: #0F1722; color: #FFFFFF;
    padding: 58px 72px 54px;
    border-bottom: 10px solid #D97706;
  }}
  .brand-row {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 30px;
  }}
  .brand-mark {{
    display: flex; align-items: center; gap: 18px;
    font-family: 'Space Grotesk', sans-serif; font-size: 38px; font-weight: 700;
    letter-spacing: -0.02em;
  }}
  .grid-icon {{
    width: 44px; height: 44px; display: grid; grid-template-columns: 1fr 1fr; gap: 5px;
  }}
  .grid-icon span {{ background: #FFFFFF; display: block; }}
  .grid-icon span.amber {{ background: #E58A1E; }}
  .price-flag {{
    background: #E58A1E; color: #0F1722;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 34px;
    padding: 12px 28px;
  }}
  .top-band h1 {{
    font-family: 'Space Grotesk', sans-serif; font-weight: 700;
    font-size: 86px; line-height: 1.02; letter-spacing: -0.03em;
    max-width: 1180px; margin-bottom: 22px;
  }}
  .top-band p {{
    font-size: 32px; line-height: 1.38; color: #CBD5E1; max-width: 1140px;
  }}
  .canvas {{
    flex: 1; padding: 54px 68px 46px;
    display: flex; flex-direction: column; gap: 36px;
  }}
  .sheet-window {{
    background: #FFFFFF; border: 4px solid #0F1722;
    display: flex; flex-direction: column;
  }}
  .sheet-bar {{
    background: #1B2738; color: #FFFFFF;
    padding: 20px 30px; display: flex; justify-content: space-between; align-items: center;
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 600;
  }}
  .sheet-bar .parity {{ color: #7DD3A8; }}
  .fx-bar {{
    background: #EAEFF4; border-bottom: 3px solid #CBD5E1;
    padding: 18px 30px; display: flex; align-items: center; gap: 22px;
    font-family: 'JetBrains Mono', monospace; font-size: 25px;
  }}
  .fx-cell {{
    background: #FFFFFF; border: 2px solid #94A3B8; padding: 6px 18px;
    font-weight: 700; color: #0F1722;
  }}
  .fx-glyph {{ color: #C26A0A; font-weight: 700; font-style: italic; }}
  .fx-formula {{ color: #0F1722; font-weight: 600; }}
  table {{ width: 100%; border-collapse: collapse; }}
  thead th {{
    background: #F8FAFC; border-bottom: 3px solid #0F1722;
    padding: 18px 18px; text-align: left; font-size: 22px; font-weight: 700;
    color: #334155;
  }}
  thead th.num {{ text-align: right; }}
  tbody td {{
    padding: 20px 18px; border-bottom: 2px solid #E2E8F0;
    font-size: 24px; vertical-align: middle;
  }}
  tbody tr.active-row td {{ background: #FEF6E7; }}
  tbody tr.active-row td:first-child {{ box-shadow: inset 8px 0 0 #D97706; }}
  .mono {{ font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }}
  .num {{ text-align: right; }}
  .id-col {{ color: #475569; font-weight: 600; }}
  .job-col strong {{ display: block; font-size: 25px; color: #0F1722; font-weight: 700; }}
  .job-col span {{ display: block; font-size: 20px; color: #475569; margin-top: 2px; }}
  .profit-val {{ font-weight: 700; color: #0F1722; }}
  .m-tag {{
    display: inline-block; padding: 6px 14px; font-weight: 700; font-size: 23px;
  }}
  .m-strong {{ background: #DCFCE7; color: #14532D; }}
  .m-watch {{ background: #FEF3C7; color: #92400E; }}
  tfoot td {{
    background: #EAEFF4; border-top: 4px solid #0F1722;
    padding: 22px 18px; font-size: 25px; font-weight: 700; color: #0F1722;
  }}
  .tab-strip {{
    display: flex; background: #E2E8F0; border-top: 3px solid #0F1722;
  }}
  .tab {{
    padding: 18px 24px; font-size: 22px; font-weight: 700; color: #334155;
    border-right: 2px solid #CBD5E1;
  }}
  .tab.is-active {{
    background: #FFFFFF; color: #0F1722;
    box-shadow: inset 0 -6px 0 #D97706;
  }}
  .summary-strip {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px;
  }}
  .metric-box {{
    background: #FFFFFF; border: 4px solid #0F1722; padding: 28px 30px;
  }}
  .metric-box.dark {{ background: #0F1722; color: #FFFFFF; }}
  .m-label {{ font-size: 23px; font-weight: 600; color: #475569; margin-bottom: 10px; }}
  .metric-box.dark .m-label {{ color: #CBD5E1; }}
  .m-val {{
    font-family: 'Space Grotesk', sans-serif; font-size: 56px; font-weight: 700;
    line-height: 1.05; letter-spacing: -0.02em; font-variant-numeric: tabular-nums;
  }}
  .m-val.green {{ color: #157347; }}
  .m-val.amber {{ color: #E58A1E; }}
  .m-sub {{ font-size: 22px; color: #475569; margin-top: 8px; }}
  .metric-box.dark .m-sub {{ color: #94A3B8; }}
  .logbook-strip {{
    background: #0F1722; color: #FFFFFF; border: 4px solid #0F1722;
    padding: 28px 34px; display: flex; justify-content: space-between; align-items: center; gap: 24px;
  }}
  .logbook-left strong {{
    display: block; font-family: 'Space Grotesk', sans-serif; font-size: 30px; color: #E58A1E;
    margin-bottom: 6px;
  }}
  .logbook-left span {{ display: block; font-size: 22px; color: #CBD5E1; }}
  .logbook-nums {{
    display: flex; gap: 36px; font-family: 'JetBrains Mono', monospace;
  }}
  .logbook-nums div span {{ display: block; font-size: 19px; color: #94A3B8; margin-bottom: 4px; }}
  .logbook-nums div strong {{ display: block; font-size: 30px; color: #FFFFFF; }}
  .logbook-nums div strong.target {{ color: #E58A1E; }}
  .footer-band {{
    margin-top: auto;
    display: flex; justify-content: space-between; align-items: center; gap: 24px;
    padding-top: 24px; border-top: 4px solid #0F1722;
    font-size: 23px; font-weight: 700; white-space: nowrap;
  }}
  .footer-band .url {{ font-family: 'JetBrains Mono', monospace; color: #C26A0A; font-size: 21px; white-space: nowrap; }}
</style>
</head>
<body>
<div class="page">
  <div class="top-band">
    <div class="brand-row">
      <div class="brand-mark">
        <div class="grid-icon"><span></span><span></span><span></span><span class="amber"></span></div>
        <span>Cellwork Trade Suite</span>
      </div>
      <div class="price-flag">$29 Once | No Subscription</div>
    </div>
    <h1>Job-costing ledger built for trades</h1>
    <p>11 linked Excel &amp; Google Sheets tabs plus a 100-page printable A4 job-site logbook PDF in English and German.</p>
  </div>
  <div class="canvas">
    <div class="sheet-window">
      <div class="sheet-bar">
        <span>Cellwork_Trade_Bookkeeping_EN.xlsx</span>
        <span class="parity">Excel + Google Sheets Formula Parity</span>
      </div>
      <div class="fx-bar">
        <span class="fx-cell">H2</span>
        <span class="fx-glyph">fx</span>
        <span class="fx-formula">=(C2-(D2+E2+F2))/C2</span>
      </div>
      <table>
        <thead>
          <tr>
            <th>Job</th>
            <th>Trade Description</th>
            <th class="num">Quote</th>
            <th class="num">Materials</th>
            <th class="num">Crew</th>
            <th class="num">Net Profit</th>
            <th class="num">Margin</th>
          </tr>
        </thead>
        <tbody>
          {''.join(rows_html)}
        </tbody>
        <tfoot>
          <tr>
            <td colspan="2">Monthly Totals (5 Jobs, {ledger['tot_hours']} Crew Hours)</td>
            <td class="mono num">${ledger['tot_quote']:,}</td>
            <td class="mono num">${ledger['tot_mat']:,}</td>
            <td class="mono num">${ledger['tot_labor']:,}</td>
            <td class="mono num">${ledger['tot_profit']:,}</td>
            <td class="mono num">{ledger['total_margin']:.1f}%</td>
          </tr>
        </tfoot>
      </table>
      <div class="tab-strip">
        <div class="tab is-active">Job Costing</div>
        <div class="tab">Estimate Calc</div>
        <div class="tab">Monthly P&amp;L</div>
        <div class="tab">VAT Reserve</div>
        <div class="tab">Crew Timesheet</div>
        <div class="tab">Invoices</div>
      </div>
    </div>

    <div class="summary-strip">
      <div class="metric-box">
        <div class="m-label">5-Job Net Profit</div>
        <div class="m-val green">${ledger['tot_profit']:,}</div>
        <div class="m-sub">{ledger['total_margin']:.1f}% after 12% shop overhead</div>
      </div>
      <div class="metric-box">
        <div class="m-label">VAT Reserve (19%)</div>
        <div class="m-val">${ledger['vat_reserve']:,}</div>
        <div class="m-sub">Set-aside tracked per invoice</div>
      </div>
      <div class="metric-box dark">
        <div class="m-label">Included Download</div>
        <div class="m-val amber">11 Tabs</div>
        <div class="m-sub">Excel, Sheets + 100p A4 PDF</div>
      </div>
    </div>

    <div class="logbook-strip">
      <div class="logbook-left">
        <strong>Printable Job-Site Logbook PDF (A4, 100 Pages)</strong>
        <span>Write field quotes &amp; material tickets on paper, then log weekly totals into Excel or Google Sheets.</span>
      </div>
      <div class="logbook-nums">
        <div><span>#1042 Total Cost</span><strong>$3,259</strong></div>
        <div><span>35% Margin Quote</span><strong class="target">$5,014</strong></div>
      </div>
    </div>

    <div class="footer-band">
      <span>Free Quarter P&amp;L Starter (.xlsx) | 60-Day Guarantee</span>
      <span class="url">listingrail.com/packs/cellwork-trade-bookkeeping-suite</span>
    </div>
  </div>
</div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): Deep blueprint slate 11-Tab Linked Bookkeeping Architecture Pin."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #0B131E; color: #F8FAFC;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .page {{
    width: 1400px; height: 2100px;
    padding: 64px 72px 54px;
    display: flex; flex-direction: column;
    background-color: #0B131E;
    background-image:
      linear-gradient(rgba(148, 163, 184, 0.08) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.08) 1px, transparent 1px);
    background-size: 48px 48px;
  }}
  .head-row {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 28px; border-bottom: 3px solid #233349;
    margin-bottom: 40px;
  }}
  .brand {{
    font-family: 'Space Grotesk', sans-serif; font-size: 34px; font-weight: 700;
    color: #E58A1E;
  }}
  .spec-code {{
    font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #94A3B8;
  }}
  h1 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 84px; line-height: 1.03;
    letter-spacing: -0.03em; font-weight: 700; color: #FFFFFF;
    margin-bottom: 22px; max-width: 1180px;
  }}
  .lead {{
    font-size: 31px; line-height: 1.4; color: #CBD5E1; max-width: 1120px;
    margin-bottom: 48px;
  }}
  .stage {{
    background: #131F30; border: 3px solid #2A3F5C; padding: 34px 38px;
  }}
  .stage.core {{ border-color: #E58A1E; background: #162438; }}
  .stage.out {{ border-color: #22C55E; background: #102422; }}
  .stage-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 24px;
  }}
  .stage-title {{
    font-family: 'Space Grotesk', sans-serif; font-size: 38px; font-weight: 700;
    color: #FFFFFF;
  }}
  .stage.core .stage-title {{ color: #F5B041; }}
  .stage.out .stage-title {{ color: #6EE7B7; }}
  .stage-note {{
    font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #94A3B8;
  }}
  .tabs-row {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;
  }}
  .tabs-row.four {{ grid-template-columns: repeat(2, 1fr); }}
  .tab-node {{
    background: #0B131E; border: 2px solid #334A69; padding: 22px 24px;
  }}
  .stage.core .tab-node {{ border-color: #9A5B13; }}
  .stage.out .tab-node {{ border-color: #1F6B4B; }}
  .tab-name {{
    font-family: 'Space Grotesk', sans-serif; font-size: 28px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 8px;
  }}
  .tab-desc {{
    font-size: 22px; line-height: 1.35; color: #CBD5E1;
  }}
  .connector {{
    display: flex; align-items: center; justify-content: center;
    height: 76px; gap: 20px;
  }}
  .arrow-stem {{
    width: 6px; height: 52px; background: #E58A1E; position: relative;
  }}
  .arrow-stem::after {{
    content: ''; position: absolute; bottom: -12px; left: -11px;
    border-left: 14px solid transparent; border-right: 14px solid transparent;
    border-top: 16px solid #E58A1E;
  }}
  .conn-label {{
    font-family: 'JetBrains Mono', monospace; font-size: 23px; font-weight: 600;
    background: #1B2B40; color: #F8FAFC; padding: 10px 22px; border: 2px solid #334A69;
  }}
  .deliverable-bar {{
    margin-top: 38px;
    background: #E58A1E; color: #0B131E;
    padding: 30px 38px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .deliv-left strong {{
    display: block; font-family: 'Space Grotesk', sans-serif;
    font-size: 38px; font-weight: 700; line-height: 1.1;
  }}
  .deliv-left span {{ display: block; font-size: 24px; font-weight: 600; margin-top: 6px; }}
  .deliv-right {{
    font-family: 'JetBrains Mono', monospace; font-size: 34px; font-weight: 700;
    background: #0B131E; color: #FFFFFF; padding: 16px 28px;
    white-space: nowrap; flex-shrink: 0;
  }}
  .foot {{
    margin-top: auto; padding-top: 26px;
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    font-size: 21px; color: #94A3B8; white-space: nowrap;
  }}
  .foot .url {{ font-family: 'JetBrains Mono', monospace; color: #F8FAFC; font-weight: 600; font-size: 20px; white-space: nowrap; }}
</style>
</head>
<body>
<div class="page">
  <div class="head-row">
    <div class="brand">Cellwork Bookkeeping Blueprint</div>
    <div class="spec-code">11 Linked Tabs | EN + DE | Offline .xlsx + Sheets</div>
  </div>
  <h1>Enter each job once. Watch 11 tabs update.</h1>
  <p class="lead">Every estimate, supplier receipt, and crew hour flows cleanly into per-job profit, monthly P&amp;L, and quarterly VAT reserves.</p>

  <div class="stage">
    <div class="stage-head">
      <div class="stage-title">Stage 1: Field &amp; Quote Inputs</div>
      <div class="stage-note">Yellow input cells only</div>
    </div>
    <div class="tabs-row">
      <div class="tab-node">
        <div class="tab-name">Estimate Calculator</div>
        <div class="tab-desc">Quote price, scope &amp; target margin check before work starts.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">Materials Markup</div>
        <div class="tab-desc">Supplier unit costs, waste buffer &amp; job material totals.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">Crew Timesheet + Burden</div>
        <div class="tab-desc">Weekly worker hours multiplied by loaded hourly labor cost.</div>
      </div>
    </div>
  </div>

  <div class="connector">
    <div class="arrow-stem"></div>
    <div class="conn-label">Live SUMIFS + Overhead Allocation Formulas (Zero Copy-Paste)</div>
  </div>

  <div class="stage core">
    <div class="stage-head">
      <div class="stage-title">Stage 2: Core Job &amp; Cash Ledgers</div>
      <div class="stage-note">Real-time margin per job</div>
    </div>
    <div class="tabs-row four">
      <div class="tab-node">
        <div class="tab-name">Per-Job Costing &amp; Margin</div>
        <div class="tab-desc">Allocates materials, crew hours &amp; shop overhead % to net profit per job ID.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">Income &amp; Expense Ledgers</div>
        <div class="tab-desc">Separates direct job COGS from fixed van, tool, insurance &amp; shop overhead.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">Invoices Register</div>
        <div class="tab-desc">Tracks client billing dates, deposits, paid status &amp; open balances.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">Receivables Aging</div>
        <div class="tab-desc">Flags 0-30, 31-60 &amp; 60+ day unpaid invoices before cash runs tight.</div>
      </div>
    </div>
  </div>

  <div class="connector">
    <div class="arrow-stem"></div>
    <div class="conn-label">Monthly Close Roll-Up + Printable Job-Site Paper Mirror</div>
  </div>

  <div class="stage out">
    <div class="stage-head">
      <div class="stage-title">Stage 3: Tax-Ready Outputs</div>
      <div class="stage-note">Ready for your accountant</div>
    </div>
    <div class="tabs-row">
      <div class="tab-node">
        <div class="tab-name">12-Month P&amp;L</div>
        <div class="tab-desc">Gross margin, operating profit &amp; month-by-month trends.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">VAT &amp; Tax Reserve</div>
        <div class="tab-desc">Calculates quarterly set-aside automatically at your rate.</div>
      </div>
      <div class="tab-node">
        <div class="tab-name">100-Page A4 Logbook PDF</div>
        <div class="tab-desc">Printable job-site estimate &amp; invoice binder in EN + DE.</div>
      </div>
    </div>
  </div>

  <div class="deliverable-bar">
    <div class="deliv-left">
      <strong>Start with the free Quarter P&amp;L Starter (.xlsx)</strong>
      <span>No signup required. Upgrade to the full 11-tab suite anytime with a 60-day guarantee.</span>
    </div>
    <div class="deliv-right">$29 ONCE</div>
  </div>

  <div class="foot">
    <span>Setup Guide &amp; Free Starter Download</span>
    <span class="url">listingrail.com/packs/cellwork-trade-bookkeeping-suite/guide/</span>
  </div>
</div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): Split-field 3-Year Contractor Bookkeeping Cost Comparison Pin."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
{_pin_font_head()}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FFFFFF; color: #0F1722;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }}
  .page {{
    width: 1400px; height: 2100px;
    display: flex; flex-direction: column;
  }}
  .top-section {{
    padding: 64px 74px 52px; background: #FFFFFF;
  }}
  .meta-line {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 24px; border-bottom: 3px solid #0F1722; margin-bottom: 38px;
    font-size: 25px; font-weight: 700; color: #334155;
  }}
  .meta-line .tag {{ color: #157347; }}
  h1 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 86px; line-height: 1.02;
    letter-spacing: -0.03em; font-weight: 700; color: #0F1722;
    margin-bottom: 24px;
  }}
  .sub {{
    font-size: 31px; line-height: 1.42; color: #3D4A5C; max-width: 1120px;
    margin-bottom: 48px;
  }}
  .bars {{
    display: flex; flex-direction: column; gap: 34px;
  }}
  .bar-row {{ display: flex; flex-direction: column; gap: 12px; }}
  .bar-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: 30px; font-weight: 700;
  }}
  .bar-head .price {{
    font-family: 'JetBrains Mono', monospace; font-size: 36px; font-weight: 700;
  }}
  .bar-track {{
    width: 100%; height: 64px; background: #EAEFF4;
    display: flex; align-items: center;
  }}
  .bar-fill {{
    height: 100%; display: flex; align-items: center; padding-left: 22px;
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
    white-space: nowrap;
  }}
  .fill-cellwork {{ width: 9%; min-width: 110px; background: #157347; color: #FFFFFF; }}
  .fill-tiller {{ width: 43.4%; background: #475569; color: #FFFFFF; }}
  .fill-wave-yr {{ width: 83.3%; background: #1E293B; color: #FFFFFF; }}
  .fill-wave-mo {{ width: 100%; background: #0F1722; color: #F5B041; }}
  .bar-note {{ font-size: 23px; color: #475569; }}
  .cellwork-callout {{
    margin-left: 24px; font-size: 25px; font-weight: 700; color: #157347;
  }}

  .bottom-section {{
    flex: 1; background: #11221B; color: #F8FAFC;
    padding: 54px 74px 48px;
    display: flex; flex-direction: column;
    border-top: 10px solid #157347;
  }}
  .bottom-section h2 {{
    font-family: 'Space Grotesk', sans-serif; font-size: 46px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 30px;
  }}
  .cmp-table {{ width: 100%; border-collapse: collapse; margin-bottom: 36px; }}
  .cmp-table th {{
    text-align: left; padding: 18px 16px; border-bottom: 3px solid #2A4C3E;
    font-size: 24px; color: #A7F3D0; font-weight: 700;
  }}
  .cmp-table td {{
    padding: 20px 16px; border-bottom: 2px solid #1D372D;
    font-size: 24px; color: #E2E8F0; vertical-align: top;
  }}
  .cmp-table td.feat {{ font-weight: 700; color: #FFFFFF; width: 28%; }}
  .cmp-table td.cw {{ color: #86EFAC; font-weight: 700; }}
  .savings-banner {{
    background: #1B3B2E; border: 3px solid #34D399;
    padding: 28px 34px; display: flex; justify-content: space-between; align-items: center;
  }}
  .sav-text strong {{
    display: block; font-family: 'Space Grotesk', sans-serif;
    font-size: 38px; color: #FFFFFF;
  }}
  .sav-text span {{ display: block; font-size: 24px; color: #A7F3D0; margin-top: 6px; }}
  .sav-price {{
    background: #E58A1E; color: #0F1722;
    font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 40px;
    padding: 16px 32px;
  }}
  .foot {{
    margin-top: auto; padding-top: 26px;
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    font-size: 20px; color: #94A3B8; white-space: nowrap;
  }}
  .foot .url {{ font-family: 'JetBrains Mono', monospace; color: #FFFFFF; font-weight: 600; font-size: 20px; white-space: nowrap; }}
</style>
</head>
<body>
<div class="page">
  <div class="top-section">
    <div class="meta-line">
      <span>3-Year Small Business &amp; Trade Bookkeeping Cost</span>
      <span class="tag">Public Prices Checked Dec 2026</span>
    </div>
    <h1>Pay $29 once instead of $684 over 3 years</h1>
    <p class="sub">Own your contractor bookkeeping files offline in Excel and Google Sheets with zero monthly software rent.</p>

    <div class="bars">
      <div class="bar-row">
        <div class="bar-head">
          <span>Cellwork Trade Bookkeeping Suite</span>
          <span class="price" style="color:#157347;">$29 total</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill fill-cellwork">$29</div>
          <span class="cellwork-callout">One-time ZIP download, 11 tabs + 100p A4 PDF</span>
        </div>
      </div>

      <div class="bar-row">
        <div class="bar-head">
          <span>Tiller Money ($99/year spreadsheet feeds)</span>
          <span class="price">$297 / 3 yrs</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill fill-tiller">$99/yr x 3 years</div>
        </div>
        <div class="bar-note">Includes automated daily bank feeds; requires ongoing annual renewal.</div>
      </div>

      <div class="bar-row">
        <div class="bar-head">
          <span>Wave Pro Annual ($190/year hosted)</span>
          <span class="price">$570 / 3 yrs</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill fill-wave-yr">$190/yr x 3 years</div>
        </div>
      </div>

      <div class="bar-row">
        <div class="bar-head">
          <span>Wave Pro Monthly ($19/month hosted)</span>
          <span class="price">$684 / 3 yrs</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill fill-wave-mo">$19/mo x 36 months = $684</div>
        </div>
        <div class="bar-note">Hosted accounting &amp; payments; Pro pricing page lists no per-job crew costing.</div>
      </div>
    </div>
  </div>

  <div class="bottom-section">
    <h2>What changes when you own the workbook</h2>
    <table class="cmp-table">
      <thead>
        <tr>
          <th>Capability</th>
          <th>Cellwork ($29 once)</th>
          <th>Hosted Subscriptions</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="feat">Per-job crew costing</td>
          <td class="cw">Built in (materials + hours + OH %)</td>
          <td>Often add-on or separate tool</td>
        </tr>
        <tr>
          <td class="feat">Offline job-site access</td>
          <td class="cw">Excel, Sheets + 100p A4 PDF</td>
          <td>Requires cloud account &amp; login</td>
        </tr>
        <tr>
          <td class="feat">Languages included</td>
          <td class="cw">English &amp; German in 1 ZIP</td>
          <td>Region-locked plan tiers</td>
        </tr>
        <tr>
          <td class="feat">Try before paying</td>
          <td class="cw">Free .xlsx starter + 60d refund</td>
          <td>Credit card or account signup</td>
        </tr>
      </tbody>
    </table>

    <div class="savings-banner">
      <div class="sav-text">
        <strong>Save $268 to $655 over 3 years</strong>
        <span>Download the free Quarter P&amp;L starter before spending $29.</span>
      </div>
      <div class="sav-price">$29 ONCE</div>
    </div>

    <div class="foot">
      <span>Sources: waveapps.com/pricing &amp; tiller.com (Dec 2026)</span>
      <span class="url">listingrail.com/packs/cellwork-trade-bookkeeping-suite</span>
    </div>
  </div>
</div>
</body>
</html>"""


def render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical mockups via Playwright Chromium at 2x HiDPI."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_docs = {
        PIN_SPECS[0]["stem"]: _pin_1_html(),
        PIN_SPECS[1]["stem"]: _pin_2_html(),
        PIN_SPECS[2]["stem"]: _pin_3_html(),
    }

    with tempfile.TemporaryDirectory(prefix="cellwork-pins-") as td:
        td_path = Path(td)
        jobs = []
        for stem, doc in html_docs.items():
            html_file = td_path / f"{stem}.html"
            raw_png = td_path / f"{stem}-raw.png"
            html_file.write_text(doc, encoding="utf-8")
            jobs.append({"stem": stem, "html": str(html_file), "raw": str(raw_png)})

        runner = td_path / "render.cjs"
        runner.write_text(
            f"""const fs = require('fs');
const {{ chromium }} = require('playwright');
const jobs = {json.dumps(jobs)};
(async () => {{
  const launchOpts = {{ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] }};
  if (fs.existsSync('/usr/bin/chromium')) launchOpts.executablePath = '/usr/bin/chromium';
  const browser = await chromium.launch(launchOpts);
  const ctx = await browser.newContext({{ viewport: {{ width: 1400, height: 2100 }}, deviceScaleFactor: 2 }});
  for (const job of jobs) {{
    const page = await ctx.newPage();
    await page.goto('file://' + job.html, {{ waitUntil: 'networkidle' }});
    await page.evaluate(() => document.fonts ? document.fonts.ready : Promise.resolve());
    await page.waitForTimeout(350);
    await page.screenshot({{ path: job.raw, type: 'png' }});
    await page.close();
  }}
  await browser.close();
}})();
""",
            encoding="utf-8",
        )
        env = os.environ.copy()
        pw_mod = str(Path.home() / ".pw" / "node_modules")
        env["NODE_PATH"] = pw_mod + (":" + env["NODE_PATH"] if env.get("NODE_PATH") else "")
        subprocess.run(["node", str(runner)], check=True, env=env)

        results: dict[str, dict[str, Any]] = {}
        for job in jobs:
            stem = job["stem"]
            raw = Path(job["raw"])
            png_out = out_dir / f"{stem}.png"
            webp_out = out_dir / f"{stem}.webp"
            with Image.open(raw) as im:
                rgb = im.convert("RGB")
                hi = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                hi.save(png_out, format="PNG", optimize=True)
                lo = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
                for q in (84, 78, 72, 66):
                    lo.save(webp_out, format="WEBP", quality=q, method=6)
                    if webp_out.stat().st_size <= MAX_WEBP_BYTES:
                        break
            results[stem] = {
                "pngPath": str(png_out),
                "webpPath": str(webp_out),
                "pngBytes": png_out.stat().st_size,
                "webpBytes": webp_out.stat().st_size,
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "sha256": sha256_file(png_out),
                "dhash": dhash(png_out),
            }
        return results


def _gtm_head_snippet() -> str:
    return (
        f"  <!-- Google Tag Manager -->\n"
        f"  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':\n"
        f"  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],\n"
        f"  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
        f"  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
        f"  }})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        f"  <!-- End Google Tag Manager -->"
    )


def _gtm_body_snippet() -> str:
    return (
        f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" '
        f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'
    )


def build_product_rich_pin_html() -> str:
    """Build owned-domain Product Rich Pin landing page."""
    ledger = compute_worked_ledger()
    pin1 = PIN_SPECS[0]
    pin1_url = f"{CANONICAL}{pin1['stem']}.png"

    # Build interactive job selector rows + server-rendered default table
    job_rows_html = []
    for idx, r in enumerate(ledger["rows"]):
        sel = ' aria-current="true" class="job-row is-selected"' if idx == 0 else ' class="job-row"'
        m_cls = "margin-strong" if r["margin"] >= 32.0 else "margin-watch"
        job_rows_html.append(
            f'<tr{sel} data-job-idx="{idx}" tabindex="0">'
            f'<td class="mono">{html.escape(r["id"])}</td>'
            f'<td><strong>{html.escape(r["job"])}</strong><span class="job-trade">{html.escape(r["trade"])}</span></td>'
            f'<td class="mono num">${r["quote"]:,}</td>'
            f'<td class="mono num">${r["materials"]:,}</td>'
            f'<td class="mono num">${r["labor"]:,}</td>'
            f'<td class="mono num">${r["overhead"]:,}</td>'
            f'<td class="mono num"><strong>${r["profit"]:,}</strong></td>'
            f'<td class="mono num"><span class="m-badge {m_cls}">{r["margin"]:.1f}%</span></td>'
            f"</tr>"
        )

    pin_cards_html = []
    for pin in PIN_SPECS:
        save_url = _pin_save_button_url(pin)
        pin_cards_html.append(
            f"""          <article class="pin-item">
            <figure class="pin-frame">
              <picture>
                <source srcset="{pin['stem']}.webp" type="image/webp">
                <img src="{pin['stem']}.png" width="1000" height="1500" decoding="async" alt="{html.escape(pin['alt'])}">
              </picture>
              <figcaption>{html.escape(pin['caption'])}</figcaption>
            </figure>
            <div class="pin-meta">
              <h3>{html.escape(pin['pin_title'])}</h3>
              <p>{html.escape(pin['description'])}</p>
              <div class="pin-actions">
                <a class="btn-secondary" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save on Pinterest</a>
                <a class="text-link" href="{pin['stem']}.png" target="_blank" rel="noopener">Full 1400x2100 PNG</a>
              </div>
            </div>
          </article>"""
        )

    pl_rows_html = []
    for label, amt, formula in QUARTER_PL_ROWS:
        is_total = label in ("Total income", "Gross profit", "Operating profit")
        cls = ' class="row-total"' if is_total else ""
        pl_rows_html.append(
            f"<tr{cls}><td>{html.escape(label)}</td><td class=\"mono num\">{html.escape(amt)}</td><td class=\"mono\">{html.escape(formula)}</td></tr>"
        )

    tabs_rows_html = []
    for tab_name, purpose, link_note in SUITE_TABS:
        tabs_rows_html.append(
            f"<tr><td><strong>{html.escape(tab_name)}</strong></td><td>{html.escape(purpose)}</td><td>{html.escape(link_note)}</td></tr>"
        )

    faq_html = []
    for q, a in FAQS:
        faq_html.append(
            f"""          <div class="faq-item">
            <h3>{html.escape(q)}</h3>
            <p>{html.escape(a)}</p>
          </div>"""
        )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{CANONICAL}#webpage",
                "url": CANONICAL,
                "name": "Cellwork Trade Bookkeeping Suite ($29 Once) | Excel, Google Sheets & PDF",
                "description": (
                    "Job-costing and small-business trade bookkeeping suite with 11 linked Excel & Google Sheets tabs, "
                    "100-page printable A4 logbook PDF in English and German, and a free Quarter P&L starter download."
                ),
                "inLanguage": "en",
                "primaryImageOfPage": {"@id": f"{CANONICAL}#pin-image-1"},
                "datePublished": TODAY,
                "dateModified": TODAY,
            },
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "sku": SLUG,
                "brand": {"@type": "Brand", "name": BRAND},
                "category": "Software > Business & Productivity Software > Accounting & Bookkeeping Templates",
                "description": (
                    "11 linked bookkeeping and job-costing tabs for contractors, trades, and solo shops in Microsoft Excel (.xlsx), "
                    "Google Sheets, and a 100-page printable A4 job-site logbook PDF in English and German. One-time $29 download "
                    "with a 60-day money-back guarantee."
                ),
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "name": "benthepythondev", "url": GUMROAD_STOREFRONT},
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Microsoft Excel, Google Sheets, PDF",
                "url": GUMROAD_URL,
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                },
                "featureList": [
                    "11 linked bookkeeping and job-costing spreadsheet tabs",
                    "Per-job profit margin allocating materials, crew hours, and shop overhead",
                    "Estimate calculator, materials markup, and labor burden tabs",
                    "Income and expense ledgers feeding a 12-month Profit & Loss statement",
                    "VAT and quarterly tax reserve ledger",
                    "Invoices register, receivables aging, and crew timesheet",
                    "100-page printable A4 job-site estimate and invoice logbook PDF",
                    "English and German editions in one instant ZIP download",
                ],
            },
            {
                "@type": "TechArticle",
                "@id": f"{CANONICAL}#article",
                "headline": "Trade bookkeeping and job-costing ledger for contractors without monthly SaaS rent",
                "description": (
                    "Interactive contractor job-costing ledger, ungated Quarter P&L Excel starter, 11-tab workbook architecture, "
                    "and verified 3-year cost comparison against Wave Pro and Tiller Money."
                ),
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "image": pin1_url,
                "mainEntityOfPage": {"@id": f"{CANONICAL}#webpage"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops & Template Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "@id": f"{CANONICAL}#pin-image-{i + 1}",
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "url": f"{CANONICAL}{p['stem']}.png",
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "caption": p["alt"],
                    "encodingFormat": "image/png",
                }
                for i, p in enumerate(PIN_SPECS)
            ],
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in FAQS
                ],
            },
        ],
    }
    jsonld_str = json.dumps(jsonld, ensure_ascii=True, separators=(",", ":"))
    jobs_json = json.dumps(WORKED_JOBS, ensure_ascii=True)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cellwork Trade Bookkeeping Suite ($29 Once) | Excel, Sheets &amp; PDF</title>
  <meta name="description" content="11-tab contractor job-costing and trade bookkeeping suite for Excel, Google Sheets, and 100-page A4 printable PDF. Free Quarter P&amp;L .xlsx starter. $29 one-time.">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin & Visual Search Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="Cellwork Small Business &amp; Trade Bookkeeping Suite ($29 One-Time)">
  <meta property="og:description" content="11 linked job-costing and bookkeeping tabs for Excel &amp; Google Sheets plus a 100-page A4 printable job-site logbook PDF (EN + DE). Free Quarter P&amp;L starter included.">
  <meta property="og:image" content="{pin1_url}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="og:availability" content="instock">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="{BRAND}">
  <meta property="product:retailer_item_id" content="{SLUG}">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Cellwork Trade Bookkeeping Suite ($29 One-Time)">
  <meta name="twitter:description" content="11 linked Excel &amp; Google Sheets trade job-costing tabs + 100-page A4 printable logbook PDF in English and German. Free .xlsx starter.">
  <meta name="twitter:image" content="{pin1_url}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --ground: #F5F7F9;
      --surface: #FFFFFF;
      --surface-alt: #EAEFF4;
      --ink: #0F1722;
      --ink-muted: #3D4A5C;
      --ink-subtle: #556478;
      --rule: #0F1722;
      --rule-soft: #D3DCE6;
      --accent: #C26A0A;
      --accent-dark: #9A5206;
      --signal: #E58A1E;
      --profit: #157347;
      --profit-bg: #DCFCE7;
      --watch: #92400E;
      --watch-bg: #FEF3C7;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    ::selection {{ background: #E58A1E; color: #0F1722; }}
    html {{ scroll-behavior: smooth; }}
    body {{ background: var(--ground); color: var(--ink); font-family: var(--font-body); }}
    h1, h2, h3 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .num {{ text-align: right; }}
    a:focus-visible, button:focus-visible, input:focus-visible, tr[tabindex]:focus-visible {{
      outline: 3px solid var(--signal); outline-offset: 2px;
    }}

    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--ground); }}
    .header-inner {{ padding-top: 14px; padding-bottom: 14px; }}
    .brand-link {{
      display: inline-flex; align-items: center; gap: 10px;
      font-family: var(--font-display); font-weight: 700; font-size: 1.18rem;
      color: var(--ink); text-decoration: none;
    }}
    .brand-squares {{
      width: 22px; height: 22px; display: grid; grid-template-columns: 1fr 1fr; gap: 3px;
    }}
    .brand-squares span {{ background: var(--ink); display: block; }}
    .brand-squares span.sq-accent {{ background: var(--signal); }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .top-nav a:hover {{ color: var(--accent); text-decoration: underline; text-underline-offset: 3px; }}

    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 24px; background: var(--ink); color: #FFFFFF;
      font-weight: 700; font-size: 0.98rem; text-decoration: none; border: 2px solid var(--ink);
      transition: background 180ms ease, transform 150ms ease;
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{
      background: #1F2D42; border-color: #1F2D42; color: #FFFFFF; text-decoration: none;
    }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 20px; background: var(--surface); color: var(--ink);
      font-weight: 600; font-size: 0.95rem; text-decoration: none; border: 2px solid var(--ink);
      transition: background 180ms ease, transform 150ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); text-decoration: none; }}
    .btn-secondary:active {{ transform: translateY(1px); }}
    .text-link {{ color: var(--accent); font-weight: 600; font-size: 0.93rem; text-decoration: underline; text-underline-offset: 3px; }}
    .text-link:hover {{ color: var(--accent-dark); }}

    .hero-section {{ padding: 44px 0 48px; border-bottom: 2px solid var(--rule); }}
    .hero-grid {{ display: grid; grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.18fr); gap: 36px; align-items: start; }}
    .hero-copy, .ledger-panel, .pin-item, .calc-panel, .inspector-box {{ min-width: 0; max-width: 100%; }}
    .hero-copy h1 {{ font-size: clamp(2.15rem, 3.85vw, 3.25rem); line-height: 1.04; margin: 0 0 18px; max-width: 18ch; }}
    .hero-lead {{ font-size: 1.08rem; line-height: 1.56; color: var(--ink-muted); max-width: 52ch; margin: 0 0 24px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 16px; }}
    .hero-terms {{ font-size: 0.92rem; color: var(--ink-muted); max-width: 54ch; margin: 0; }}
    .answer-box {{
      margin-top: 22px; padding: 18px 20px; background: var(--surface-alt);
      max-width: 56ch; font-size: 0.95rem; line-height: 1.58; color: var(--ink);
    }}

    /* Signature interactive Trade Job-Costing & Formula Ledger */
    .ledger-panel {{ background: var(--surface); border: 2px solid var(--rule); }}
    .ledger-head {{
      background: var(--ink); color: #FFFFFF; padding: 13px 18px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }}
    .ledger-file {{ font-family: var(--font-mono); font-size: 0.84rem; font-weight: 700; color: #FFFFFF; }}
    .ledger-parity {{ font-family: var(--font-mono); font-size: 0.78rem; color: #86EFAC; }}
    .fx-strip {{
      background: var(--surface-alt); border-bottom: 1px solid var(--rule-soft);
      padding: 10px 18px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
      font-family: var(--font-mono); font-size: 0.82rem;
    }}
    .fx-ref {{ background: var(--surface); border: 1px solid #94A3B8; padding: 2px 9px; font-weight: 700; }}
    .fx-sym {{ color: var(--accent); font-weight: 700; font-style: italic; }}
    .ledger-table-wrap {{ overflow-x: auto; }}
    .ledger-table {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
    .ledger-table th {{
      text-align: left; padding: 9px 10px; background: #F8FAFC;
      border-bottom: 2px solid var(--rule); font-weight: 700; white-space: nowrap;
    }}
    .ledger-table th.num {{ text-align: right; }}
    .ledger-table td {{ padding: 9px 10px; border-bottom: 1px solid var(--rule-soft); vertical-align: middle; white-space: nowrap; }}
    .ledger-table tr.job-row {{ cursor: pointer; transition: background 140ms ease; }}
    .ledger-table tr.job-row:hover td {{ background: #F1F5F9; }}
    .ledger-table tr.job-row.is-selected td {{ background: #FEF6E7; }}
    .job-trade {{ display: block; font-size: 0.72rem; color: var(--ink-subtle); font-weight: 500; }}
    .m-badge {{ display: inline-block; padding: 2px 7px; font-weight: 700; font-size: 0.74rem; }}
    .margin-strong {{ background: var(--profit-bg); color: #14532D; }}
    .margin-watch {{ background: var(--watch-bg); color: var(--watch); }}
    .ledger-table tfoot td {{
      background: var(--surface-alt); border-top: 2px solid var(--rule);
      font-weight: 700; padding: 10px;
    }}

    .job-editor {{
      padding: 16px 18px; background: #F8FAFC; border-top: 2px solid var(--rule);
    }}
    .job-editor-head {{
      display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap;
      margin-bottom: 12px;
    }}
    .job-editor-title {{ font-family: var(--font-display); font-weight: 700; font-size: 0.96rem; }}
    .job-editor-hint {{ font-size: 0.82rem; color: var(--ink-muted); }}
    .editor-inputs {{
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px; margin-bottom: 14px;
    }}
    .field-box {{ display: flex; flex-direction: column; gap: 4px; }}
    .field-box label {{ font-size: 0.76rem; font-weight: 700; color: var(--ink-muted); }}
    .field-box input {{
      width: 100%; min-height: 40px; padding: 6px 8px;
      border: 1.5px solid #94A3B8; background: #FFFBEB;
      font-family: var(--font-mono); font-size: 0.88rem; font-weight: 600; color: var(--ink);
    }}
    .editor-out {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px;
      padding-top: 12px; border-top: 1px solid var(--rule-soft);
    }}
    .out-stat span {{ display: block; font-size: 0.75rem; color: var(--ink-muted); }}
    .out-stat strong {{ display: block; font-family: var(--font-mono); font-size: 1.04rem; margin-top: 2px; }}
    .out-stat strong.is-profit {{ color: var(--profit); }}

    .section-block {{ padding: 64px 0; border-bottom: 1px solid var(--rule-soft); }}
    .section-block.tinted {{ background: var(--surface-alt); }}
    .section-block h2 {{ font-size: clamp(1.75rem, 3vw, 2.3rem); line-height: 1.1; margin: 0 0 12px; }}
    .section-intro {{ font-size: 1.02rem; color: var(--ink-muted); max-width: 64ch; margin: 0 0 30px; line-height: 1.55; }}

    /* 2:3 Visual Search Catalog */
    .pin-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px; align-items: stretch; }}
    .pin-item {{ background: var(--surface); border: 2px solid var(--rule); display: flex; flex-direction: column; }}
    .pin-frame {{ margin: 0; background: var(--surface-alt); border-bottom: 2px solid var(--rule); }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover; }}
    .pin-frame figcaption {{ padding: 10px 14px; font-size: 0.84rem; color: var(--ink-muted); background: var(--surface-alt); }}
    .pin-meta {{ flex: 1; padding: 18px 20px 22px; display: flex; flex-direction: column; gap: 10px; }}
    .pin-meta h3 {{ font-size: 1.08rem; line-height: 1.25; margin: 0; }}
    .pin-meta p {{ font-size: 0.92rem; line-height: 1.5; color: var(--ink-muted); margin: 0; }}
    .pin-actions {{ display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-top: auto; padding-top: 10px; }}
    .feed-strip {{
      margin-top: 28px; padding: 16px 20px; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-wrap: wrap; gap: 14px 24px; align-items: center; justify-content: space-between;
      font-size: 0.92rem;
    }}
    .feed-links {{ display: flex; flex-wrap: wrap; gap: 14px 20px; }}

    /* Interactive 11-Tab Inspector */
    .inspector-box {{ background: var(--surface); border: 2px solid var(--rule); }}
    .tab-bar {{
      display: flex; flex-wrap: wrap; background: var(--surface-alt); border-bottom: 2px solid var(--rule);
    }}
    .tab-bar button {{
      appearance: none; border: 0; border-right: 1px solid var(--rule-soft);
      background: transparent; color: var(--ink); font-family: var(--font-display);
      font-weight: 700; font-size: 0.94rem; padding: 14px 20px; cursor: pointer;
      min-height: 48px; transition: background 150ms ease;
    }}
    .tab-bar button[aria-selected="true"] {{
      background: var(--ink); color: #FFFFFF;
    }}
    .tab-panel {{ padding: 24px; }}
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
    .data-table th {{
      text-align: left; padding: 10px 12px; background: var(--surface-alt);
      border-bottom: 2px solid var(--rule); font-weight: 700;
    }}
    .data-table th.num {{ text-align: right; }}
    .data-table td {{ padding: 10px 12px; border-bottom: 1px solid var(--rule-soft); vertical-align: top; }}
    .data-table tr.row-total td {{ background: var(--surface-alt); font-weight: 700; }}
    .table-scroll {{ overflow-x: auto; }}

    /* 3-Year Cost & Time Payback Calculator */
    .calc-grid {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 32px; align-items: start; }}
    .calc-panel {{ background: var(--surface); border: 2px solid var(--rule); padding: 24px; }}
    .calc-fields {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px; }}
    .calc-results {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
      padding-top: 18px; border-top: 2px solid var(--rule);
    }}
    .calc-stat span {{ display: block; font-size: 0.82rem; color: var(--ink-muted); }}
    .calc-stat strong {{ display: block; font-family: var(--font-display); font-size: 1.6rem; margin-top: 4px; font-variant-numeric: tabular-nums; }}
    .calc-stat strong.is-profit {{ color: var(--profit); }}

    .faq-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px 36px; }}
    .faq-item h3 {{ font-size: 1.08rem; margin: 0 0 8px; line-height: 1.3; }}
    .faq-item p {{ font-size: 0.95rem; line-height: 1.58; color: var(--ink-muted); margin: 0; }}

    .bundle-strip {{
      margin-top: 28px; padding: 24px 28px; background: var(--ink); color: #FFFFFF;
      display: flex; flex-wrap: wrap; gap: 20px; align-items: center; justify-content: space-between;
    }}
    .bundle-strip h3 {{ color: #FFFFFF; margin: 0 0 6px; font-size: 1.28rem; }}
    .bundle-strip p {{ color: #CBD5E1; margin: 0; font-size: 0.96rem; max-width: 56ch; }}
    .bundle-strip .btn-amber {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 24px; background: var(--signal); color: var(--ink);
      font-weight: 700; text-decoration: none; border: 2px solid var(--signal);
    }}
    .bundle-strip .btn-amber:hover {{ background: #F59E0B; border-color: #F59E0B; }}

    .site-footer {{ background: var(--ground); border-top: 2px solid var(--rule); padding: 36px 0 48px; font-size: 0.92rem; color: var(--ink-muted); }}
    .footer-inner {{ display: flex; flex-wrap: wrap; gap: 16px 28px; justify-content: space-between; align-items: center; }}
    .footer-links {{ display: flex; flex-wrap: wrap; gap: 14px 22px; }}
    .footer-links a {{ color: var(--ink); font-weight: 600; text-decoration: none; }}
    .footer-links a:hover {{ color: var(--accent); text-decoration: underline; }}

    @media (max-width: 1024px) {{
      .hero-grid, .calc-grid {{ grid-template-columns: 1fr; }}
      .pin-grid {{ grid-template-columns: 1fr; }}
      .editor-inputs {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .editor-out {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    }}
    @media (max-width: 720px) {{
      .hero-section {{ padding: 28px 0 34px; }}
      .section-block {{ padding: 44px 0; }}
      .faq-grid, .calc-fields, .calc-results {{ grid-template-columns: 1fr; }}
      .hero-actions {{ flex-direction: column; align-items: stretch; }}
      .hero-actions a {{ width: 100%; }}
    }}
  </style>
  <script type="application/ld+json">{jsonld_str}</script>
{_gtm_head_snippet()}
</head>
<body>
{_gtm_body_snippet()}
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand-link" href="{CANONICAL}">
        <span class="brand-squares" aria-hidden="true"><span></span><span></span><span></span><span class="sq-accent"></span></span>
        <span>Cellwork Trade Suite</span>
      </a>
      <nav class="top-nav" aria-label="Primary">
        <a href="#visual-catalog">Visual Pins</a>
        <a href="#workbook-inspector">11 Tabs</a>
        <a href="#cost-compare">3-Year Cost</a>
        <a href="{GUIDE_CANONICAL}">Setup Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Suite ($29 Once)</a>
      </nav>
    </div>
  </header>

  <main>
    <section class="hero-section">
      <div class="container hero-grid">
        <div class="hero-copy">
          <h1>Track trade job profit without SaaS rent</h1>
          <p class="hero-lead">11 linked Excel and Google Sheets bookkeeping tabs plus a 100-page printable A4 job-site logbook PDF in English and German. Test the live job-costing ledger or download the free Quarter P&amp;L starter before spending $29.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Buy Full Suite ($29 Once)</a>
            <a class="btn-secondary" href="{STARTER_FILENAME}" download>Download Free Starter (.xlsx)</a>
          </div>
          <p class="hero-terms">One-time purchase on Gumroad. Instant ZIP download. Offline Excel + Google Sheets parity. 60-day money-back guarantee.</p>
          <div class="answer-box" id="aeo-answer">
            <strong>Direct summary:</strong> Cellwork Small Business &amp; Trade Bookkeeping Suite is a $29 one-time spreadsheet and printable logbook kit for contractors, trades, and solo shops. It connects 11 tabs covering job costing, an estimate calculator, materials markup, labor burden, income and expense ledgers, monthly P&amp;L, a VAT and tax reserve, invoices, receivables, and a crew timesheet in Microsoft Excel (.xlsx) and Google Sheets, paired with a 100-page A4 printable job-site logbook PDF in English and German. Unlike Wave Pro ($19/month or $190/year) or Tiller Money ($99/year), there is no recurring subscription or cloud account required, and you can test the free Quarter P&amp;L starter workbook on this page with zero sign-up.
          </div>
        </div>

        <div class="ledger-panel" id="job-ledger-workbench" data-ui>
          <div class="ledger-head">
            <span class="ledger-file">Cellwork_Trade_Bookkeeping_EN.xlsx</span>
            <span class="ledger-parity">Interactive Job-Costing Formula Ledger</span>
          </div>
          <div class="fx-strip">
            <span class="fx-ref" id="cw-fx-cell">H2</span>
            <span class="fx-sym">fx</span>
            <span id="cw-fx-formula">=(C2-(D2+E2+F2))/C2 &nbsp;|&nbsp; Net margin after 12% shop overhead</span>
          </div>
          <div class="ledger-table-wrap">
            <table class="ledger-table" aria-label="Worked trade jobs">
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
              <tbody id="cw-job-tbody">
                {''.join(job_rows_html)}
              </tbody>
              <tfoot>
                <tr>
                  <td colspan="2">Monthly Totals (5 Jobs, {ledger['tot_hours']}h)</td>
                  <td class="mono num">${ledger['tot_quote']:,}</td>
                  <td class="mono num">${ledger['tot_mat']:,}</td>
                  <td class="mono num">${ledger['tot_labor']:,}</td>
                  <td class="mono num">${ledger['tot_oh']:,}</td>
                  <td class="mono num">${ledger['tot_profit']:,}</td>
                  <td class="mono num">{ledger['total_margin']:.1f}%</td>
                </tr>
              </tfoot>
            </table>
          </div>

          <div class="job-editor">
            <div class="job-editor-head">
              <span class="job-editor-title" id="cw-active-job">Active Job: #1042 Kitchen Panel &amp; Rewire</span>
              <span class="job-editor-hint">Click any row above or edit yellow input cells</span>
            </div>
            <div class="editor-inputs">
              <div class="field-box">
                <label for="cw-quote">Quote ($)</label>
                <input id="cw-quote" type="number" min="100" step="50" value="4800">
              </div>
              <div class="field-box">
                <label for="cw-materials">Materials ($)</label>
                <input id="cw-materials" type="number" min="0" step="25" value="1350">
              </div>
              <div class="field-box">
                <label for="cw-hours">Crew Hours</label>
                <input id="cw-hours" type="number" min="1" step="1" value="24">
              </div>
              <div class="field-box">
                <label for="cw-rate">Rate ($/hr)</label>
                <input id="cw-rate" type="number" min="10" step="5" value="65">
              </div>
              <div class="field-box">
                <label for="cw-oh">Overhead (%)</label>
                <input id="cw-oh" type="number" min="0" max="60" step="1" value="12">
              </div>
            </div>
            <div class="editor-out">
              <div class="out-stat">
                <span>Total Job Cost</span>
                <strong id="cw-out-cost">$3,259</strong>
              </div>
              <div class="out-stat">
                <span>Net Profit</span>
                <strong class="is-profit" id="cw-out-profit">$1,541 (32.1%)</strong>
              </div>
              <div class="out-stat">
                <span>19% VAT Reserve</span>
                <strong id="cw-out-vat">$912</strong>
              </div>
              <div class="out-stat">
                <span>Quote for 35% Margin</span>
                <strong id="cw-out-target">$5,014</strong>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block" id="visual-catalog">
      <div class="container">
        <h2>2:3 visual search pin catalog</h2>
        <p class="section-intro">Three high-resolution 2:3 vertical reference sheets (1400x2100 PNG for Pinterest Rich Pins and crisp 1000x1500 WebP for fast mobile previews) showing the live job-costing ledger, the 11-tab formula flow, and the 3-year subscription cost breakdown.</p>
        <div class="pin-grid">
{''.join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable Pinterest Catalog &amp; Agent Feeds</strong>
          <div class="feed-links">
            <a class="text-link" href="pinterest-catalog.csv">pinterest-catalog.csv</a>
            <a class="text-link" href="catalog.xml">catalog.xml (RSS 2.0)</a>
            <a class="text-link" href="pinterest-catalog.json">pinterest-catalog.json</a>
            <a class="text-link" href="{MD_URL}">Markdown twin (.md)</a>
            <a class="text-link" href="{GUIDE_CANONICAL}">Article Rich Pin Setup Guide</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block tinted" id="workbook-inspector">
      <div class="container">
        <h2>Inspect the 11 linked tabs and free starter</h2>
        <p class="section-intro">Download the real 3-tab Quarter P&amp;L starter right now without entering an email address, or inspect how the full 11-tab suite links estimates, crew timesheets, monthly P&amp;L, and your printable A4 site logbook.</p>
        <div class="inspector-box" data-inspector>
          <div class="tab-bar" role="tablist" aria-label="Cellwork workbook contents">
            <button type="button" role="tab" id="tab-pl" aria-controls="panel-pl" aria-selected="true">Free Quarter P&amp;L Starter</button>
            <button type="button" role="tab" id="tab-tabs" aria-controls="panel-tabs" aria-selected="false">All 11 Linked Tabs</button>
            <button type="button" role="tab" id="tab-pdf" aria-controls="panel-pdf" aria-selected="false">100-Page A4 Logbook PDF</button>
            <button type="button" role="tab" id="tab-langs" aria-controls="panel-langs" aria-selected="false">English + German ZIP</button>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-pl" aria-labelledby="tab-pl">
            <p>The ungated free starter workbook (<code>{STARTER_FILENAME}</code>) ships with three tabs: <strong>README</strong>, <strong>Quarter P&amp;L</strong>, and <strong>Job Costing</strong>. Replace any yellow cell with your real numbers and watch gross profit, operating profit, and margins recalculate live.</p>
            <div class="table-scroll">
              <table class="data-table">
                <thead><tr><th>Quarter P&amp;L Line Item</th><th class="num">Example Quarter</th><th>Formula / Notes</th></tr></thead>
                <tbody>{''.join(pl_rows_html)}</tbody>
              </table>
            </div>
            <p style="margin-top:16px;"><a class="btn-secondary" href="{STARTER_FILENAME}" download>Download {STARTER_FILENAME} (Free)</a></p>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-tabs" aria-labelledby="tab-tabs" hidden>
            <div class="table-scroll">
              <table class="data-table">
                <thead><tr><th>Workbook Tab</th><th>What It Tracks</th><th>Formula Connection</th></tr></thead>
                <tbody>{''.join(tabs_rows_html)}</tbody>
              </table>
            </div>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-pdf" aria-labelledby="tab-pdf" hidden>
            <h3>Printable A4 Job-Site Estimate &amp; Invoice Logbook (100 Pages)</h3>
            <p>Contractors do not always want a laptop open on a wet or dusty site. Every purchase includes a clean 100-page A4 printable PDF formatted for ring binders or clipboards so you can write job-site quotes, material tickets, and crew hours on paper and transcribe them into the Excel or Google Sheets workbook at week end.</p>
            <ul>
              <li>Print the entire 100-page binder once or reprint single estimate and invoice sheets as needed.</li>
              <li>Clean tabular layout with room for materials markup, crew hours, client sign-off, and invoice reference.</li>
              <li>Included in both English and German layouts inside the same Gumroad ZIP file.</li>
            </ul>
          </div>
          <div class="tab-panel" role="tabpanel" id="panel-langs" aria-labelledby="tab-langs" hidden>
            <h3>What is inside the instant Gumroad ZIP download</h3>
            <ul>
              <li><strong>English folder:</strong> Native Microsoft Excel workbook (<code>.xlsx</code>), Google Sheets import workbook with identical formulas, and 100-page A4 printable logbook PDF.</li>
              <li><strong>German folder:</strong> Full German-language Excel workbook, Google Sheets import workbook, and 100-page A4 printable PDF with VAT (USt) reserve labels.</li>
              <li><strong>Formula safety:</strong> Keep the original ZIP file untouched as a backup copy; work on a duplicate workbook per fiscal year.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block" id="cost-compare">
      <div class="container">
        <h2>3-year contractor bookkeeping cost comparison</h2>
        <p class="section-intro">Compare Cellwork ($29 once) against verified public pricing for hosted accounting and spreadsheet bank-feed subscriptions. Choose hosted software if you need automated bank feeds or card processing; choose Cellwork if you want offline trade job costing with zero recurring bills.</p>
        <div class="calc-grid">
          <div class="calc-panel" id="cw-savings-calc">
            <h3 style="margin:0 0 14px;">3-Year Subscription Savings Calculator</h3>
            <div class="calc-fields">
              <div class="field-box">
                <label for="cw-saas-mo">Monthly Accounting Plan ($/mo)</label>
                <input id="cw-saas-mo" type="number" min="0" step="1" value="19">
              </div>
              <div class="field-box">
                <label for="cw-years">Ownership Horizon (Years)</label>
                <input id="cw-years" type="number" min="1" max="10" step="1" value="3">
              </div>
              <div class="field-box">
                <label for="cw-admin-hrs">Admin Hours Saved / Month</label>
                <input id="cw-admin-hrs" type="number" min="0" step="0.5" value="2">
              </div>
              <div class="field-box">
                <label for="cw-bill-rate">Your Billable Rate ($/hr)</label>
                <input id="cw-bill-rate" type="number" min="15" step="5" value="65">
              </div>
            </div>
            <div class="calc-results">
              <div class="calc-stat">
                <span>Subscription Total</span>
                <strong id="cw-sub-total">$684</strong>
              </div>
              <div class="calc-stat">
                <span>Software Cash Saved</span>
                <strong class="is-profit" id="cw-cash-saved">$655</strong>
              </div>
              <div class="calc-stat">
                <span>Annual Time Value</span>
                <strong id="cw-time-val">$1,560</strong>
              </div>
            </div>
          </div>

          <div class="table-scroll">
            <table class="data-table" aria-label="Bookkeeping tools comparison">
              <thead>
                <tr>
                  <th>Option</th>
                  <th>Price</th>
                  <th>3-Year Cost</th>
                  <th>Best Fit</th>
                </tr>
              </thead>
              <tbody>
                <tr class="row-total">
                  <td><strong>Cellwork Trade Suite</strong></td>
                  <td class="mono">$29 once</td>
                  <td class="mono">$29</td>
                  <td>Offline Excel + Google Sheets + 100p A4 PDF, per-job crew &amp; overhead costing, EN + DE</td>
                </tr>
                <tr>
                  <td><a class="text-link" href="https://tiller.com/" target="_blank" rel="noopener">Tiller Money</a></td>
                  <td class="mono">$99/year</td>
                  <td class="mono">$297</td>
                  <td>Automated daily bank feeds into Google Sheets &amp; Excel (checked Dec 2026)</td>
                </tr>
                <tr>
                  <td><a class="text-link" href="https://www.waveapps.com/pricing" target="_blank" rel="noopener">Wave Pro</a></td>
                  <td class="mono">$19/mo or $190/yr</td>
                  <td class="mono">$570-$684</td>
                  <td>Hosted cloud accounting, online invoicing &amp; card payments (checked Dec 2026)</td>
                </tr>
                <tr>
                  <td><a class="text-link" href="https://www.vertex42.com/ExcelTemplates/business-budget.html" target="_blank" rel="noopener">Vertex42 Free</a></td>
                  <td class="mono">$0</td>
                  <td class="mono">$0</td>
                  <td>Single-purpose private-use Excel sheets you link yourself</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="bundle-strip">
          <div>
            <h3>Need household &amp; event budgets too? Complete Cellwork 3-Suite Collection ($79 once)</h3>
            <p>Bundles Trade Bookkeeping ($29), Wedding Budget &amp; Planning ($39), and Debt Snowball &amp; Family Finance ($29) in Excel, Google Sheets, and printable PDFs, saving $18 with the same 60-day money-back guarantee.</p>
          </div>
          <a class="btn-amber" href="{GUMROAD_BUNDLE_URL}" data-gumroad-checkout data-pack-slug="cellwork-all-three-suite" data-pack-price="{BUNDLE_PRICE_USD}" target="_blank" rel="noopener">View 3-Suite Collection ($79)</a>
        </div>
      </div>
    </section>

    <section class="section-block tinted" id="faq">
      <div class="container">
        <h2>Contractor bookkeeping questions, answered straight</h2>
        <div class="faq-grid">
{''.join(faq_html)}
        </div>
      </div>
    </section>

    <section class="section-block" id="verification">
      <div class="container">
        <h2>Who built this and how the figures were checked</h2>
        <p class="section-intro">Cellwork is published by Ben (benthepythondev) on Gumroad ({GUMROAD_STOREFRONT}). Every worked job row in the ledger above is computed from live arithmetic (Crew Cost = Hours x Rate; Overhead = Direct Cost x Overhead %; Net Profit = Quote - Total Cost), matching both the official cover preview and the downloadable Quarter P&amp;L starter workbook. Competitor prices for Wave Pro ($19/mo or $190/yr) and Tiller Money ($99/yr) were verified on their public pricing pages in December 2026. Cellwork is a bookkeeping aid, not tax or accounting advice; confirm your VAT and tax reserve rates with your accountant.</p>
        <div class="hero-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Trade Bookkeeping Suite ($29)</a>
          <a class="btn-secondary" href="{GUIDE_CANONICAL}">Read 11-Tab Setup Guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <span>Cellwork Trade Bookkeeping Suite. Published on Listingrail &amp; sold via Gumroad Merchant of Record.</span>
      <nav class="footer-links" aria-label="Footer">
        <a href="{SITE_ORIGIN}/packs/">All Packs</a>
        <a href="{GUIDE_CANONICAL}">Setup Guide</a>
        <a href="{MD_URL}">Markdown Twin</a>
        <a href="{SITE_ORIGIN}/packs/llms.txt">llms.txt</a>
        <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Gumroad Storefront</a>
      </nav>
    </div>
  </footer>

  <script src="../packs.js"></script>
  <script>
  (function () {{
    var JOBS = {jobs_json};
    var tbody = document.getElementById('cw-job-tbody');
    var qEl = document.getElementById('cw-quote');
    var mEl = document.getElementById('cw-materials');
    var hEl = document.getElementById('cw-hours');
    var rEl = document.getElementById('cw-rate');
    var ohEl = document.getElementById('cw-oh');
    var activeTitle = document.getElementById('cw-active-job');
    var fxCell = document.getElementById('cw-fx-cell');
    var fxFormula = document.getElementById('cw-fx-formula');
    var outCost = document.getElementById('cw-out-cost');
    var outProfit = document.getElementById('cw-out-profit');
    var outVat = document.getElementById('cw-out-vat');
    var outTarget = document.getElementById('cw-out-target');

    function fmt(n) {{
      return '$' + Math.round(n).toLocaleString('en-US');
    }}

    function recalcJob() {{
      var quote = Math.max(1, Number(qEl.value) || 0);
      var mat = Math.max(0, Number(mEl.value) || 0);
      var hrs = Math.max(0, Number(hEl.value) || 0);
      var rate = Math.max(0, Number(rEl.value) || 0);
      var ohPct = Math.max(0, Number(ohEl.value) || 0);
      var labor = hrs * rate;
      var direct = mat + labor;
      var overhead = Math.round(direct * ohPct / 100);
      var totalCost = direct + overhead;
      var profit = quote - totalCost;
      var margin = (profit / quote) * 100;
      var vat = Math.round(quote * 0.19);
      var targetQuote = Math.round(totalCost / 0.65);
      outCost.textContent = fmt(totalCost);
      outProfit.textContent = fmt(profit) + ' (' + margin.toFixed(1) + '%)';
      outVat.textContent = fmt(vat);
      outTarget.textContent = fmt(targetQuote);
    }}

    function selectJob(idx) {{
      var j = JOBS[idx];
      if (!j) return;
      Array.prototype.forEach.call(tbody.querySelectorAll('tr.job-row'), function (tr, i) {{
        tr.classList.toggle('is-selected', i === idx);
        if (i === idx) tr.setAttribute('aria-current', 'true');
        else tr.removeAttribute('aria-current');
      }});
      var rowNum = idx + 2;
      activeTitle.textContent = 'Active Job: ' + j.id + ' ' + j.job;
      fxCell.textContent = 'H' + rowNum;
      fxFormula.textContent = '=(C' + rowNum + '-(D' + rowNum + '+E' + rowNum + '+F' + rowNum + '))/C' + rowNum + ' | Net margin after ' + j.oh_pct + '% shop overhead';
      qEl.value = j.quote;
      mEl.value = j.materials;
      hEl.value = j.hours;
      rEl.value = j.rate;
      ohEl.value = j.oh_pct;
      recalcJob();
    }}

    if (tbody) {{
      tbody.addEventListener('click', function (ev) {{
        var tr = ev.target && ev.target.closest ? ev.target.closest('tr[data-job-idx]') : null;
        if (tr) selectJob(Number(tr.getAttribute('data-job-idx')));
      }});
      tbody.addEventListener('keydown', function (ev) {{
        if (ev.key === 'Enter' || ev.key === ' ') {{
          var tr = ev.target && ev.target.closest ? ev.target.closest('tr[data-job-idx]') : null;
          if (tr) {{ ev.preventDefault(); selectJob(Number(tr.getAttribute('data-job-idx'))); }}
        }}
      }});
    }}
    [qEl, mEl, hEl, rEl, ohEl].forEach(function (inp) {{
      if (inp) inp.addEventListener('input', recalcJob);
    }});
    recalcJob();

    // 3-Year Savings Calculator
    var saasEl = document.getElementById('cw-saas-mo');
    var yrsEl = document.getElementById('cw-years');
    var admEl = document.getElementById('cw-admin-hrs');
    var billEl = document.getElementById('cw-bill-rate');
    var subOut = document.getElementById('cw-sub-total');
    var savOut = document.getElementById('cw-cash-saved');
    var timeOut = document.getElementById('cw-time-val');
    function recalcSavings() {{
      var mo = Math.max(0, Number(saasEl.value) || 0);
      var yrs = Math.max(1, Number(yrsEl.value) || 1);
      var hrs = Math.max(0, Number(admEl.value) || 0);
      var rate = Math.max(0, Number(billEl.value) || 0);
      var subTotal = mo * 12 * yrs;
      var saved = Math.max(0, subTotal - {PRICE_USD});
      var timeVal = hrs * 12 * rate;
      subOut.textContent = fmt(subTotal);
      savOut.textContent = fmt(saved);
      timeOut.textContent = fmt(timeVal);
    }}
    [saasEl, yrsEl, admEl, billEl].forEach(function (inp) {{
      if (inp) inp.addEventListener('input', recalcSavings);
    }});
    recalcSavings();
  }})();
  </script>
</body>
</html>
"""


def build_article_rich_pin_html() -> str:
    """Build owned-domain Article Rich Pin setup guide (/guide/)."""
    pin2 = PIN_SPECS[1]
    pin2_url = f"{CANONICAL}{pin2['stem']}.png"
    save_url = _pin_save_button_url(pin2)

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{GUIDE_CANONICAL}#webpage",
                "url": GUIDE_CANONICAL,
                "name": "11-Tab Contractor Bookkeeping Setup Guide | Cellwork Trade Suite",
                "description": (
                    "Step-by-step guide to setting up the Cellwork 11-tab trade bookkeeping workbook in Microsoft Excel, "
                    "importing into Google Sheets with formula parity, and running monthly job-costing and VAT close."
                ),
                "inLanguage": "en",
                "primaryImageOfPage": {"@id": f"{GUIDE_CANONICAL}#hero-pin"},
                "datePublished": TODAY,
                "dateModified": TODAY,
            },
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": "Set up an 11-tab trade bookkeeping and job-costing workbook in Excel and Google Sheets",
                "description": pin2["description"],
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": f"{SITE_ORIGIN}/"},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "image": pin2_url,
                "mainEntityOfPage": {"@id": f"{GUIDE_CANONICAL}#webpage"},
            },
            {
                "@type": "TechArticle",
                "@id": f"{GUIDE_CANONICAL}#techarticle",
                "headline": "How Cellwork links estimates, crew timesheets, job costing, monthly P&L, and VAT reserve",
                "proficiencyLevel": "Beginner",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "image": pin2_url,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops & Template Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#hero-pin",
                "contentUrl": pin2_url,
                "url": pin2_url,
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "caption": pin2["alt"],
                "encodingFormat": "image/png",
            },
        ],
    }
    jsonld_str = json.dumps(jsonld, ensure_ascii=True, separators=(",", ":"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>11-Tab Trade Bookkeeping Setup Guide | Cellwork Excel &amp; Google Sheets</title>
  <meta name="description" content="Step-by-step setup guide for the Cellwork Trade Bookkeeping Suite: import into Excel or Google Sheets, configure shop overhead and VAT reserve, and print the A4 logbook.">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="Set up an 11-tab trade bookkeeping workbook in Excel and Google Sheets">
  <meta property="og:description" content="{html.escape(pin2['description'])}">
  <meta property="og:image" content="{pin2_url}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin2['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Small Business &amp; Trade Bookkeeping">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="11-Tab Trade Bookkeeping Setup Guide | Cellwork">
  <meta name="twitter:description" content="{html.escape(pin2['description'])}">
  <meta name="twitter:image" content="{pin2_url}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --ground: #F5F7F9;
      --surface: #FFFFFF;
      --surface-alt: #EAEFF4;
      --ink: #0F1722;
      --ink-muted: #3D4A5C;
      --rule: #0F1722;
      --rule-soft: #D3DCE6;
      --accent: #C26A0A;
      --signal: #E58A1E;
      --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
      --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    body {{ background: var(--ground); color: var(--ink); font-family: var(--font-body); }}
    h1, h2, h3 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--ground); }}
    .header-inner {{ padding: 14px 0; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 22px; background: var(--ink); color: #FFFFFF;
      font-weight: 700; text-decoration: none; border: 2px solid var(--ink);
    }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 20px; background: var(--surface); color: var(--ink);
      font-weight: 600; text-decoration: none; border: 2px solid var(--ink);
    }}
    .guide-grid {{
      display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 0.7fr);
      gap: 40px; padding: 48px 0 64px; align-items: start;
    }}
    .guide-article {{ min-width: 0; max-width: 72ch; }}
    .guide-article h1 {{ font-size: clamp(2rem, 3.6vw, 2.95rem); line-height: 1.06; margin: 0 0 16px; }}
    .guide-meta {{ font-size: 0.9rem; color: var(--ink-muted); margin-bottom: 24px; }}
    .guide-article h2 {{ font-size: 1.55rem; margin: 36px 0 12px; }}
    .guide-article p, .guide-article li {{ font-size: 1rem; line-height: 1.62; color: var(--ink-muted); }}
    .guide-article strong {{ color: var(--ink); }}
    .guide-article pre {{
      background: var(--ink); color: #F8FAFC; padding: 16px 18px; overflow-x: auto;
      font-family: var(--font-mono); font-size: 0.86rem; line-height: 1.5; margin: 16px 0;
    }}
    .pin-aside {{
      background: var(--surface); border: 2px solid var(--rule); padding: 18px;
      position: sticky; top: 24px;
    }}
    .pin-aside img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; border: 1px solid var(--rule-soft); margin-bottom: 14px; }}
    .pin-aside .actions {{ display: flex; flex-direction: column; gap: 10px; }}
    .site-footer {{ background: var(--ground); border-top: 2px solid var(--rule); padding: 32px 0 48px; font-size: 0.92rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--ink); font-weight: 600; text-decoration: underline; }}
    @media (max-width: 960px) {{
      .guide-grid {{ grid-template-columns: 1fr; padding: 28px 0 44px; }}
      .pin-aside {{ position: static; }}
    }}
    @media (max-width: 720px) {{
      .guide-article pre {{ font-size: 0.72rem; padding: 14px; }}
    }}
  </style>
  <script type="application/ld+json">{jsonld_str}</script>
{_gtm_head_snippet()}
</head>
<body>
{_gtm_body_snippet()}
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand-link" href="{CANONICAL}">Cellwork Trade Suite</a>
      <nav class="top-nav" aria-label="Guide navigation">
        <a href="{CANONICAL}">Product Overview</a>
        <a href="../{STARTER_FILENAME}" download>Free .xlsx Starter</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Full Suite ($29)</a>
      </nav>
    </div>
  </header>

  <main class="container guide-grid">
    <article class="guide-article">
      <h1>Set up an 11-tab trade bookkeeping workbook in Excel and Google Sheets</h1>
      <p class="guide-meta">By Ben (benthepythondev) | Updated {TODAY} | Applies to Cellwork Small Business &amp; Trade Bookkeeping Suite ($29 one-time)</p>

      <p>Most contractors lose margin between quoting a job and paying bills at month end because estimates, supplier invoices, and crew hours sit in three separate files. This guide walks through how the Cellwork workbook links 11 tabs so one entry updates job profit, monthly P&amp;L, and quarterly VAT reserves automatically.</p>

      <h2>Step 1: Keep a clean master copy and open in Excel or Google Sheets</h2>
      <p>After downloading the ZIP archive from Gumroad (or starting with the <a href="../{STARTER_FILENAME}" download>free Quarter P&amp;L starter</a>), unzip the folder and choose either the <strong>English</strong> or <strong>German</strong> edition. Leave the original file untouched as your backup template and duplicate it as <code>Cellwork_2027_Working.xlsx</code>.</p>
      <ul>
        <li><strong>Microsoft Excel:</strong> Double-click the <code>.xlsx</code> file. All formulas run locally with zero internet connection required.</li>
        <li><strong>Google Sheets:</strong> Open a blank Google Sheet, choose <strong>File &gt; Import &gt; Upload</strong>, select the <code>.xlsx</code> workbook, and choose Replace spreadsheet. All 11 tabs and cross-sheet formulas carry over cleanly.</li>
      </ul>

      <h2>Step 2: Configure your hourly labor burden and shop overhead rate</h2>
      <p>Open the <strong>Labor Burden</strong> tab first. Enter hourly crew wages, payroll tax, workers compensation, and realistic billable hours per year so your job quotes reflect true loaded crew cost rather than base pay alone. Next, set your shop overhead percentage (for example 12% for van, insurance, tools, and admin) and your local VAT or quarterly tax reserve rate.</p>

      <h2>Step 3: Quote the job and track actuals on one row</h2>
      <p>Every project gets one Job ID (such as <code>#1042 Kitchen Panel &amp; Rewire</code>). As supplier receipts arrive and weekly crew hours are logged on the <strong>Crew Timesheet</strong> tab, the <strong>Job Costing</strong> ledger computes exact direct cost, allocated overhead, net profit, and net margin percentage:</p>
<pre>Direct Cost  = Materials + (Crew Hours * Loaded Rate)
Overhead $   = ROUND(Direct Cost * Overhead_Pct, 0)
Total Cost   = Direct Cost + Overhead $
Net Profit   = Quote - Total Cost
Net Margin % = (Quote - Total Cost) / Quote</pre>
      <p>On the worked example (#1042 at a $4,800 quote with $1,350 materials, 24 crew hours at $65/hr, and 12% shop overhead), total job cost lands at $3,259, leaving $1,541 net profit (32.1% margin) and flagging $912 for the 19% VAT reserve.</p>

      <h2>Step 4: Close the month and reconcile receivables</h2>
      <p>Log client payments on the <strong>Income Ledger</strong> and supplier/shop bills on the <strong>Expense Ledger</strong>. The <strong>Monthly P&amp;L</strong> tab rolls up gross profit, operating profit, and margin across all 12 months while the <strong>Receivables</strong> tab highlights unpaid balances in 0-30, 31-60, and 60+ day aging buckets.</p>

      <h2>Step 5: Print the 100-page A4 logbook for field work</h2>
      <p>Print the included 100-page A4 PDF once into a truck binder so you can capture job-site measurements, materials tickets, and signatures on paper and transfer the final numbers into your workbook every Friday afternoon.</p>

      <p style="margin-top:28px;">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}" target="_blank" rel="noopener">Get Full 11-Tab Suite ($29 Once)</a>
      </p>
    </article>

    <aside class="pin-aside" aria-label="Workflow reference pin">
      <picture>
        <source srcset="../{pin2['stem']}.webp" type="image/webp">
        <img src="../{pin2['stem']}.png" width="1000" height="1500" alt="{html.escape(pin2['alt'])}">
      </picture>
      <div class="actions">
        <a class="btn-secondary" href="{html.escape(save_url)}" target="_blank" rel="noopener">Save Blueprint Pin on Pinterest</a>
        <a class="btn-secondary" href="../{STARTER_FILENAME}" download>Download Free Starter (.xlsx)</a>
        <a class="btn-primary" href="{CANONICAL}">Open Interactive Ledger</a>
      </div>
    </aside>
  </main>

  <footer class="site-footer">
    <div class="container">
      Cellwork Small Business &amp; Trade Bookkeeping Suite Setup Guide. Published by benthepythondev. <a href="{CANONICAL}">Back to product page</a>.
    </div>
  </footer>
  <script src="../../packs.js"></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    """Build clean AEO/agent-readable Markdown twin under packs/cellwork-trade-bookkeeping-suite.md."""
    ledger = compute_worked_ledger()
    lines = [
        f"# {PRODUCT_NAME}",
        "",
        f"> 11 linked bookkeeping and job-costing tabs for Microsoft Excel and Google Sheets plus a 100-page printable A4 job-site logbook PDF in English and German. One-time ${PRICE_USD} purchase on Gumroad with a 60-day money-back guarantee.",
        "",
        f"- **Canonical Product Rich Pin Page:** {CANONICAL}",
        f"- **Article Rich Pin Setup Guide:** {GUIDE_CANONICAL}",
        f"- **Direct Gumroad Checkout (${PRICE_USD} once):** {GUMROAD_URL}",
        f"- **Complete 3-Suite Collection (${BUNDLE_PRICE_USD} once):** {GUMROAD_BUNDLE_URL}",
        f"- **Ungated Free Starter Workbook (.xlsx):** {STARTER_URL}",
        f"- **Pinterest Visual Catalog CSV:** {CANONICAL}pinterest-catalog.csv",
        f"- **Pinterest Catalog RSS/XML:** {CANONICAL}catalog.xml",
        f"- **Pinterest Catalog JSON:** {CANONICAL}pinterest-catalog.json",
        f"- **Verified:** {TODAY}",
        "",
        "## What is included",
        "",
        f"- {TAB_COUNT} linked spreadsheet tabs: Job Costing, Estimate Calculator, Materials Markup, Labor Burden, Income Ledger, Expense Ledger, Monthly P&L, VAT & Tax Reserve, Invoices, Receivables, and Crew Timesheet.",
        f"- {PDF_PAGES}-page printable A4 job-site estimate and invoice logbook PDF.",
        "- Microsoft Excel (.xlsx), Google Sheets import file with identical formulas, and printable PDF in English and German in one ZIP download.",
        f"- Free ungated Quarter P&L & Job-Costing starter (.xlsx) available at {STARTER_URL}.",
        "",
        "## Worked 5-Job Contractor Ledger Example",
        "",
        "| Job | Trade Description | Quote | Materials | Crew | 12% OH | Net Profit | Margin |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in ledger["rows"]:
        lines.append(
            f"| {r['id']} | {r['job']} | ${r['quote']:,} | ${r['materials']:,} | ${r['labor']:,} | ${r['overhead']:,} | ${r['profit']:,} | {r['margin']:.1f}% |"
        )
    lines.extend(
        [
            f"| **Totals** | **5 Jobs ({ledger['tot_hours']}h)** | **${ledger['tot_quote']:,}** | **${ledger['tot_mat']:,}** | **${ledger['tot_labor']:,}** | **${ledger['tot_oh']:,}** | **${ledger['tot_profit']:,}** | **{ledger['total_margin']:.1f}%** |",
            "",
            f"- 19% VAT Reserve across the 5 worked jobs: **${ledger['vat_reserve']:,}**.",
            "",
            "## 3-Year Cost Comparison (Verified December 2026)",
            "",
            "| Product | Pricing | 3-Year Total | Notes |",
            "| --- | --- | --- | --- |",
            "| Cellwork Trade Bookkeeping Suite | $29 one-time | $29 | Offline Excel, Google Sheets & 100-page A4 PDF (EN + DE), 60-day guarantee |",
            "| Tiller Money | $99/year | $297 | Automated daily bank feeds into Google Sheets & Excel |",
            "| Wave Pro | $19/month or $190/year | $570-$684 | Hosted accounting, invoicing and card payments |",
            "| Vertex42 Free Templates | Free | $0 | Separate single-purpose Excel sheets for private use |",
            "",
            "## 2:3 Visual Search Catalog Pins",
            "",
        ]
    )
    for p in PIN_SPECS:
        lines.append(f"- **{p['pin_title']}**: {CANONICAL}{p['stem']}.png (1400x2100 PNG) / {CANONICAL}{p['stem']}.webp (1000x1500 WebP)")
    lines.extend(["", "## FAQ", ""])
    for q, a in FAQS:
        lines.append(f"### {q}")
        lines.append("")
        lines.append(a)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_catalog_feeds(out_dir: Path, pin_metrics: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Write pinterest-catalog.csv, catalog.xml (RSS 2.0), and pinterest-catalog.json."""
    csv_path = out_dir / "pinterest-catalog.csv"
    xml_path = out_dir / "catalog.xml"
    json_path = out_dir / "pinterest-catalog.json"

    all_png_urls = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    csv_fields = [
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
        "google_product_category",
        "product_type",
        "custom_label_0",
        "custom_label_1",
    ]

    csv_rows_out: list[dict[str, str]] = []
    manifest_pins: list[dict[str, Any]] = []
    for idx, p in enumerate(PIN_SPECS):
        img_url = f"{CANONICAL}{p['stem']}.png"
        webp_url = f"{CANONICAL}{p['stem']}.webp"
        add_imgs = [u for u in all_png_urls if u != img_url]
        dest_link = _pin_utm_url(p["destination"], p["utm_content"])
        row = {
            "id": p["id"],
            "title": p["title"],
            "description": p["description"],
            "link": dest_link,
            "image_link": img_url,
            "additional_image_link": ",".join(add_imgs),
            "price": f"{PRICE_STR} USD",
            "availability": "in stock",
            "condition": "new",
            "brand": BRAND,
            "google_product_category": "Software > Business & Productivity Software",
            "product_type": "Digital Downloads > Spreadsheets > Small Business & Trade Bookkeeping",
            "custom_label_0": p["custom_label_0"],
            "custom_label_1": p["custom_label_1"],
        }
        csv_rows_out.append(row)
        metrics = pin_metrics[p["stem"]]
        manifest_pins.append(
            {
                "index": idx,
                "id": p["id"],
                "stem": p["stem"],
                "richPinType": p["rich_pin_type"],
                "title": p["title"],
                "pinTitle": p["pin_title"],
                "description": p["description"],
                "alt": p["alt"],
                "link": dest_link,
                "imageUrl": img_url,
                "webpUrl": webp_url,
                "saveButtonUrl": _pin_save_button_url(p),
                "pngDimensions": metrics["pngDimensions"],
                "webpDimensions": metrics["webpDimensions"],
                "pngBytes": metrics["pngBytes"],
                "webpBytes": metrics["webpBytes"],
                "sha256": metrics["sha256"],
                "dhash": metrics["dhash"],
            }
        )

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=csv_fields)
        writer.writeheader()
        writer.writerows(csv_rows_out)

    rss = ET.Element("rss", {"version": "2.0", "xmlns:g": "http://base.google.com/ns/1.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{SHORT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} (${PRICE_USD} one-time)."
    )

    for row in csv_rows_out:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "g:id").text = row["id"]
        ET.SubElement(item, "title").text = row["title"]
        ET.SubElement(item, "description").text = row["description"]
        ET.SubElement(item, "link").text = row["link"]
        ET.SubElement(item, "g:image_link").text = row["image_link"]
        ET.SubElement(item, "g:additional_image_link").text = row["additional_image_link"]
        ET.SubElement(item, "g:price").text = row["price"]
        ET.SubElement(item, "g:availability").text = row["availability"]
        ET.SubElement(item, "g:condition").text = row["condition"]
        ET.SubElement(item, "g:brand").text = row["brand"]
        ET.SubElement(item, "g:google_product_category").text = row["google_product_category"]
        ET.SubElement(item, "g:product_type").text = row["product_type"]

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)

    manifest = {
        "schemaVersion": "1.0",
        "generatedOn": TODAY,
        "slug": SLUG,
        "gumroadProductId": GUMROAD_PRODUCT_ID,
        "productName": PRODUCT_NAME,
        "brand": BRAND,
        "priceUsd": PRICE_USD,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "gumroadUrl": GUMROAD_URL,
        "gumroadBundleUrl": GUMROAD_BUNDLE_URL,
        "starterWorkbookUrl": STARTER_URL,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": manifest_pins,
    }
    json_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify_artifacts(out_dir: Path = OUT_DIR) -> list[str]:
    """Verify all generated HTML, 2:3 images, dHash uniqueness, starter xlsx, and catalog feeds."""
    errors: list[str] = []
    required_files = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / STARTER_FILENAME,
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ]
    for p in PIN_SPECS:
        required_files.append(out_dir / f"{p['stem']}.png")
        required_files.append(out_dir / f"{p['stem']}.webp")

    for f in required_files:
        if not f.is_file():
            errors.append(f"Missing artifact: {f}")
    if errors:
        return errors

    pin_hashes: list[tuple[str, str]] = []
    for p in PIN_SPECS:
        png = out_dir / f"{p['stem']}.png"
        webp = out_dir / f"{p['stem']}.webp"
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"{png.name} size {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"{webp.name} size {im.size} != {WEBP_SIZE}")
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"{webp.name} too large: {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        h = dhash(png)
        pin_hashes.append((p["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            dist = hamming(h, sib_hash)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{p['stem']} dHash too close to {sib_name} (dist={dist})")

    for i in range(len(pin_hashes)):
        for j in range(i + 1, len(pin_hashes)):
            dist = hamming(pin_hashes[i][1], pin_hashes[j][1])
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{pin_hashes[i][0]} and {pin_hashes[j][0]} too similar (dist={dist})")

    for html_file in (out_dir / "index.html", out_dir / "guide" / "index.html"):
        text = html_file.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in text:
            errors.append(f"Forbidden github.io domain in {html_file}")
        if GTM_ID not in text:
            errors.append(f"Missing GTM {GTM_ID} in {html_file}")
        if GUMROAD_URL not in text:
            errors.append(f"Missing Gumroad URL {GUMROAD_URL} in {html_file}")
        if "AggregateRating" in text or '"@type":"Review"' in text:
            errors.append(f"Forbidden unverified review schema in {html_file}")
        if "\u2014" in text or "\u2013" in text:
            errors.append(f"Disallowed em/en dash in {html_file}")

    with (out_dir / "pinterest-catalog.csv").open(encoding="utf-8", newline="") as fh:
        csv_rows = list(csv.DictReader(fh))
    if len(csv_rows) != 3:
        errors.append(f"Expected 3 CSV rows, got {len(csv_rows)}")
    ET.parse(out_dir / "catalog.xml")
    manifest = json.loads((out_dir / "pinterest-catalog.json").read_text(encoding="utf-8"))
    if len(manifest.get("pins", [])) != 3:
        errors.append("pinterest-catalog.json must have 3 pins")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Preview outputs without writing files")
    parser.add_argument("--write", action="store_true", help="Render 2:3 pins and write HTML, starter xlsx, MD, CSV, XML, JSON")
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts and dHash uniqueness")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} (${PRICE_USD} one-time | {GUMROAD_URL})")
        print(f"[DRY-RUN] Canonical: {CANONICAL}")
        print(f"[DRY-RUN] Guide: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Starter workbook: {STARTER_URL} (from {STARTER_SRC.name})")
        print(
            f"[DRY-RUN] Would render {len(PIN_SPECS)} 2:3 pins "
            f"({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG + {WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)"
        )
        print(f"[DRY-RUN] Would write pinterest-catalog.csv, catalog.xml, pinterest-catalog.json, and {MD_TWIN}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        if not STARTER_SRC.is_file():
            raise FileNotFoundError(f"Missing starter workbook source: {STARTER_SRC}")
        shutil.copy2(STARTER_SRC, OUT_DIR / STARTER_FILENAME)
        pin_metrics = render_pins(OUT_DIR)
        (OUT_DIR / "index.html").write_text(build_product_rich_pin_html(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(build_article_rich_pin_html(), encoding="utf-8")
        MD_TWIN.write_text(build_markdown_twin(), encoding="utf-8")
        manifest = write_catalog_feeds(OUT_DIR, pin_metrics)
        print(f"Wrote {OUT_DIR} + {MD_TWIN}")
        for pin in manifest["pins"]:
            print(
                f"  {pin['stem']}: PNG {pin['pngDimensions'][0]}x{pin['pngDimensions'][1]} ({pin['pngBytes']} B) | "
                f"WebP {pin['webpDimensions'][0]}x{pin['webpDimensions'][1]} ({pin['webpBytes']} B) | dHash={pin['dhash']}"
            )

    if args.verify or args.write:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: Product + Article Rich Pins, 3 distinct 2:3 PNG/WebP mockups, starter .xlsx, CSV/XML/JSON feeds, and MD twin all valid.")


if __name__ == "__main__":
    main()
