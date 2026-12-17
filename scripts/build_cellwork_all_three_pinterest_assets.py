#!/usr/bin/env python3
"""Build Pinterest Rich Pin landing pages (Product + Article), 2:3 visual search
catalog mockups, Markdown twin, and Pinterest Catalog feeds (CSV, RSS/XML, JSON)
for the Cellwork Complete 3-Suite Collection ($79 one-time, Gumroad /l/cellwork-all-three-suite).

Generates under packs/cellwork-all-three-suite/:
  - index.html                                   (Owned-domain Product Rich Pin landing page)
  - guide/index.html                             (Owned-domain Article Rich Pin setup guide)
  - pinterest-catalog.csv                        (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                  (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                       (Structured catalog manifest + SHA256 + dHashes)
  - pin-3-suite-bundle-ledger-2x3.png/.webp      (1400x2100 HiDPI PNG + 1000x1500 fast WebP)
  - pin-excel-sheets-pdf-setup-guide-2x3.png/.webp
  - pin-one-time-vs-subscriptions-2x3.png/.webp
And Markdown twin:
  - packs/cellwork-all-three-suite.md

Usage:
  python3 scripts/build_cellwork_all_three_pinterest_assets.py --dry-run
  python3 scripts/build_cellwork_all_three_pinterest_assets.py --write
  python3 scripts/build_cellwork_all_three_pinterest_assets.py --verify
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SLUG = "cellwork-all-three-suite"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
GUMROAD_WEDDING_URL = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
GUMROAD_TRADE_URL = "https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite"
GUMROAD_DEBT_URL = "https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite"
GUMROAD_ID = "O9DywgJVvQH1q8aaanp02A=="
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-17"
PUBLISHED_ISO = "2026-12-17T00:00:00Z"

PRODUCT_NAME = "Cellwork Complete 3-Suite Collection (Excel + Google Sheets + PDF)"
SHORT_NAME = "Cellwork Complete 3-Suite Collection"
PRICE_USD = 79
COMPARE_AT_USD = 97
SAVINGS_USD = 18
PRICE_STR = "79.00"
TOTAL_TABS = 37
TOTAL_PDF_PAGES = 300
GUARANTEE_DAYS = 60

PNG_SIZE = (1400, 2100)
WEBP_SIZE = (1000, 1500)
MAX_WEBP_BYTES = 180_000
DHASH_MIN_DISTANCE = 10

# Existing covers and sibling Pinterest pin dHashes (must keep Hamming distance >= 10)
EXISTING_COVER_DHASHES: dict[str, str] = {
    "cellwork-all-three-suite": "02a4df4d4d4d4d6d",
    "cellwork-debt-snowball-suite": "c8ca4a4b4b494cca",
    "cellwork-trade-bookkeeping-suite": "ce4b4549484e4e49",
    "cellwork-wedding-suite": "ee2d2d2dad8d2d2d",
    "snapchat-pin-n8n-change-review-flow-2x3": "616d715977638c29",
    "snapchat-pin-story-schema-change-log-2x3": "8682b89d919a1a83",
    "snapchat-pin-year1-social-ops-benchmark-2x3": "86a28784849a9a03",
    "ecom-pin-sku-audit-sheet": "991e65acaaa0a6ba",
    "ecom-pin-n8n-shopify-pipeline": "52900923094c3543",
    "ecom-pin-saas-cost-benchmark": "948474724fda66e2",
    "wholesaler-pin-deal-pipeline": "92b0a4ea48888086",
    "wholesaler-pin-workflow-architecture": "6b1f4e4f4f4b2d79",
    "wholesaler-pin-roi-comparison": "696f82929898b606",
    "yahoo-pin-ledger-schema": "4659455ddcdc0d05",
    "yahoo-pin-n8n-sync-architecture": "8cb282a4a090c984",
    "yahoo-pin-year1-cost-benchmark": "59194c78796565cc",
}

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "cellwork-3-suite-pin-01-bundle-ledger",
        "stem": "pin-3-suite-bundle-ledger-2x3",
        "rich_pin_type": "product",
        "title": "Cellwork Complete 3-Suite Collection: 37 Excel & Google Sheets Tabs + 300 A4 PDF Pages ($79)",
        "pin_title": "Cellwork 3-Suite Bundle: 37 Excel/Sheets Tabs + 300 A4 PDFs ($79)",
        "description": (
            "All three Cellwork planning suites in one ZIP: Wedding Budget (14 tabs), Trade Bookkeeping (11 tabs), "
            "and Debt Snowball & Family Finance (12 tabs), plus three 100-page A4 printable PDFs in English and "
            "German. $79 one-time (save $18 vs $97 separately) with a 60-day money-back guarantee."
        ),
        "alt": (
            "Vertical 2:3 ledger sheet for Cellwork Complete 3-Suite Collection listing 14 Wedding Budget tabs, "
            "11 Trade Bookkeeping tabs, 12 Debt Snowball tabs, 300 A4 printable PDF pages, EN and DE folders, and $79 price."
        ),
        "caption": "Product Rich Pin: all 3 suites, 37 linked spreadsheet tabs, 300 A4 printable PDF pages, and $79 bundle breakdown.",
        "destination": CANONICAL,
        "utm_content": "pin_01_3_suite_bundle_ledger",
        "custom_label_0": "3_suite_bundle_ledger",
        "custom_label_1": "product_rich_pin",
    },
    {
        "id": "cellwork-3-suite-pin-02-excel-sheets-pdf-guide",
        "stem": "pin-excel-sheets-pdf-setup-guide-2x3",
        "rich_pin_type": "article",
        "title": "How to Import Cellwork Excel Workbooks into Google Sheets & Print 300 A4 Binder Pages",
        "pin_title": "Setup Guide: Excel, Google Sheets Import & A4 Print Binder Workflow",
        "description": (
            "Step-by-step setup guide for the Cellwork Complete 3-Suite Collection: unzip English or German folders, "
            "open .xlsx files in Excel or upload to Google Sheets with File > Import > Upload preserving all 37 linked "
            "tab formulas, and print the three 100-page A4 PDF workbooks at 100% scale."
        ),
        "alt": (
            "Vertical 2:3 dark slate setup blueprint showing the 4-step Cellwork ZIP workflow for Excel .xlsx, "
            "Google Sheets formula import, English and German folders, and 100% scale A4 binder printing."
        ),
        "caption": "Article Rich Pin: 4-step Excel, Google Sheets formula import, and A4 print-binder workflow for EN and DE folders.",
        "destination": GUIDE_CANONICAL,
        "utm_content": "pin_02_excel_sheets_pdf_guide",
        "custom_label_0": "excel_sheets_pdf_guide",
        "custom_label_1": "article_rich_pin",
    },
    {
        "id": "cellwork-3-suite-pin-03-one-time-vs-subscriptions",
        "stem": "pin-one-time-vs-subscriptions-2x3",
        "rich_pin_type": "product",
        "title": "$79 One-Time 3-Suite Spreadsheet Bundle vs $99-$289/Year Finance & Bookkeeping Apps",
        "pin_title": "$79 Once vs $99-$289/Yr Finance & Bookkeeping Subscriptions",
        "description": (
            "Verified Dec 2026 cost comparison comparing Cellwork Complete 3-Suite Collection ($79 one-time, save $18 "
            "vs $97 separately) against Tiller ($99/yr, $297 over 3 years), Wave Pro ($190/yr, $570 over 3 years), "
            "and single-purpose templates. Includes 300 A4 printable PDF pages and a 60-day guarantee."
        ),
        "alt": (
            "Vertical 2:3 3-year cost comparison chart pitting Cellwork Complete 3-Suite Collection at $79 one-time "
            "against buying the 3 suites separately ($97), Tiller ($297), Wave Pro ($570), and Tiller plus Wave Pro ($867)."
        ),
        "caption": "Visual search benchmark pin: verified Dec 2026 1-year and 3-year cost comparison with candid tradeoffs.",
        "destination": f"{CANONICAL}#compare",
        "utm_content": "pin_03_one_time_vs_subscriptions",
        "custom_label_0": "one_time_vs_subscriptions",
        "custom_label_1": "product_rich_pin",
    },
]

SUITES: list[dict[str, Any]] = [
    {
        "id": "wedding",
        "name": "Wedding Budget & Planning Suite",
        "tabs": 14,
        "standalone_usd": 39,
        "standalone_url": GUMROAD_WEDDING_URL,
        "accent": "#6B2D3D",
        "tint": "#F6ECEF",
        "filename": "Cellwork_Wedding_Suite.xlsx",
        "pdf_pages": 100,
        "summary": "Budget cap and variance tracking, guest list and RSVP counts, seating chart, vendor bid comparison, deposit payment schedule, and a 12-month planning timeline.",
        "tab_list": [
            "01 Dashboard & Budget Cap",
            "02 Category Allocation",
            "03 Vendor Bids Compare",
            "04 Payment & Deposit Schedule",
            "05 Guest List & Dietary",
            "06 RSVP & Headcount Rollup",
            "07 Seating Chart Matrix",
            "08 12-Month Checklist",
            "09 Ceremony & Day-Of Timeline",
            "10 Gift & Thank-You Ledger",
            "11 Decor & Rental Inventory",
            "12 Photography Shot List",
            "13 Contacts & Contracts",
            "14 README & Print Guide",
        ],
        "formula_example": "=SUMIF(Payments!C4:C80, \"Paid\", Payments!E4:E80) / Budget!B3",
        "rows": [
            ("Venue & Catering", "$15,000", "$14,200", "-$800", "Under cap"),
            ("Photography & Video", "$3,500", "$3,400", "-$100", "Deposit paid"),
            ("Florals, Decor & Music", "$3,500", "$2,900", "-$600", "2 bids left"),
            ("Suite Total (118 guests)", "$22,000", "$20,500", "-$1,500", "93.2% allocated"),
        ],
        "headers": ["Category", "Cap", "Actual", "Variance", "Status"],
    },
    {
        "id": "trade",
        "name": "Small Business & Trade Bookkeeping Suite",
        "tabs": 11,
        "standalone_usd": 29,
        "standalone_url": GUMROAD_TRADE_URL,
        "accent": "#1B4D3E",
        "tint": "#E6F2EC",
        "filename": "Cellwork_Trade_Bookkeeping.xlsx",
        "pdf_pages": 100,
        "summary": "Job-level costing per project, quote estimate calculator, linked income and expense ledgers, monthly P&L, VAT and tax reserve, invoices, receivables, and crew timesheet.",
        "tab_list": [
            "01 Monthly P&L Summary",
            "02 Job Costing Ledger",
            "03 Estimate & Quote Builder",
            "04 Income Register",
            "05 Materials & Expense Log",
            "06 VAT & Tax Reserve",
            "07 Invoices & Receivables",
            "08 Crew Timesheet",
            "09 Vehicle & Equipment Costs",
            "10 Quarterly Accountant Export",
            "11 README & Formula Map",
        ],
        "formula_example": "=(JobQuote - SUM(Materials, Labor)) / JobQuote",
        "rows": [
            ("#1042 Kitchen Rewire", "$4,800", "$3,259", "$1,541", "32.1% margin"),
            ("#1043 Boiler Swap & Flue", "$6,250", "$4,000", "$2,250", "36.0% margin"),
            ("#1044 Roof Flashing Repair", "$3,420", "$2,452", "$968", "28.3% margin"),
            ("3-Job Batch Total", "$14,470", "$9,711", "$4,759", "32.9% blended"),
        ],
        "headers": ["Job", "Quoted", "Direct Cost", "Net Profit", "Margin"],
    },
    {
        "id": "debt",
        "name": "Debt Snowball & Annual Family Finance Suite",
        "tabs": 12,
        "standalone_usd": 29,
        "standalone_url": GUMROAD_DEBT_URL,
        "accent": "#254866",
        "tint": "#E9F0F6",
        "filename": "Cellwork_Debt_Snowball.xlsx",
        "pdf_pages": 100,
        "summary": "Debt inventory, automatic snowball rollover schedule, side-by-side avalanche interest comparison, annual family budget, monthly cash flow, sinking funds, net worth, and emergency fund.",
        "tab_list": [
            "01 Snowball vs Avalanche",
            "02 Debt Inventory",
            "03 Month-by-Month Rollover",
            "04 Annual Family Budget",
            "05 Monthly Cash Flow",
            "06 Fixed Bills Calendar",
            "07 Sinking Funds Tracker",
            "08 Emergency Fund Ladder",
            "09 Household Net Worth",
            "10 Extra Payment Simulator",
            "11 Year-End Review",
            "12 README & Setup Notes",
        ],
        "formula_example": "=MIN(Balance, MinPayment + ExtraRollover)",
        "rows": [
            ("Credit Card A (21.9% APR)", "$2,400", "$95/mo", "Month 8", "Closed first"),
            ("Credit Card B (18.4% APR)", "$5,200", "$155/mo", "Month 19", "Rollover +$95"),
            ("Auto Loan (6.8% APR)", "$8,500", "$285/mo", "Month 27", "Rollover +$250"),
            ("Household Total (+$250 extra)", "$16,100", "$785/mo", "27 months", "$2,793 saved"),
        ],
        "headers": ["Account", "Balance", "Payment", "Payoff", "Snowball Note"],
    },
]

# Competitor pricing verified live on Dec 8-11, 2026 (matches live Gumroad listing & Cellwork comparison pages)
COMPETITORS: list[tuple[str, str, str, str, str, str]] = [
    (
        "Cellwork Complete 3-Suite Collection (Gumroad)",
        "$79 once",
        "$79",
        "$79",
        "3 Excel (.xlsx) + 3 Google Sheets + 300 A4 PDF pages (EN + DE), 37 linked tabs, 60-day guarantee",
        "Offline files only; no automatic bank-account sync or hosted online invoicing portal",
    ),
    (
        "Cellwork 3 Suites Bought Separately",
        "$97 once",
        "$97",
        "$97",
        "Wedding ($39) + Trade Bookkeeping ($29) + Debt Snowball ($29) purchased individually",
        "Costs $18 more than the bundle and splits downloads across three orders",
    ),
    (
        "Tiller Money (checked 2026-12-08)",
        "$99/year",
        "$99",
        "$297",
        "Automated daily bank feeds into Google Sheets & Excel with Foundation Template",
        "Recurring yearly fee; personal finance only (no wedding planner, contractor job costing, or printable PDFs)",
    ),
    (
        "Wave Pro (checked 2026-12-11)",
        "$19/mo ($190/yr)",
        "$190",
        "$570",
        "Hosted small-business accounting, invoicing, bank feeds, and online payment acceptance",
        "Recurring yearly fee; built for hosted accounting rather than offline multi-suite household and trade sheets",
    ),
    (
        "Vertex42 Extended / Pro Templates (checked 2026-12-08)",
        "$9.95-$97/file",
        "$20-$137",
        "$20-$137",
        "Single-purpose Excel & Google Sheets templates (Wedding $9.95 personal / $97 pro; Debt $9.95 / $39.95)",
        "Separate unlinked files per task; no bilingual EN+DE folders and no 300-page A4 printable PDF binders",
    ),
]

TRADEOFFS: list[tuple[str, str]] = [
    (
        "Offline spreadsheets and printable PDFs, not hosted SaaS",
        "Your numbers stay in your own Excel file, Google Drive, or printed binder. If you want automatic daily bank feeds, Tiller ($99/yr) is built for that. If you want hosted invoicing and online card payments, Wave Pro ($190/yr) is the better fit.",
    ),
    (
        "Digital instant download, no physical shipping",
        "No paperback book ships from this page. The three 100-page PDF workbooks are formatted at A4 size so you can print individual sections or full binders at home at 100% scale.",
    ),
    (
        "Planning and bookkeeping aid, not tax or legal advice",
        "The trade bookkeeping suite calculates job margins, monthly P&L, and tax/VAT reserve estimates using the rate you enter. Confirm filing rules and reserve percentages with your accountant.",
    ),
    (
        "Clean copy backup rule",
        "Keep the original unzipped files untouched in an archive folder and work inside dated copies so you can always restore clean formulas if you restructure rows.",
    ),
]

FAQS: list[tuple[str, str]] = [
    (
        "What is included in the Cellwork Complete 3-Suite Collection?",
        "One ZIP download containing all three suites: Wedding Budget & Planning (14 linked tabs), Small Business & Trade Bookkeeping (11 linked tabs), and Debt Snowball & Annual Family Finance (12 linked tabs). Every suite ships as Microsoft Excel (.xlsx), a Google Sheets import file with the same tabs and formulas, and a 100-page A4 printable PDF workbook (300 A4 pages total) in both English and German.",
    ),
    (
        "How much does the bundle save compared to buying suites separately?",
        "The Complete 3-Suite Collection is $79 one-time. Bought separately on Gumroad, the Wedding Suite is $39, Trade Bookkeeping is $29, and Debt Snowball is $29 ($97 total). Buying the collection saves $18 and delivers all files in one ZIP.",
    ),
    (
        "Do I need a paid Microsoft Excel subscription to use it?",
        "No. Every suite includes a Google Sheets import file that works with a free Google account (File > Import > Upload preserves the linked tabs and formulas), plus the 300 A4 PDF pages print without any spreadsheet software.",
    ),
    (
        "Is this a recurring subscription or a one-time payment?",
        "It is a one-time $79 purchase processed via Gumroad. There are no monthly fees, seat charges, or annual renewals.",
    ),
    (
        "Are both English and German editions really included in the same download?",
        "Yes. Unzip the archive and choose either the English or German folder. Both language editions include the .xlsx workbooks, Google Sheets import files, and 100-page A4 PDF workbooks for all three suites.",
    ),
    (
        "What if the collection does not fit my workflow?",
        "Every Cellwork collection purchase on Gumroad carries a 60-day money-back guarantee. If the workbooks do not do what the listing describes, request a refund within 60 days for your money back.",
    ),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash(image_path: Path, size: int = 8) -> str:
    """Compute a 64-bit difference hash (dHash) as 16 lowercase hex chars."""
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
        px = list(gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata())
    bits: list[str] = []
    for y in range(size):
        row = px[y * (size + 1) : (y + 1) * (size + 1)]
        for x in range(size):
            bits.append("1" if row[x] > row[x + 1] else "0")
    return f"{int(''.join(bits), 2):016x}"


def hamming(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def _pin_utm_url(dest: str, utm_content: str) -> str:
    parts = urllib.parse.urlsplit(dest)
    q = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    q.extend(
        [
            ("utm_source", "pinterest"),
            ("utm_medium", "rich_pin"),
            ("utm_campaign", SLUG),
            ("utm_content", utm_content),
        ]
    )
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(q), parts.fragment))


def _pin_save_button_url(spec: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": _pin_utm_url(spec["destination"], spec["utm_content"]),
            "media": f"{CANONICAL}{spec['stem']}.png",
            "description": spec["description"],
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _pin_1_html() -> str:
    """Pin 1 (1400x2100): Light archival bond-paper 3-Suite Ledger Poster (Product Rich Pin)."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #FAFBF9; color: #101D26;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 64px 72px 58px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .top {
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 28px; border-bottom: 3px solid #101D26;
  }
  .brand { display: flex; align-items: center; gap: 16px; }
  .mark {
    width: 44px; height: 44px; display: grid; grid-template-columns: 1fr 1fr; gap: 5px;
  }
  .mark span { display: block; border-radius: 3px; }
  .m1 { background: #6B2D3D; }
  .m2 { background: #1B4D3E; }
  .m3 { background: #254866; }
  .m4 { background: #8A5A0A; }
  .brand-name { font-size: 32px; font-weight: 800; letter-spacing: -0.02em; color: #101D26; }
  .price-block { text-align: right; }
  .price-main { font-family: 'Fraunces', Georgia, serif; font-size: 62px; font-weight: 700; color: #8A5A0A; line-height: 1; }
  .price-sub { font-size: 21px; font-weight: 600; color: #43535E; margin-top: 6px; }

  .hero { margin-top: 34px; }
  h1 {
    font-family: 'Fraunces', Georgia, serif; font-size: 74px; font-weight: 700;
    line-height: 1.03; letter-spacing: -0.025em; color: #101D26;
  }
  .lead {
    margin-top: 22px; font-size: 28px; line-height: 1.38; color: #364752; max-width: 1180px;
  }
  .facts {
    margin-top: 32px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px;
    background: #F1F4F1; padding: 24px 28px; border-radius: 8px;
  }
  .fact-v { font-family: 'Fraunces', Georgia, serif; font-size: 40px; font-weight: 700; color: #101D26; line-height: 1.05; }
  .fact-l { font-size: 19px; font-weight: 600; color: #43535E; margin-top: 6px; }

  .suites { display: flex; flex-direction: column; gap: 24px; margin-top: 32px; }
  .suite {
    border-radius: 10px; overflow: hidden; border: 2px solid #D9E0DC; background: #FFFFFF;
  }
  .suite-hd {
    padding: 20px 28px; display: flex; justify-content: space-between; align-items: center; color: #FFFFFF;
  }
  .s-wed .suite-hd { background: #6B2D3D; }
  .s-trd .suite-hd { background: #1B4D3E; }
  .s-dbt .suite-hd { background: #254866; }
  .suite-title { font-size: 29px; font-weight: 700; letter-spacing: -0.01em; }
  .suite-meta { font-family: 'IBM Plex Mono', monospace; font-size: 21px; font-weight: 600; opacity: 0.95; }
  .suite-body { padding: 22px 28px 24px; }
  .suite-desc { font-size: 22px; line-height: 1.4; color: #2D3D47; margin-bottom: 16px; }
  .tbl { width: 100%; border-collapse: collapse; font-size: 20px; font-variant-numeric: tabular-nums; }
  .tbl th {
    text-align: left; font-weight: 700; color: #43535E; padding: 10px 12px;
    background: #F4F7F5; border-bottom: 1px solid #D9E0DC;
  }
  .tbl td { padding: 11px 12px; border-bottom: 1px solid #EAEEEC; color: #101D26; font-weight: 500; }
  .tbl td.num, .tbl th.num { text-align: right; font-family: 'IBM Plex Mono', monospace; }
  .tbl tr:last-child td { border-bottom: none; font-weight: 700; background: #FAFBF9; }

  .foot {
    margin-top: 28px; padding-top: 24px; border-top: 2px solid #D9E0DC;
    display: flex; justify-content: space-between; align-items: center;
  }
  .foot-l { font-size: 22px; font-weight: 700; color: #1B4D3E; }
  .foot-r { font-family: 'IBM Plex Mono', monospace; font-size: 20px; font-weight: 600; color: #43535E; }
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="top">
        <div class="brand">
          <div class="mark"><span class="m1"></span><span class="m2"></span><span class="m3"></span><span class="m4"></span></div>
          <div class="brand-name">Cellwork 3-Suite Collection</div>
        </div>
        <div class="price-block">
          <div class="price-main">$79 once</div>
          <div class="price-sub">Save $18 vs $97 separately</div>
        </div>
      </div>

      <div class="hero">
        <h1>37 Linked Spreadsheet Tabs &amp; 300 A4 Print Pages</h1>
        <p class="lead">Wedding Budget, Small Business Trade Bookkeeping, and Debt Snowball &amp; Family Finance in Excel (.xlsx), Google Sheets, and printable PDF. English and German editions in one ZIP.</p>
      </div>

      <div class="facts">
        <div><div class="fact-v">37 Tabs</div><div class="fact-l">14 Wedding, 11 Trade, 12 Debt</div></div>
        <div><div class="fact-v">300 pp.</div><div class="fact-l">Three 100-page A4 PDFs</div></div>
        <div><div class="fact-v">EN + DE</div><div class="fact-l">Both languages in 1 ZIP</div></div>
        <div><div class="fact-v">60 Days</div><div class="fact-l">Money-back guarantee</div></div>
      </div>

      <div class="suites">
        <div class="suite s-wed">
          <div class="suite-hd">
            <div class="suite-title">1. Wedding Budget &amp; Planning Suite</div>
            <div class="suite-meta">14 tabs | 100p A4 PDF | $39 solo</div>
          </div>
          <div class="suite-body">
            <div class="suite-desc">Budget cap, vendor bids, payment schedule, guest list, seating matrix, and 12-month timeline.</div>
            <table class="tbl">
              <tr><th>Category</th><th class="num">Cap</th><th class="num">Actual</th><th class="num">Variance</th></tr>
              <tr><td>Venue &amp; Catering (118 guests)</td><td class="num">$15,000</td><td class="num">$14,200</td><td class="num">-$800</td></tr>
              <tr><td>Suite Total (93.2% allocated)</td><td class="num">$22,000</td><td class="num">$20,500</td><td class="num">-$1,500</td></tr>
            </table>
          </div>
        </div>

        <div class="suite s-trd">
          <div class="suite-hd">
            <div class="suite-title">2. Small Business &amp; Trade Bookkeeping Suite</div>
            <div class="suite-meta">11 tabs | 100p A4 PDF | $29 solo</div>
          </div>
          <div class="suite-body">
            <div class="suite-desc">Job costing, quote estimator, income &amp; expense ledgers, monthly P&amp;L, VAT/tax reserve, invoices, and crew timesheet.</div>
            <table class="tbl">
              <tr><th>Job</th><th class="num">Quoted</th><th class="num">Direct Cost</th><th class="num">Net Margin</th></tr>
              <tr><td>#1043 Boiler Swap &amp; Flue</td><td class="num">$6,250</td><td class="num">$4,000</td><td class="num">36.0%</td></tr>
              <tr><td>3-Job Batch Summary</td><td class="num">$14,470</td><td class="num">$9,711</td><td class="num">32.9%</td></tr>
            </table>
          </div>
        </div>

        <div class="suite s-dbt">
          <div class="suite-hd">
            <div class="suite-title">3. Debt Snowball &amp; Annual Family Finance Suite</div>
            <div class="suite-meta">12 tabs | 100p A4 PDF | $29 solo</div>
          </div>
          <div class="suite-body">
            <div class="suite-desc">Debt inventory, automatic rollover schedule, avalanche comparison, annual cash flow, sinking funds, and net worth.</div>
            <table class="tbl">
              <tr><th>Account</th><th class="num">Balance</th><th class="num">Payoff</th><th class="num">Interest Saved</th></tr>
              <tr><td>Credit Cards A &amp; B + Auto Loan (+$250/mo)</td><td class="num">$16,100</td><td class="num">27 mo</td><td class="num">$2,793</td></tr>
            </table>
          </div>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-l">Excel (.xlsx) + Google Sheets + Printable A4 PDF</div>
      <div class="foot-r">listingrail.com/packs/cellwork-all-three-suite/</div>
    </div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    """Pin 2 (1400x2100): Deep slate architectural setup blueprint (Article Rich Pin)."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #14222D; color: #FAFBF9;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 68px 72px 60px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .header {
    padding-bottom: 34px; border-bottom: 2px solid #2A4052;
  }
  .kicker-row {
    display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;
    font-size: 24px; font-weight: 700; color: #DFAC4D;
  }
  h1 {
    font-family: 'Fraunces', Georgia, serif; font-size: 72px; font-weight: 700;
    line-height: 1.04; letter-spacing: -0.025em; color: #FAFBF9;
  }
  .sub {
    margin-top: 22px; font-size: 27px; line-height: 1.42; color: #C7D5DF; max-width: 1200px;
  }

  .steps { display: flex; flex-direction: column; gap: 26px; margin-top: 38px; }
  .step {
    background: #1C2F3E; border: 2px solid #2E485C; border-radius: 10px;
    padding: 30px 34px; display: grid; grid-template-columns: 96px 1fr; gap: 26px; align-items: start;
  }
  .step-num {
    width: 84px; height: 84px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'Fraunces', Georgia, serif; font-size: 44px; font-weight: 700; color: #FAFBF9;
  }
  .n1 { background: #8A5A0A; }
  .n2 { background: #1B4D3E; }
  .n3 { background: #254866; }
  .n4 { background: #6B2D3D; }
  .step h2 { font-size: 32px; font-weight: 700; color: #FAFBF9; margin-bottom: 10px; }
  .step p { font-size: 23px; line-height: 1.44; color: #D1DDE6; }
  .code {
    margin-top: 14px; background: #0E1922; border: 1px solid #2D4456; border-radius: 6px;
    padding: 14px 20px; font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #DFAC4D;
  }

  .tree {
    margin-top: 34px; background: #0E1922; border: 2px solid #2A4052; border-radius: 10px;
    padding: 28px 34px;
  }
  .tree-title { font-size: 24px; font-weight: 700; color: #FAFBF9; margin-bottom: 14px; }
  .tree pre {
    font-family: 'IBM Plex Mono', monospace; font-size: 20px; line-height: 1.55; color: #B9CBD8;
  }
  .tree .hl { color: #DFAC4D; font-weight: 600; }

  .foot {
    margin-top: 28px; padding-top: 24px; border-top: 2px solid #2A4052;
    display: flex; justify-content: space-between; align-items: center;
  }
  .foot-l { font-size: 23px; font-weight: 700; color: #DFAC4D; }
  .foot-r { font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #B9CBD8; }
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="header">
        <div class="kicker-row">
          <span>Cellwork Setup Guide</span>
          <span>Excel + Google Sheets + A4 PDF</span>
        </div>
        <h1>Import All 37 Tabs &amp; Print Your A4 Workbooks</h1>
        <p class="sub">Unzip once, keep a master copy safe, upload formulas cleanly to Google Sheets without a paid Excel license, and print crisp 100-page A4 planning binders.</p>
      </div>

      <div class="steps">
        <div class="step">
          <div class="step-num n1">1</div>
          <div>
            <h2>Unzip and pick English or German</h2>
            <p>Extract the single Gumroad ZIP into a master backup folder, then duplicate your working copy so clean formulas stay preserved.</p>
          </div>
        </div>
        <div class="step">
          <div class="step-num n2">2</div>
          <div>
            <h2>Open in Excel or upload to Google Sheets</h2>
            <p>No paid Microsoft 365 license required. Every suite ships with a matched Google Sheets import workbook keeping all linked tab references intact.</p>
            <div class="code">Google Sheets: File &gt; Import &gt; Upload &gt; Replace spreadsheet</div>
          </div>
        </div>
        <div class="step">
          <div class="step-num n3">3</div>
          <div>
            <h2>Enter your baseline inputs on the Setup tab</h2>
            <p>Set wedding budget cap, contractor tax reserve percentage, or debt balances and extra monthly rollover once. Downstream dashboards recalculate automatically.</p>
          </div>
        </div>
        <div class="step">
          <div class="step-num n4">4</div>
          <div>
            <h2>Print A4 PDF binders at 100% scale</h2>
            <p>Each suite includes a 100-page A4 printable PDF workbook (300 pages total) for wedding binder tabs, job-site clipboards, and kitchen-table debt check-ins.</p>
          </div>
        </div>
      </div>

      <div class="tree">
        <div class="tree-title">Inside the single Cellwork ZIP archive</div>
        <pre><span class="hl">Cellwork_Complete_3_Suite/</span>
  EN/  Wedding_Suite.xlsx + GoogleSheets + 100p_A4_PDF
       Trade_Bookkeeping.xlsx + GoogleSheets + 100p_A4_PDF
       Debt_Snowball_Finance.xlsx + GoogleSheets + 100p_A4_PDF
  DE/  Hochzeit_Budget.xlsx + Handwerk_Buchhaltung.xlsx + Schulden_Planer.xlsx</pre>
      </div>
    </div>

    <div class="foot">
      <div class="foot-l">$79 one-time | 60-day guarantee</div>
      <div class="foot-r">listingrail.com/packs/cellwork-all-three-suite/guide/</div>
    </div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    """Pin 3 (1400x2100): Spruce-and-Paper 3-Year Cost Comparison Chart (Product Rich Pin)."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1400px; height: 2100px; overflow: hidden;
    background: #E6F2EC; color: #101D26;
    font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
  }
  .canvas {
    width: 1400px; height: 2100px; padding: 66px 72px 58px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .hero { padding-bottom: 34px; }
  .top-line {
    display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;
    font-size: 24px; font-weight: 700; color: #1B4D3E;
  }
  h1 {
    font-family: 'Fraunces', Georgia, serif; font-size: 74px; font-weight: 700;
    line-height: 1.03; letter-spacing: -0.025em; color: #101D26;
  }
  .sub {
    margin-top: 22px; font-size: 27px; line-height: 1.4; color: #2B3F4A; max-width: 1180px;
  }

  .chart-panel {
    background: #FFFFFF; border: 2px solid #BFD5CA; border-radius: 12px;
    padding: 40px 44px;
  }
  .chart-hd {
    display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 30px;
    padding-bottom: 18px; border-bottom: 2px solid #E2EAE5;
  }
  .chart-title { font-size: 30px; font-weight: 800; color: #101D26; }
  .chart-note { font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #43535E; }

  .bars { display: flex; flex-direction: column; gap: 30px; }
  .bar-row { display: flex; flex-direction: column; gap: 10px; }
  .bar-meta { display: flex; justify-content: space-between; align-items: baseline; }
  .bar-name { font-size: 26px; font-weight: 700; color: #101D26; }
  .bar-val { font-family: 'IBM Plex Mono', monospace; font-size: 27px; font-weight: 700; color: #101D26; }
  .bar-sub { font-size: 20px; color: #43535E; }
  .track {
    width: 100%; height: 42px; background: #EEF3F0; border-radius: 6px; overflow: hidden;
  }
  .fill { height: 100%; border-radius: 6px; }
  .f-cellwork { width: 9.1%; background: #1B4D3E; }
  .f-solo { width: 11.2%; background: #8A5A0A; }
  .f-tiller { width: 34.3%; background: #4B6A82; }
  .f-wave { width: 65.7%; background: #6B2D3D; }
  .f-combo { width: 100%; background: #14222D; }

  .callouts {
    margin-top: 32px; display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
  }
  .box {
    background: #FFFFFF; border: 2px solid #BFD5CA; border-radius: 10px; padding: 28px 30px;
  }
  .box h2 { font-size: 26px; font-weight: 800; color: #1B4D3E; margin-bottom: 12px; }
  .box p { font-size: 22px; line-height: 1.45; color: #2D3D47; }
  .box-dark { background: #14222D; border-color: #14222D; color: #FAFBF9; }
  .box-dark h2 { color: #DFAC4D; }
  .box-dark p { color: #D1DDE6; }

  .foot {
    margin-top: 28px; padding-top: 24px; border-top: 2px solid #BFD5CA;
    display: flex; justify-content: space-between; align-items: center;
  }
  .foot-l { font-size: 23px; font-weight: 800; color: #1B4D3E; }
  .foot-r { font-family: 'IBM Plex Mono', monospace; font-size: 20px; color: #2B3F4A; }
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="hero">
        <div class="top-line">
          <span>3-Year Cost Benchmark</span>
          <span>Verified Dec 2026</span>
        </div>
        <h1>$79 Once vs $297 to $867 in Annual Subscriptions</h1>
        <p class="sub">Own all three linked spreadsheet suites and 300 A4 printable PDF pages outright. No monthly fees, no renewal lock-in, and $18 off buying the three suites individually.</p>
      </div>

      <div class="chart-panel">
        <div class="chart-hd">
          <div class="chart-title">3-Year Total Software Spend (USD)</div>
          <div class="chart-note">Listed public pricing</div>
        </div>
        <div class="bars">
          <div class="bar-row">
            <div class="bar-meta">
              <div class="bar-name">Cellwork Complete 3-Suite Collection</div>
              <div class="bar-val">$79 total</div>
            </div>
            <div class="track"><div class="fill f-cellwork"></div></div>
            <div class="bar-sub">One-time payment: 37 tabs + 300 A4 PDF pages (EN + DE) + 60-day guarantee</div>
          </div>

          <div class="bar-row">
            <div class="bar-meta">
              <div class="bar-name">Buying 3 Cellwork Suites Separately</div>
              <div class="bar-val">$97 total</div>
            </div>
            <div class="track"><div class="fill f-solo"></div></div>
            <div class="bar-sub">Wedding ($39) + Trade Bookkeeping ($29) + Debt Snowball ($29)</div>
          </div>

          <div class="bar-row">
            <div class="bar-meta">
              <div class="bar-name">Tiller Money ($99/yr, checked 2026-12-08)</div>
              <div class="bar-val">$297 / 3 yr</div>
            </div>
            <div class="track"><div class="fill f-tiller"></div></div>
            <div class="bar-sub">Adds automatic daily bank feeds; personal finance only, recurring yearly</div>
          </div>

          <div class="bar-row">
            <div class="bar-meta">
              <div class="bar-name">Wave Pro ($190/yr, checked 2026-12-11)</div>
              <div class="bar-val">$570 / 3 yr</div>
            </div>
            <div class="track"><div class="fill f-wave"></div></div>
            <div class="bar-sub">Hosted accounting &amp; online payments; business only, recurring yearly</div>
          </div>

          <div class="bar-row">
            <div class="bar-meta">
              <div class="bar-name">Tiller + Wave Pro Combined</div>
              <div class="bar-val">$867 / 3 yr</div>
            </div>
            <div class="track"><div class="fill f-combo"></div></div>
            <div class="bar-sub">Still excludes wedding planning spreadsheets and 300 A4 printable PDFs</div>
          </div>
        </div>
      </div>

      <div class="callouts">
        <div class="box">
          <h2>When Cellwork wins</h2>
          <p>You want private offline Excel and Google Sheets files plus printable A4 binders for wedding, trade jobs, and family debt paid once.</p>
        </div>
        <div class="box box-dark">
          <h2>Honest tradeoff</h2>
          <p>Need live automatic bank feeds? Pick Tiller. Need hosted online invoicing and card payments? Pick Wave Pro. Cellwork stays offline by design.</p>
        </div>
      </div>
    </div>

    <div class="foot">
      <div class="foot-l">Save $18 on the 3-Suite Bundle ($79)</div>
      <div class="foot-r">listingrail.com/packs/cellwork-all-three-suite/#compare</div>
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
            f"""let pw;
for (const p of ['playwright', '/home/paseo/.pw/node_modules/playwright', 'playwright-core']) {{
  try {{ pw = require(p); break; }} catch {{}}
}}
if (!pw) {{ console.error('playwright not found'); process.exit(1); }}
const jobs = {json.dumps(jobs)};
(async () => {{
  const browser = await pw.chromium.launch({{ headless: true }});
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


def _shared_css() -> str:
    return """    :root {
      --paper: #FAFBF9;
      --paper-tint: #F1F4F1;
      --paper-card: #FFFFFF;
      --rule: #D6DDD8;
      --ink: #101D26;
      --ink-soft: #43535E;
      --ink-muted: #556672;
      --spruce: #1B4D3E;
      --spruce-hover: #133A2E;
      --spruce-tint: #E6F2EC;
      --claret: #6B2D3D;
      --claret-tint: #F6ECEF;
      --steel: #254866;
      --steel-tint: #E9F0F6;
      --brass: #8A5A0A;
      --stage: #14222D;
      --radius-sm: 4px;
      --radius-md: 8px;
      --font-display: 'Fraunces', Georgia, serif;
      --font-sans: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      --font-mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
    }
    *, *::before, *::after { box-sizing: border-box; }
    html { scroll-behavior: smooth; accent-color: var(--spruce); }
    body {
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 17px;
      line-height: 1.58;
      -webkit-font-smoothing: antialiased;
    }
    ::selection { background: var(--spruce-tint); color: var(--ink); }
    a { color: var(--spruce); text-underline-offset: 0.18em; }
    a:hover { color: var(--spruce-hover); }
    :focus-visible { outline: 2px solid var(--spruce); outline-offset: 3px; border-radius: 2px; }
    .skip-link {
      position: absolute; left: -9999px; top: 0; background: var(--stage); color: #FAFBF9;
      padding: 12px 18px; font-weight: 600; z-index: 100;
    }
    .skip-link:focus { left: 16px; top: 16px; }

    .wrap { max-width: 1200px; margin: 0 auto; padding: 0 28px; }
    .num { font-variant-numeric: tabular-nums; }

    /* Top bar: plain, no glass chrome */
    .topbar {
      background: var(--paper);
      border-bottom: 1px solid var(--rule);
    }
    .topbar-inner {
      display: flex; align-items: center; justify-content: space-between; gap: 20px;
      min-height: 70px; flex-wrap: wrap; padding: 10px 0;
    }
    .wordmark {
      display: inline-flex; align-items: center; gap: 11px;
      text-decoration: none; color: var(--ink); font-weight: 800; font-size: 18px; letter-spacing: -0.02em;
    }
    .cw-mark {
      width: 24px; height: 24px; display: grid; grid-template-columns: 1fr 1fr; gap: 3px; flex-shrink: 0;
    }
    .cw-mark span { display: block; border-radius: 2px; }
    .cw-mark .c1 { background: var(--claret); }
    .cw-mark .c2 { background: var(--spruce); }
    .cw-mark .c3 { background: var(--steel); }
    .cw-mark .c4 { background: var(--brass); }

    .nav { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
    .nav a {
      text-decoration: none; color: var(--ink-soft); font-size: 15px; font-weight: 600;
      padding: 10px 12px; min-height: 44px; display: inline-flex; align-items: center;
      border-radius: var(--radius-sm);
    }
    .nav a:hover { color: var(--ink); background: var(--paper-tint); }

    /* Buttons: flat, decisive, zero gradients */
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      min-height: 48px; padding: 12px 24px; border-radius: var(--radius-sm);
      font-family: var(--font-sans); font-size: 16px; font-weight: 700;
      text-decoration: none; border: 1px solid transparent; cursor: pointer;
      transition: background-color 180ms ease, transform 120ms ease, border-color 180ms ease;
    }
    .btn:active { transform: translateY(1px); }
    .btn-primary { background: var(--spruce); color: #FAFBF9; }
    .btn-primary:hover { background: var(--spruce-hover); color: #FAFBF9; }
    .btn-secondary { background: transparent; color: var(--ink); border-color: var(--ink); }
    .btn-secondary:hover { background: var(--paper-tint); color: var(--ink); }
    .btn-sm { min-height: 44px; padding: 9px 16px; font-size: 14px; }

    /* Hero: asymmetric 58/42 composition */
    .hero { padding: 72px 0 88px; }
    .hero-grid {
      display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
      gap: 48px; align-items: start;
    }
    .hero h1 {
      margin: 0; font-family: var(--font-display); font-size: clamp(2.4rem, 4.4vw, 3.6rem);
      font-weight: 700; line-height: 1.05; letter-spacing: -0.025em; text-wrap: balance;
      color: var(--ink);
    }
    .hero-lead {
      margin: 24px 0 0; max-width: 60ch; font-size: 19px; line-height: 1.56; color: var(--ink-soft);
    }
    .hero-actions {
      margin-top: 30px; display: flex; flex-wrap: wrap; align-items: center; gap: 14px;
    }
    .hero-note {
      margin-top: 16px; font-size: 14px; color: var(--ink-muted); max-width: 60ch;
    }
    .hero-facts {
      margin-top: 36px; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 20px; padding-top: 24px; border-top: 1px solid var(--rule);
    }
    .hero-facts dt { font-size: 14px; font-weight: 600; color: var(--ink-muted); }
    .hero-facts dd {
      margin: 4px 0 0; font-family: var(--font-display); font-size: 26px; font-weight: 700;
      color: var(--ink); line-height: 1.15;
    }

    /* Hero specimen: tactile 3-suite ledger stack */
    .ledger-specimen {
      background: var(--stage); color: #FAFBF9; border-radius: var(--radius-md);
      padding: 24px;
    }
    .specimen-head {
      display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
      padding-bottom: 14px; border-bottom: 1px solid #2A4052; margin-bottom: 18px;
    }
    .specimen-head strong { font-size: 15px; font-weight: 700; color: #FAFBF9; }
    .specimen-head span { font-size: 14px; color: #DFAC4D; font-weight: 600; }
    .suite-strip {
      background: #FFFFFF; color: var(--ink); border-radius: 6px; overflow: hidden;
      margin-bottom: 14px;
    }
    .suite-strip:last-of-type { margin-bottom: 0; }
    .strip-bar {
      padding: 10px 14px; color: #FFFFFF; display: flex; justify-content: space-between;
      align-items: center; font-size: 14px; font-weight: 700;
    }
    .bar-wedding { background: var(--claret); }
    .bar-trade { background: var(--spruce); }
    .bar-debt { background: var(--steel); }
    .strip-body {
      padding: 12px 14px; display: flex; justify-content: space-between; gap: 10px;
      font-size: 13px; color: var(--ink-soft); align-items: center; flex-wrap: nowrap;
    }
    .strip-formula {
      font-family: var(--font-mono); font-size: 12px; color: var(--ink);
      background: var(--paper-tint); padding: 4px 8px; border-radius: 3px; white-space: nowrap; flex-shrink: 0;
    }
    .specimen-foot {
      margin-top: 18px; padding-top: 14px; border-top: 1px solid #2A4052;
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      font-size: 14px; color: #C9D7E0; flex-wrap: wrap;
    }
    .specimen-foot strong { color: #DFAC4D; font-size: 16px; }

    /* Section cadence */
    section.band { padding: 84px 0; }
    section.band-tinted { background: var(--paper-tint); }
    section.band-dark { background: var(--stage); color: #FAFBF9; }
    .sec-head { max-width: 72ch; margin-bottom: 40px; }
    .sec-head h2 {
      margin: 0; font-family: var(--font-display); font-size: clamp(1.9rem, 3vw, 2.55rem);
      font-weight: 700; line-height: 1.12; letter-spacing: -0.02em; text-wrap: balance;
    }
    .sec-head p { margin: 14px 0 0; font-size: 17px; color: var(--ink-soft); max-width: 65ch; }
    .band-dark .sec-head p { color: #C7D5DF; }

    /* Visual Search Catalog (3 bespoke 2:3 pins) */
    .pin-grid {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 28px;
    }
    .pin-figure {
      margin: 0; background: var(--paper-card); border-radius: var(--radius-md);
      overflow: hidden; display: flex; flex-direction: column;
    }
    .pin-figure picture { display: block; background: var(--paper-tint); }
    .pin-figure img {
      display: block; width: 100%; height: auto; aspect-ratio: 2 / 3; object-fit: cover;
    }
    .pin-meta {
      padding: 20px; display: flex; flex-direction: column; gap: 12px; flex: 1;
    }
    .pin-meta h3 { margin: 0; font-size: 17px; font-weight: 700; line-height: 1.3; color: var(--ink); }
    .pin-meta p { margin: 0; font-size: 14px; line-height: 1.5; color: var(--ink-soft); }
    .pin-actions {
      margin-top: auto; padding-top: 8px; display: flex; flex-wrap: wrap; gap: 10px;
    }
    .feed-strip {
      margin-top: 32px; padding: 20px 24px; background: var(--paper-card);
      border-radius: var(--radius-md); display: flex; flex-wrap: wrap;
      align-items: center; justify-content: space-between; gap: 16px;
      font-size: 15px;
    }
    .feed-links { display: flex; flex-wrap: wrap; gap: 18px; }
    .feed-links a { font-weight: 600; }

    /* Interactive 3-Suite Workbook Inspector (data-ui) */
    .workbench {
      background: var(--paper-card); border: 1px solid var(--rule); border-radius: var(--radius-md);
      overflow: hidden;
    }
    .tab-bar {
      display: flex; flex-wrap: wrap; gap: 6px; padding: 14px 18px;
      background: var(--paper-tint); border-bottom: 1px solid var(--rule);
    }
    .tab-btn {
      min-height: 44px; padding: 10px 18px; border: 1px solid transparent;
      border-radius: var(--radius-sm); background: transparent; color: var(--ink-soft);
      font-family: var(--font-sans); font-size: 15px; font-weight: 700; cursor: pointer;
    }
    .tab-btn:hover { color: var(--ink); background: #E4EAE6; }
    .tab-btn[aria-selected="true"] {
      background: var(--spruce); color: #FAFBF9;
    }
    .tab-panel { padding: 28px; }
    .tab-panel[hidden] { display: none; }
    .panel-grid {
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.65fr); gap: 28px;
    }
    .formula-bar {
      margin: 0 0 18px; padding: 12px 16px; background: var(--paper-tint);
      border: 1px solid var(--rule); border-radius: var(--radius-sm);
      font-family: var(--font-mono); font-size: 13px; color: var(--ink);
      overflow-x: auto; white-space: nowrap;
    }
    .table-scroll { overflow-x: auto; }
    table.ledger {
      width: 100%; border-collapse: collapse; font-size: 15px; font-variant-numeric: tabular-nums;
    }
    table.ledger th {
      text-align: left; padding: 11px 12px; background: var(--paper-tint);
      border-bottom: 1px solid var(--rule); font-weight: 700; color: var(--ink);
      white-space: nowrap;
    }
    table.ledger td {
      padding: 11px 12px; border-bottom: 1px solid #E6ECE8; color: var(--ink);
    }
    table.ledger tr:last-child td { font-weight: 700; background: #F7FAF8; }
    .tab-list {
      margin: 0; padding: 18px 20px; background: var(--paper-tint); border-radius: var(--radius-sm);
      list-style: none; columns: 1;
    }
    .tab-list li {
      padding: 5px 0; font-size: 14px; color: var(--ink-soft); border-bottom: 1px solid #E2E8E4;
    }
    .tab-list li:last-child { border-bottom: none; }

    /* Interactive Cost & Savings Workbench */
    .calc-grid {
      display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 36px; align-items: start;
    }
    .calc-controls {
      background: #1C2F3E; border-radius: var(--radius-md); padding: 28px;
    }
    .calc-controls h3 { margin: 0 0 18px; font-size: 19px; color: #FAFBF9; }
    .suite-check {
      display: flex; align-items: center; justify-content: space-between; gap: 14px;
      padding: 14px 16px; margin-bottom: 10px; border-radius: var(--radius-sm);
      background: #14222D; cursor: pointer; min-height: 52px;
    }
    .suite-check input { width: 20px; height: 20px; flex-shrink: 0; }
    .suite-check-label { display: flex; align-items: center; gap: 12px; font-size: 15px; font-weight: 600; color: #FAFBF9; }
    .suite-check-price { font-family: var(--font-mono); font-size: 15px; color: #DFAC4D; font-weight: 600; }
    .horizon-row { margin-top: 22px; }
    .horizon-row label { display: block; font-size: 15px; font-weight: 600; color: #C7D5DF; margin-bottom: 10px; }
    .horizon-btns { display: flex; gap: 10px; flex-wrap: wrap; }
    .horizon-btn {
      min-height: 44px; padding: 9px 18px; border-radius: var(--radius-sm);
      border: 1px solid #3C566A; background: transparent; color: #FAFBF9;
      font-family: var(--font-sans); font-size: 15px; font-weight: 600; cursor: pointer;
    }
    .horizon-btn[aria-pressed="true"] {
      background: #DFAC4D; color: #101D26; border-color: #DFAC4D;
    }

    .calc-output {
      background: #FAFBF9; color: var(--ink); border-radius: var(--radius-md); padding: 28px;
    }
    .calc-output h3 { margin: 0 0 18px; font-family: var(--font-display); font-size: 24px; color: var(--ink); }
    .calc-stats {
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-bottom: 22px;
    }
    .calc-stat { padding: 16px; background: var(--paper-tint); border-radius: var(--radius-sm); }
    .calc-stat dt { font-size: 13px; font-weight: 600; color: var(--ink-muted); }
    .calc-stat dd {
      margin: 6px 0 0; font-family: var(--font-display); font-size: 30px; font-weight: 700;
      color: var(--ink); line-height: 1.1; font-variant-numeric: tabular-nums;
    }
    .calc-verdict { margin: 0 0 22px; font-size: 15px; color: var(--ink-soft); }

    /* Comparison table & tradeoffs */
    .compare-wrap { overflow-x: auto; background: var(--paper-card); border-radius: var(--radius-md); }
    table.compare {
      width: 100%; border-collapse: collapse; font-size: 15px; font-variant-numeric: tabular-nums;
    }
    table.compare th {
      text-align: left; padding: 14px 16px; background: var(--stage); color: #FAFBF9;
      font-weight: 700; white-space: nowrap;
    }
    table.compare td {
      padding: 15px 16px; border-bottom: 1px solid var(--rule); vertical-align: top;
    }
    table.compare tbody tr:first-child td { background: var(--spruce-tint); font-weight: 600; }

    .tradeoff-list {
      margin: 36px 0 0; padding: 0; list-style: none;
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px;
    }
    .tradeoff-list li {
      background: var(--paper-card); padding: 22px 24px; border-radius: var(--radius-md);
    }
    .tradeoff-list h3 { margin: 0 0 8px; font-size: 17px; font-weight: 700; color: var(--ink); }
    .tradeoff-list p { margin: 0; font-size: 15px; color: var(--ink-soft); }

    /* FAQ: clean 2-column open layout */
    .faq-grid {
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px 40px;
    }
    .faq-item h3 { margin: 0 0 10px; font-size: 18px; font-weight: 700; color: var(--ink); line-height: 1.3; }
    .faq-item p { margin: 0; font-size: 15px; color: var(--ink-soft); }

    /* Guide steps */
    .guide-steps { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 24px; }
    .guide-step {
      background: var(--paper-card); border-radius: var(--radius-md); padding: 28px 30px;
      display: grid; grid-template-columns: 56px 1fr; gap: 20px; align-items: start;
    }
    .guide-num {
      width: 48px; height: 48px; border-radius: var(--radius-sm); background: var(--spruce); color: #FAFBF9;
      font-family: var(--font-display); font-size: 24px; font-weight: 700;
      display: flex; align-items: center; justify-content: center;
    }
    .guide-step > div { min-width: 0; }
    .guide-step h2 { margin: 0 0 10px; font-family: var(--font-display); font-size: 24px; color: var(--ink); }
    .guide-step p { margin: 0; color: var(--ink-soft); max-width: 68ch; }
    .guide-step pre {
      margin: 14px 0 0; padding: 14px 16px; background: var(--stage); color: #DFAC4D;
      border-radius: var(--radius-sm); font-family: var(--font-mono); font-size: 13px;
      max-width: 100%; overflow-x: auto;
    }

    /* Footer */
    footer.site-foot {
      background: var(--stage); color: #C7D5DF; padding: 56px 0 48px;
    }
    .foot-grid {
      display: flex; flex-wrap: wrap; justify-content: space-between; gap: 28px; align-items: start;
      padding-bottom: 28px; border-bottom: 1px solid #2A4052;
    }
    .foot-brand { font-family: var(--font-display); font-size: 26px; font-weight: 700; color: #FAFBF9; margin: 0 0 8px; }
    .foot-links { display: flex; flex-wrap: wrap; gap: 18px; }
    .foot-links a { color: #FAFBF9; font-size: 15px; font-weight: 600; text-decoration: none; }
    .foot-links a:hover { color: #DFAC4D; text-decoration: underline; }
    .foot-legal { margin: 24px 0 0; font-size: 13px; color: #9BB0BF; max-width: 92ch; }

    @media (max-width: 960px) {
      .hero-grid, .panel-grid, .calc-grid { grid-template-columns: 1fr; }
      .pin-grid { grid-template-columns: 1fr; max-width: 460px; }
      .tradeoff-list, .faq-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 720px) {
      .nav { display: none; }
      .topbar-inner { min-height: 62px; flex-wrap: nowrap; }
    }
    @media (max-width: 600px) {
      .wrap { padding: 0 18px; }
      .hero { padding: 36px 0 52px; }
      section.band { padding: 52px 0; }
      .hero-facts { grid-template-columns: 1fr; gap: 14px; }
      .calc-stats { grid-template-columns: 1fr; }
      .guide-step { grid-template-columns: 1fr; }
      .strip-body { flex-wrap: wrap; }
    }
    @media (prefers-reduced-motion: reduce) {
      html { scroll-behavior: auto; }
      *, *::before, *::after { transition: none !important; }
    }"""


def build_product_rich_pin_html() -> str:
    """Build the owned-domain Pinterest Product Rich Pin landing page."""
    pin0 = PIN_SPECS[0]
    og_img = f"{CANONICAL}{pin0['stem']}.png"
    title = "Cellwork Complete 3-Suite Collection: 37 Excel & Sheets Tabs + 300 PDFs ($79)"
    description = (
        "Download all three Cellwork suites in one ZIP: Wedding Budget (14 tabs), Trade Bookkeeping (11 tabs), "
        "and Debt Snowball (12 tabs) in Excel, Google Sheets, and 300 A4 PDF pages. $79 once, save $18."
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{CANONICAL}#webpage",
                "url": CANONICAL,
                "name": title,
                "description": description,
                "inLanguage": "en",
                "datePublished": TODAY,
                "dateModified": TODAY,
                "primaryImageOfPage": {"@id": f"{CANONICAL}#pin-0"},
            },
            {
                "@type": "Product",
                "@id": f"{CANONICAL}#product",
                "name": PRODUCT_NAME,
                "description": (
                    "All three Cellwork workbook suites in one instant ZIP download: Wedding Budget & Planning "
                    "(14 linked tabs), Small Business & Trade Bookkeeping (11 linked tabs), and Debt Snowball "
                    "& Annual Family Finance (12 linked tabs). Includes 3 Excel (.xlsx) files, 3 Google Sheets "
                    "import workbooks, and three 100-page A4 printable PDFs (300 pages) in English and German."
                ),
                "sku": "CELLWORK-3SUITE-BUNDLE",
                "mpn": GUMROAD_ID,
                "category": "Software > Business & Productivity Software > Spreadsheets",
                "brand": {"@type": "Brand", "name": "Cellwork"},
                "image": [f"{CANONICAL}{p['stem']}.png" for p in PIN_SPECS],
                "url": CANONICAL,
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "priceValidUntil": "2027-12-31",
                    "seller": {
                        "@type": "Person",
                        "name": "Ben (benthepythondev)",
                        "url": GUMROAD_STOREFRONT,
                    },
                    "hasMerchantReturnPolicy": {
                        "@type": "MerchantReturnPolicy",
                        "applicableCountry": "US",
                        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                        "merchantReturnDays": GUARANTEE_DAYS,
                        "returnMethod": "https://schema.org/ReturnByMail",
                        "returnFees": "https://schema.org/FreeReturn",
                    },
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{CANONICAL}#software",
                "name": PRODUCT_NAME,
                "applicationCategory": "FinanceApplication",
                "operatingSystem": "Microsoft Excel, Google Sheets, Printable A4 PDF",
                "url": GUMROAD_URL,
                "inLanguage": ["en", "de"],
                "offers": {
                    "@type": "Offer",
                    "price": PRICE_STR,
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "Article",
                "@id": f"{CANONICAL}#overview",
                "headline": title,
                "description": description,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "image": og_img,
                "mainEntityOfPage": {"@id": f"{CANONICAL}#webpage"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Packs & Workbooks", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                ],
            },
            *[
                {
                    "@type": "ImageObject",
                    "@id": f"{CANONICAL}#pin-{idx}",
                    "url": f"{CANONICAL}{p['stem']}.png",
                    "contentUrl": f"{CANONICAL}{p['stem']}.png",
                    "width": PNG_SIZE[0],
                    "height": PNG_SIZE[1],
                    "caption": p["caption"],
                    "name": p["pin_title"],
                    "creator": {"@type": "Person", "name": "Ben (benthepythondev)"},
                    "creditText": "Cellwork by benthepythondev",
                }
                for idx, p in enumerate(PIN_SPECS)
            ],
            {
                "@type": "FAQPage",
                "@id": f"{CANONICAL}#faq",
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

    pin_cards_html: list[str] = []
    for idx, p in enumerate(PIN_SPECS):
        save_url = html.escape(_pin_save_button_url(p))
        pin_png = f"./{p['stem']}.png"
        pin_webp = f"./{p['stem']}.webp"
        pin_cards_html.append(
            f"""        <figure class="pin-figure">
          <picture>
            <source srcset="{pin_webp}" type="image/webp" />
            <img src="{pin_png}" alt="{html.escape(p['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" loading="lazy" decoding="async" />
          </picture>
          <figcaption class="pin-meta">
            <h3>{html.escape(p['pin_title'])}</h3>
            <p>{html.escape(p['caption'])}</p>
            <div class="pin-actions">
              <a class="btn btn-primary btn-sm" href="{save_url}" target="_blank" rel="noopener noreferrer">Save to Pinterest</a>
              <a class="btn btn-secondary btn-sm" href="{pin_png}" target="_blank" rel="noopener">Open 1400x2100 PNG</a>
            </div>
          </figcaption>
        </figure>"""
        )

    tab_panels_html: list[str] = []
    for idx, s in enumerate(SUITES):
        hidden_attr = "" if idx == 0 else " hidden"
        header_cells = "".join(f"<th>{html.escape(h)}</th>" for h in s["headers"])
        body_rows = "\n".join(
            "                  <tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>"
            for row in s["rows"]
        )
        tab_items = "\n".join(f"                <li>{html.escape(t)}</li>" for t in s["tab_list"])
        tab_panels_html.append(
            f"""          <div id="panel-{s['id']}" class="tab-panel" role="tabpanel" aria-labelledby="tab-{s['id']}"{hidden_attr}>
            <div class="panel-grid">
              <div>
                <h3 style="margin:0 0 8px;font-family:var(--font-display);font-size:24px;">{html.escape(s['name'])}</h3>
                <p style="margin:0 0 16px;color:var(--ink-soft);">{html.escape(s['summary'])}</p>
                <div class="formula-bar"><strong>Formula sample:</strong> {html.escape(s['formula_example'])}</div>
                <div class="table-scroll">
                  <table class="ledger">
                    <thead><tr>{header_cells}</tr></thead>
                    <tbody>
{body_rows}
                    </tbody>
                  </table>
                </div>
                <p style="margin:14px 0 0;font-size:14px;color:var(--ink-muted);">
                  File: <code>{html.escape(s['filename'])}</code> + Google Sheets import + {s['pdf_pages']}-page A4 PDF (EN &amp; DE).
                  Sold solo at <a href="{html.escape(s['standalone_url'])}" data-gumroad-checkout data-pack-slug="cellwork-{s['id']}" data-pack-price="{s['standalone_usd']}">${s['standalone_usd']} on Gumroad</a> or bundled here.
                </p>
              </div>
              <div>
                <h4 style="margin:0 0 10px;font-size:15px;font-weight:700;">Included tabs ({s['tabs']})</h4>
                <ul class="tab-list">
{tab_items}
                </ul>
              </div>
            </div>
          </div>"""
        )

    tab_panels_html.append(
        """          <div id="panel-manifest" class="tab-panel" role="tabpanel" aria-labelledby="tab-manifest" hidden>
            <div class="panel-grid">
              <div>
                <h3 style="margin:0 0 8px;font-family:var(--font-display);font-size:24px;">Single ZIP Download &amp; 300-Page A4 PDF Manifest</h3>
                <p style="margin:0 0 16px;color:var(--ink-soft);">Every Cellwork 3-Suite Collection download unpacks cleanly into two language folders (English and German). Each folder holds all three Excel workbooks, matched Google Sheets import files, and three 100-page A4 printable PDF workbooks.</p>
                <div class="formula-bar">Cellwork_Complete_3_Suite.zip -&gt; EN/ (3 xlsx, 3 Sheets, 3 PDF) + DE/ (3 xlsx, 3 Sheets, 3 PDF)</div>
                <div class="table-scroll">
                  <table class="ledger">
                    <thead><tr><th>Format</th><th>Count</th><th>Notes</th></tr></thead>
                    <tbody>
                      <tr><td>Microsoft Excel (.xlsx)</td><td>3 workbooks</td><td>37 linked tabs total, offline formula calculation</td></tr>
                      <tr><td>Google Sheets Import</td><td>3 workbooks</td><td>Upload via File &gt; Import &gt; Upload with free Google account</td></tr>
                      <tr><td>Printable A4 PDF Workbooks</td><td>300 pages</td><td>Three 100-page binders formatted for 100% scale home printing</td></tr>
                      <tr><td>Languages Included</td><td>English &amp; German</td><td>Both complete editions included in one purchase</td></tr>
                    </tbody>
                  </table>
                </div>
              </div>
              <div>
                <h4 style="margin:0 0 10px;font-size:15px;font-weight:700;">Purchase terms</h4>
                <ul class="tab-list">
                  <li>$79 one-time payment on Gumroad</li>
                  <li>Saves $18 vs $97 bought separately</li>
                  <li>Instant digital ZIP download</li>
                  <li>No subscriptions or seat limits</li>
                  <li>60-day money-back guarantee</li>
                  <li>No physical paperback shipped</li>
                </ul>
              </div>
            </div>
          </div>"""
    )

    compare_rows_html = "\n".join(
        f"""            <tr>
              <td>{html.escape(opt)}</td>
              <td class="num">{html.escape(listed)}</td>
              <td class="num">{html.escape(yr1)}</td>
              <td class="num">{html.escape(yr3)}</td>
              <td>{html.escape(inc)}</td>
              <td>{html.escape(trade)}</td>
            </tr>"""
        for opt, listed, yr1, yr3, inc, trade in COMPETITORS
    )

    tradeoff_items_html = "\n".join(
        f"""          <li>
            <h3>{html.escape(head)}</h3>
            <p>{html.escape(body)}</p>
          </li>"""
        for head, body in TRADEOFFS
    )

    faq_items_html = "\n".join(
        f"""        <div class="faq-item">
          <h3>{html.escape(q)}</h3>
          <p>{html.escape(a)}</p>
        </div>"""
        for q, a in FAQS
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  <link rel="canonical" href="{CANONICAL}" />
  <link rel="alternate" type="text/markdown" href="{MD_URL}" />
  <link rel="alternate" type="application/rss+xml" title="Cellwork 3-Suite Pinterest Visual Catalog" href="{CANONICAL}catalog.xml" />
  <meta name="robots" content="index,follow,max-image-preview:large" />
  <meta name="pinterest-rich-pin" content="true" />
  <meta property="og:type" content="product" />
  <meta property="og:site_name" content="Listingrail" />
  <meta property="og:url" content="{CANONICAL}" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(description)}" />
  <meta property="og:image" content="{og_img}" />
  <meta property="og:image:width" content="{PNG_SIZE[0]}" />
  <meta property="og:image:height" content="{PNG_SIZE[1]}" />
  <meta property="og:image:alt" content="{html.escape(pin0['alt'])}" />
  <meta property="og:availability" content="instock" />
  <meta property="product:price:amount" content="{PRICE_STR}" />
  <meta property="product:price:currency" content="USD" />
  <meta property="product:availability" content="instock" />
  <meta property="product:condition" content="new" />
  <meta property="product:brand" content="Cellwork" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(title)}" />
  <meta name="twitter:description" content="{html.escape(description)}" />
  <meta name="twitter:image" content="{og_img}" />
  <link rel="icon" href="/favicon.ico" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
{_gtm_head_snippet()}
  <script type="application/ld+json">
{json.dumps(jsonld, indent=2)}
  </script>
  <style>
{_shared_css()}
  </style>
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main">Skip to main content</a>

  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="wordmark" href="{CANONICAL}">
        <span class="cw-mark" aria-hidden="true"><span class="c1"></span><span class="c2"></span><span class="c3"></span><span class="c4"></span></span>
        <span>Cellwork</span>
      </a>
      <nav class="nav" aria-label="Primary">
        <a href="#visual-catalog">Visual pins</a>
        <a href="#workbench">37-tab preview</a>
        <a href="#calculator">Savings calculator</a>
        <a href="#compare">Compare</a>
        <a href="./guide/">Setup guide</a>
      </nav>
      <a class="btn btn-primary btn-sm" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get all 3 suites ($79)</a>
    </div>
  </header>

  <main id="main">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>37 linked tabs, 300 A4 pages, paid once.</h1>
          <p class="hero-lead">The Cellwork Complete 3-Suite Collection bundles Wedding Budget &amp; Planning (14 tabs), Small Business &amp; Trade Bookkeeping (11 tabs), and Debt Snowball &amp; Family Finance (12 tabs) in Excel (.xlsx), Google Sheets, and printable PDF in English and German.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Download 3-suite bundle ($79)</a>
            <a class="btn btn-secondary" href="./guide/">Setup guide</a>
          </div>
          <p class="hero-note">One-time $79 checkout on Gumroad (saves $18 vs $97 bought separately). Instant ZIP download with a 60-day money-back guarantee.</p>
          <dl class="hero-facts num">
            <div>
              <dt>Linked tabs across 3 suites</dt>
              <dd>37 tabs</dd>
            </div>
            <div>
              <dt>Printable A4 PDF binders</dt>
              <dd>300 pages</dd>
            </div>
            <div>
              <dt>Languages in one ZIP</dt>
              <dd>EN + DE</dd>
            </div>
          </dl>
        </div>

        <aside class="ledger-specimen" data-ui aria-label="Included suites summary">
          <div class="specimen-head">
            <strong>Complete 3-Suite Archive</strong>
            <span>Save $18 vs solo suites</span>
          </div>
          <div class="suite-strip">
            <div class="strip-bar bar-wedding"><span>Wedding Budget &amp; Planning</span><span>14 tabs</span></div>
            <div class="strip-body">
              <span>Budget cap, guest list, seating, 12-mo plan</span>
              <span class="strip-formula">100p A4 PDF</span>
            </div>
          </div>
          <div class="suite-strip">
            <div class="strip-bar bar-trade"><span>Trade &amp; Small Business Bookkeeping</span><span>11 tabs</span></div>
            <div class="strip-body">
              <span>Job costing, P&amp;L, VAT reserve, invoices</span>
              <span class="strip-formula">100p A4 PDF</span>
            </div>
          </div>
          <div class="suite-strip">
            <div class="strip-bar bar-debt"><span>Debt Snowball &amp; Family Finance</span><span>12 tabs</span></div>
            <div class="strip-body">
              <span>Rollover payoff, avalanche compare, cash flow</span>
              <span class="strip-formula">100p A4 PDF</span>
            </div>
          </div>
          <div class="specimen-foot">
            <span>Excel (.xlsx) + Google Sheets + A4 PDF</span>
            <strong>$79 one-time</strong>
          </div>
        </aside>
      </div>
    </section>

    <section id="visual-catalog" class="band band-tinted">
      <div class="wrap">
        <div class="sec-head">
          <h2>Pinterest 2:3 Visual Search Catalog</h2>
          <p>Three crisp 1400x2100 vertical spec sheets formatted for Pinterest Product and Article Rich Pins. Save any sheet directly to your planning or bookkeeping board, or inspect the merchant catalog feeds below.</p>
        </div>
        <div class="pin-grid">
{chr(10).join(pin_cards_html)}
        </div>
        <div class="feed-strip">
          <strong>Machine-readable Pinterest &amp; AI catalog feeds</strong>
          <div class="feed-links">
            <a href="./pinterest-catalog.csv">CSV catalog feed</a>
            <a href="./catalog.xml">RSS 2.0 XML feed</a>
            <a href="./pinterest-catalog.json">JSON manifest</a>
            <a href="../cellwork-all-three-suite.md">Markdown twin</a>
          </div>
        </div>
      </div>
    </section>

    <section id="workbench" class="band">
      <div class="wrap">
        <div class="sec-head">
          <h2>Inspect every tab across all three suites before buying</h2>
          <p>Switch between the three workbooks and the ZIP manifest to inspect the actual linked tab maps, formula conventions, and worked ledger rows included in the collection.</p>
        </div>
        <div class="workbench" data-ui data-inspector>
          <div class="tab-bar" role="tablist" aria-label="Cellwork suite preview tabs">
            <button id="tab-wedding" class="tab-btn" role="tab" type="button" aria-selected="true" aria-controls="panel-wedding">Wedding Budget (14 tabs)</button>
            <button id="tab-trade" class="tab-btn" role="tab" type="button" aria-selected="false" aria-controls="panel-trade">Trade Bookkeeping (11 tabs)</button>
            <button id="tab-debt" class="tab-btn" role="tab" type="button" aria-selected="false" aria-controls="panel-debt">Debt Snowball (12 tabs)</button>
            <button id="tab-manifest" class="tab-btn" role="tab" type="button" aria-selected="false" aria-controls="panel-manifest">ZIP &amp; 300-Page PDF Manifest</button>
          </div>
{chr(10).join(tab_panels_html)}
        </div>
      </div>
    </section>

    <section id="calculator" class="band band-dark">
      <div class="wrap">
        <div class="sec-head">
          <h2>Bundle savings &amp; subscription payback calculator</h2>
          <p>Select the suites you plan to use and your planning horizon to compare the $79 one-time Cellwork bundle against buying suites separately or paying yearly subscriptions like Tiller ($99/yr) and Wave Pro ($190/yr).</p>
        </div>
        <div class="calc-grid">
          <div class="calc-controls">
            <h3>1. Choose suites you need</h3>
            <label class="suite-check">
              <span class="suite-check-label"><input type="checkbox" id="cw-chk-wedding" data-suite-price="39" checked /> Wedding Budget &amp; Planning (14 tabs)</span>
              <span class="suite-check-price">$39 solo</span>
            </label>
            <label class="suite-check">
              <span class="suite-check-label"><input type="checkbox" id="cw-chk-trade" data-suite-price="29" checked /> Small Business &amp; Trade Bookkeeping (11 tabs)</span>
              <span class="suite-check-price">$29 solo</span>
            </label>
            <label class="suite-check">
              <span class="suite-check-label"><input type="checkbox" id="cw-chk-debt" data-suite-price="29" checked /> Debt Snowball &amp; Family Finance (12 tabs)</span>
              <span class="suite-check-price">$29 solo</span>
            </label>
            <div class="horizon-row">
              <label>2. Compare subscription horizon</label>
              <div class="horizon-btns" role="group" aria-label="Comparison horizon in years">
                <button type="button" class="horizon-btn" data-years="1" aria-pressed="false">1 Year</button>
                <button type="button" class="horizon-btn" data-years="2" aria-pressed="false">2 Years</button>
                <button type="button" class="horizon-btn" data-years="3" aria-pressed="true">3 Years</button>
              </div>
            </div>
          </div>

          <div class="calc-output">
            <h3>Cost breakdown</h3>
            <dl class="calc-stats">
              <div class="calc-stat">
                <dt>Buying selected solo</dt>
                <dd id="cw-out-solo">$97</dd>
              </div>
              <div class="calc-stat">
                <dt>3-Suite Bundle price</dt>
                <dd id="cw-out-bundle">$79</dd>
              </div>
              <div class="calc-stat">
                <dt>Bundle savings today</dt>
                <dd id="cw-out-save">$18</dd>
              </div>
              <div class="calc-stat">
                <dt>Tiller + Wave Pro (<span id="cw-out-years">3 yr</span>)</dt>
                <dd id="cw-out-saas">$867</dd>
              </div>
            </dl>
            <p class="calc-verdict" id="cw-out-verdict">All 3 suites selected: the $79 bundle saves $18 upfront vs buying separately ($97) and avoids $788 in 3-year Tiller + Wave Pro subscription fees.</p>
            <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Complete 3-Suite Collection ($79)</a>
          </div>
        </div>
      </div>
    </section>

    <section id="compare" class="band band-tinted">
      <div class="wrap">
        <div class="sec-head">
          <h2>Honest comparison against Tiller, Wave Pro, and Vertex42</h2>
          <p>Every listed price below was checked directly on the vendor pricing page in December 2026. Pick Cellwork when you want private offline Excel/Sheets workbooks plus printable A4 PDFs paid once; pick a hosted subscription if automatic bank feeds or online payment links are your priority.</p>
        </div>
        <div class="compare-wrap">
          <table class="compare">
            <thead>
              <tr>
                <th>Option</th>
                <th>Listed Price</th>
                <th>Year 1</th>
                <th>3-Year Total</th>
                <th>Included Scope</th>
                <th>Honest Tradeoff</th>
              </tr>
            </thead>
            <tbody>
{compare_rows_html}
            </tbody>
          </table>
        </div>

        <ul class="tradeoff-list">
{tradeoff_items_html}
        </ul>
      </div>
    </section>

    <section id="faq" class="band">
      <div class="wrap">
        <div class="sec-head">
          <h2>Frequently asked questions</h2>
          <p>Direct answers verified against the live Gumroad listing for Cellwork Complete 3-Suite Collection.</p>
        </div>
        <div class="faq-grid">
{faq_items_html}
        </div>
      </div>
    </section>
  </main>

  <footer class="site-foot">
    <div class="wrap">
      <div class="foot-grid">
        <div>
          <p class="foot-brand">Cellwork</p>
          <p style="margin:0;max-width:48ch;font-size:15px;">Excel (.xlsx), Google Sheets, and 300-page A4 printable PDF workbook suites published by Ben (benthepythondev).</p>
        </div>
        <div class="foot-links">
          <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Gumroad Checkout ($79)</a>
          <a href="./guide/">Setup Guide</a>
          <a href="../cellwork-all-three-suite.md">Markdown Spec</a>
          <a href="./pinterest-catalog.csv">Catalog CSV</a>
          <a href="./catalog.xml">Catalog XML</a>
          <a href="../">All Packs</a>
        </div>
      </div>
      <p class="foot-legal">Not affiliated with Microsoft, Google, Tiller, Wave, or Vertex42. Cellwork workbooks are planning and bookkeeping aids, not legal, tax, or financial advice. No physical paperback ships from this page; all three 100-page PDF workbooks are instant digital A4 downloads covered by a 60-day money-back guarantee on Gumroad.</p>
    </div>
  </footer>

  <script src="../packs.js" defer></script>
  <script>
  (function () {{
    var checks = Array.prototype.slice.call(document.querySelectorAll('input[data-suite-price]'));
    var yearBtns = Array.prototype.slice.call(document.querySelectorAll('button[data-years]'));
    var outSolo = document.getElementById('cw-out-solo');
    var outSave = document.getElementById('cw-out-save');
    var outSaas = document.getElementById('cw-out-saas');
    var outYears = document.getElementById('cw-out-years');
    var outVerdict = document.getElementById('cw-out-verdict');
    var years = 3;

    function update() {{
      var solo = 0;
      var count = 0;
      var hasTrade = false;
      var hasDebt = false;
      checks.forEach(function (el) {{
        if (el.checked) {{
          solo += Number(el.getAttribute('data-suite-price') || 0);
          count += 1;
          if (el.id === 'cw-chk-trade') hasTrade = true;
          if (el.id === 'cw-chk-debt') hasDebt = true;
        }}
      }});
      var saasAnnual = (hasDebt ? 99 : 0) + (hasTrade ? 190 : 0);
      if (saasAnnual === 0 && count > 0) saasAnnual = 99;
      var saasTotal = saasAnnual * years;
      var bundlePrice = 79;
      var diff = solo - bundlePrice;
      outSolo.textContent = '$' + solo;
      outSave.textContent = diff > 0 ? '$' + diff : '$0';
      outSaas.textContent = '$' + saasTotal;
      outYears.textContent = years + (years === 1 ? ' yr' : ' yr');
      if (count === 3) {{
        outVerdict.textContent = 'All 3 suites selected: the $79 bundle saves $18 upfront vs buying separately ($97) and avoids $' + Math.max(0, saasTotal - bundlePrice) + ' in ' + years + '-year Tiller + Wave Pro subscription fees.';
      }} else if (count === 0) {{
        outVerdict.textContent = 'Select one or more suites above to compare solo pricing against the $79 3-suite bundle.';
      }} else if (solo > bundlePrice) {{
        outVerdict.textContent = 'Selected solo suites total $' + solo + ', so the $79 bundle saves $' + diff + ' today.';
      }} else {{
        outVerdict.textContent = count + ' suite' + (count === 1 ? '' : 's') + ' selected ($' + solo + ' solo). Buy solo if you only need that suite, or add the remaining suites in the $79 bundle to cover all three at once.';
      }}
    }}

    checks.forEach(function (el) {{ el.addEventListener('change', update); }});
    yearBtns.forEach(function (btn) {{
      btn.addEventListener('click', function () {{
        years = Number(btn.getAttribute('data-years') || 3);
        yearBtns.forEach(function (b) {{ b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); }});
        update();
      }});
    }});
    update();
  }})();
  </script>
</body>
</html>
"""


def build_article_rich_pin_html() -> str:
    """Build the owned-domain Pinterest Article Rich Pin setup guide page."""
    pin1 = PIN_SPECS[1]
    og_img = f"{CANONICAL}{pin1['stem']}.png"
    title = "How to Set Up Cellwork in Excel, Google Sheets & A4 Print Binders"
    description = (
        "Step-by-step setup guide for the Cellwork Complete 3-Suite Collection: import .xlsx files into Google "
        "Sheets preserving all 37 linked tab formulas, choose English or German folders, and print 300 A4 pages."
    )

    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": f"{GUIDE_CANONICAL}#webpage",
                "url": GUIDE_CANONICAL,
                "name": title,
                "description": description,
                "inLanguage": "en",
                "datePublished": TODAY,
                "dateModified": TODAY,
            },
            {
                "@type": "Article",
                "@id": f"{GUIDE_CANONICAL}#article",
                "headline": title,
                "description": description,
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": TODAY,
                "dateModified": TODAY,
                "articleSection": "Spreadsheets & Printable Workbooks",
                "image": og_img,
                "mainEntityOfPage": {"@id": f"{GUIDE_CANONICAL}#webpage"},
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{GUIDE_CANONICAL}#breadcrumbs",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Packs & Workbooks", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                    {"@type": "ListItem", "position": 4, "name": "Setup Guide", "item": GUIDE_CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "@id": f"{GUIDE_CANONICAL}#pin-guide",
                "url": og_img,
                "contentUrl": og_img,
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "caption": pin1["caption"],
                "creator": {"@type": "Person", "name": "Ben (benthepythondev)"},
            },
        ],
    }

    save_url = html.escape(_pin_save_button_url(pin1))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)} | Cellwork</title>
  <meta name="description" content="{html.escape(description)}" />
  <link rel="canonical" href="{GUIDE_CANONICAL}" />
  <meta name="robots" content="index,follow,max-image-preview:large" />
  <meta name="pinterest-rich-pin" content="true" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Listingrail" />
  <meta property="og:url" content="{GUIDE_CANONICAL}" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(description)}" />
  <meta property="og:image" content="{og_img}" />
  <meta property="og:image:width" content="{PNG_SIZE[0]}" />
  <meta property="og:image:height" content="{PNG_SIZE[1]}" />
  <meta property="og:image:alt" content="{html.escape(pin1['alt'])}" />
  <meta property="article:author" content="Ben (benthepythondev)" />
  <meta property="article:section" content="Spreadsheets &amp; Printable Workbooks" />
  <meta property="article:published_time" content="{PUBLISHED_ISO}" />
  <meta property="article:modified_time" content="{PUBLISHED_ISO}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(title)}" />
  <meta name="twitter:description" content="{html.escape(description)}" />
  <meta name="twitter:image" content="{og_img}" />
  <link rel="icon" href="/favicon.ico" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
{_gtm_head_snippet()}
  <script type="application/ld+json">
{json.dumps(jsonld, indent=2)}
  </script>
  <style>
{_shared_css()}
  </style>
</head>
<body>
{_gtm_body_snippet()}
  <a class="skip-link" href="#main">Skip to guide</a>

  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="wordmark" href="../">
        <span class="cw-mark" aria-hidden="true"><span class="c1"></span><span class="c2"></span><span class="c3"></span><span class="c4"></span></span>
        <span>Cellwork Setup Guide</span>
      </a>
      <nav class="nav" aria-label="Guide navigation">
        <a href="../">Back to 3-Suite Bundle</a>
        <a href="../#workbench">37-tab preview</a>
        <a href="../#compare">Compare prices</a>
      </nav>
      <a class="btn btn-primary btn-sm" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Download Bundle ($79)</a>
    </div>
  </header>

  <main id="main">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <h1>Import 37 tabs and print 300 A4 pages</h1>
          <p class="hero-lead">Follow this four-step checklist to unpack the English or German folders from your Gumroad ZIP, preserve every cross-tab formula in Excel or Google Sheets, and print clean A4 binders at home.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Complete 3-Suite Collection ($79)</a>
            <a class="btn btn-secondary" href="{save_url}" target="_blank" rel="noopener noreferrer">Save guide pin on Pinterest</a>
          </div>
          <p class="hero-note">Updated {TODAY} by Ben (benthepythondev). Works with Microsoft Excel and free Google Sheets accounts.</p>
        </div>
        <figure class="pin-figure" style="max-width:380px;">
          <picture>
            <source srcset="../{pin1['stem']}.webp" type="image/webp" />
            <img src="../{pin1['stem']}.png" alt="{html.escape(pin1['alt'])}" width="{WEBP_SIZE[0]}" height="{WEBP_SIZE[1]}" fetchpriority="high" />
          </picture>
        </figure>
      </div>
    </section>

    <section class="band band-tinted">
      <div class="wrap">
        <ol class="guide-steps">
          <li class="guide-step">
            <div class="guide-num">1</div>
            <div>
              <h2>Unzip and keep a clean master archive</h2>
              <p>After Gumroad checkout, download the single ZIP archive and unzip it into a dedicated folder. Pick either the English (EN) or German (DE) subfolder, then duplicate the files before entering your live figures so you can always revert to untouched formulas.</p>
              <pre>Cellwork_Complete_3_Suite/
  EN/  Wedding_Suite (14 tabs) | Trade_Bookkeeping (11 tabs) | Debt_Snowball (12 tabs) + 3x 100p A4 PDF
  DE/  Hochzeit_Budget | Handwerk_Buchhaltung | Schulden_Planer + 3x 100p A4 PDF</pre>
            </div>
          </li>
          <li class="guide-step">
            <div class="guide-num">2</div>
            <div>
              <h2>Open directly in Microsoft Excel or import into Google Sheets</h2>
              <p>In Microsoft Excel, open any <code>.xlsx</code> workbook directly and enable editing. In Google Sheets (free Google account), open a blank spreadsheet, choose <strong>File &gt; Import &gt; Upload</strong>, select the matched Google Sheets import file, and pick <strong>Replace spreadsheet</strong> so all cross-tab SUMIF and rollover formulas carry over cleanly.</p>
            </div>
          </li>
          <li class="guide-step">
            <div class="guide-num">3</div>
            <div>
              <h2>Enter your baseline inputs first</h2>
              <p>Start with each suite's input cells before editing category rows: set your total wedding budget cap and guest target in the Wedding Suite, set your hourly labor rate and tax/VAT reserve percentage in the Trade Bookkeeping Suite, and enter creditor balances, APRs, minimum payments, and monthly extra rollover in the Debt Snowball Suite.</p>
            </div>
          </li>
          <li class="guide-step">
            <div class="guide-num">4</div>
            <div>
              <h2>Print your three 100-page A4 PDF workbooks at 100% scale</h2>
              <p>Open any of the three 100-page PDF workbooks in Preview or Adobe Reader, select <strong>A4 paper size</strong> and <strong>Actual size (100% scale)</strong>, and print only the sections you need (vendor binder tabs, job-site material logs, or monthly debt payoff check-ins) or bind the complete 100-page workbook.</p>
            </div>
          </li>
        </ol>
      </div>
    </section>
  </main>

  <footer class="site-foot">
    <div class="wrap">
      <div class="foot-grid">
        <div>
          <p class="foot-brand">Cellwork</p>
          <p style="margin:0;max-width:48ch;font-size:15px;">Complete 3-Suite Collection setup guide. $79 one-time ZIP with 60-day money-back guarantee on Gumroad.</p>
        </div>
        <div class="foot-links">
          <a href="../">3-Suite Bundle Page</a>
          <a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Gumroad Checkout ($79)</a>
          <a href="../pinterest-catalog.csv">Catalog CSV</a>
          <a href="../catalog.xml">Catalog XML</a>
        </div>
      </div>
      <p class="foot-legal">Not affiliated with Microsoft, Google, Tiller, Wave, or Vertex42. Cellwork spreadsheets and PDFs are planning and bookkeeping aids, not legal, tax, or financial advice.</p>
    </div>
  </footer>

  <script src="../../packs.js" defer></script>
</body>
</html>
"""


def build_markdown_twin() -> str:
    """Build the clean AEO/agent Markdown twin for packs/cellwork-all-three-suite.md."""
    lines = [
        f"# {PRODUCT_NAME}",
        "",
        f"> All three Cellwork workbook suites in one instant ZIP download (37 linked spreadsheet tabs + 300 A4 printable PDF pages in English and German), priced at ${PRICE_USD} one-time (save ${SAVINGS_USD} vs ${COMPARE_AT_USD} bought separately) with a {GUARANTEE_DAYS}-day money-back guarantee.",
        "",
        f"- **Canonical product page (Pinterest Product Rich Pin):** {CANONICAL}",
        f"- **Setup guide (Pinterest Article Rich Pin):** {GUIDE_CANONICAL}",
        f"- **Direct Gumroad checkout:** {GUMROAD_URL}",
        f"- **Gumroad product ID:** `{GUMROAD_ID}`",
        f"- **Price:** ${PRICE_USD}.00 USD one-time (compare at ${COMPARE_AT_USD}.00 separately; save ${SAVINGS_USD}.00)",
        f"- **Formats:** 3 Microsoft Excel (.xlsx), 3 Google Sheets import workbooks, 3 printable A4 PDF workbooks ({TOTAL_PDF_PAGES} pages total)",
        "- **Languages:** English and German (both included in one ZIP)",
        f"- **Pinterest Catalog CSV:** {CANONICAL}pinterest-catalog.csv",
        f"- **Pinterest Catalog RSS/XML:** {CANONICAL}catalog.xml",
        f"- **Pinterest Catalog JSON:** {CANONICAL}pinterest-catalog.json",
        f"- **Verified:** {TODAY} against the live Gumroad listing",
        "",
        "## Included suites (37 linked tabs total)",
        "",
    ]
    for s in SUITES:
        lines.append(
            f"- **{s['name']}** ({s['tabs']} linked tabs, {s['pdf_pages']}-page A4 PDF, ${s['standalone_usd']} separately at {s['standalone_url']}): {s['summary']}"
        )

    lines += [
        "",
        "## Pinterest 2:3 visual search catalog mockups",
        "",
    ]
    for p in PIN_SPECS:
        lines.append(
            f"- **{p['pin_title']}** ({p['rich_pin_type']} Rich Pin): {CANONICAL}{p['stem']}.png (1400x2100 PNG) / {CANONICAL}{p['stem']}.webp (1000x1500 WebP)"
        )

    lines += [
        "",
        "## Honest comparison (verified December 2026)",
        "",
        "| Option | Listed Price | Year 1 | 3-Year Total | Included Scope | Tradeoff |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for opt, listed, yr1, yr3, inc, trade in COMPETITORS:
        lines.append(f"| {opt} | {listed} | {yr1} | {yr3} | {inc} | {trade} |")

    lines += [
        "",
        "## Scope boundaries and tradeoffs",
        "",
    ]
    for head, body in TRADEOFFS:
        lines.append(f"- **{head}**: {body}")

    lines += [
        "",
        "## Frequently asked questions",
        "",
    ]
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
            "brand": "Cellwork",
            "google_product_category": "Software > Business & Productivity Software",
            "product_type": "Digital Downloads > Spreadsheets & Printable Workbooks > Cellwork Bundles",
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
        "gumroadId": GUMROAD_ID,
        "productName": PRODUCT_NAME,
        "priceUsd": PRICE_USD,
        "compareAtUsd": COMPARE_AT_USD,
        "currency": "USD",
        "canonicalUrl": CANONICAL,
        "guideUrl": GUIDE_CANONICAL,
        "gumroadUrl": GUMROAD_URL,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": manifest_pins,
    }
    json_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def verify_artifacts(out_dir: Path = OUT_DIR) -> list[str]:
    """Verify all generated HTML, 2:3 images, dHash uniqueness, and catalog feeds."""
    errors: list[str] = []
    required_files = [
        out_dir / "index.html",
        out_dir / "guide" / "index.html",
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
    parser.add_argument("--write", action="store_true", help="Render 2:3 pins and write HTML, MD, CSV, XML, JSON")
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts and dHash uniqueness")
    args = parser.parse_args()

    if not any((args.dry_run, args.write, args.verify)):
        parser.error("Pass --dry-run, --write, or --verify")

    if args.dry_run:
        print(f"[DRY-RUN] Product: {PRODUCT_NAME} (${PRICE_USD} one-time | {GUMROAD_URL})")
        print(f"[DRY-RUN] Canonical: {CANONICAL}")
        print(f"[DRY-RUN] Guide: {GUIDE_CANONICAL}")
        print(
            f"[DRY-RUN] Would render {len(PIN_SPECS)} 2:3 pins "
            f"({PNG_SIZE[0]}x{PNG_SIZE[1]} PNG + {WEBP_SIZE[0]}x{WEBP_SIZE[1]} WebP)"
        )
        print(f"[DRY-RUN] Would write pinterest-catalog.csv, catalog.xml, pinterest-catalog.json, and {MD_TWIN}")
        return

    if args.write:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        GUIDE_DIR.mkdir(parents=True, exist_ok=True)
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
        print(
            "VERIFY OK: Product + Article Rich Pins, 3 distinct 2:3 PNG/WebP mockups, "
            "CSV/XML/JSON feeds, and MD twin all valid."
        )


if __name__ == "__main__":
    main()
