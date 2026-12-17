#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, ungated 5-creditor starter workbook copy, and
Pinterest Catalog feeds (CSV, RSS/XML, JSON) for the Cellwork Debt Snowball &
Annual Family Finance Suite ($29 one-time, Gumroad /l/cellwork-debt-snowball-suite).

Generates under packs/cellwork-debt-snowball-suite/:
  - index.html                                           (Owned-domain Product Rich Pin page)
  - guide/index.html                                     (Owned-domain Article Rich Pin guide)
  - cellwork-debt-snowball-starter-5-creditor.xlsx       (Ungated 5-creditor Excel/Sheets starter)
  - pinterest-catalog.csv                                (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                          (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                               (Structured manifest + SHA256 + dHashes)
  - pin-debt-snowball-cascade-2x3.png/.webp              (1400x2100 HiDPI PNG + 1000x1500 WebP)
  - pin-snowball-vs-avalanche-guide-2x3.png/.webp
  - pin-zero-subscription-cost-benchmark-2x3.png/.webp
And Markdown twin:
  - packs/cellwork-debt-snowball-suite.md

Usage:
  python3 scripts/build_cellwork_debt_snowball_pinterest_assets.py --dry-run
  python3 scripts/build_cellwork_debt_snowball_pinterest_assets.py --write
  python3 scripts/build_cellwork_debt_snowball_pinterest_assets.py --verify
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
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "cellwork-debt-snowball-suite"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"
STARTER_FILENAME = "cellwork-debt-snowball-starter-5-creditor.xlsx"
STARTER_SOURCE = ROOT / "cellwork-debt-snowball" / STARTER_FILENAME

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
STARTER_URL = f"{CANONICAL}{STARTER_FILENAME}"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
BUNDLE_GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
GUMROAD_PRODUCT_ID = "gumroad:eBZ100VgyVHTjkLcBioP_w=="
GUMROAD_SKU = "bpddfq"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

PRODUCT_NAME = "Cellwork Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF)"
SHORT_NAME = "Cellwork Debt Snowball & Family Finance Suite"
PRICE_USD = 29
PRICE_STR = "29.00"
BUNDLE_PRICE_USD = 79
ZIP_SIZE = "227 KB"

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing covers and sibling Pinterest pin dHashes (all new pins keep Hamming >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "cover-cellwork-debt-snowball-suite": "c8ca4a4b4b494cca",
    "cover-cellwork-all-three-suite": "02a4df4d4d4d4d6d",
    "cover-cellwork-wedding-suite": "ee2d2d2dad8d2d2d",
    "cover-cellwork-trade-bookkeeping-suite": "ce4b4549484e4e49",
    "chrome-mv3-pin-stripe-architecture": "8cc4a6c0c8d8889a",
    "chrome-mv3-pin-cws-v2-ci-pipeline": "736f1f0f1f1d5961",
    "chrome-mv3-pin-zero-cut-cost-benchmark": "5d5e028282989884",
    "ecom-pin-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pin-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pin-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-pin-deal-pipeline": "92b0a4ea48888086",
    "wholesaler-pin-workflow-architecture": "6b1f4e4f4f4b2d79",
    "wholesaler-pin-roi-comparison": "696f82929898b606",
    "yahoo-pin-ledger-schema": "4659455ddcdc0d05",
    "yahoo-pin-n8n-sync-architecture": "8cb282a4a090c984",
    "yahoo-pin-year1-cost-benchmark": "59194c78796565cc",
    "snapchat-pin-story-schema": "8682b89d919a1a83",
    "snapchat-pin-n8n-flow": "616d715977638c29",
    "snapchat-pin-year1-benchmark": "86a28784849a9a03",
}

WORKBOOK_FORMULA_SPEC = """# Cellwork Debt Snowball Starter & Suite Rollover Math (Excel + Google Sheets)
# APR convention: enter 19.9 for 19.9 percent (never 0.199). Formulas divide by 100 and 12.

# 1. Monthly Rollover Pool (extra payment + cleared minimums from prior month)
G4 = Snowball_Starter!$B$11 + IF(B3<0.01, Snowball_Starter!$E$5, 0)
     + IF(C3<0.01, Snowball_Starter!$E$6, 0) + IF(D3<0.01, Snowball_Starter!$E$7, 0)
     + IF(E3<0.01, Snowball_Starter!$E$8, 0) + IF(F3<0.01, Snowball_Starter!$E$9, 0)

# 2. Monthly Interest Accrual per Creditor
Interest_i = MAX(PrevBalance_i, 0) * APR_i / 100 / 12

# 3. Balance After Minimum Payment, Then Snowball Cascade Allocation
AfterMin_i = MAX(PrevBalance_i + Interest_i - MIN(MinPay_i, PrevBalance_i + Interest_i), 0)
Extra_i    = MIN(RemainingPool, AfterMin_i)
NewBal_i   = MAX(AfterMin_i - Extra_i, 0)

# 4. Dynamic Debt-Free Month Lookup (zero macros, works offline in Excel & Google Sheets)
DebtFreeMonth = MAX(MATCH(0, Schedule!B:B, 0)-3, MATCH(0, Schedule!C:C, 0)-3, ...)"""

TWELVE_TABS_SPEC = """Cellwork Debt Snowball & Annual Family Finance Suite (12 Linked Tabs, EN + DE)
------------------------------------------------------------------------------
01. Start & Setup          : Currency selector, household payday cycle, APR entry check
02. Debt Inventory (25)    : Creditor name, starting balance, APR %, minimum, due date
03. Snowball Schedule      : Automatic rollover cascade (smallest balance first, 120+ mo)
04. Avalanche Schedule     : Highest-APR-first schedule with live interest-saved delta
05. Snowball vs Avalanche  : Side-by-side months to zero, interest delta, first-win dates
06. Annual Cash Flow (12M) : Monthly income, fixed bills, variable spend, surplus to debt
07. Monthly Budget Ledger  : Planned vs actual envelope totals feeding the annual sheet
08. Sinking Funds Tracker  : Car repairs, insurance renewals, annual gifts, property tax
09. Emergency Fund Ladder  : Starter $1,000 target to 3-month and 6-month runway milestones
10. Household Net Worth    : Assets minus liabilities logged monthly across the full year
11. Bill Calendar & Due    : Chronological due-date checklist to prevent late fees
12. Print Summary Sheet    : Clean A4/Letter dashboard matching the 100-page printable PDF"""

PDF_WORKBOOK_SPEC = """100-Page Printable Household Finance & Payoff Workbook (A4 PDF, EN + DE)
------------------------------------------------------------------------
- Section A (Pages 1-16)  : Master debt inventory sheets + 25-debt snowball thermometer logs
- Section B (Pages 17-40) : 12-month cash-flow spreads (planned vs actual per paycheck)
- Section C (Pages 41-64) : Monthly bill checklists, subscription audit & no-spend trackers
- Section D (Pages 65-84) : Sinking funds ledgers + emergency fund milestone bars
- Section E (Pages 85-100): Quarterly net worth reviews & year-end household audit pages

Delivered in one 227 KB ZIP with both English and German folders.
Print single-sided or duplex at home; zero ink-heavy dark fills."""

STARTER_PREVIEW_SPEC = """Free Ungated 5-Creditor Starter Workbook (Included Download on This Page)
-------------------------------------------------------------------------
Filename : cellwork-debt-snowball-starter-5-creditor.xlsx
Tabs     : README, Snowball_Starter (5 editable creditors), Schedule (120-month formulas)
Preloaded:
  1. Credit card A | $2,400 | 22.0% APR | $60 min  -> Clears Month 9
  2. Credit card B | $5,200 | 18.0% APR | $120 min -> Clears Month 21
  3. Auto loan     | $8,500 |  6.5% APR | $260 min -> Clears Month 27
  Extra payment    | +$250/mo ($690/mo total)
  Result           | Debt-free Month 27 | Total interest $2,127

Works directly in Microsoft Excel and via Google Drive -> Open with Google Sheets.
No email signup, no bank credentials, no trial clock."""

COMPETITOR_ROWS: list[dict[str, str]] = [
    {
        "name": "Cellwork Debt Snowball Suite",
        "price": "$29 once",
        "yr3": "$29",
        "privacy": "100% offline files; zero bank login",
        "formats": "Excel (.xlsx), Google Sheets, 100-page A4 PDF (EN + DE)",
        "highlight": "yes",
    },
    {
        "name": "Cellwork Complete 3-Suite Bundle",
        "price": "$79 once (saves $18)",
        "yr3": "$79",
        "privacy": "100% offline files; zero bank login",
        "formats": "Debt Snowball + Wedding + Trade Bookkeeping suites",
        "highlight": "yes",
    },
    {
        "name": "Tiller Money",
        "price": "$99/year (30-day trial)",
        "yr3": "$297",
        "privacy": "Automated bank feed connection required",
        "formats": "Google Sheets & Excel feeds (no dedicated PDF workbook)",
        "highlight": "no",
    },
    {
        "name": "YNAB (You Need A Budget)",
        "price": "$109/year or $14.99/mo",
        "yr3": "$327",
        "privacy": "Cloud SaaS account + optional bank sync",
        "formats": "Web & mobile apps (no editable Excel/Sheets workbook)",
        "highlight": "no",
    },
    {
        "name": "Quicken Simplifi",
        "price": "$83.88/yr list ($4.19/mo promo)",
        "yr3": "$218",
        "privacy": "Cloud SaaS account + bank aggregation",
        "formats": "Web & mobile apps (no printable binder PDF)",
        "highlight": "no",
    },
    {
        "name": "Vertex42 Debt Reduction Calculator",
        "price": "Free basic / paid upgrades",
        "yr3": "$0+",
        "privacy": "Offline spreadsheet",
        "formats": "10-creditor payoff schedule only (no annual budget or PDF)",
        "highlight": "no",
    },
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "cellwork-debt-snowball-pin-01-cascade",
        "stem": "pin-debt-snowball-cascade-2x3",
        "rich_pin_type": "product",
        "title": "Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF, $29 Once)",
        "pin_title": "Debt Snowball Spreadsheet & 100-Page Printable Family Finance Suite ($29)",
        "description": (
            "Map up to 25 debts to zero with automatic monthly rollover, side-by-side Snowball vs Avalanche "
            "comparison, 12-month family cash flow, sinking funds, net worth, and a 100-page A4 printable PDF "
            "in English and German. One-time $29 purchase, zero subscriptions, 60-day money-back guarantee. "
            "Includes a free ungated 5-creditor starter .xlsx download."
        ),
        "alt": (
            "Vertical 2:3 household ledger sheet showing the Cellwork Debt Snowball cascade taking $16,100 in "
            "household debt to $0 in 27 months with +$250/mo extra: Credit Card A clears Month 9, Credit Card B "
            "clears Month 21, Auto Loan clears Month 27, plus the 12 linked Excel/Sheets tabs and 100-page A4 PDF."
        ),
        "utm_content": "pin_01_debt_snowball_cascade",
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_01_debt_snowball_cascade"
        ),
        "custom_label_0": "debt_snowball_cascade",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "cellwork-debt-snowball-pin-02-setup-guide",
        "stem": "pin-snowball-vs-avalanche-guide-2x3",
        "rich_pin_type": "article",
        "title": "How to Set Up a Debt Snowball vs Avalanche Spreadsheet in 15 Minutes (No Bank Login)",
        "pin_title": "4-Step Debt Snowball vs Avalanche Spreadsheet Setup Guide (Excel & Sheets)",
        "description": (
            "Step-by-step setup blueprint for building a private household debt payoff plan without connecting "
            "bank logins: list balances and APR as whole numbers, compare Snowball vs Avalanche interest saved, "
            "roll cleared minimums automatically across up to 25 debts, and print monthly A4 tracker sheets. "
            "Download the free 5-creditor Excel/Google Sheets starter first."
        ),
        "alt": (
            "Vertical 2:3 deep navy financial setup checklist showing four numbered steps to configure a debt "
            "snowball and avalanche spreadsheet in Excel or Google Sheets: inventory up to 25 debts, enter APR "
            "as percent numbers, activate rollover formulas, and print A4 household milestone pages."
        ),
        "utm_content": "pin_02_snowball_vs_avalanche_guide",
        "link": (
            f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_02_snowball_vs_avalanche_guide"
        ),
        "custom_label_0": "snowball_vs_avalanche_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "cellwork-debt-snowball-pin-03-cost-benchmark",
        "stem": "pin-zero-subscription-cost-benchmark-2x3",
        "rich_pin_type": "product",
        "title": "$29 One-Time Family Budget & Debt Suite vs $99/yr Tiller & $109/yr YNAB (3-Year Cost)",
        "pin_title": "$29 One-Time Budget Spreadsheet vs $297 Tiller & $327 YNAB (3-Year Cost)",
        "description": (
            "Verified Dec 2026 3-year household budgeting cost comparison: Cellwork Debt Snowball & Family "
            "Finance Suite is $29 once (Excel + Google Sheets + 100-page A4 PDF in English and German, 60-day "
            "guarantee) vs $297 over 3 years for Tiller ($99/yr), $327 for YNAB ($109/yr), and $218 for Quicken "
            "Simplifi. Zero bank credentials, zero annual renewal."
        ),
        "alt": (
            "Vertical 2:3 3-year budgeting software cost chart comparing Cellwork Debt Snowball Suite at $29 once "
            "against Quicken Simplifi ($218 over 3 years), Tiller Money ($297 over 3 years), and YNAB ($327 over "
            "3 years), highlighting $268 saved vs Tiller and $298 saved vs YNAB."
        ),
        "utm_content": "pin_03_zero_subscription_benchmark",
        "link": (
            f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin"
            f"&utm_campaign={SLUG}&utm_content=pin_03_zero_subscription_benchmark#compare"
        ),
        "custom_label_0": "zero_subscription_benchmark",
        "custom_label_1": "product_rich_pin",
    },
]

FAQS: list[tuple[str, str]] = [
    (
        "What files are inside the $29 Cellwork Debt Snowball & Annual Family Finance Suite?",
        "You receive one 227 KB ZIP with both English and German folders containing the 12-tab Microsoft Excel "
        "(.xlsx) workbook, the matching Google Sheets import file with live formulas, and a 100-page printable "
        "A4 household budget and debt payoff PDF.",
    ),
    (
        "How many debts does the full suite handle compared to the free starter?",
        "The free ungated starter sheet on this page models up to 5 creditors with full monthly rollover formulas. "
        "The full $29 suite scales to 25 debts, compares Snowball and Avalanche side by side, and links 12-month "
        "cash flow, sinking funds, net worth, and an emergency fund.",
    ),
    (
        "Do I have to link my bank accounts or pay a recurring fee?",
        "No. Cellwork is a one-time $29 purchase with zero subscriptions and zero bank logins. Every balance, "
        "payment, and budget stays locally in your own Excel file, Google Drive, or printed A4 binder.",
    ),
    (
        "How does Cellwork compare to Tiller ($99/yr) and YNAB ($109/yr)?",
        "Tiller ($99/yr) and YNAB ($109/yr) charge recurring annual fees for cloud bank-feed synchronization. "
        "Over 3 years, Tiller costs $297 and YNAB costs $327. If you prefer entering monthly balances yourself "
        "and owning the spreadsheet forever, Cellwork is $29 once.",
    ),
    (
        "How should I enter APR percentages in the workbook?",
        "Enter APR as a standard percent number such as 19.9 for 19.9 percent rather than 0.199. Every formula "
        "in both the free starter and full suite divides by 100 and by 12 to compute monthly interest.",
    ),
    (
        "What is the refund policy if the workbook does not fit my household?",
        "Every purchase on Gumroad is backed by a 60-day money-back guarantee. If the suite does not work as "
        "described in Excel, Google Sheets, or print, request a refund within 60 days for a full refund.",
    ),
]


def dhash(image_path: Path, hash_size: int = 8) -> str:
    """Compute 64-bit difference hash (16 hex chars) matching repo sibling pin audits."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(gray.get_flattened_data()) if hasattr(gray, "get_flattened_data") else list(gray.getdata())
    bits = 0
    for row in range(hash_size):
        offset = row * (hash_size + 1)
        for col in range(hash_size):
            bits = (bits << 1) | (1 if pixels[offset + col] > pixels[offset + col + 1] else 0)
    return f"{bits:016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinterest_save_url(pin: dict[str, Any]) -> str:
    img_url = f"{CANONICAL}{pin['stem']}.png"
    desc = f"{pin['pin_title']} | {pin['description']}"
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(
        {"url": pin["link"], "media": img_url, "description": desc}
    )


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Crisp Swiss household ledger showing the 27-month Snowball Cascade."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@500;600;700&family=JetBrains+Mono:wght@500;700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #F5F7FA; color: #101828;
    font-family: 'DM Sans', system-ui, sans-serif;
    font-variant-numeric: tabular-nums;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 74px 78px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
    background: #F5F7FA;
  }
  .top-strip {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 28px; border-bottom: 4px solid #101828;
  }
  .brand {
    display: flex; align-items: center; gap: 18px;
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 38px; font-weight: 800;
    color: #164E63; letter-spacing: -0.02em;
  }
  .brand-grid {
    width: 44px; height: 44px; display: grid; grid-template-columns: 1fr 1fr; gap: 6px;
  }
  .brand-grid span { background: #164E63; display: block; }
  .brand-grid span.hi { background: #0F766E; }
  .price-tag {
    background: #164E63; color: #FFFFFF; padding: 16px 32px;
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 36px; font-weight: 700;
  }
  .hero { padding: 34px 0 26px; }
  h1 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 92px; line-height: 0.99;
    letter-spacing: -0.035em; color: #101828; margin-bottom: 22px;
  }
  .sub {
    font-size: 32px; line-height: 1.38; color: #475467; max-width: 1120px; font-weight: 500;
  }
  .sheet {
    background: #FFFFFF; border: 3px solid #101828;
    display: flex; flex-direction: column;
  }
  .sheet-bar {
    background: #164E63; color: #FFFFFF; padding: 22px 34px;
    display: flex; justify-content: space-between; align-items: center;
  }
  .sheet-title {
    font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
  }
  .sheet-note {
    font-size: 22px; font-weight: 600; color: #CCFBF1;
  }
  .kpi-row {
    display: grid; grid-template-columns: repeat(3, 1fr);
    border-bottom: 2px solid #CBD5E1;
  }
  .kpi {
    padding: 28px 34px; border-right: 2px solid #CBD5E1;
  }
  .kpi:last-child { border-right: 0; }
  .kpi-label { font-size: 21px; color: #475467; font-weight: 600; margin-bottom: 8px; }
  .kpi-val {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 56px; font-weight: 800;
    color: #101828; line-height: 1;
  }
  .kpi-val.teal { color: #0F766E; }
  .kpi-sub { font-size: 20px; color: #475467; margin-top: 8px; }
  table.ledger {
    width: 100%; border-collapse: collapse;
  }
  table.ledger th {
    text-align: left; padding: 18px 26px; background: #EBF0F6;
    font-size: 22px; font-weight: 700; color: #101828; border-bottom: 2px solid #101828;
  }
  table.ledger th.num, table.ledger td.num { text-align: right; }
  table.ledger td {
    padding: 22px 26px; font-size: 26px; font-weight: 600;
    border-bottom: 2px solid #E2E8F0; color: #101828;
  }
  table.ledger tr.tot td {
    background: #F8FAFC; font-weight: 700; border-bottom: 2px solid #101828;
  }
  .clear-cell {
    color: #0F766E; font-weight: 700;
  }
  .curve-box {
    padding: 28px 34px 26px; background: #FFFFFF;
  }
  .curve-head {
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 14px;
  }
  .curve-title {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700; color: #101828;
  }
  .curve-meta { font-size: 21px; color: #475467; font-weight: 600; }
  .bottom-grid {
    display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 26px; margin-top: 26px;
  }
  .panel {
    background: #FFFFFF; border: 3px solid #101828; padding: 28px 32px;
  }
  .panel h2 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; font-weight: 700;
    color: #101828; margin-bottom: 14px;
  }
  .panel ul { list-style: none; display: flex; flex-direction: column; gap: 10px; }
  .panel li {
    font-size: 23px; line-height: 1.35; color: #334155; font-weight: 500;
    padding-left: 24px; position: relative;
  }
  .panel li::before {
    content: ""; position: absolute; left: 0; top: 12px;
    width: 10px; height: 10px; background: #0F766E;
  }
  .footer-strip {
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 24px; border-top: 4px solid #101828;
    font-size: 24px; font-weight: 700; color: #101828;
  }
  .footer-url {
    font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #164E63;
  }
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="top-strip">
      <div class="brand">
        <div class="brand-grid"><span></span><span class="hi"></span><span></span><span></span></div>
        <span>Cellwork Finance Suite</span>
      </div>
      <div class="price-tag">$29 One-Time | No Subscription</div>
    </div>

    <div class="hero">
      <h1>Debt Snowball &amp;<br>Family Finance Suite</h1>
      <p class="sub">12 linked Excel &amp; Google Sheets tabs for up to 25 debts plus a 100-page printable A4 workbook in English &amp; German.</p>
    </div>

    <div class="sheet">
      <div class="sheet-bar">
        <span class="sheet-title">Cellwork_Debt_Snowball_Suite.xlsx</span>
        <span class="sheet-note">Worked Example: +$250/mo Extra Rollover</span>
      </div>
      <div class="kpi-row">
        <div class="kpi">
          <div class="kpi-label">Starting Debt</div>
          <div class="kpi-val">$16,100</div>
          <div class="kpi-sub">3 of 25 debt rows shown</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Debt-Free Timeline</div>
          <div class="kpi-val teal">Month 27</div>
          <div class="kpi-sub">$690/mo steady payment</div>
        </div>
        <div class="kpi">
          <div class="kpi-label">Total Interest</div>
          <div class="kpi-val">$2,127</div>
          <div class="kpi-sub">Snowball + Avalanche side-by-side</div>
        </div>
      </div>
      <table class="ledger">
        <thead>
          <tr>
            <th>Creditor</th>
            <th class="num">Balance</th>
            <th class="num">APR</th>
            <th class="num">Minimum</th>
            <th class="num">Snowball Cleared</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>1. Credit Card A</td>
            <td class="num">$2,400</td>
            <td class="num">22.0%</td>
            <td class="num">$60</td>
            <td class="num clear-cell">Month 9</td>
          </tr>
          <tr>
            <td>2. Credit Card B</td>
            <td class="num">$5,200</td>
            <td class="num">18.0%</td>
            <td class="num">$120</td>
            <td class="num clear-cell">Month 21</td>
          </tr>
          <tr>
            <td>3. Auto Loan</td>
            <td class="num">$8,500</td>
            <td class="num">6.5%</td>
            <td class="num">$260</td>
            <td class="num clear-cell">Month 27</td>
          </tr>
          <tr class="tot">
            <td>Total Household Rollover</td>
            <td class="num">$16,100</td>
            <td class="num">3 Debts</td>
            <td class="num">$440 + $250</td>
            <td class="num clear-cell">$0 Balance Mo 27</td>
          </tr>
        </tbody>
      </table>
      <div class="curve-box">
        <div class="curve-head">
          <span class="curve-title">Remaining Principal Cascade ($16,100 to $0)</span>
          <span class="curve-meta">Each cleared minimum accelerates the next debt</span>
        </div>
        <svg viewBox="0 0 1160 220" width="1160" height="220" aria-hidden="true">
          <line x1="24" y1="184" x2="1136" y2="184" stroke="#CBD5E1" stroke-width="3"/>
          <line x1="24" y1="104" x2="1136" y2="104" stroke="#E2E8F0" stroke-width="2" stroke-dasharray="8 8"/>
          <line x1="24" y1="26" x2="1136" y2="26" stroke="#E2E8F0" stroke-width="2" stroke-dasharray="8 8"/>
          <polygon fill="#CCFBF1" opacity="0.55" points="24,26 394,86 888,154 1136,184 24,184"/>
          <polyline fill="none" stroke="#0F766E" stroke-width="6" points="24,26 394,86 888,154 1136,184"/>
          <circle cx="24" cy="26" r="10" fill="#164E63"/>
          <circle cx="394" cy="86" r="10" fill="#164E63"/>
          <circle cx="888" cy="154" r="10" fill="#164E63"/>
          <circle cx="1136" cy="184" r="11" fill="#0F766E"/>
          <text x="24" y="214" font-size="22" font-weight="700" fill="#475467">Today: $16,100</text>
          <text x="320" y="64" font-size="22" font-weight="700" fill="#101828">Card A cleared (Mo 9)</text>
          <text x="720" y="112" font-size="22" font-weight="700" fill="#101828">Card B cleared (Mo 21)</text>
          <text x="920" y="214" font-size="22" font-weight="700" fill="#0F766E">Debt-Free: Month 27</text>
        </svg>
      </div>
    </div>

    <div class="bottom-grid">
      <div class="panel">
        <h2>Inside the 227 KB ZIP (EN + DE)</h2>
        <ul>
          <li>12 linked Excel (.xlsx) &amp; Google Sheets tabs</li>
          <li>Snowball &amp; Avalanche payoff for up to 25 debts</li>
          <li>12-month cash flow, sinking funds &amp; net worth</li>
          <li>100-page printable A4 household binder PDF</li>
        </ul>
      </div>
      <div class="panel">
        <h2>Try Before Buying</h2>
        <ul>
          <li>Free 5-creditor .xlsx starter download</li>
          <li>Zero bank logins or cloud tracking</li>
          <li>60-day money-back guarantee</li>
          <li>Instant download on Gumroad</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="footer-strip">
    <span>Instant ZIP Download + Free 5-Creditor Starter</span>
    <span class="footer-url">listingrail.com/packs/cellwork-debt-snowball-suite/</span>
  </div>
</div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): High-contrast deep navy 4-step Snowball vs Avalanche setup guide."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@500;600;700&family=JetBrains+Mono:wght@500;700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #0B1622; color: #F8FAFC;
    font-family: 'DM Sans', system-ui, sans-serif;
    font-variant-numeric: tabular-nums;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 76px 80px 70px;
    display: flex; flex-direction: column; justify-content: space-between;
    background: #0B1622;
  }
  .top-row {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 28px; border-bottom: 3px solid #26425A;
  }
  .kicker {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 32px; font-weight: 700;
    color: #5EEAD4;
  }
  .tag {
    background: #13293D; border: 2px solid #5EEAD4; color: #CCFBF1;
    padding: 12px 26px; font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700;
  }
  .hero { padding: 38px 0 32px; }
  h1 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 86px; line-height: 1.02;
    letter-spacing: -0.03em; color: #FFFFFF; margin-bottom: 24px;
  }
  .sub {
    font-size: 31px; line-height: 1.4; color: #CBD5E1; max-width: 1140px;
  }
  .steps {
    display: flex; flex-direction: column; gap: 24px;
  }
  .step {
    background: #122334; border: 2px solid #27445E; padding: 30px 34px;
    display: grid; grid-template-columns: 96px 1fr; gap: 28px; align-items: start;
  }
  .num {
    width: 86px; height: 86px; background: #0F766E; color: #FFFFFF;
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 44px; font-weight: 800;
    display: flex; align-items: center; justify-content: center;
  }
  .num.alt { background: #1E5F74; }
  .step h2 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 35px; font-weight: 700;
    color: #FFFFFF; margin-bottom: 8px;
  }
  .step p {
    font-size: 25px; line-height: 1.4; color: #CBD5E1; margin-bottom: 12px;
  }
  .formula {
    background: #08111A; border-left: 5px solid #5EEAD4; color: #99F6E4;
    font-family: 'JetBrains Mono', monospace; font-size: 21px; padding: 12px 18px;
  }
  .compare-strip {
    display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 26px;
  }
  .method {
    background: #122334; border: 2px solid #27445E; padding: 26px 30px;
  }
  .method h3 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; color: #5EEAD4;
    margin-bottom: 10px;
  }
  .method p { font-size: 23px; line-height: 1.4; color: #E2E8F0; }
  .footer-strip {
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 26px; border-top: 3px solid #26425A;
    font-size: 24px; font-weight: 600; color: #E2E8F0;
  }
  .footer-url { font-family: 'JetBrains Mono', monospace; font-size: 21px; color: #5EEAD4; }
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="top-row">
      <div class="kicker">Cellwork Setup Blueprint</div>
      <div class="tag">EXCEL + GOOGLE SHEETS + A4 PDF</div>
    </div>

    <div class="hero">
      <h1>Snowball vs Avalanche<br>in 15 Minutes</h1>
      <p class="sub">Four offline steps to build a self-updating 25-debt payoff schedule without linking bank accounts or renting a monthly app.</p>
    </div>

    <div class="steps">
      <div class="step">
        <div class="num">1</div>
        <div>
          <h2>Enter balances, minimums &amp; whole-number APR</h2>
          <p>List each creditor once in the Debt Inventory tab. Type 19.9 for 19.9% APR so formulas never misread decimals by 100x.</p>
          <div class="formula">Monthly Interest = MAX(PrevBalance, 0) * APR / 100 / 12</div>
        </div>
      </div>

      <div class="step">
        <div class="num alt">2</div>
        <div>
          <h2>Set your monthly extra snowball pool</h2>
          <p>Add any steady extra amount from your 12-month household cash flow tab. Even +$150 to +$250/mo cuts years off payoff.</p>
          <div class="formula">Rollover Pool = Extra + SUM(Cleared_Debt_Minimums)</div>
        </div>
      </div>

      <div class="step">
        <div class="num">3</div>
        <div>
          <h2>Compare Snowball and Avalanche side by side</h2>
          <p>Read the exact debt-free month and total interest for both methods before deciding which payoff order keeps your household consistent.</p>
          <div class="formula">DebtFreeMonth = MAX(MATCH(0, Schedule!B:B, 0) - 3, ...)</div>
        </div>
      </div>

      <div class="step">
        <div class="num alt">4</div>
        <div>
          <h2>Print your monthly A4 milestone sheets</h2>
          <p>Keep the 100-page A4 PDF binder on the kitchen counter (English or German) and cross off every cleared balance.</p>
          <div class="formula">Includes free ungated 5-creditor starter .xlsx to test today</div>
        </div>
      </div>
    </div>

    <div class="compare-strip">
      <div class="method">
        <h3>Debt Snowball</h3>
        <p>Smallest balance first. Clears whole accounts early to free up monthly cash flow and momentum.</p>
      </div>
      <div class="method">
        <h3>Debt Avalanche</h3>
        <p>Highest APR first. Minimizes total mathematical interest paid across high-rate credit cards.</p>
      </div>
    </div>
  </div>

  <div class="footer-strip">
    <span>Full Setup Guide + Free 5-Creditor .xlsx</span>
    <span class="footer-url">listingrail.com/packs/cellwork-debt-snowball-suite/guide/</span>
  </div>
</div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): High-impact 3-year household budgeting cost comparison bar chart."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@500;600;700&family=JetBrains+Mono:wght@500;700&display=swap">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #E6ECF2; color: #101828;
    font-family: 'DM Sans', system-ui, sans-serif;
    font-variant-numeric: tabular-nums;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 74px 78px 68px;
    display: flex; flex-direction: column; justify-content: space-between;
    background: #E6ECF2;
  }
  .header-row {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 26px; border-bottom: 4px solid #101828;
  }
  .eyebrow {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 32px; font-weight: 700;
    color: #164E63;
  }
  .date-badge {
    background: #101828; color: #FFFFFF; padding: 12px 24px;
    font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 700;
  }
  .hero { padding: 34px 0 28px; }
  h1 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 88px; line-height: 1.01;
    letter-spacing: -0.035em; color: #101828; margin-bottom: 22px;
  }
  .sub {
    font-size: 32px; line-height: 1.38; color: #334155; max-width: 1140px; font-weight: 500;
  }
  .chart-card {
    background: #FFFFFF; border: 3px solid #101828; padding: 44px 46px;
    display: flex; flex-direction: column; gap: 30px;
  }
  .chart-title {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 36px; font-weight: 700;
    color: #101828; padding-bottom: 18px; border-bottom: 2px solid #CBD5E1;
    display: flex; justify-content: space-between; align-items: baseline;
  }
  .chart-title span.small { font-size: 22px; color: #475467; font-family: 'DM Sans', sans-serif; font-weight: 600; }
  .bar-row {
    display: flex; flex-direction: column; gap: 10px;
  }
  .bar-meta {
    display: flex; justify-content: space-between; align-items: baseline;
  }
  .bar-name { font-size: 28px; font-weight: 700; color: #101828; }
  .bar-detail { font-size: 23px; font-weight: 600; color: #475467; }
  .bar-track {
    width: 100%; height: 64px; background: #EBF0F6; position: relative;
    display: flex; align-items: center;
  }
  .bar-fill {
    height: 100%; display: flex; align-items: center; justify-content: flex-end;
    padding-right: 22px; color: #FFFFFF;
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 34px; font-weight: 800;
  }
  .bar-fill.win { background: #0F766E; justify-content: flex-start; padding-left: 20px; min-width: 165px; }
  .bar-fill.mid { background: #475569; }
  .bar-fill.high { background: #1E293B; }
  .bar-fill.max { background: #164E63; }
  .bar-call {
    margin-left: 20px; font-size: 24px; font-weight: 700; color: #0F766E;
  }
  .savings-band {
    background: #164E63; color: #FFFFFF; padding: 36px 42px;
    display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px; margin-top: 26px;
  }
  .sav-box { border-right: 2px solid #2A6F86; padding-right: 20px; }
  .sav-box:last-child { border-right: 0; padding-right: 0; }
  .sav-label { font-size: 21px; color: #CCFBF1; font-weight: 600; margin-bottom: 8px; }
  .sav-val {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 56px; font-weight: 800;
    color: #FFFFFF; line-height: 1;
  }
  .sav-sub { font-size: 20px; color: #E2E8F0; margin-top: 8px; }
  .footnote {
    font-size: 20px; color: #475467; line-height: 1.4; margin-top: 18px;
  }
  .bottom-cards {
    display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 24px;
  }
  .bcard {
    background: #FFFFFF; border: 3px solid #101828; padding: 26px 30px;
  }
  .bcard h3 {
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 28px; font-weight: 700;
    color: #101828; margin-bottom: 10px;
  }
  .bcard p { font-size: 22px; line-height: 1.4; color: #334155; font-weight: 500; }
  .footer-strip {
    display: flex; justify-content: space-between; align-items: center; gap: 20px;
    padding-top: 24px; border-top: 4px solid #101828;
    font-size: 23px; font-weight: 700; color: #101828; white-space: nowrap;
  }
  .footer-url { font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #164E63; white-space: nowrap; }
</style>
</head>
<body>
<div class="canvas">
  <div>
    <div class="header-row">
      <div class="eyebrow">Household Finance Cost Benchmark</div>
      <div class="date-badge">VERIFIED DEC 2026</div>
    </div>

    <div class="hero">
      <h1>Own Your Budget.<br>Stop Paying $99+/yr.</h1>
      <p class="sub">3-year cumulative cost of Cellwork ($29 one-time Excel + Google Sheets + 100-page PDF) vs recurring subscription apps.</p>
    </div>

    <div class="chart-card">
      <div class="chart-title">
        <span>3-Year Total Cost (USD)</span>
        <span class="small">Published seller pricing, Dec 2026</span>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <span class="bar-name">Cellwork Debt Snowball Suite</span>
          <span class="bar-detail">$29 one-time | Excel + Sheets + 100p A4 PDF (EN + DE)</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill win" style="width: 15%;">$29</div>
          <span class="bar-call">No renewal ever | 60-day guarantee</span>
        </div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <span class="bar-name">Quicken Simplifi</span>
          <span class="bar-detail">$4.19/mo Yr 1 promo + $6.99/mo list (billed annually)</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill mid" style="width: 67%;">$218</div>
        </div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <span class="bar-name">Tiller Money</span>
          <span class="bar-detail">$99/year after 30-day free trial (automated bank feeds)</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill high" style="width: 91%;">$297</div>
        </div>
      </div>

      <div class="bar-row">
        <div class="bar-meta">
          <span class="bar-name">YNAB (You Need A Budget)</span>
          <span class="bar-detail">$109/year annual plan ($14.99/mo monthly)</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill max" style="width: 100%;">$327</div>
        </div>
      </div>
    </div>

    <div class="savings-band">
      <div class="sav-box">
        <div class="sav-label">Saved vs Tiller (3 yr)</div>
        <div class="sav-val">$268</div>
        <div class="sav-sub">Goes straight to debt principal</div>
      </div>
      <div class="sav-box">
        <div class="sav-label">Saved vs YNAB (3 yr)</div>
        <div class="sav-val">$298</div>
        <div class="sav-sub">Zero annual renewal bill</div>
      </div>
      <div class="sav-box">
        <div class="sav-label">Bank Login Needed</div>
        <div class="sav-val">None</div>
        <div class="sav-sub">Private local &amp; printable files</div>
      </div>
    </div>

    <p class="footnote">Published prices checked 2026-12-17 on seller sites: tiller.com/pricing ($99/yr), ynab.com/pricing ($109/yr), quicken.com/products/simplifi ($4.19/mo yr 1 promo, $6.99/mo list). Tiller, YNAB, and Simplifi offer automated bank feeds; Cellwork is an offline self-owned spreadsheet and printable PDF suite.</p>

    <div class="bottom-cards">
      <div class="bcard">
        <h3>What Your $29 Unlocks</h3>
        <p>12 linked Excel &amp; Google Sheets tabs for 25 debts, Snowball vs Avalanche, annual cash flow, and a 100-page A4 PDF (EN + DE).</p>
      </div>
      <div class="bcard">
        <h3>Try Free + 60-Day Guarantee</h3>
        <p>Test the free ungated 5-creditor .xlsx starter first. Every full suite purchase carries a 60-day money-back guarantee.</p>
      </div>
    </div>
  </div>

  <div class="footer-strip">
    <span>Free 5-Creditor Starter + Live Calculator</span>
    <span class="footer-url">listingrail.com/packs/cellwork-debt-snowball-suite/</span>
  </div>
</div>
</body>
</html>"""


def render_pins(out_dir: Path) -> dict[str, dict[str, Any]]:
    """Render all three 2:3 vertical pins at 1400x2100 PNG and 1000x1500 fast WebP."""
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
            f"""const {{ chromium }} = require('playwright');
const jobs = {json.dumps(jobs)};
(async () => {{
  const browser = await chromium.launch({{ headless: true }});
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
            raw_path = Path(job["raw"])
            png_path = out_dir / f"{stem}.png"
            webp_path = out_dir / f"{stem}.webp"
            with Image.open(raw_path) as im:
                rgb = im.convert("RGB")
                hi = rgb.resize(PNG_SIZE, Image.Resampling.LANCZOS)
                hi.save(png_path, format="PNG", optimize=True)
                lo = rgb.resize(WEBP_SIZE, Image.Resampling.LANCZOS)
                for q in (84, 76, 68):
                    lo.save(webp_path, format="WEBP", quality=q, method=6)
                    if webp_path.stat().st_size <= MAX_WEBP_BYTES:
                        break
            results[stem] = {
                "png_bytes": png_path.stat().st_size,
                "webp_bytes": webp_path.stat().st_size,
                "sha256": sha256_file(png_path),
                "dhash": dhash(png_path),
            }
        return results


def build_product_jsonld() -> str:
    graph: list[dict[str, Any]] = [
        {
            "@type": "Product",
            "name": PRODUCT_NAME,
            "sku": GUMROAD_SKU,
            "description": (
                "Zero-subscription household debt payoff and family finance suite with 12 linked Excel and "
                "Google Sheets tabs (up to 25 debts with automatic monthly rollover, side-by-side Snowball vs "
                "Avalanche comparison, 12-month cash flow, sinking funds, net worth, emergency fund) plus a "
                "100-page printable A4 workbook PDF in English and German."
            ),
            "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
            "url": CANONICAL,
            "brand": {"@type": "Brand", "name": "Cellwork"},
            "category": "Personal Finance & Budgeting Spreadsheets",
            "offers": {
                "@type": "Offer",
                "url": GUMROAD_URL,
                "priceCurrency": "USD",
                "price": PRICE_STR,
                "availability": "https://schema.org/InStock",
                "itemCondition": "https://schema.org/NewCondition",
                "seller": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
            },
        },
        {
            "@type": "SoftwareApplication",
            "name": SHORT_NAME,
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "Microsoft Excel, Google Sheets, PDF (A4 Print)",
            "url": CANONICAL,
            "downloadUrl": STARTER_URL,
            "offers": {
                "@type": "Offer",
                "price": PRICE_STR,
                "priceCurrency": "USD",
                "url": GUMROAD_URL,
            },
        },
        {
            "@type": "HowTo",
            "name": "How to build a zero-subscription debt snowball payoff plan in Excel or Google Sheets",
            "description": (
                "Set up the free 5-creditor starter or full 25-debt Cellwork suite in four steps without "
                "connecting bank logins."
            ),
            "step": [
                {
                    "@type": "HowToStep",
                    "name": "Download the workbook and choose English or German",
                    "text": "Open the .xlsx workbook directly in Microsoft Excel or import it into Google Sheets.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Enter balances, minimums, and whole-number APR",
                    "text": "List creditors smallest balance first and enter APR as a whole percent number like 19.9.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Add your monthly extra payment and compare Snowball vs Avalanche",
                    "text": "Review your debt-free month, cleared-account dates, and total interest saved.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Track monthly cash flow and print the A4 workbook",
                    "text": "Use the 12-month cash flow, sinking funds, and 100-page A4 PDF binder to stay on plan.",
                },
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Digital Packs & Suites", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
            ],
        },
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
    ]
    for pin in PIN_SPECS:
        graph.append(
            {
                "@type": "ImageObject",
                "name": pin["pin_title"],
                "description": pin["alt"],
                "contentUrl": f"{CANONICAL}{pin['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            }
        )
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def build_article_jsonld() -> str:
    pin = PIN_SPECS[1]
    graph: list[dict[str, Any]] = [
        {
            "@type": "Article",
            "headline": "How to Set Up a Debt Snowball vs Avalanche Spreadsheet in 15 Minutes",
            "description": pin["description"],
            "image": f"{CANONICAL}{pin['stem']}.png",
            "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
            "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
            "datePublished": PUBLISHED_ISO,
            "dateModified": PUBLISHED_ISO,
            "mainEntityOfPage": GUIDE_CANONICAL,
        },
        {
            "@type": "HowTo",
            "name": "Debt Snowball vs Avalanche Excel and Google Sheets Setup Checklist",
            "description": pin["description"],
            "step": [
                {
                    "@type": "HowToStep",
                    "name": "Audit and sort your debts",
                    "text": "Record creditor name, current payoff balance, APR as a whole percent number, and minimum payment.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Allocate a steady monthly extra snowball amount",
                    "text": "Confirm your surplus from the 12-month cash flow tab and enter it in the extra payment cell.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Compare Snowball vs Avalanche payoff schedules",
                    "text": "Review months to debt-free and interest difference side by side before locking your order.",
                },
                {
                    "@type": "HowToStep",
                    "name": "Print monthly A4 tracker sheets",
                    "text": "Use the included 100-page A4 PDF workbook in English or German to mark each cleared milestone.",
                },
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Digital Packs & Suites", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
            ],
        },
        {
            "@type": "ImageObject",
            "name": pin["pin_title"],
            "description": pin["alt"],
            "contentUrl": f"{CANONICAL}{pin['stem']}.png",
            "width": PNG_SIZE[0],
            "height": PNG_SIZE[1],
            "encodingFormat": "image/png",
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=True)


def render_product_page() -> str:
    hero_pin = PIN_SPECS[0]
    hero_png = f"{CANONICAL}{hero_pin['stem']}.png"

    pin_cards = []
    for idx, pin in enumerate(PIN_SPECS, start=1):
        save_href = html.escape(pinterest_save_url(pin))
        target_href = "guide/" if pin["rich_pin_type"] == "article" else "#compare" if idx == 3 else "#simulator"
        target_label = (
            "Read Setup Guide" if pin["rich_pin_type"] == "article"
            else "Inspect 3-Year Math" if idx == 3
            else "Run Payoff Simulator"
        )
        pin_cards.append(
            f"""          <figure class="pin-item">
            <div class="pin-frame">
              <picture>
                <source srcset="{pin['stem']}.webp" type="image/webp">
                <img src="{pin['stem']}.png" width="1000" height="1500" loading="lazy" alt="{html.escape(pin['alt'])}">
              </picture>
            </div>
            <figcaption>
              <h3>{html.escape(pin['pin_title'])}</h3>
              <p>{html.escape(pin['description'])}</p>
              <div class="pin-actions">
                <a class="btn-secondary" href="{save_href}" target="_blank" rel="noopener noreferrer">Save 2:3 Pin on Pinterest</a>
                <a class="pin-link" href="{target_href}">{target_label}</a>
                <a class="pin-link" href="{pin['stem']}.png" download>1400x2100 PNG</a>
              </div>
            </figcaption>
          </figure>"""
        )

    compare_trs = []
    for row in COMPETITOR_ROWS:
        cls = ' class="row-highlight"' if row["highlight"] == "yes" else ""
        compare_trs.append(
            f"""            <tr{cls}>
              <th scope="row">{html.escape(row['name'])}</th>
              <td><strong>{html.escape(row['price'])}</strong></td>
              <td class="num"><strong>{html.escape(row['yr3'])}</strong></td>
              <td>{html.escape(row['privacy'])}</td>
              <td>{html.escape(row['formats'])}</td>
            </tr>"""
        )

    faq_blocks = []
    for q, a in FAQS:
        faq_blocks.append(
            f"""          <div class="faq-item">
            <h3>{html.escape(q)}</h3>
            <p>{html.escape(a)}</p>
          </div>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cellwork Debt Snowball &amp; Family Finance Suite ($29 Once) | Excel, Sheets &amp; PDF</title>
  <meta name="description" content="{html.escape(hero_pin['description'])}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="icon" href="/favicon.ico">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Product Rich Pin Metadata -->
  <meta property="og:type" content="product">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{html.escape(hero_pin['title'])}">
  <meta property="og:description" content="{html.escape(hero_pin['description'])}">
  <meta property="og:image" content="{hero_png}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(hero_pin['alt'])}">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="og:availability" content="instock">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="Cellwork">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(hero_pin['pin_title'])}">
  <meta name="twitter:description" content="{html.escape(hero_pin['description'])}">
  <meta name="twitter:image" content="{hero_png}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --ground: #F5F7FA;
      --surface: #FFFFFF;
      --surface-alt: #EBF0F6;
      --ink: #101828;
      --ink-muted: #475467;
      --rule: #101828;
      --rule-soft: #CBD5E1;
      --accent: #164E63;
      --accent-hover: #0E3A4A;
      --positive: #0F766E;
      --positive-soft: #CCFBF1;
      --code-bg: #0B1622;
      --code-ink: #E2E8F0;
      --font-display: 'Bricolage Grotesque', system-ui, -apple-system, sans-serif;
      --font-body: 'DM Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    body {{
      background: var(--ground);
      color: var(--ink);
      font-family: var(--font-body);
      font-variant-numeric: tabular-nums;
    }}
    h1, h2, h3 {{
      font-family: var(--font-display);
      letter-spacing: -0.028em;
      text-wrap: balance;
    }}
    a {{ color: var(--accent); }}
    .site-header {{
      background: var(--surface);
      border-bottom: 2px solid var(--rule);
    }}
    .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
    .brand-link {{
      display: inline-flex; align-items: center; gap: 10px;
      font-family: var(--font-display); font-weight: 800; font-size: 1.2rem;
      color: var(--ink); text-decoration: none;
    }}
    .brand-squares {{
      width: 22px; height: 22px; display: grid; grid-template-columns: 1fr 1fr; gap: 3px;
    }}
    .brand-squares span {{ background: var(--accent); display: block; }}
    .brand-squares span.hi {{ background: var(--positive); }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 10px 20px; align-items: center; }}
    .top-nav a {{
      color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem;
    }}
    .top-nav a:hover {{ color: var(--accent); text-decoration: underline; }}

    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 22px;
      background: var(--accent); color: #FFFFFF; border: 2px solid var(--accent);
      font-family: var(--font-display); font-weight: 700; font-size: 0.98rem;
      text-decoration: none; cursor: pointer;
      transition: background-color 160ms ease, transform 120ms ease;
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{
      background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; text-decoration: none;
    }}
    .btn-primary:active {{ transform: translateY(1px); }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 18px;
      background: var(--surface); color: var(--ink); border: 2px solid var(--rule);
      font-family: var(--font-display); font-weight: 700; font-size: 0.95rem;
      text-decoration: none; cursor: pointer;
      transition: background-color 160ms ease;
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); text-decoration: none; }}

    /* Hero split */
    .hero-band {{
      padding: 44px 0 52px;
      border-bottom: 2px solid var(--rule);
      background: var(--ground);
    }}
    .hero-split {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr);
      gap: 36px;
      align-items: start;
    }}
    .hero-split > *, .workbench-grid > *, .pin-grid > *, .faq-grid > *, .closing-grid > * {{
      min-width: 0; max-width: 100%;
    }}
    .hero-copy h1 {{
      font-size: clamp(2.15rem, 1.4rem + 2.5vw, 3.45rem);
      line-height: 1.03;
      color: var(--ink);
      margin-bottom: 18px;
    }}
    .hero-lede {{
      font-size: 1.1rem; line-height: 1.56; color: var(--ink-muted);
      max-width: 56ch; margin: 0 0 24px;
    }}
    .hero-lede strong {{ color: var(--ink); }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 20px; }}
    .hero-facts {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      border-top: 2px solid var(--rule); padding-top: 16px; gap: 16px;
    }}
    .fact-num {{
      font-family: var(--font-display); font-size: 1.45rem; font-weight: 800; color: var(--ink);
      line-height: 1.1;
    }}
    .fact-label {{ font-size: 0.86rem; color: var(--ink-muted); margin-top: 4px; }}

    /* Live spreadsheet preview artifact (data-ui) */
    .ledger-preview {{
      background: var(--surface); border: 2px solid var(--rule);
      overflow: hidden;
    }}
    .ledger-chrome {{
      background: var(--accent); color: #FFFFFF; padding: 12px 18px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      font-size: 0.86rem; font-weight: 600;
    }}
    .ledger-file {{ font-family: var(--font-mono); font-size: 0.82rem; }}
    .formula-bar {{
      background: var(--surface-alt); border-bottom: 1px solid var(--rule-soft);
      padding: 8px 16px; font-family: var(--font-mono); font-size: 0.78rem;
      color: var(--ink); overflow-x: auto; white-space: nowrap;
    }}
    .formula-bar span {{ color: var(--accent); font-weight: 700; margin-right: 10px; }}
    .preview-table-wrap {{ overflow-x: auto; }}
    table.preview-tbl {{
      width: 100%; border-collapse: collapse; font-size: 0.86rem;
    }}
    table.preview-tbl th, table.preview-tbl td {{
      padding: 10px 10px; border-bottom: 1px solid var(--rule-soft); text-align: left;
    }}
    table.preview-tbl th {{ background: #F8FAFC; font-weight: 700; font-size: 0.84rem; color: var(--ink-muted); }}
    table.preview-tbl .num {{ text-align: right; }}
    table.preview-tbl tr.sum-row td {{ background: var(--surface-alt); font-weight: 700; border-bottom: 0; }}
    .status-clear {{ color: var(--positive); font-weight: 700; }}
    .ledger-tabs {{
      display: flex; flex-wrap: wrap; gap: 6px; padding: 10px 14px;
      background: #F8FAFC; border-top: 1px solid var(--rule-soft);
      font-size: 0.78rem; font-weight: 600; color: var(--ink-muted);
    }}
    .ledger-tabs span {{ padding: 4px 8px; background: var(--surface); border: 1px solid var(--rule-soft); }}
    .ledger-tabs span.active {{ background: var(--accent); color: #FFFFFF; border-color: var(--accent); }}

    /* Sections */
    .band {{ padding: 56px 0; border-bottom: 1px solid var(--rule-soft); }}
    .band.alt {{ background: var(--surface); }}
    .band-head {{ max-width: 68ch; margin-bottom: 28px; }}
    .band-head h2 {{ font-size: clamp(1.6rem, 1.2rem + 1.4vw, 2.3rem); margin-bottom: 10px; }}
    .band-head p {{ margin: 0; color: var(--ink-muted); font-size: 1.02rem; }}

    /* Interactive Dual Workbench */
    .workbench-grid {{
      display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr);
      gap: 28px; align-items: start;
    }}
    .panel-box {{
      background: var(--surface); border: 2px solid var(--rule); padding: 24px;
    }}
    .panel-box h3 {{ font-size: 1.3rem; margin-bottom: 8px; }}
    .panel-sub {{ font-size: 0.94rem; color: var(--ink-muted); margin: 0 0 18px; }}
    .sim-controls {{
      display: flex; flex-wrap: wrap; gap: 14px; align-items: end; margin-bottom: 18px;
    }}
    .field {{ display: flex; flex-direction: column; gap: 6px; min-width: 150px; }}
    .field label {{ font-size: 0.86rem; font-weight: 700; color: var(--ink); }}
    .field input, .field select {{
      min-height: 44px; padding: 8px 12px; border: 2px solid var(--rule-soft);
      background: var(--surface); color: var(--ink); font-family: var(--font-body);
      font-size: 0.96rem; font-weight: 600;
    }}
    .field input:focus, .field select:focus {{ border-color: var(--accent); outline: none; }}
    .sim-table-wrap {{ overflow-x: auto; margin-bottom: 18px; }}
    table.sim-tbl {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; min-width: 500px; }}
    table.sim-tbl th, table.sim-tbl td {{ padding: 8px 8px; border-bottom: 1px solid var(--rule-soft); text-align: left; }}
    table.sim-tbl th {{ font-size: 0.82rem; color: var(--ink-muted); font-weight: 700; }}
    table.sim-tbl input {{
      width: 100%; min-height: 38px; padding: 6px 8px; border: 1px solid var(--rule-soft);
      font-family: var(--font-body); font-size: 0.9rem; font-weight: 600; color: var(--ink);
    }}
    table.sim-tbl input.num-in {{ text-align: right; }}
    .sim-kpis {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px; background: var(--surface-alt); padding: 16px; border: 1px solid var(--rule-soft);
    }}
    .sim-kpi-lbl {{ font-size: 0.82rem; color: var(--ink-muted); font-weight: 600; }}
    .sim-kpi-val {{
      font-family: var(--font-display); font-size: 1.5rem; font-weight: 800; color: var(--ink);
      margin-top: 2px;
    }}
    .sim-kpi-val.pos {{ color: var(--positive); }}
    .sim-summary {{ margin: 14px 0 0; font-size: 0.94rem; color: var(--ink-muted); line-height: 1.5; }}

    .savings-outputs {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 18px 0 14px;
    }}
    .sav-tile {{
      background: var(--surface-alt); border: 1px solid var(--rule-soft); padding: 14px;
    }}
    .sav-tile.highlight {{ background: var(--positive-soft); border-color: var(--positive); }}
    .sav-tile-lbl {{ font-size: 0.82rem; color: var(--ink-muted); font-weight: 600; }}
    .sav-tile-val {{
      font-family: var(--font-display); font-size: 1.65rem; font-weight: 800; color: var(--ink);
      margin-top: 2px;
    }}
    .sav-tile.highlight .sav-tile-val {{ color: var(--positive); }}

    /* Workbook Inspector Tabs */
    .inspector-box {{ background: var(--surface); border: 2px solid var(--rule); min-width: 0; max-width: 100%; overflow: hidden; }}
    .tab-bar {{
      display: flex; flex-wrap: wrap; border-bottom: 2px solid var(--rule);
      background: var(--surface-alt);
    }}
    .tab-btn {{
      min-height: 46px; padding: 10px 18px; border: 0; border-right: 1px solid var(--rule-soft);
      background: transparent; color: var(--ink); font-family: var(--font-display);
      font-weight: 700; font-size: 0.92rem; cursor: pointer;
    }}
    .tab-btn[aria-selected="true"] {{ background: var(--accent); color: #FFFFFF; }}
    .tab-panel {{ padding: 20px; min-width: 0; max-width: 100%; }}
    .tab-panel pre {{
      margin: 0; padding: 18px; background: var(--code-bg); color: var(--code-ink);
      font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.55; overflow-x: auto;
    }}
    .panel-bar {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      flex-wrap: wrap; margin-bottom: 12px;
    }}
    .panel-bar p {{ margin: 0; font-size: 0.94rem; color: var(--ink-muted); }}

    /* Pinterest 2:3 Visual Catalog */
    .pin-grid {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px;
    }}
    .pin-item {{
      margin: 0; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-direction: column;
    }}
    .pin-frame {{ border-bottom: 2px solid var(--rule); background: var(--surface-alt); }}
    .pin-frame img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; }}
    .pin-item figcaption {{
      padding: 18px; display: flex; flex-direction: column; flex: 1; gap: 10px;
    }}
    .pin-item h3 {{ font-size: 1.08rem; margin: 0; }}
    .pin-item p {{ font-size: 0.9rem; color: var(--ink-muted); line-height: 1.5; margin: 0; flex: 1; }}
    .pin-actions {{ display: flex; flex-direction: column; gap: 8px; margin-top: 8px; }}
    .pin-link {{ font-size: 0.88rem; font-weight: 600; color: var(--accent); }}
    .feed-strip {{
      display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center;
      margin-top: 22px; padding: 14px 18px; background: var(--surface-alt);
      border: 1px solid var(--rule-soft); font-size: 0.9rem;
    }}
    .feed-strip strong {{ color: var(--ink); }}
    .feed-strip a {{ font-family: var(--font-mono); font-size: 0.84rem; font-weight: 600; }}

    /* Comparison table */
    .table-scroll {{ overflow-x: auto; }}
    table.cmp-tbl {{
      width: 100%; min-width: 680px; border-collapse: collapse;
      background: var(--surface); border: 2px solid var(--rule);
    }}
    table.cmp-tbl th, table.cmp-tbl td {{
      padding: 13px 16px; border-bottom: 1px solid var(--rule-soft); text-align: left;
      vertical-align: top; font-size: 0.94rem;
    }}
    table.cmp-tbl thead th {{
      background: var(--surface-alt); font-family: var(--font-display);
      font-weight: 700; border-bottom: 2px solid var(--rule);
    }}
    table.cmp-tbl .num {{ text-align: right; }}
    table.cmp-tbl tr.row-highlight td, table.cmp-tbl tr.row-highlight th {{
      background: #ECFDF5;
    }}

    /* FAQ */
    .faq-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px 32px; }}
    .faq-item {{ border-top: 2px solid var(--rule); padding-top: 14px; }}
    .faq-item h3 {{ font-size: 1.06rem; margin-bottom: 8px; }}
    .faq-item p {{ margin: 0; font-size: 0.95rem; color: var(--ink-muted); line-height: 1.55; }}

    /* Final CTA Band */
    .closing-band {{
      background: var(--ink); color: #FFFFFF; padding: 52px 0;
    }}
    .closing-grid {{
      display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 0.7fr);
      gap: 32px; align-items: center;
    }}
    .closing-band h2 {{ color: #FFFFFF; font-size: clamp(1.65rem, 1.2rem + 1.4vw, 2.35rem); margin-bottom: 12px; }}
    .closing-band p {{ color: #CBD5E1; margin: 0 0 12px; max-width: 60ch; }}
    .closing-actions {{ display: flex; flex-direction: column; gap: 12px; }}
    .closing-actions .btn-primary {{ background: #FFFFFF; color: var(--ink); border-color: #FFFFFF; }}
    .closing-actions .btn-primary:hover {{ background: var(--positive-soft); border-color: var(--positive-soft); color: var(--ink); }}
    .closing-actions .btn-secondary {{ background: transparent; color: #FFFFFF; border-color: #64748B; }}
    .closing-actions .btn-secondary:hover {{ background: #1E293B; color: #FFFFFF; }}

    .site-footer {{
      background: var(--surface); border-top: 2px solid var(--rule);
      padding: 28px 0; font-size: 0.9rem; color: var(--ink-muted);
    }}
    .footer-inner {{
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px 24px;
    }}
    .footer-links {{ display: flex; flex-wrap: wrap; gap: 10px 18px; }}
    .footer-links a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 960px) {{
      .hero-split, .workbench-grid, .pin-grid, .faq-grid, .closing-grid {{
        grid-template-columns: 1fr;
      }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .hero-band {{ padding: 28px 0 36px; }}
      .panel-box {{ padding: 16px; }}
      .tab-panel {{ padding: 14px; }}
      .hero-facts, .sim-kpis, .savings-outputs {{ grid-template-columns: 1fr; }}
      .hero-actions a {{ width: 100%; }}
    }}
  </style>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
  }})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
  <script type="application/ld+json">{build_product_jsonld()}</script>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../">
        <span class="brand-squares" aria-hidden="true"><span></span><span class="hi"></span><span></span><span></span></span>
        <span>Cellwork on Listingrail</span>
      </a>
      <nav class="top-nav" aria-label="Product navigation">
        <a href="#simulator">Payoff Simulator</a>
        <a href="#visual-catalog">2:3 Visual Catalog</a>
        <a href="#compare">Cost vs Tiller &amp; YNAB</a>
        <a href="guide/">Setup Guide</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite ($29)</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <section class="hero-band">
      <div class="wrap hero-split">
        <div class="hero-copy">
          <h1>Pay off 25 debts with zero subscriptions</h1>
          <p class="hero-lede"><strong>Cellwork Debt Snowball &amp; Annual Family Finance Suite</strong> gives your household 12 linked Excel and Google Sheets tabs plus a 100-page printable A4 workbook PDF in English and German for <strong>$29 once</strong>. Download the free 5-creditor starter sheet below with no email gate, or unlock all 25 debts with a 60-day money-back guarantee.</p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite on Gumroad ($29 Once)</a>
            <a class="btn-secondary" href="{STARTER_FILENAME}" download>Download Free 5-Creditor Starter (.xlsx)</a>
          </div>
          <div class="hero-facts">
            <div>
              <div class="fact-num">12 Tabs + 100p PDF</div>
              <div class="fact-label">Excel, Google Sheets &amp; A4 print (EN + DE)</div>
            </div>
            <div>
              <div class="fact-num">Up to 25 Debts</div>
              <div class="fact-label">Automatic rollover, Snowball vs Avalanche</div>
            </div>
            <div>
              <div class="fact-num">$0 Bank Access</div>
              <div class="fact-label">Private offline files, 60-day refund policy</div>
            </div>
          </div>
        </div>

        <div class="ledger-preview" data-ui aria-label="Cellwork Debt Snowball workbook preview">
          <div class="ledger-chrome">
            <span class="ledger-file">Cellwork_Debt_Snowball_Suite.xlsx</span>
            <span>Worked Example: $16,100 to $0</span>
          </div>
          <div class="formula-bar"><span>fx</span>=MAX(Prev+Interest-MIN(MinPay,Prev+Interest)-MIN(RolloverPool,AfterMin), 0)</div>
          <div class="preview-table-wrap">
            <table class="preview-tbl">
              <thead>
                <tr>
                  <th scope="col">Creditor</th>
                  <th scope="col" class="num">Balance</th>
                  <th scope="col" class="num">APR</th>
                  <th scope="col" class="num">Min</th>
                  <th scope="col" class="num">Clears</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Credit card A</td>
                  <td class="num">$2,400</td>
                  <td class="num">22.0%</td>
                  <td class="num">$60</td>
                  <td class="num status-clear">Mo 9</td>
                </tr>
                <tr>
                  <td>Credit card B</td>
                  <td class="num">$5,200</td>
                  <td class="num">18.0%</td>
                  <td class="num">$120</td>
                  <td class="num status-clear">Mo 21</td>
                </tr>
                <tr>
                  <td>Auto loan</td>
                  <td class="num">$8,500</td>
                  <td class="num">6.5%</td>
                  <td class="num">$260</td>
                  <td class="num status-clear">Mo 27</td>
                </tr>
                <tr class="sum-row">
                  <td>Total (+$250/mo)</td>
                  <td class="num">$16,100</td>
                  <td class="num">$2,127 int.</td>
                  <td class="num">$690/mo</td>
                  <td class="num status-clear">$0 Mo 27</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="ledger-tabs" aria-hidden="true">
            <span class="active">Snowball Schedule</span>
            <span>Avalanche Compare</span>
            <span>12M Cash Flow</span>
            <span>Sinking Funds</span>
            <span>Net Worth</span>
            <span>Emergency Fund</span>
          </div>
        </div>
      </div>
    </section>

    <section class="band alt" id="simulator">
      <div class="wrap">
        <div class="band-head">
          <h2>Test the payoff math and 3-year savings live</h2>
          <p>Run the exact monthly rollover formula used in the Cellwork Excel and Google Sheets workbooks, then compare one-time ownership against recurring personal-finance subscriptions.</p>
        </div>

        <div class="workbench-grid">
          <div class="panel-box">
            <h3>Interactive Snowball vs Avalanche Simulator</h3>
            <p class="panel-sub">Edit any creditor balance, whole-number APR, minimum payment, or extra monthly snowball amount. Calculations run locally in your browser.</p>

            <div class="sim-controls">
              <div class="field">
                <label for="cw-extra">Extra payment / month ($)</label>
                <input id="cw-extra" type="number" min="0" step="25" value="250">
              </div>
              <div class="field">
                <label for="cw-method">Payoff order</label>
                <select id="cw-method">
                  <option value="snowball" selected>Debt Snowball (smallest balance first)</option>
                  <option value="avalanche">Debt Avalanche (highest APR first)</option>
                </select>
              </div>
            </div>

            <div class="sim-table-wrap">
              <table class="sim-tbl">
                <thead>
                  <tr>
                    <th scope="col">Creditor</th>
                    <th scope="col">Balance ($)</th>
                    <th scope="col">APR (%)</th>
                    <th scope="col">Minimum ($)</th>
                    <th scope="col">Clears</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td><input type="text" class="cw-name" aria-label="Debt 1 name" value="Credit card A"></td>
                    <td><input type="number" class="cw-bal num-in" aria-label="Debt 1 balance" min="0" value="2400"></td>
                    <td><input type="number" class="cw-apr num-in" aria-label="Debt 1 APR" min="0" step="0.1" value="22"></td>
                    <td><input type="number" class="cw-min num-in" aria-label="Debt 1 minimum" min="0" value="60"></td>
                    <td class="cw-clear status-clear">Month 9</td>
                  </tr>
                  <tr>
                    <td><input type="text" class="cw-name" aria-label="Debt 2 name" value="Credit card B"></td>
                    <td><input type="number" class="cw-bal num-in" aria-label="Debt 2 balance" min="0" value="5200"></td>
                    <td><input type="number" class="cw-apr num-in" aria-label="Debt 2 APR" min="0" step="0.1" value="18"></td>
                    <td><input type="number" class="cw-min num-in" aria-label="Debt 2 minimum" min="0" value="120"></td>
                    <td class="cw-clear status-clear">Month 21</td>
                  </tr>
                  <tr>
                    <td><input type="text" class="cw-name" aria-label="Debt 3 name" value="Auto loan"></td>
                    <td><input type="number" class="cw-bal num-in" aria-label="Debt 3 balance" min="0" value="8500"></td>
                    <td><input type="number" class="cw-apr num-in" aria-label="Debt 3 APR" min="0" step="0.1" value="6.5"></td>
                    <td><input type="number" class="cw-min num-in" aria-label="Debt 3 minimum" min="0" value="260"></td>
                    <td class="cw-clear status-clear">Month 27</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div class="sim-kpis">
              <div>
                <div class="sim-kpi-lbl">Debt-Free Timeline</div>
                <div class="sim-kpi-val pos" id="cw-out-months">Month 27</div>
              </div>
              <div>
                <div class="sim-kpi-lbl">Total Interest Paid</div>
                <div class="sim-kpi-val" id="cw-out-interest">$2,127</div>
              </div>
              <div>
                <div class="sim-kpi-lbl">Monthly Payment</div>
                <div class="sim-kpi-val" id="cw-out-payment">$690</div>
              </div>
            </div>
            <p class="sim-summary" id="cw-sim-note">Snowball clears Credit card A in Month 9 and finishes all 3 debts in 27 months ($2,127 total interest). Switch to Avalanche above to compare interest side by side.</p>
          </div>

          <div class="panel-box">
            <h3>Subscription Savings Calculator</h3>
            <p class="panel-sub">Compare Cellwork's one-time price against verified December 2026 annual subscriptions.</p>

            <div class="sim-controls">
              <div class="field">
                <label for="cw-comp">Compare against</label>
                <select id="cw-comp">
                  <option value="99" selected>Tiller Money ($99/year)</option>
                  <option value="109">YNAB ($109/year)</option>
                  <option value="83.88">Quicken Simplifi ($83.88/year list)</option>
                  <option value="79.99">EveryDollar Premium ($79.99/year)</option>
                </select>
              </div>
              <div class="field">
                <label for="cw-years">Years of use</label>
                <select id="cw-years">
                  <option value="1">1 year</option>
                  <option value="2">2 years</option>
                  <option value="3" selected>3 years</option>
                  <option value="5">5 years</option>
                </select>
              </div>
              <div class="field">
                <label for="cw-edition">Cellwork edition</label>
                <select id="cw-edition">
                  <option value="29" selected>Debt Snowball Suite ($29 once)</option>
                  <option value="79">Complete 3-Suite Collection ($79 once)</option>
                </select>
              </div>
            </div>

            <div class="savings-outputs">
              <div class="sav-tile">
                <div class="sav-tile-lbl">Subscription Cost</div>
                <div class="sav-tile-val" id="cw-sub-cost">$297</div>
              </div>
              <div class="sav-tile highlight">
                <div class="sav-tile-lbl">Net Cash Kept</div>
                <div class="sav-tile-val" id="cw-net-save">$268</div>
              </div>
            </div>

            <p class="sim-summary" id="cw-sav-note">Over 3 years, Tiller Money totals $297 while the Cellwork Debt Snowball Suite costs $29 once, keeping $268 toward debt principal.</p>
            <div style="margin-top: 18px; display: flex; flex-direction: column; gap: 10px;">
              <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Download Full Suite ($29 Once)</a>
              <a class="btn-secondary" href="{BUNDLE_GUMROAD_URL}" data-gumroad-checkout data-pack-slug="cellwork-all-three-suite" data-pack-price="{BUNDLE_PRICE_USD}">Or Get All 3 Cellwork Suites ($79, Save $18)</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="inspector">
      <div class="wrap">
        <div class="band-head">
          <h2>Inspect the formulas, 12 workbook tabs, and 100-page PDF</h2>
          <p>Review the exact Excel and Google Sheets rollover logic, tab map, printable A4 binder structure, and free 5-creditor starter before purchasing.</p>
        </div>

        <div class="inspector-box" data-inspector>
          <div class="tab-bar" role="tablist" aria-label="Cellwork workbook contents">
            <button class="tab-btn" type="button" role="tab" id="tab-formulas" aria-controls="panel-formulas" aria-selected="true">Rollover Formulas</button>
            <button class="tab-btn" type="button" role="tab" id="tab-tabs" aria-controls="panel-tabs" aria-selected="false">12 Linked Tabs</button>
            <button class="tab-btn" type="button" role="tab" id="tab-pdf" aria-controls="panel-pdf" aria-selected="false">100-Page A4 PDF</button>
            <button class="tab-btn" type="button" role="tab" id="tab-starter" aria-controls="panel-starter" aria-selected="false">Free 5-Creditor Starter</button>
          </div>

          <div class="tab-panel" role="tabpanel" id="panel-formulas" aria-labelledby="tab-formulas">
            <div class="panel-bar">
              <p>Zero macros or VBA scripts. Every formula runs natively in Microsoft Excel and Google Sheets.</p>
              <button class="btn-secondary" type="button" data-copy-target="code-formulas">Copy Formula Spec</button>
            </div>
            <pre id="code-formulas">{html.escape(WORKBOOK_FORMULA_SPEC)}</pre>
          </div>

          <div class="tab-panel" role="tabpanel" id="panel-tabs" aria-labelledby="tab-tabs" hidden>
            <div class="panel-bar">
              <p>Delivered in both English and German folders inside one 227 KB ZIP archive.</p>
              <button class="btn-secondary" type="button" data-copy-target="code-tabs">Copy Tab Map</button>
            </div>
            <pre id="code-tabs">{html.escape(TWELVE_TABS_SPEC)}</pre>
          </div>

          <div class="tab-panel" role="tabpanel" id="panel-pdf" aria-labelledby="tab-pdf" hidden>
            <div class="panel-bar">
              <p>High-contrast A4 printable household workbook designed for home printers without dark ink washes.</p>
              <button class="btn-secondary" type="button" data-copy-target="code-pdf">Copy PDF Index</button>
            </div>
            <pre id="code-pdf">{html.escape(PDF_WORKBOOK_SPEC)}</pre>
          </div>

          <div class="tab-panel" role="tabpanel" id="panel-starter" aria-labelledby="tab-starter" hidden>
            <div class="panel-bar">
              <p>Test the live workbook formulas in Excel or Google Sheets right now with no email wall.</p>
              <a class="btn-primary" href="{STARTER_FILENAME}" download>Download {STARTER_FILENAME}</a>
            </div>
            <pre id="code-starter">{html.escape(STARTER_PREVIEW_SPEC)}</pre>
          </div>
        </div>
      </div>
    </section>

    <section class="band alt" id="visual-catalog">
      <div class="wrap">
        <div class="band-head">
          <h2>Pinterest Rich Pins and 2:3 visual search catalog</h2>
          <p>Three bespoke 2:3 vertical reference sheets (1400x2100 HiDPI PNG and 1000x1500 WebP) structured with Product and Article Rich Pin metadata and machine-readable Pinterest Catalog feeds.</p>
        </div>

        <div class="pin-grid">
{chr(10).join(pin_cards)}
        </div>

        <div class="feed-strip" aria-label="Machine-readable Pinterest catalog feeds">
          <strong>Pinterest Catalog Feeds:</strong>
          <a href="pinterest-catalog.csv">pinterest-catalog.csv</a>
          <a href="catalog.xml">catalog.xml (RSS 2.0)</a>
          <a href="pinterest-catalog.json">pinterest-catalog.json</a>
          <a href="../{SLUG}.md">Markdown twin (.md)</a>
          <a href="{STARTER_FILENAME}" download>Free 5-creditor .xlsx</a>
        </div>
      </div>
    </section>

    <section class="band" id="compare">
      <div class="wrap">
        <div class="band-head">
          <h2>Cellwork vs Tiller, YNAB, Quicken Simplifi, and Vertex42</h2>
          <p>Published seller prices verified on 2026-12-17. Pick a subscription app if automated daily bank feeds are your top priority; pick Cellwork if you want to own an offline spreadsheet and printable binder outright.</p>
        </div>

        <div class="table-scroll">
          <table class="cmp-tbl">
            <thead>
              <tr>
                <th scope="col">Tool</th>
                <th scope="col">Published Price</th>
                <th scope="col" class="num">3-Year Cost</th>
                <th scope="col">Data &amp; Bank Access</th>
                <th scope="col">Formats Included</th>
              </tr>
            </thead>
            <tbody>
{chr(10).join(compare_trs)}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="band alt" id="faq">
      <div class="wrap">
        <div class="band-head">
          <h2>Questions before downloading</h2>
          <p>Straight answers on formats, debt limits, APR entry, and the 60-day refund policy.</p>
        </div>

        <div class="faq-grid">
{chr(10).join(faq_blocks)}
        </div>
      </div>
    </section>

    <section class="closing-band">
      <div class="wrap closing-grid">
        <div>
          <h2>Start free with 5 creditors, or own the full 25-debt family suite for $29 once</h2>
          <p>Instant 227 KB ZIP download via Gumroad with Microsoft Excel (.xlsx), Google Sheets import file, and the 100-page A4 printable PDF workbook in English and German. Backed by a 60-day money-back guarantee.</p>
        </div>
        <div class="closing-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite on Gumroad ($29)</a>
          <a class="btn-secondary" href="{STARTER_FILENAME}" download>Download Free 5-Creditor Starter (.xlsx)</a>
          <a class="btn-secondary" href="guide/">Read the 15-Minute Setup Guide</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-inner">
      <div>Independent spreadsheet suite by Cellwork (<a href="{GUMROAD_STOREFRONT}">benthepythondev.gumroad.com</a>). Planning estimate, not financial advice. Not affiliated with Microsoft, Google LLC, Tiller, YNAB, Ramsey Solutions, Quicken, or Vertex42.</div>
      <div class="footer-links">
        <a href="../">All Packs</a>
        <a href="guide/">Setup Guide</a>
        <a href="pinterest-catalog.csv">Catalog CSV</a>
        <a href="catalog.xml">Catalog XML</a>
        <a href="../{SLUG}.md">Markdown Twin</a>
      </div>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
    (function () {{
      var extraEl = document.getElementById("cw-extra");
      var methodEl = document.getElementById("cw-method");
      var outMonths = document.getElementById("cw-out-months");
      var outInterest = document.getElementById("cw-out-interest");
      var outPayment = document.getElementById("cw-out-payment");
      var simNote = document.getElementById("cw-sim-note");

      function fmtUsd(n) {{
        return "$" + Math.round(n).toLocaleString("en-US");
      }}

      function simulatePayoff(debts, extra, method) {{
        var items = debts.map(function (d, idx) {{
          return {{
            idx: idx,
            name: d.name || ("Debt " + (idx + 1)),
            bal: Math.max(0, d.bal),
            apr: Math.max(0, d.apr),
            minPay: Math.max(0, d.minPay),
            cleared: d.bal <= 0 ? 0 : null
          }};
        }});

        var order = items.slice().sort(function (a, b) {{
          if (method === "avalanche") {{
            return (b.apr - a.apr) || (a.bal - b.bal);
          }}
          return (a.bal - b.bal) || (b.apr - a.apr);
        }}).map(function (x) {{ return x.idx; }});

        var totalInterest = 0;
        var month = 0;
        var maxMonths = 360;

        while (month < maxMonths && items.some(function (x) {{ return x.bal > 0.01; }})) {{
          month += 1;
          var pool = Math.max(0, extra);
          items.forEach(function (x) {{
            if (x.bal <= 0.01) pool += x.minPay;
          }});

          items.forEach(function (x) {{
            if (x.bal <= 0.01) return;
            var interest = x.bal * x.apr / 100 / 12;
            totalInterest += interest;
            var due = x.bal + interest;
            var paidMin = Math.min(x.minPay, due);
            x.bal = Math.max(due - paidMin, 0);
          }});

          for (var i = 0; i < order.length; i++) {{
            var target = items[order[i]];
            if (target.bal <= 0.01 || pool <= 0.01) continue;
            var addPay = Math.min(pool, target.bal);
            target.bal = Math.max(target.bal - addPay, 0);
            pool -= addPay;
          }}

          items.forEach(function (x) {{
            if (x.cleared === null && x.bal <= 0.01) {{
              x.bal = 0;
              x.cleared = month;
            }}
          }});
        }}

        return {{
          months: month,
          totalInterest: totalInterest,
          clearedByIdx: items.map(function (x) {{ return x.cleared; }})
        }};
      }}

      function runSim() {{
        var rows = document.querySelectorAll(".sim-tbl tbody tr");
        var debts = [];
        var minSum = 0;
        rows.forEach(function (tr) {{
          var name = (tr.querySelector(".cw-name").value || "").trim();
          var bal = Math.max(0, Number(tr.querySelector(".cw-bal").value) || 0);
          var apr = Math.max(0, Number(tr.querySelector(".cw-apr").value) || 0);
          var minPay = Math.max(0, Number(tr.querySelector(".cw-min").value) || 0);
          minSum += minPay;
          debts.push({{ name: name, bal: bal, apr: apr, minPay: minPay }});
        }});

        var extra = Math.max(0, Number(extraEl.value) || 0);
        var method = methodEl.value === "avalanche" ? "avalanche" : "snowball";
        var res = simulatePayoff(debts, extra, method);
        var altMethod = method === "snowball" ? "avalanche" : "snowball";
        var altRes = simulatePayoff(debts, extra, altMethod);

        rows.forEach(function (tr, i) {{
          var c = res.clearedByIdx[i];
          tr.querySelector(".cw-clear").textContent = c === 0 ? "Paid" : (c ? ("Month " + c) : "360+ mo");
        }});

        outMonths.textContent = "Month " + res.months;
        outInterest.textContent = fmtUsd(res.totalInterest);
        outPayment.textContent = fmtUsd(minSum + extra);

        var diff = Math.round(Math.abs(res.totalInterest - altRes.totalInterest));
        var label = method === "snowball" ? "Debt Snowball" : "Debt Avalanche";
        var altLabel = altMethod === "snowball" ? "Debt Snowball" : "Debt Avalanche";
        simNote.textContent =
          label + " reaches $0 in Month " + res.months + " with " + fmtUsd(res.totalInterest) +
          " total interest (" + fmtUsd(minSum + extra) + "/mo paid). " +
          altLabel + " finishes in Month " + altRes.months + " with " + fmtUsd(altRes.totalInterest) +
          " interest (" + fmtUsd(diff) + " difference).";
      }}

      document.querySelectorAll(".sim-tbl input, #cw-extra, #cw-method").forEach(function (el) {{
        el.addEventListener("input", runSim);
        el.addEventListener("change", runSim);
      }});
      runSim();

      var compEl = document.getElementById("cw-comp");
      var yearsEl = document.getElementById("cw-years");
      var editionEl = document.getElementById("cw-edition");
      var subCostEl = document.getElementById("cw-sub-cost");
      var netSaveEl = document.getElementById("cw-net-save");
      var savNoteEl = document.getElementById("cw-sav-note");

      function runSavings() {{
        var annual = Number(compEl.value) || 99;
        var yrs = Number(yearsEl.value) || 3;
        var oneTime = Number(editionEl.value) || 29;
        var subTotal = annual * yrs;
        var netSaved = Math.max(0, subTotal - oneTime);
        var compName = compEl.options[compEl.selectedIndex].text.split(" (")[0];
        var edName = oneTime === 79 ? "Complete 3-Suite Collection ($79 once)" : "Cellwork Debt Snowball Suite ($29 once)";

        subCostEl.textContent = fmtUsd(subTotal);
        netSaveEl.textContent = fmtUsd(netSaved);
        savNoteEl.textContent =
          "Over " + yrs + (yrs === 1 ? " year, " : " years, ") + compName + " totals " +
          fmtUsd(subTotal) + " while " + edName + " keeps " + fmtUsd(netSaved) + " in your household budget.";
      }}

      [compEl, yearsEl, editionEl].forEach(function (el) {{
        if (el) el.addEventListener("change", runSavings);
      }});
      runSavings();
    }})();
  </script>
</body>
</html>
"""


def render_guide_page() -> str:
    pin1 = PIN_SPECS[1]
    pin1_png = f"{CANONICAL}{pin1['stem']}.png"
    pin1_save = html.escape(pinterest_save_url(pin1))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Debt Snowball vs Avalanche Spreadsheet Setup Guide (Excel &amp; Google Sheets)</title>
  <meta name="description" content="{html.escape(pin1['description'])}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="icon" href="/favicon.ico">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="How to Set Up a Debt Snowball vs Avalanche Spreadsheet in 15 Minutes">
  <meta property="og:description" content="{html.escape(pin1['description'])}">
  <meta property="og:image" content="{pin1_png}">
  <meta property="og:image:width" content="{PNG_SIZE[0]}">
  <meta property="og:image:height" content="{PNG_SIZE[1]}">
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Personal Finance &amp; Budgeting">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="4-Step Debt Snowball vs Avalanche Spreadsheet Setup Guide">
  <meta name="twitter:description" content="{html.escape(pin1['description'])}">
  <meta name="twitter:image" content="{pin1_png}">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --ground: #F5F7FA;
      --surface: #FFFFFF;
      --surface-alt: #EBF0F6;
      --ink: #101828;
      --ink-muted: #475467;
      --rule: #101828;
      --rule-soft: #CBD5E1;
      --accent: #164E63;
      --accent-hover: #0E3A4A;
      --code-bg: #0B1622;
      --code-ink: #E2E8F0;
      --font-display: 'Bricolage Grotesque', system-ui, -apple-system, sans-serif;
      --font-body: 'DM Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    }}
    body {{
      background: var(--ground); color: var(--ink); font-family: var(--font-body);
      font-variant-numeric: tabular-nums;
    }}
    h1, h2 {{ font-family: var(--font-display); font-weight: 700; letter-spacing: -0.025em; text-wrap: balance; }}
    code {{ overflow-wrap: anywhere; font-family: var(--font-mono); }}
    .site-header {{ border-bottom: 2px solid var(--rule); background: var(--surface); }}
    .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
    .brand-link {{ font-family: var(--font-display); font-weight: 800; font-size: 1.18rem; color: var(--ink); text-decoration: none; }}
    .top-nav {{ display: flex; flex-wrap: wrap; gap: 12px 18px; align-items: center; }}
    .top-nav a {{ color: var(--ink); text-decoration: none; font-weight: 600; font-size: 0.94rem; }}
    .btn-primary, .top-nav a.btn-primary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 22px; background: var(--accent); color: #FFFFFF;
      font-family: var(--font-display); font-weight: 700; text-decoration: none; border: 2px solid var(--accent);
    }}
    .btn-primary:hover, .top-nav a.btn-primary:hover {{
      background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; text-decoration: none;
    }}
    .btn-secondary {{
      display: inline-flex; align-items: center; justify-content: center;
      min-height: 48px; padding: 12px 18px; background: var(--surface); color: var(--ink);
      font-family: var(--font-display); font-weight: 700; text-decoration: none; border: 2px solid var(--rule);
    }}
    .btn-secondary:hover {{ background: var(--surface-alt); color: var(--ink); text-decoration: none; }}

    .guide-layout {{
      display: grid; grid-template-columns: minmax(0, 1.32fr) minmax(0, 0.78fr);
      gap: 44px; padding: 48px 0 64px; align-items: start;
    }}
    .guide-article, .pin-aside {{ min-width: 0; max-width: 100%; }}
    .guide-article h1 {{ font-size: clamp(1.8rem, 3.4vw, 2.85rem); line-height: 1.07; margin: 0 0 16px; }}
    .guide-meta {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 28px; }}
    .guide-article h2 {{ font-size: 1.5rem; margin: 34px 0 12px; }}
    .guide-article p, .guide-article li {{ font-size: 1.02rem; line-height: 1.62; color: var(--ink-muted); max-width: 66ch; }}
    .guide-article pre {{
      background: var(--code-bg); color: var(--code-ink); padding: 16px 18px;
      font-family: var(--font-mono); font-size: 0.8rem; line-height: 1.55; overflow-x: auto; margin: 16px 0;
    }}
    .pin-aside {{ background: var(--surface); border: 2px solid var(--rule); padding: 20px; }}
    .pin-aside img {{ display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; border: 1px solid var(--rule-soft); }}
    .pin-aside p {{ font-size: 0.92rem; color: var(--ink-muted); line-height: 1.52; margin: 14px 0 18px; }}
    .aside-actions {{ display: flex; flex-direction: column; gap: 10px; }}
    .site-footer {{ background: var(--surface); border-top: 2px solid var(--rule); padding: 26px 0; font-size: 0.9rem; color: var(--ink-muted); }}
    .site-footer a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 900px) {{
      .guide-layout {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .wrap.header-inner {{ padding-top: 14px; padding-bottom: 16px; }}
      .guide-layout {{ padding: 32px 0 48px; }}
    }}
  </style>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
  }})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
  <script type="application/ld+json">{build_article_jsonld()}</script>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip-link" href="#main-content">Skip to main content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand-link" href="../../">Cellwork on Listingrail</a>
      <nav class="top-nav" aria-label="Guide navigation">
        <a href="../">Suite Overview</a>
        <a href="../#simulator">Live Simulator</a>
        <a href="../{STARTER_FILENAME}" download>Free 5-Creditor .xlsx</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite ($29)</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <div class="wrap guide-layout">
      <article class="guide-article">
        <h1>Set up a Debt Snowball vs Avalanche spreadsheet in 15 minutes</h1>
        <p class="guide-meta">By Ben (benthepythondev) | Updated {TODAY} | Microsoft Excel, Google Sheets &amp; A4 Print</p>

        <p>You do not need a $99/year bank-sync subscription to build an accurate household debt payoff plan. This four-step setup guide shows how the Cellwork Debt Snowball &amp; Annual Family Finance Suite (and its free ungated 5-creditor starter workbook) calculates monthly rollover payments, compares Snowball against Avalanche, and ties payoff goals to your annual household cash flow.</p>

        <h2>1. List every balance, minimum payment, and whole-number APR</h2>
        <p>Open the <code>Snowball_Starter</code> or <code>Debt Inventory</code> tab in Microsoft Excel or Google Sheets (upload the <code>.xlsx</code> file to Google Drive and choose Open with Google Sheets). Enter each creditor balance, statement minimum, and APR as a standard percent number such as <code>19.9</code> rather than <code>0.199</code>. Every Cellwork formula divides by 100 and by 12 automatically so decimal typos never break your interest schedule.</p>
        <pre>{html.escape(WORKBOOK_FORMULA_SPEC)}</pre>

        <h2>2. Lock a sustainable extra monthly snowball amount</h2>
        <p>In the worked example ($2,400 Card A at 22%, $5,200 Card B at 18%, and $8,500 Auto Loan at 6.5%), statement minimums total $440/month. Adding $250/month extra creates a steady $690/month household payment. When Card A clears in Month 9, its $60 minimum rolls automatically into the extra pool ($310/month) attacking Card B, then both cleared minimums roll into the Auto Loan to finish everything in Month 27.</p>

        <h2>3. Compare Snowball vs Avalanche before committing</h2>
        <p>Debt Snowball attacks the smallest balance first to eliminate individual bills quickly. Debt Avalanche attacks the highest APR first to minimize total interest. The full Cellwork suite runs both schedules side by side across up to 25 debts so your household can inspect the exact interest delta and debt-free month before choosing.</p>
        <pre>{html.escape(TWELVE_TABS_SPEC)}</pre>

        <h2>4. Connect annual cash flow and print the A4 milestone binder</h2>
        <p>Debt plans fail when irregular bills (car insurance, annual renewals, holidays) raid the payoff pool. Link your 12-month cash flow, sinking funds, and starter emergency fund tabs inside the same workbook, then print the 100-page A4 PDF binder (English or German) so every milestone stays visible off-screen.</p>

        <h2>Next step</h2>
        <p>Download the <a href="../{STARTER_FILENAME}" download>free 5-creditor starter .xlsx</a> to test the rollover formulas right now, or get the complete 12-tab Excel + Google Sheets + 100-page A4 PDF suite on Gumroad ($29 once, 60-day money-back guarantee).</p>
      </article>

      <aside class="pin-aside" aria-label="Debt Snowball Setup Checklist Pin">
        <picture>
          <source srcset="../{pin1['stem']}.webp" type="image/webp">
          <img src="../{pin1['stem']}.png" width="1000" height="1500" alt="{html.escape(pin1['alt'])}">
        </picture>
        <p>Save this 1400x2100 4-step Debt Snowball vs Avalanche setup blueprint to your family budget or personal finance Pinterest board.</p>
        <div class="aside-actions">
          <a class="btn-secondary" href="{pin1_save}" target="_blank" rel="noopener noreferrer">Save Guide Pin on Pinterest</a>
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite ($29 Once)</a>
          <a class="btn-secondary" href="../">Back to Product Spec &amp; Simulator</a>
        </div>
      </aside>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      Independent spreadsheet suite by Cellwork (<a href="{GUMROAD_STOREFRONT}">benthepythondev.gumroad.com</a>). Planning estimate, not financial advice. Not affiliated with Microsoft, Google LLC, Tiller, YNAB, Ramsey Solutions, Quicken, or Vertex42.
    </div>
  </footer>
  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def render_markdown_twin() -> str:
    faq_lines = []
    for q, a in FAQS:
        faq_lines.append(f"### {q}\n\n{a}\n")
    pin_lines = []
    for i, pin in enumerate(PIN_SPECS, start=1):
        pin_lines.append(
            f"- Pin {i} ({pin['rich_pin_type']}): {pin['pin_title']} | "
            f"PNG: {CANONICAL}{pin['stem']}.png | WebP: {CANONICAL}{pin['stem']}.webp"
        )
    return f"""# {PRODUCT_NAME}

> Zero-subscription household debt payoff and annual family finance spreadsheet suite: 12 linked Microsoft Excel and Google Sheets tabs for up to 25 debts (Snowball vs Avalanche side by side, 12-month cash flow, sinking funds, net worth, emergency fund) plus a 100-page printable A4 workbook PDF in English and German.

- Canonical product page: {CANONICAL}
- Setup guide (Article Rich Pin): {GUIDE_CANONICAL}
- Free ungated 5-creditor starter (.xlsx): {STARTER_URL}
- Direct Gumroad checkout: {GUMROAD_URL}
- Complete 3-Suite Bundle ($79, saves $18): {BUNDLE_GUMROAD_URL}
- Storefront: {GUMROAD_STOREFRONT}
- Price: $29.00 one-time (60-day money-back guarantee)
- Archive size: {ZIP_SIZE} (English + German folders)
- Verified: {TODAY}

## What is included

1. **12 Linked Spreadsheet Tabs (Excel .xlsx + Google Sheets import):** Start & Setup, Debt Inventory (up to 25 creditors), Snowball Payoff Schedule with automatic monthly rollover, Avalanche Schedule, Snowball vs Avalanche Comparison, 12-Month Annual Cash Flow, Monthly Budget Ledger, Sinking Funds Tracker, Emergency Fund Ladder, Household Net Worth, Bill Calendar, and Print Summary Sheet.
2. **100-Page Printable A4 Workbook PDF:** Matching paper debt thermometers, monthly paycheck spreads, bill checklists, sinking fund trackers, and quarterly net worth review pages in both English and German.
3. **Free Ungated 5-Creditor Starter Sheet:** Downloadable directly at {STARTER_URL} with zero email wall so households can verify the live rollover formulas before purchasing.

## 3-Year cost comparison (verified Dec 2026)

- Cellwork Debt Snowball Suite: $29 once ($29 over 3 years; offline Excel + Google Sheets + 100-page A4 PDF; 60-day guarantee).
- Cellwork Complete 3-Suite Collection: $79 once ($79 over 3 years; saves $18 vs buying Debt Snowball, Wedding, and Trade Bookkeeping separately).
- Tiller Money: $99/year after 30-day free trial ($297 over 3 years; automated bank feeds).
- YNAB (You Need A Budget): $109/year or $14.99/month ($327 over 3 years; cloud app).
- Quicken Simplifi: $4.19/month Year-1 promo, $6.99/month list billed annually ($218 over 3 years; cloud app).
- Vertex42 Debt Reduction Calculator: Free basic 10-creditor payoff schedule only (no annual family budget or 100-page printable binder).

## Pinterest Visual Catalog & Feeds

{chr(10).join(pin_lines)}
- Pinterest Catalog CSV: {CANONICAL}pinterest-catalog.csv
- Pinterest Catalog RSS/XML: {CANONICAL}catalog.xml
- Visual Catalog JSON Manifest: {CANONICAL}pinterest-catalog.json

## FAQ

{chr(10).join(faq_lines)}
Independent spreadsheet suite by Cellwork. Planning estimate, not financial advice. Not affiliated with Microsoft, Google LLC, Tiller, YNAB, Ramsey Solutions, Quicken, or Vertex42.
"""


def write_catalog_feeds(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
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
    all_pngs = [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for idx, pin in enumerate(PIN_SPECS):
            img = all_pngs[idx]
            others = ",".join(u for i, u in enumerate(all_pngs) if i != idx)
            writer.writerow(
                {
                    "id": pin["id"],
                    "title": pin["title"],
                    "description": pin["description"],
                    "link": pin["link"],
                    "image_link": img,
                    "additional_image_link": others,
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": "Cellwork",
                    "google_product_category": "Software > Computer Software > Business & Productivity Software",
                    "product_type": "Digital Downloads > Personal Finance Spreadsheets > Debt Payoff & Family Budget",
                    "custom_label_0": pin["custom_label_0"],
                    "custom_label_1": pin["custom_label_1"],
                }
            )

    ET.register_namespace("g", "http://base.google.com/ns/1.0")
    g_ns = "{http://base.google.com/ns/1.0}"
    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{SHORT_NAME} - Pinterest Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = (
        f"Pinterest Product & Article Rich Pin 2:3 visual search catalog for {PRODUCT_NAME} ($29 one-time)."
    )
    for idx, pin in enumerate(PIN_SPECS):
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, f"{g_ns}id").text = pin["id"]
        ET.SubElement(item, "title").text = pin["title"]
        ET.SubElement(item, "description").text = pin["description"]
        ET.SubElement(item, "link").text = pin["link"]
        ET.SubElement(item, f"{g_ns}image_link").text = all_pngs[idx]
        ET.SubElement(item, f"{g_ns}additional_image_link").text = ",".join(
            u for i, u in enumerate(all_pngs) if i != idx
        )
        ET.SubElement(item, f"{g_ns}price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, f"{g_ns}availability").text = "in stock"
        ET.SubElement(item, f"{g_ns}condition").text = "new"
        ET.SubElement(item, f"{g_ns}brand").text = "Cellwork"
        ET.SubElement(item, f"{g_ns}google_product_category").text = (
            "Software > Computer Software > Business & Productivity Software"
        )
        ET.SubElement(item, f"{g_ns}product_type").text = (
            "Digital Downloads > Personal Finance Spreadsheets > Debt Payoff & Family Budget"
        )
    ET.indent(rss, space="  ")
    (out_dir / "catalog.xml").write_text(
        ET.tostring(rss, encoding="unicode", xml_declaration=True), encoding="utf-8"
    )

    manifest = {
        "schemaVersion": "1.0",
        "generatedOn": TODAY,
        "slug": SLUG,
        "productId": GUMROAD_PRODUCT_ID,
        "sku": GUMROAD_SKU,
        "productName": PRODUCT_NAME,
        "priceUsd": PRICE_USD,
        "bundlePriceUsd": BUNDLE_PRICE_USD,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "starterWorkbookUrl": STARTER_URL,
        "gumroadUrl": GUMROAD_URL,
        "bundleGumroadUrl": BUNDLE_GUMROAD_URL,
        "storefrontUrl": GUMROAD_STOREFRONT,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": [
            {
                "index": idx,
                "id": pin["id"],
                "stem": pin["stem"],
                "richPinType": pin["rich_pin_type"],
                "title": pin["title"],
                "pinTitle": pin["pin_title"],
                "description": pin["description"],
                "alt": pin["alt"],
                "link": pin["link"],
                "imageUrl": f"{CANONICAL}{pin['stem']}.png",
                "webpUrl": f"{CANONICAL}{pin['stem']}.webp",
                "saveButtonUrl": pinterest_save_url(pin),
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "pngBytes": pin_meta[pin["stem"]]["png_bytes"],
                "webpBytes": pin_meta[pin["stem"]]["webp_bytes"],
                "sha256": pin_meta[pin["stem"]]["sha256"],
                "dhash": pin_meta[pin["stem"]]["dhash"],
            }
            for idx, pin in enumerate(PIN_SPECS)
        ],
    }
    (out_dir / "pinterest-catalog.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )


def verify_artifacts(out_dir: Path) -> list[str]:
    """Verify every generated file, workbook ZIP, image size, dHash uniqueness, and anti-slop guard."""
    errors: list[str] = []
    starter_dst = out_dir / STARTER_FILENAME
    required = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        starter_dst,
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ]
    for p in required:
        if not p.is_file():
            errors.append(f"Missing required artifact: {p}")

    if errors:
        return errors

    if not zipfile.is_zipfile(starter_dst):
        errors.append(f"{starter_dst.name} is not a valid OOXML ZIP archive")
    else:
        with zipfile.ZipFile(starter_dst) as zf:
            names = set(zf.namelist())
            for req_member in ("xl/workbook.xml", "xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/worksheets/sheet3.xml"):
                if req_member not in names:
                    errors.append(f"{starter_dst.name} missing {req_member}")

    for text_file in (
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
        out_dir / "pinterest-catalog.csv",
        out_dir / "catalog.xml",
        out_dir / "pinterest-catalog.json",
        MD_TWIN,
    ):
        txt = text_file.read_text(encoding="utf-8")
        if "benthepythondev00.github.io" in txt:
            errors.append(f"{text_file.name} references benthepythondev00.github.io")
        if "\u2014" in txt or "\u2013" in txt:
            errors.append(f"{text_file.name} contains em-dash or en-dash")

    hashes: list[tuple[str, str]] = []
    for pin in PIN_SPECS:
        png = out_dir / f"{pin['stem']}.png"
        webp = out_dir / f"{pin['stem']}.webp"
        if not png.is_file() or not webp.is_file():
            errors.append(f"Missing pin assets for {pin['stem']}")
            continue
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"{png.name} size {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"{webp.name} size {im.size} != {WEBP_SIZE}")
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"{webp.name} size {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        h = dhash(png)
        hashes.append((pin["stem"], h))
        for sib_name, sib_hash in EXISTING_COVER_DHASHES.items():
            dist = hamming(h, sib_hash)
            if dist < DHASH_MIN_DISTANCE:
                errors.append(f"{pin['stem']} dHash too close to {sib_name} (Hamming={dist})")

    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            dist = hamming(hashes[i][1], hashes[j][1])
            if dist < DHASH_MIN_DISTANCE:
                errors.append(
                    f"Pins {hashes[i][0]} and {hashes[j][0]} too similar (Hamming={dist})"
                )

    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print build plan without writing files")
    parser.add_argument("--write", action="store_true", help="Render pins and write all Rich Pin assets")
    parser.add_argument("--verify", action="store_true", help="Verify generated assets on disk")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} ({GUMROAD_PRODUCT_ID})")
        print(f"[DRY-RUN] Canonical Product Rich Pin: {CANONICAL}")
        print(f"[DRY-RUN] Canonical Article Rich Pin: {GUIDE_CANONICAL}")
        print(f"[DRY-RUN] Free Starter Workbook: {STARTER_URL} (from {STARTER_SOURCE})")
        print(f"[DRY-RUN] Gumroad Checkout: {GUMROAD_URL} ($29 one-time, 60-day guarantee)")
        print(f"[DRY-RUN] Output directory: {OUT_DIR}")
        print(f"[DRY-RUN] Pins to render ({len(PIN_SPECS)} at {PNG_SIZE} PNG + {WEBP_SIZE} WebP):")
        for pin in PIN_SPECS:
            print(f"  - {pin['stem']} ({pin['rich_pin_type']}): {pin['pin_title']}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
        if not STARTER_SOURCE.is_file():
            raise FileNotFoundError(f"Starter workbook missing at {STARTER_SOURCE}")
        shutil.copy2(STARTER_SOURCE, OUT_DIR / STARTER_FILENAME)
        pin_meta = render_pins(OUT_DIR)
        (OUT_DIR / "index.html").write_text(render_product_page(), encoding="utf-8")
        (GUIDE_DIR / "index.html").write_text(render_guide_page(), encoding="utf-8")
        MD_TWIN.write_text(render_markdown_twin(), encoding="utf-8")
        write_catalog_feeds(OUT_DIR, pin_meta)
        for stem, info in pin_meta.items():
            print(
                f"WROTE {stem}: PNG {info['png_bytes']} B, WebP {info['webp_bytes']} B, "
                f"dHash={info['dhash']}"
            )

    if args.verify or args.write:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            sys.exit(1)
        print("VERIFY OK: All Rich Pin pages, starter .xlsx, 2:3 PNG/WebP pins, dHashes, and catalog feeds valid.")


if __name__ == "__main__":
    main()
