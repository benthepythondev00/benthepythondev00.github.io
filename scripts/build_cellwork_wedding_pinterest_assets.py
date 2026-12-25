#!/usr/bin/env python3
"""Build Listingrail SSR buyer page, setup guide, 2:3 Pinterest visual catalog
mockups, Markdown twin, ungated wedding budget starter workbook copy, and
Pinterest Catalog feeds (CSV, RSS/XML, JSON) for the Cellwork Wedding Budget &
Planning Suite ($39 one-time, Gumroad /l/cellwork-wedding-suite).

Generates under packs/cellwork-wedding-suite/:
  - index.html                                    (Owned-domain Product Rich Pin SSR page)
  - guide/index.html                              (Owned-domain Article Rich Pin setup guide)
  - cellwork-wedding-budget.xlsx                  (Ungated Excel/Google Sheets starter copy)
  - pinterest-catalog.csv                         (Pinterest Visual Catalog CSV feed)
  - catalog.xml                                   (Pinterest RSS 2.0 / Merchant XML feed)
  - pinterest-catalog.json                        (Structured manifest + SHA256 + dHashes)
  - pin-wedding-budget-ledger-2x3.png/.webp       (1400x2100 HiDPI PNG + 1000x1500 WebP)
  - pin-14-tab-wedding-setup-guide-2x3.png/.webp
  - pin-wedding-suite-vs-apps-2x3.png/.webp
And Markdown twin:
  - packs/cellwork-wedding-suite.md

Usage:
  python3 scripts/build_cellwork_wedding_pinterest_assets.py --dry-run
  python3 scripts/build_cellwork_wedding_pinterest_assets.py --write
  python3 scripts/build_cellwork_wedding_pinterest_assets.py --verify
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
SLUG = "cellwork-wedding-suite"
OUT_DIR = ROOT / "packs" / SLUG
GUIDE_DIR = OUT_DIR / "guide"
MD_TWIN = ROOT / "packs" / f"{SLUG}.md"
STARTER_FILENAME = "cellwork-wedding-budget.xlsx"
STARTER_SOURCE = ROOT / "spreadsheets" / "wedding-budget-spreadsheet" / STARTER_FILENAME

SITE_ORIGIN = "https://listingrail.com"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUIDE_CANONICAL = f"{CANONICAL}guide/"
MD_URL = f"{SITE_ORIGIN}/packs/{SLUG}.md"
STARTER_URL = f"{CANONICAL}{STARTER_FILENAME}"
OWNED_STARTER_GUIDE_URL = f"{SITE_ORIGIN}/spreadsheets/wedding-budget-spreadsheet/"
GUMROAD_STOREFRONT = "https://benthepythondev.gumroad.com/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-wedding-suite"
BUNDLE_GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cellwork-all-three-suite"
GUMROAD_PRODUCT_ID = "gumroad:65w8VoIqle6-zyDntX0gGA=="
GUMROAD_SKU = "cellwork-wedding-suite"
GTM_ID = "GTM-PQG7BMFT"
TODAY = "2026-12-25"
PUBLISHED_ISO = "2026-12-25T00:00:00Z"

PRODUCT_NAME = "Cellwork Wedding Budget & Planning Suite (Excel + Google Sheets + PDF)"
SHORT_NAME = "Cellwork Wedding Budget & Planning Suite"
PRICE_USD = 39
PRICE_STR = "39.00"
BUNDLE_PRICE_USD = 79
SEPARATE_PRICE_USD = 97
BUNDLE_SAVING_USD = 18
ZIP_SIZE = "245 KB (250,853 bytes)"
TABS_COUNT = 14
FORMULAS_COUNT = 225
PDF_PAGES = 100
GUARANTEE_DAYS = 60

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
    "debt-pin-cascade": "9aa0b427a38c8ca2",
    "debt-pin-guide": "373f5f5d4f3f7761",
    "debt-pin-benchmark": "a6e08390d8da198a",
}

TABS_ENGLISH: list[tuple[str, str]] = [
    ("01_Dashboard", "Executive budget summary, guest count KPIs, contingency reserve, and payment readiness"),
    ("02_Budget_Master", "Estimated vs actual costs across categories with automatic variance and per-guest math"),
    ("03_Guest_List", "Household RSVPs, plus-ones, meal selections, dietary notes, and invitation status"),
    ("04_Seating_Chart", "Table assignments linked to confirmed guest counts and reception room capacity"),
    ("05_Vendor_Bids", "Side-by-side quote comparison across venues, catering, photo, florals, and music"),
    ("06_Payment_Schedule", "Deposit amounts, balance due dates, paid checkboxes, and upcoming cash-out calendar"),
    ("07_Venue_Scorecard", "Weighted scoring matrix for venue visits covering capacity, catering rules, and fees"),
    ("08_Timeline_12Mo", "Month-by-month 12-month planning checklist from engagement through wedding week"),
    ("09_DayOf_RunSheet", "Minute-by-minute wedding day schedule with vendor arrival times and contact numbers"),
    ("10_Ceremony_Reception", "Processional order, readings, music cues, speeches, and reception transitions"),
    ("11_Photo_ShotList", "Family groupings, couple portraits, ceremony moments, and reception must-have shots"),
    ("12_Gift_Registry", "Gift log, giver addresses, and thank-you card tracking status"),
    ("13_Emergency_Kit", "Day-of backup kit checklist for attire, stationery, tech, and venue contingencies"),
    ("14_Import_Guide", "Step-by-step Excel and Google Sheets setup notes with formula conventions"),
]

# Verified baseline categories matching covers/cellwork-wedding-suite.png ($25,000 total, 120 guests, 10% reserve = $2,500)
BUDGET_CATEGORIES: list[dict[str, Any]] = [
    {"category": "Venue & Catering", "share": 45.0, "amount": 10125, "status": "Deposit Paid"},
    {"category": "Photography & Video", "share": 12.1, "amount": 2723, "status": "Contract Signed"},
    {"category": "Florals & Decor", "share": 9.9, "amount": 2228, "status": "2 Bids Open"},
    {"category": "Attire & Beauty", "share": 8.3, "amount": 1856, "status": "Scheduled"},
    {"category": "Music & Entertainment", "share": 8.3, "amount": 1856, "status": "Quote Locked"},
    {"category": "Print, Ceremony & Misc", "share": 16.4, "amount": 3712, "status": "On Track"},
]

FOURTEEN_TABS_SPEC = "\n".join(
    [
        "Cellwork Wedding Budget & Planning Suite (14 Linked Tabs, English & German)",
        "---------------------------------------------------------------------------",
        *[f"{name:<22}: {desc}" for name, desc in TABS_ENGLISH],
    ]
)

FORMULA_AUDIT_SPEC = """Cellwork Wedding Suite Verified Formula Architecture (225 Formulas per Edition)
-------------------------------------------------------------------------------
Archive verified  : cellwork-wedding-suite.zip (250,853 bytes, 40 entries, 38/38 manifest pass)
Formula count     : 225 live formulas in English workbook + 225 live formulas in German workbook
Error cells       : 0 (#REF!, #DIV/0!, #VALUE!, #NAME?, #N/A verified clean)
Macros / VBA      : 0 (standard .xlsx files, zero macro warnings)
External links    : 0 (100% offline local calculation)
Universal funcs   : IFERROR, SUMIF, SUM, COUNTA, COUNTIF, MAX, IF, MIN, ROUND

Key Forecast Pattern (also live in the free ungated starter .xlsx):
  Food_Estimate  = Guest_Count * Catering_Per_Guest
  Line_Forecast  = IF(ISNUMBER(Actual), Actual, Estimate)
  Line_Variance  = Line_Forecast - Estimate
  Contingency    = ROUND(Total_Budget * Reserve_Pct, 2)
  Cost_Per_Guest = IFERROR(ROUND(Total_Forecast / Guest_Count, 2), 0)"""

PDF_BINDER_SPEC = """100-Page Printable A4 Wedding Planning Binder (2 PDFs: English + German)
------------------------------------------------------------------------
Page size         : A4 (595.28 x 841.89 pts), print-ready layout, 0 bloated raster embeds
Section 1 (p.1-18): Vision, 12-month countdown milestones, and master budget worksheets
Section 2 (p.19-42): Venue scorecard sheets, vendor bid comparison tables, and payment logs
Section 3 (p.43-66): Guest list ledgers, RSVP tallies, meal counts, and seating floor worksheets
Section 4 (p.67-86): Ceremony order, reception run sheet, photo shot lists, and music cues
Section 5 (p.87-100): Gift registry tracker, thank-you card log, emergency kit, and venue notes

Delivered in one ZIP with both English and German editions included.
Page 1 states: One-Time Purchase - Personal & Single-Business Use, Zero Subscription."""

STARTER_SPEC = """Free Ungated Wedding Budget Starter Workbook (Direct Download on This Page)
---------------------------------------------------------------------------
Filename : cellwork-wedding-budget.xlsx (8.1 KB OOXML .xlsx, zero macros)
Preloaded:
  Total budget limit : $15,000
  Guest count        : 80 guests at $85/guest food & drink ($6,800)
  Fixed estimates    : $8,000 across 8 fixed categories ($4,400 actual venue entered)
  Forecast total     : $15,000 ($0 remaining at 80 guests; +10 guests = -$850 over budget)

Open directly in Microsoft Excel, or upload to Google Sheets via:
File -> Import -> Upload -> Create new spreadsheet. No email wall, no account required."""

COMPETITOR_ROWS: list[dict[str, str]] = [
    {
        "name": "Cellwork Wedding Budget & Planning Suite",
        "price": "$39 once",
        "formats": "Excel (.xlsx), Google Sheets, 100-page A4 PDF (EN + DE)",
        "scope": "14 linked tabs, 225 formulas, RSVPs, seating, vendor bids, payments, 12-month timeline",
        "tradeoff": "Manual entry (no bank feeds); personal & single-business license (no template resale)",
        "highlight": "yes",
    },
    {
        "name": "Cellwork Complete 3-Suite Collection",
        "price": "$79 once (saves $18 vs $97 solo)",
        "formats": "Excel (.xlsx), Google Sheets, 300 A4 PDF pages (EN + DE)",
        "scope": "Wedding Suite (14 tabs) + Trade Bookkeeping (11 tabs) + Debt Snowball (12 tabs)",
        "tradeoff": "Best value if you also want household debt payoff or trade job costing",
        "highlight": "yes",
    },
    {
        "name": "Vertex42 Wedding Planner Template",
        "price": "$9.95 personal / $97 professional",
        "formats": "Excel 2010+ and Google Sheets; free printable checklist PDF",
        "scope": "Budget, vendor quotes, guest lists, checklists, and schedules",
        "tradeoff": "Lower personal price; $97 for professional use; no 100-page printable binder or German edition",
        "highlight": "no",
    },
    {
        "name": "The Knot & Zola Wedding Apps",
        "price": "Free (ad & registry monetized)",
        "formats": "Cloud web & mobile apps only (no editable .xlsx workbook)",
        "scope": "Wedding website, gift registry, vendor marketplace, basic app budget tracker",
        "tradeoff": "Great for registries; public App Store reviews cite cluttered UI and inaccurate budget tabs",
        "highlight": "no",
    },
    {
        "name": "Tiller Money",
        "price": "$99/year ($297 over 3 years)",
        "formats": "Google Sheets & Excel with automated bank feeds",
        "scope": "General household expense tracking and bank transaction sync",
        "tradeoff": "Strong automated bank sync; recurring annual fee, not wedding-specific, no seating or PDF binder",
        "highlight": "no",
    },
    {
        "name": "Notion & Canva Wedding Templates",
        "price": "Free to $39.99 once",
        "formats": "Notion workspaces or Canva design boards",
        "scope": "Moodboards, visual timelines, checklists, basic Notion tables",
        "tradeoff": "Visual styling strength; requires Notion/Canva accounts instead of offline Excel/Sheets formulas",
        "highlight": "no",
    },
]

FAQS: list[tuple[str, str]] = [
    (
        "What is included in the $39 Cellwork Wedding Budget & Planning Suite?",
        "One 250,853-byte ZIP archive containing both English and German editions: the 14-tab Microsoft Excel (.xlsx) workbook with 225 verified live formulas, the matching Google Sheets import file, 28 reference CSVs, a Google Sheets import guide, and two 100-page printable A4 planning binder PDFs.",
    ),
    (
        "Does it work in both Microsoft Excel and Google Sheets without macros?",
        "Yes. Every formula uses nine universal spreadsheet functions (IFERROR, SUMIF, SUM, COUNTA, COUNTIF, MAX, IF, MIN, ROUND) with zero VBA macros and zero external links. In Google Sheets, choose File -> Import -> Upload -> Create new spreadsheet to keep every formula intact.",
    ),
    (
        "Can I test the budget formulas before buying the full suite?",
        "Yes. Download the free ungated cellwork-wedding-budget.xlsx starter directly from this page with no email required, or test numbers live in the interactive guest-count forecaster above. The starter covers 9 categories and per-guest catering math; the $39 suite expands to 14 linked tabs and the 100-page A4 PDF.",
    ),
    (
        "What are the buyer license terms for the Cellwork Wedding Suite?",
        "Your $39 one-time payment grants a non-exclusive personal and single-business license with zero subscription fees. You may use the workbooks and printable PDFs for your own wedding or inside a single independent wedding-planning practice. Reselling, redistributing, or republishing the template files is not permitted.",
    ),
    (
        "How does the 60-day money-back guarantee work?",
        "Every purchase through Gumroad is backed by a 60-day money-back guarantee. If the workbooks or printable PDFs do not open or work as described in Excel, Google Sheets, or print, request a refund within 60 days for a full refund.",
    ),
    (
        "Should I buy the Wedding Suite for $39 or the Complete 3-Suite Collection for $79?",
        "Buy the standalone Wedding Suite at $39 once if you only need wedding budgeting, guest/RSVP tracking, seating, and vendor schedules. Choose the $79 Complete 3-Suite Collection if you also want the Trade Bookkeeping Suite ($29) and Debt Snowball & Family Finance Suite ($29), saving $18 versus buying all three separately ($97).",
    ),
]

PIN_SPECS: list[dict[str, Any]] = [
    {
        "id": "cellwork-wedding-pin-01-budget-ledger",
        "stem": "pin-wedding-budget-ledger-2x3",
        "richPinType": "product",
        "title": "Wedding Budget & Planning Suite (Excel + Google Sheets + 100-Page PDF, $39 Once)",
        "pinTitle": "Wedding Budget & Planning Spreadsheet Suite: 14 Tabs + 100-Page A4 PDF ($39)",
        "description": (
            "Plan your wedding budget, guest list, seating chart, vendor bids, and payment due dates in "
            "14 linked Excel & Google Sheets tabs with 225 verified formulas plus a 100-page printable A4 "
            "binder PDF in English and German. One-time $39 purchase, zero subscriptions, 60-day guarantee. "
            "Includes a free ungated Excel budget starter download."
        ),
        "alt": (
            "Vertical 2:3 editorial wedding budget ledger showing a $25,000 wedding plan for 120 guests "
            "with a 10 percent contingency reserve ($2,500), $22,500 allocatable across 6 categories, "
            "$208.33 per guest, 14 linked Excel and Google Sheets tabs, 225 formulas, and 100-page A4 PDF."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin&utm_campaign={SLUG}&utm_content=pin_01_wedding_budget_ledger",
    },
    {
        "id": "cellwork-wedding-pin-02-setup-guide",
        "stem": "pin-14-tab-wedding-setup-guide-2x3",
        "richPinType": "article",
        "title": "How to Set Up a 14-Tab Wedding Budget & Seating Spreadsheet in 15 Minutes",
        "pinTitle": "4-Step Wedding Budget, RSVP & Vendor Payment Spreadsheet Setup Guide",
        "description": (
            "Step-by-step setup guide for organizing a wedding budget in Microsoft Excel or Google Sheets "
            "without ad-heavy cloud apps: lock your guest count and 10 percent reserve, link RSVPs to table "
            "seating, track vendor deposits by due date, and print the 100-page A4 binder in English or German."
        ),
        "alt": (
            "Vertical 2:3 botanical sage wedding setup blueprint outlining four steps to configure a 14-tab "
            "wedding spreadsheet in Excel or Google Sheets: set budget and 10 percent reserve, link RSVPs "
            "and seating, compare vendor bids and deposit due dates, and print the 100-page A4 binder."
        ),
        "link": f"{GUIDE_CANONICAL}?utm_source=pinterest&utm_medium=rich_pin&utm_campaign={SLUG}&utm_content=pin_02_wedding_setup_guide",
    },
    {
        "id": "cellwork-wedding-pin-03-vs-apps",
        "stem": "pin-wedding-suite-vs-apps-2x3",
        "richPinType": "product",
        "title": "$39 One-Time Wedding Spreadsheet Suite vs Free Wedding Apps, Vertex42 & Tiller",
        "pinTitle": "Wedding Budget Spreadsheet Comparison: Cellwork ($39) vs Vertex42, Apps & Tiller",
        "description": (
            "Verified Dec 2026 comparison: Cellwork Wedding Budget & Planning Suite ($39 once for 14 linked "
            "Excel/Sheets tabs, 225 formulas, and 100-page A4 PDF in English & German, 60-day guarantee) "
            "vs Vertex42 ($9.95 personal / $97 pro, no binder/German), Tiller ($99/yr), and cloud-locked apps."
        ),
        "alt": (
            "Vertical 2:3 comparison chart contrasting Cellwork Wedding Suite ($39 one-time, 14 Excel and "
            "Google Sheets tabs, 100-page A4 PDF in English and German) against Vertex42 ($9.95 personal "
            "or $97 professional), Tiller ($297 over 3 years), and ad-supported free wedding apps."
        ),
        "link": f"{CANONICAL}?utm_source=pinterest&utm_medium=rich_pin&utm_campaign={SLUG}&utm_content=pin_03_wedding_vs_apps#compare",
    },
]


def dhash(image_path: Path, hash_size: int = 8) -> str:
    with Image.open(image_path) as im:
        gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        pixels = list(gray.getdata())
    bits = []
    for row in range(hash_size):
        offset = row * (hash_size + 1)
        for col in range(hash_size):
            bits.append(1 if pixels[offset + col] < pixels[offset + col + 1] else 0)
    val = 0
    for b in bits:
        val = (val << 1) | b
    return f"{val:016x}"


def hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinterest_save_url(pin: dict[str, Any]) -> str:
    params = urllib.parse.urlencode(
        {
            "url": pin["link"],
            "media": f"{CANONICAL}{pin['stem']}.png",
            "description": f"{pin['pinTitle']} | {pin['description']}",
        }
    )
    return f"https://www.pinterest.com/pin/create/button/?{params}"


def _pin_1_html() -> str:
    rows_html = "\n".join(
        f"""        <tr>
          <td class="cat">{html.escape(r['category'])}</td>
          <td class="num">{r['share']:.1f}%</td>
          <td class="num amt">${r['amount']:,}</td>
          <td class="st">{html.escape(r['status'])}</td>
        </tr>"""
        for r in BUDGET_CATEGORIES
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=DM+Sans:wght@400;500;600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; background: #F7F5F2; color: #18181B;
    font-family: 'DM Sans', system-ui, sans-serif; font-variant-numeric: tabular-nums;
    display: flex; flex-direction: column;
  }}
  .top-bar {{
    background: #7C2634; color: #FFFFFF; padding: 54px 72px 58px;
    border-bottom: 8px solid #18181B;
  }}
  .brand {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 32px; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 22px; color: #F5DCE0; }}
  h1 {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 82px; line-height: 1.02; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 24px; }}
  .sub {{ font-size: 34px; line-height: 1.38; color: #F7ECEE; max-width: 1120px; }}
  .body {{ padding: 54px 72px; flex: 1; display: flex; flex-direction: column; gap: 40px; }}
  .kpi-strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }}
  .kpi {{ background: #FFFFFF; border: 4px solid #18181B; padding: 28px 30px; }}
  .kpi-val {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 60px; font-weight: 800; color: #7C2634; line-height: 1.05; }}
  .kpi-lbl {{ font-size: 24px; color: #52525B; margin-top: 8px; font-weight: 600; }}
  .sheet {{ background: #FFFFFF; border: 4px solid #18181B; }}
  .sheet-head {{
    background: #18181B; color: #FFFFFF; padding: 22px 30px;
    display: flex; justify-content: space-between; font-size: 24px; font-weight: 700;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 27px; }}
  th, td {{ padding: 22px 30px; border-bottom: 2px solid #E4E0D8; text-align: left; }}
  th {{ background: #EDEAE4; font-size: 22px; color: #3F3F46; font-weight: 700; }}
  .num {{ text-align: right; }}
  .amt {{ font-weight: 700; color: #18181B; }}
  .st {{ color: #2F5D50; font-weight: 700; }}
  .reserve-row {{ background: #F5ECEE; font-weight: 700; }}
  .reserve-row td {{ color: #7C2634; border-bottom: none; }}
  .specs {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
    background: #EDEAE4; border: 4px solid #18181B; padding: 30px 36px; font-size: 26px; line-height: 1.45;
  }}
  .specs strong {{ color: #18181B; }}
  .foot {{
    background: #18181B; color: #FFFFFF; padding: 36px 72px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .price {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 52px; font-weight: 800; }}
  .url {{ font-size: 28px; color: #F5DCE0; font-weight: 600; }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand">Cellwork Wedding Suite</div>
    <h1>14-Tab Wedding Budget &amp; Planning Ledger</h1>
    <p class="sub">Microsoft Excel (.xlsx) + Google Sheets + 100-Page A4 Printable Binder PDF in English &amp; German.</p>
  </div>
  <div class="body">
    <div class="kpi-strip">
      <div class="kpi"><div class="kpi-val">$25,000</div><div class="kpi-lbl">Sample Budget (120 Guests)</div></div>
      <div class="kpi"><div class="kpi-val">$208.33</div><div class="kpi-lbl">Per-Guest Cost Breakdown</div></div>
      <div class="kpi"><div class="kpi-val">225</div><div class="kpi-lbl">Live Formulas (0 Macros)</div></div>
    </div>
    <div class="sheet">
      <div class="sheet-head"><span>02_Budget_Master.xlsx</span><span>10% Contingency Reserve Included</span></div>
      <table>
        <thead><tr><th>Category</th><th class="num">Share</th><th class="num">Allocated</th><th>Status</th></tr></thead>
        <tbody>
{rows_html}
        <tr class="reserve-row"><td>10% Contingency Reserve</td><td class="num">10.0%</td><td class="num">$2,500</td><td>Protected Buffer</td></tr>
        </tbody>
      </table>
    </div>
    <div class="specs">
      <div><strong>14 Linked Tabs:</strong> Dashboard, Budget, RSVPs, Seating Chart, Vendor Bids, Payment Schedule, 12-Mo Timeline, Day-Of Run Sheet.</div>
      <div><strong>Zero Subscriptions:</strong> Own your files offline in Excel &amp; Google Sheets. Backed by a 60-day money-back guarantee.</div>
    </div>
  </div>
  <div class="foot">
    <div class="price">$39 One-Time | Free .xlsx Starter</div>
    <div class="url">listingrail.com/packs/cellwork-wedding-suite</div>
  </div>
</body>
</html>"""


def _pin_2_html() -> str:
    steps = [
        ("1", "Lock budget, guests & 10% reserve", "Enter your total limit, guest count, and catering rate per person in 01_Dashboard and 02_Budget_Master. Every category total and per-guest cost updates automatically."),
        ("2", "Connect RSVPs to your seating chart", "Track household invitations, meal choices, and dietary notes in 03_Guest_List, then assign confirmed tables in 04_Seating_Chart."),
        ("3", "Compare vendor bids & deposit dates", "Score venues in 07_Venue_Scorecard, compare quotes side by side in 05_Vendor_Bids, and schedule every deposit due date in 06_Payment_Schedule."),
        ("4", "Print the 100-page A4 binder (EN + DE)", "Bring printed day-of run sheets, photo shot lists, and emergency kit checklists to venue walk-throughs without relying on Wi-Fi."),
    ]
    steps_html = "\n".join(
        f"""    <div class="step">
      <div class="num">{n}</div>
      <div>
        <h2>{html.escape(t)}</h2>
        <p>{html.escape(d)}</p>
      </div>
    </div>"""
        for n, t, d in steps
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=DM+Sans:wght@400;500;600;700&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1400px; height: 2100px; background: #1F3D36; color: #F7F5F2;
    font-family: 'DM Sans', system-ui, sans-serif;
    display: flex; flex-direction: column;
  }}
  .head {{ padding: 68px 76px 48px; border-bottom: 4px solid #3D6B60; }}
  .brand {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; font-weight: 800; color: #BFE3D8; margin-bottom: 20px; }}
  h1 {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 80px; line-height: 1.04; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 22px; }}
  .lede {{ font-size: 32px; line-height: 1.4; color: #DCEBE6; max-width: 1120px; }}
  .steps {{ padding: 52px 76px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 28px; }}
  .step {{
    background: #F7F5F2; color: #18181B; border: 4px solid #18181B;
    padding: 36px 40px; display: grid; grid-template-columns: 96px 1fr; gap: 32px; align-items: start;
  }}
  .num {{
    width: 84px; height: 84px; background: #7C2634; color: #FFFFFF;
    font-family: 'Bricolage Grotesque', sans-serif; font-size: 46px; font-weight: 800;
    display: flex; align-items: center; justify-content: center;
  }}
  .step h2 {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 40px; line-height: 1.12; margin-bottom: 12px; color: #18181B; }}
  .step p {{ font-size: 27px; line-height: 1.44; color: #3F3F46; }}
  .foot {{
    background: #122621; color: #FFFFFF; padding: 38px 76px;
    display: flex; justify-content: space-between; align-items: center; border-top: 4px solid #3D6B60;
  }}
  .cta {{ font-family: 'Bricolage Grotesque', sans-serif; font-size: 40px; font-weight: 800; color: #F7F5F2; }}
  .url {{ font-size: 26px; color: #BFE3D8; font-weight: 600; }}
</style>
</head>
<body>
  <div class="head">
    <div class="brand">Cellwork Setup Guide</div>
    <h1>Set Up Your Wedding Spreadsheet in 15 Minutes</h1>
    <p class="lede">Works offline in Microsoft Excel and via Google Sheets Import. Zero macros, zero bank logins, English &amp; German included.</p>
  </div>
  <div class="steps">
{steps_html}
  </div>
  <div class="foot">
    <div class="cta">Free .xlsx Starter + Full $39 Suite</div>
    <div class="url">listingrail.com/packs/cellwork-wedding-suite/guide/</div>
  </div>
</body>
</html>"""


def _pin_3_html() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=DM+Sans:wght@400;500;600;700&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1400px; height: 2100px; background: #18181B; color: #F7F5F2;
    font-family: 'DM Sans', system-ui, sans-serif; font-variant-numeric: tabular-nums;
    display: flex; flex-direction: column;
  }
  .head { padding: 66px 76px 46px; border-bottom: 4px solid #3F3F46; }
  .brand { font-family: 'Bricolage Grotesque', sans-serif; font-size: 30px; font-weight: 800; color: #E9A1AA; margin-bottom: 20px; }
  h1 { font-family: 'Bricolage Grotesque', sans-serif; font-size: 80px; line-height: 1.03; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 22px; }
  .lede { font-size: 32px; line-height: 1.4; color: #D4D4D8; max-width: 1120px; }
  .cards { padding: 52px 76px; flex: 1; display: flex; flex-direction: column; gap: 30px; justify-content: center; }
  .row {
    background: #27272A; border: 3px solid #52525B; padding: 34px 40px;
    display: grid; grid-template-columns: 1.15fr 0.55fr 1.15fr; gap: 28px; align-items: center;
  }
  .row.win { background: #F7F5F2; color: #18181B; border: 5px solid #7C2634; }
  .name { font-family: 'Bricolage Grotesque', sans-serif; font-size: 38px; font-weight: 800; line-height: 1.15; }
  .cost { font-family: 'Bricolage Grotesque', sans-serif; font-size: 44px; font-weight: 800; color: #E9A1AA; text-align: right; }
  .row.win .cost { color: #7C2634; }
  .note { font-size: 25px; line-height: 1.4; color: #D4D4D8; }
  .row.win .note { color: #3F3F46; font-weight: 500; }
  .bundle-bar {
    margin: 0 76px 44px; background: #7C2634; color: #FFFFFF; padding: 32px 42px;
    display: flex; justify-content: space-between; align-items: center;
  }
  .bundle-bar strong { font-family: 'Bricolage Grotesque', sans-serif; font-size: 38px; }
  .bundle-bar span { font-size: 28px; color: #F5DCE0; }
  .foot {
    background: #09090B; padding: 34px 76px;
    display: flex; justify-content: space-between; align-items: center; border-top: 3px solid #3F3F46;
  }
  .foot-l { font-size: 28px; font-weight: 700; color: #F7F5F2; }
  .foot-r { font-size: 26px; color: #E9A1AA; font-weight: 600; }
</style>
</head>
<body>
  <div class="head">
    <div class="brand">Honest Comparison (Dec 2026)</div>
    <h1>Own Your Wedding Spreadsheet Forever</h1>
    <p class="lede">How Cellwork Wedding Suite ($39 once) compares with Vertex42, Tiller, and ad-supported wedding apps.</p>
  </div>
  <div class="cards">
    <div class="row win">
      <div class="name">Cellwork Wedding Suite</div>
      <div class="cost">$39 once</div>
      <div class="note">14 Excel + Google Sheets tabs, 225 formulas, 100-page A4 PDF (EN + DE), 60-day guarantee.</div>
    </div>
    <div class="row">
      <div class="name">Vertex42 Wedding Planner</div>
      <div class="cost">$9.95 / $97</div>
      <div class="note">Lower personal price ($9.95); $97 for professional use; no 100-page A4 binder or German edition.</div>
    </div>
    <div class="row">
      <div class="name">The Knot &amp; Zola Apps</div>
      <div class="cost">Free (Ads)</div>
      <div class="note">Good registries, but cloud-locked; App Store reviews cite cluttered UI &amp; inaccurate budget math.</div>
    </div>
    <div class="row">
      <div class="name">Tiller Money</div>
      <div class="cost">$99/yr</div>
      <div class="note">$297 over 3 years for bank-feed sync; not wedding-specific and no seating or printable binder.</div>
    </div>
  </div>
  <div class="bundle-bar">
    <strong>Need Debt + Trade Suites too? $79 All-Three Bundle</strong>
    <span>Saves $18 vs $97 separately</span>
  </div>
  <div class="foot">
    <div class="foot-l">60-Day Money-Back Guarantee | Personal &amp; Single-Business License</div>
    <div class="foot-r">listingrail.com/packs/cellwork-wedding-suite</div>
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

    with tempfile.TemporaryDirectory(prefix="cellwork-wedding-pins-") as td:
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
    hero_pin = PIN_SPECS[0]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "name": PRODUCT_NAME,
                "description": hero_pin["description"],
                "image": [
                    f"{CANONICAL}{PIN_SPECS[0]['stem']}.png",
                    f"{CANONICAL}{PIN_SPECS[1]['stem']}.png",
                    f"{CANONICAL}{PIN_SPECS[2]['stem']}.png",
                ],
                "sku": GUMROAD_SKU,
                "category": "Spreadsheets & Wedding Planning Templates",
                "brand": {"@type": "Brand", "name": "Cellwork"},
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": PRICE_STR,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "name": "Cellwork", "url": GUMROAD_STOREFRONT},
                },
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
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Digital Packs & Suites", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": SHORT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "ImageObject",
                "name": hero_pin["pinTitle"],
                "description": hero_pin["alt"],
                "contentUrl": f"{CANONICAL}{hero_pin['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=True)


def build_article_jsonld() -> str:
    guide_pin = PIN_SPECS[1]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": guide_pin["title"],
                "description": guide_pin["description"],
                "image": f"{CANONICAL}{guide_pin['stem']}.png",
                "author": {"@type": "Person", "name": "Ben (benthepythondev)", "url": GUMROAD_STOREFRONT},
                "publisher": {"@type": "Organization", "name": "Listingrail", "url": SITE_ORIGIN},
                "datePublished": PUBLISHED_ISO,
                "dateModified": PUBLISHED_ISO,
                "mainEntityOfPage": GUIDE_CANONICAL,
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
                "name": guide_pin["pinTitle"],
                "description": guide_pin["alt"],
                "contentUrl": f"{CANONICAL}{guide_pin['stem']}.png",
                "width": PNG_SIZE[0],
                "height": PNG_SIZE[1],
                "encodingFormat": "image/png",
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=True)


def render_product_page() -> str:
    hero_pin = PIN_SPECS[0]
    comp_rows_html = "\n".join(
        f"""            <tr class="{'is-highlight' if r['highlight'] == 'yes' else ''}">
              <th scope="row">{html.escape(r['name'])}</th>
              <td class="num-col">{html.escape(r['price'])}</td>
              <td>{html.escape(r['formats'])}</td>
              <td>{html.escape(r['scope'])}</td>
              <td>{html.escape(r['tradeoff'])}</td>
            </tr>"""
        for r in COMPETITOR_ROWS
    )
    faq_html = "\n".join(
        f"""        <div class="faq-item">
          <h3>{html.escape(q)}</h3>
          <p>{html.escape(a)}</p>
        </div>"""
        for q, a in FAQS
    )
    pin_cards_html = "\n".join(
        f"""        <figure class="pin-card">
          <a href="{html.escape(p['link'])}">
            <picture>
              <source srcset="{html.escape(p['stem'])}.webp" type="image/webp">
              <img src="{html.escape(p['stem'])}.png" alt="{html.escape(p['alt'])}" width="1000" height="1500" loading="lazy">
            </picture>
          </a>
          <figcaption>
            <h3>{html.escape(p['pinTitle'])}</h3>
            <p>{html.escape(p['description'])}</p>
            <div class="pin-actions">
              <a class="btn-secondary" href="{html.escape(pinterest_save_url(p))}" target="_blank" rel="noopener">Save on Pinterest</a>
              <a class="pin-link" href="{html.escape(p['stem'])}.png">Full 1400x2100 PNG</a>
            </div>
          </figcaption>
        </figure>"""
        for p in PIN_SPECS
    )
    initial_rows_html = "\n".join(
        f"""                <tr>
                  <td>{html.escape(r['category'])}</td>
                  <td class="num-col">{r['share']:.1f}%</td>
                  <td class="num-col" data-cat-amt="{r['share']}">${r['amount']:,}</td>
                  <td class="status-cell">{html.escape(r['status'])}</td>
                </tr>"""
        for r in BUDGET_CATEGORIES
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cellwork Wedding Budget &amp; Planning Suite ($39 Once) | Excel, Sheets &amp; PDF</title>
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
  <meta property="og:image" content="{CANONICAL}{hero_pin['stem']}.png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(hero_pin['alt'])}">
  <meta property="product:price:amount" content="{PRICE_STR}">
  <meta property="product:price:currency" content="USD">
  <meta property="og:availability" content="instock">
  <meta property="product:availability" content="instock">
  <meta property="product:condition" content="new">
  <meta property="product:brand" content="Cellwork">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(hero_pin['pinTitle'])}">
  <meta name="twitter:description" content="{html.escape(hero_pin['description'])}">
  <meta name="twitter:image" content="{CANONICAL}{hero_pin['stem']}.png">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    :root {{
      --ground: #F7F5F2;
      --surface: #FFFFFF;
      --surface-alt: #EDEAE4;
      --ink: #18181B;
      --ink-muted: #52525B;
      --rule: #18181B;
      --rule-soft: #D6D1C8;
      --accent: #7C2634;
      --accent-hover: #5E1A25;
      --positive: #2F5D50;
      --positive-soft: #E5F0EC;
      --code-bg: #181517;
      --code-ink: #F4F1EC;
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
      font-family: var(--font-display); font-weight: 800; font-size: 1.18rem;
      color: var(--ink); text-decoration: none;
    }}
    .brand-mark {{
      width: 22px; height: 22px; display: grid; grid-template-columns: 1fr 1fr; gap: 3px;
    }}
    .brand-mark span {{ background: var(--accent); display: block; }}
    .brand-mark span.sage {{ background: var(--positive); }}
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

    .hero-band {{
      padding: 44px 0 52px;
      border-bottom: 2px solid var(--rule);
      background: var(--ground);
    }}
    .hero-split {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1.06fr);
      gap: 36px;
      align-items: start;
    }}
    .hero-split > *, .two-col-band > *, .pin-grid > *, .faq-grid > *, .license-grid > * {{
      min-width: 0; max-width: 100%;
    }}
    .hero-copy h1 {{
      font-size: clamp(2.1rem, 1.4rem + 2.4vw, 3.35rem);
      line-height: 1.03;
      color: var(--ink);
      margin-bottom: 18px;
    }}
    .hero-lede {{
      font-size: 1.08rem; line-height: 1.56; color: var(--ink-muted);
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

    .ledger-preview {{
      background: var(--surface); border: 2px solid var(--rule);
      overflow: hidden;
    }}
    .ledger-chrome {{
      background: var(--accent); color: #FFFFFF; padding: 12px 18px;
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      font-size: 0.86rem; font-weight: 600;
    }}
    .calc-controls {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px; padding: 16px 18px; background: var(--surface-alt);
      border-bottom: 1px solid var(--rule-soft);
    }}
    .calc-controls label {{
      display: flex; flex-direction: column; gap: 5px;
      font-size: 0.82rem; font-weight: 600; color: var(--ink);
    }}
    .calc-controls input {{
      width: 100%; min-height: 40px; padding: 8px 10px;
      background: var(--surface); color: var(--ink);
      border: 1.5px solid var(--rule); font-family: inherit; font-size: 0.96rem; font-weight: 700;
    }}
    .calc-summary {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      border-bottom: 1px solid var(--rule-soft); background: var(--surface);
    }}
    .calc-metric {{ padding: 14px 16px; border-right: 1px solid var(--rule-soft); }}
    .calc-metric:last-child {{ border-right: none; }}
    .calc-metric-val {{
      font-family: var(--font-display); font-size: 1.28rem; font-weight: 800; color: var(--accent);
    }}
    .calc-metric-lbl {{ font-size: 0.8rem; color: var(--ink-muted); margin-top: 2px; }}
    .ledger-table-wrap {{ overflow-x: auto; }}
    .ledger-table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    .ledger-table th, .ledger-table td {{
      padding: 10px 14px; border-bottom: 1px solid var(--rule-soft); text-align: left;
    }}
    .ledger-table th {{ background: var(--ground); font-size: 0.82rem; color: var(--ink-muted); font-weight: 700; }}
    .num-col {{ text-align: right; white-space: nowrap; }}
    .status-cell {{ color: var(--positive); font-weight: 600; white-space: nowrap; }}
    .ledger-foot {{
      padding: 12px 18px; background: var(--positive-soft); color: var(--ink);
      font-size: 0.86rem; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
    }}

    .section-band {{
      padding: 56px 0; border-bottom: 2px solid var(--rule);
    }}
    .section-band.alt {{ background: var(--surface); }}
    .section-band h2 {{
      font-size: clamp(1.65rem, 1.2rem + 1.3vw, 2.35rem);
      line-height: 1.1; margin: 0 0 14px;
    }}
    .section-intro {{
      font-size: 1.02rem; line-height: 1.6; color: var(--ink-muted);
      max-width: 68ch; margin: 0 0 28px;
    }}

    .inspector-box {{
      background: var(--surface); border: 2px solid var(--rule);
    }}
    .inspector-tabs {{
      display: flex; flex-wrap: wrap; border-bottom: 2px solid var(--rule); background: var(--surface-alt);
    }}
    .inspector-tabs button {{
      padding: 13px 18px; background: transparent; border: none; border-right: 1px solid var(--rule-soft);
      font-family: var(--font-display); font-weight: 700; font-size: 0.92rem; color: var(--ink);
      cursor: pointer; min-height: 46px;
    }}
    .inspector-tabs button[aria-selected="true"] {{
      background: var(--ink); color: #FFFFFF;
    }}
    .inspector-panel {{ padding: 20px; }}
    .inspector-panel pre {{
      background: var(--code-bg); color: var(--code-ink);
      padding: 18px; margin: 0; overflow-x: auto;
      font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.55;
    }}
    .panel-bar {{
      display: flex; justify-content: space-between; align-items: center; gap: 12px;
      margin-bottom: 12px; flex-wrap: wrap;
    }}

    .compare-wrap {{ overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }}
    .compare-table {{ width: 100%; border-collapse: collapse; font-size: 0.93rem; }}
    .compare-table th, .compare-table td {{
      padding: 14px 16px; border-bottom: 1px solid var(--rule-soft); text-align: left; vertical-align: top;
    }}
    .compare-table thead th {{ background: var(--ink); color: #FFFFFF; font-family: var(--font-display); }}
    .compare-table tr.is-highlight {{ background: #FBF6F7; }}
    .compare-table tr.is-highlight th {{ color: var(--accent); font-weight: 800; }}

    .license-grid {{
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px;
    }}
    .license-box {{
      background: var(--surface); border: 2px solid var(--rule); padding: 24px;
    }}
    .license-box h3 {{ font-size: 1.25rem; margin: 0 0 10px; }}
    .license-box p, .license-box li {{ font-size: 0.96rem; line-height: 1.58; color: var(--ink-muted); }}
    .license-box ul {{ margin: 12px 0 0; padding-left: 20px; }}
    .license-box li {{ margin-bottom: 6px; }}

    .pin-grid {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px;
    }}
    .pin-card {{
      margin: 0; background: var(--surface); border: 2px solid var(--rule);
      display: flex; flex-direction: column;
    }}
    .pin-card img {{
      display: block; width: 100%; height: auto; aspect-ratio: 2 / 3;
      border-bottom: 2px solid var(--rule);
    }}
    .pin-card figcaption {{
      padding: 18px; display: flex; flex-direction: column; flex: 1; gap: 10px;
    }}
    .pin-card h3 {{ font-size: 1.08rem; line-height: 1.25; margin: 0; }}
    .pin-card p {{ font-size: 0.9rem; line-height: 1.5; color: var(--ink-muted); margin: 0; flex: 1; }}
    .pin-actions {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 6px; }}
    .pin-link {{ font-size: 0.86rem; font-weight: 600; }}

    .faq-grid {{
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px;
    }}
    .faq-item {{
      background: var(--surface); border: 2px solid var(--rule); padding: 22px;
    }}
    .faq-item h3 {{ font-size: 1.1rem; line-height: 1.25; margin: 0 0 10px; }}
    .faq-item p {{ font-size: 0.95rem; line-height: 1.56; color: var(--ink-muted); margin: 0; }}

    .bundle-cta-band {{
      background: var(--ink); color: #FFFFFF; padding: 48px 0;
      border-bottom: 2px solid var(--rule);
    }}
    .bundle-cta-inner {{
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 24px;
    }}
    .bundle-cta-band h2 {{ color: #FFFFFF; margin: 0 0 10px; }}
    .bundle-cta-band p {{ color: #D4D4D8; max-width: 60ch; margin: 0; line-height: 1.55; }}
    .bundle-actions {{ display: flex; flex-wrap: wrap; gap: 12px; }}

    .capture-wrap {{ padding: 40px 0; border-bottom: 2px solid var(--rule); }}
    .site-footer {{
      background: var(--surface); padding: 28px 0; font-size: 0.9rem; color: var(--ink-muted);
    }}
    .footer-links {{ display: flex; flex-wrap: wrap; gap: 12px 22px; margin-bottom: 12px; }}
    .footer-links a {{ color: var(--ink); font-weight: 600; }}

    @media (max-width: 960px) {{
      .hero-split, .pin-grid, .faq-grid, .license-grid {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
      .hero-band {{ padding: 28px 0 36px; }}
      .hero-facts, .calc-controls, .calc-summary {{ grid-template-columns: 1fr; }}
      .calc-metric {{ border-right: none; border-bottom: 1px solid var(--rule-soft); }}
      .calc-metric:last-child {{ border-bottom: none; }}
      .section-band {{ padding: 38px 0; }}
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
        <span class="brand-mark" aria-hidden="true"><span></span><span class="sage"></span><span class="sage"></span><span></span></span>
        <span>Cellwork on Listingrail</span>
      </a>
      <nav class="top-nav" aria-label="Suite navigation">
        <a href="#inspector">14 Tabs &amp; Formulas</a>
        <a href="#compare">Compare Rivals</a>
        <a href="#license">License &amp; Refund</a>
        <a href="guide/">Setup Guide</a>
        <a href="{STARTER_FILENAME}" download>Free .xlsx Starter</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Suite (${PRICE_USD})</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <section class="hero-band">
      <div class="wrap hero-split">
        <div class="hero-copy">
          <h1>Wedding budget and planning suite for Excel, Sheets and print</h1>
          <p class="lede">
            Run your entire wedding in one offline workbook with <strong>14 linked tabs</strong>,
            <strong>225 verified formulas</strong>, and a <strong>100-page A4 printable binder PDF</strong>
            in both English and German. Pay <strong>$39 once</strong> with zero subscriptions and a
            <strong>60-day money-back guarantee</strong>, or test the formulas first with our free starter.
          </p>
          <div class="hero-actions">
            <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Wedding Suite (${PRICE_USD} once)</a>
            <a class="btn-secondary" href="{STARTER_FILENAME}" download>Download Free Budget .xlsx</a>
            <a class="btn-secondary" href="guide/">Read 15-Minute Setup Guide</a>
          </div>
          <div class="hero-facts">
            <div>
              <div class="fact-num">14 tabs / 225</div>
              <div class="fact-label">Linked tabs &amp; live formulas (0 macros)</div>
            </div>
            <div>
              <div class="fact-num">100-page A4</div>
              <div class="fact-label">Printable binder in English &amp; German</div>
            </div>
            <div>
              <div class="fact-num">$39 once</div>
              <div class="fact-label">60-day guarantee, zero recurring fee</div>
            </div>
          </div>
        </div>

        <div class="ledger-preview" data-ui id="forecaster">
          <div class="ledger-chrome">
            <span>Live Wedding Budget Forecaster (02_Budget_Master)</span>
            <span>Interactive Preview</span>
          </div>
          <div class="calc-controls">
            <label>Total Budget ($)
              <input type="number" id="cw-budget" min="3000" max="200000" step="500" value="25000">
            </label>
            <label>Guest Count
              <input type="number" id="cw-guests" min="10" max="500" step="5" value="120">
            </label>
            <label>Reserve (%)
              <input type="number" id="cw-reserve" min="0" max="30" step="1" value="10">
            </label>
          </div>
          <div class="calc-summary">
            <div class="calc-metric">
              <div class="calc-metric-val" id="cw-alloc">$22,500</div>
              <div class="calc-metric-lbl">Allocatable Budget</div>
            </div>
            <div class="calc-metric">
              <div class="calc-metric-val" id="cw-res-amt">$2,500</div>
              <div class="calc-metric-lbl">Contingency Reserve</div>
            </div>
            <div class="calc-metric">
              <div class="calc-metric-val" id="cw-per-guest">$208.33</div>
              <div class="calc-metric-lbl">Total Cost per Guest</div>
            </div>
          </div>
          <div class="ledger-table-wrap">
            <table class="ledger-table">
              <thead>
                <tr>
                  <th scope="col">Category</th>
                  <th scope="col" class="num-col">Share</th>
                  <th scope="col" class="num-col">Allocated</th>
                  <th scope="col">Example Status</th>
                </tr>
              </thead>
              <tbody>
{initial_rows_html}
              </tbody>
            </table>
          </div>
          <div class="ledger-foot">
            <span id="cw-plus10">Adding +10 guests shifts cost per guest to $192.31 (or +$850 catering at $85/head).</span>
            <a href="{OWNED_STARTER_GUIDE_URL}">Open full starter guide</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band alt" id="inspector">
      <div class="wrap">
        <h2>Inspect all 14 linked tabs, 225 formulas and the 100-page A4 binder</h2>
        <p class="section-intro">
          Every figure below comes directly from the audited {ZIP_SIZE} ZIP archive: 40 entries, 38 of 38
          manifest checks passing, zero formula errors, zero macros, and complete English and German folders.
        </p>
        <div class="inspector-box" data-inspector>
          <div class="inspector-tabs" role="tablist" aria-label="Suite file previews">
            <button type="button" role="tab" aria-selected="true" aria-controls="panel-tabs">14 Linked Tabs</button>
            <button type="button" role="tab" aria-selected="false" aria-controls="panel-formulas">225-Formula Audit</button>
            <button type="button" role="tab" aria-selected="false" aria-controls="panel-pdf">100-Page A4 PDF (EN + DE)</button>
            <button type="button" role="tab" aria-selected="false" aria-controls="panel-starter">Free .xlsx Starter</button>
          </div>
          <div class="inspector-panel" id="panel-tabs" role="tabpanel">
            <div class="panel-bar">
              <strong>Workbook Architecture (English &amp; German Editions)</strong>
              <button type="button" class="btn-secondary" data-copy-target="code-tabs">Copy tab list</button>
            </div>
            <pre id="code-tabs">{html.escape(FOURTEEN_TABS_SPEC)}</pre>
          </div>
          <div class="inspector-panel" id="panel-formulas" role="tabpanel" hidden>
            <div class="panel-bar">
              <strong>Zero-Macro Universal Formula Verification</strong>
              <button type="button" class="btn-secondary" data-copy-target="code-formulas">Copy formula audit</button>
            </div>
            <pre id="code-formulas">{html.escape(FORMULA_AUDIT_SPEC)}</pre>
          </div>
          <div class="inspector-panel" id="panel-pdf" role="tabpanel" hidden>
            <div class="panel-bar">
              <strong>Printable A4 Wedding Planning Binder (English &amp; German)</strong>
              <button type="button" class="btn-secondary" data-copy-target="code-pdf">Copy binder map</button>
            </div>
            <pre id="code-pdf">{html.escape(PDF_BINDER_SPEC)}</pre>
          </div>
          <div class="inspector-panel" id="panel-starter" role="tabpanel" hidden>
            <div class="panel-bar">
              <strong>Free Ungated Starter Workbook</strong>
              <a class="btn-secondary" href="{STARTER_FILENAME}" download>Download {STARTER_FILENAME}</a>
            </div>
            <pre id="code-starter">{html.escape(STARTER_SPEC)}</pre>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band" id="compare">
      <div class="wrap">
        <h2>Honest comparison with Vertex42, wedding apps and Tiller</h2>
        <p class="section-intro">
          Prices and product terms checked December 2026 against public product pages. We disclose that
          Cellwork is our own product and note plainly where each alternative is a better fit.
        </p>
        <div class="compare-wrap">
          <table class="compare-table">
            <thead>
              <tr>
                <th scope="col">Option</th>
                <th scope="col" class="num-col">Price</th>
                <th scope="col">Formats</th>
                <th scope="col">Core Scope</th>
                <th scope="col">Honest Tradeoff</th>
              </tr>
            </thead>
            <tbody>
{comp_rows_html}
            </tbody>
          </table>
        </div>
        <p class="section-intro" style="margin-top:16px;margin-bottom:0;">
          Sources checked Dec 2026:
          <a href="https://www.vertex42.com/ExcelTemplates/wedding-planner.html" target="_blank" rel="noopener">Vertex42 Wedding Planner</a>,
          <a href="https://tiller.com/pricing/" target="_blank" rel="noopener">Tiller Pricing</a>,
          <a href="https://apps.apple.com/us/app/zola-wedding-planner/id852691916" target="_blank" rel="noopener">Zola App Store</a>,
          <a href="https://apps.apple.com/us/app/the-knot-wedding-planner-app/id457941553" target="_blank" rel="noopener">The Knot App Store</a>, and
          <a href="{GUMROAD_URL}" target="_blank" rel="noopener">Cellwork on Gumroad</a>.
        </p>
      </div>
    </section>

    <section class="section-band alt" id="license">
      <div class="wrap">
        <h2>Buyer license terms and 60-day money-back guarantee</h2>
        <p class="section-intro">
          Clear ownership terms stated up front before checkout, matching page 1 of the English and German PDFs.
        </p>
        <div class="license-grid">
          <div class="license-box">
            <h3>Personal &amp; single-business license</h3>
            <p>One-time purchase with zero subscription renewals or seat fees.</p>
            <ul>
              <li><strong>Permitted:</strong> Use across your own wedding or inside one independent wedding-planning practice to organize client events.</li>
              <li><strong>Offline ownership:</strong> Keep local copies in Microsoft Excel, Google Drive, and printed A4 binders indefinitely.</li>
              <li><strong>Not permitted:</strong> Reselling, redistributing, sublicensing, or republishing the workbook, CSVs, or PDFs as your own template or bundle.</li>
              <li><strong>Scope note:</strong> Planning and budgeting tool only, not legal, tax, or financial advice.</li>
            </ul>
          </div>
          <div class="license-box">
            <h3>60-day guarantee &amp; delivery</h3>
            <p>Instant ZIP download via Gumroad Merchant of Record (tax/VAT handled automatically).</p>
            <ul>
              <li><strong>60-day refund window:</strong> If the spreadsheets or A4 PDFs do not open or work as described, request a full refund within 60 days.</li>
              <li><strong>Zero lock-in:</strong> No cloud account required to run the Excel files; standard Google Sheets import supported.</li>
              <li><strong>Both languages included:</strong> English and German folders ship inside the same {ZIP_SIZE} download.</li>
              <li><strong>Setup guide:</strong> Follow the <a href="guide/">15-minute setup guide</a> or try the <a href="{STARTER_FILENAME}" download>free .xlsx starter</a> first.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="section-band" id="catalog">
      <div class="wrap">
        <h2>Standalone Pinterest visual catalog &amp; 2:3 reference sheets</h2>
        <p class="section-intro">
          Save any 2:3 planning blueprint to your wedding board or inspect the machine-readable catalog feeds
          (<a href="pinterest-catalog.csv">CSV</a>, <a href="catalog.xml">RSS/XML</a>, <a href="pinterest-catalog.json">JSON</a>, <a href="../{SLUG}.md">Markdown twin</a>).
        </p>
        <div class="pin-grid">
{pin_cards_html}
        </div>
      </div>
    </section>

    <section class="section-band alt" id="faq">
      <div class="wrap">
        <h2>Frequently asked questions</h2>
        <div class="faq-grid">
{faq_html}
        </div>
      </div>
    </section>

    <section class="bundle-cta-band">
      <div class="wrap bundle-cta-inner">
        <div>
          <h2>Save $18 with the Complete 3-Suite Collection ($79 once)</h2>
          <p>
            Bundle the Wedding Budget Suite ($39), Trade Bookkeeping Suite ($29), and Debt Snowball &amp;
            Family Finance Suite ($29) for $79 instead of $97 separately. 37 linked tabs and 300 A4 PDF pages in English and German.
          </p>
        </div>
        <div class="bundle-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Buy Wedding Suite (${PRICE_USD})</a>
          <a class="btn-secondary" href="{BUNDLE_GUMROAD_URL}" data-gumroad-checkout data-pack-slug="cellwork-all-three-suite" data-pack-price="{BUNDLE_PRICE_USD}">Get All 3 Suites (${BUNDLE_PRICE_USD})</a>
        </div>
      </div>
    </section>

    <section class="capture-wrap">
      <div class="wrap">
        <div id="cellwork-wedding-capture"></div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-links">
        <a href="../">All Listingrail Packs</a>
        <a href="guide/">Wedding Setup Guide</a>
        <a href="{OWNED_STARTER_GUIDE_URL}">Free Wedding Budget Starter Guide</a>
        <a href="../cellwork-all-three-suite/">Complete 3-Suite Bundle ($79)</a>
        <a href="../cellwork-trade-bookkeeping-suite/">Trade Bookkeeping Suite ($29)</a>
        <a href="../cellwork-debt-snowball-suite/">Debt Snowball Suite ($29)</a>
        <a href="../{SLUG}.md">Markdown Twin</a>
        <a href="/privacy/">Privacy</a>
        <a href="/terms/">Terms</a>
      </div>
      <p>
        Powered by Listingrail (listingrail.com). Independent spreadsheet suite by Cellwork (Ben / benthepythondev).
        Planning estimate, not legal or financial advice. Not affiliated with Microsoft, Google LLC, Vertex42, The Knot, Zola, Tiller, Notion, or Canva.
      </p>
    </div>
  </footer>

  <script defer src="../packs.js"></script>
  <script defer src="https://income.146-59-68-85.nip.io/api/public/capture/widget.js"
    data-business="cellwork-wedding" data-mode="inline" data-target="#cellwork-wedding-capture"
    data-magnet="the free wedding budget starter link" data-headline="Email yourself the starter workbook link"
    data-subtext="Download the Excel file above with no signup, or send this page link to your inbox for later."
    data-cta="Send link to inbox" data-consent="Send me this link and occasional Cellwork updates. I can unsubscribe at any time."></script>
  <script>
  (function () {{
    var bEl = document.getElementById('cw-budget');
    var gEl = document.getElementById('cw-guests');
    var rEl = document.getElementById('cw-reserve');
    var allocEl = document.getElementById('cw-alloc');
    var resEl = document.getElementById('cw-res-amt');
    var pgEl = document.getElementById('cw-per-guest');
    var p10El = document.getElementById('cw-plus10');
    var catCells = document.querySelectorAll('[data-cat-amt]');
    function fmt(n) {{ return '$' + Math.round(n).toLocaleString('en-US'); }}
    function update() {{
      var budget = Math.max(1000, Number(bEl.value) || 25000);
      var guests = Math.max(1, Number(gEl.value) || 120);
      var resPct = Math.min(40, Math.max(0, Number(rEl.value) || 0));
      var reserve = Math.round(budget * (resPct / 100));
      var alloc = budget - reserve;
      var perGuest = budget / guests;
      var perGuest10 = budget / (guests + 10);
      allocEl.textContent = fmt(alloc);
      resEl.textContent = fmt(reserve);
      pgEl.textContent = '$' + perGuest.toFixed(2);
      catCells.forEach(function (cell) {{
        var share = Number(cell.getAttribute('data-cat-amt') || 0);
        cell.textContent = fmt(alloc * (share / 100));
      }});
      p10El.textContent = 'Adding +10 guests shifts cost per guest to $' + perGuest10.toFixed(2) + ' (or +$850 catering at $85/head).';
    }}
    [bEl, gEl, rEl].forEach(function (el) {{ if (el) el.addEventListener('input', update); }});
    update();
  }})();
  </script>
</body>
</html>"""


def render_guide_page() -> str:
    guide_pin = PIN_SPECS[1]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Wedding Budget &amp; Planning Spreadsheet Setup Guide (Excel &amp; Google Sheets)</title>
  <meta name="description" content="{html.escape(guide_pin['description'])}">
  <link rel="canonical" href="{GUIDE_CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version">
  <link rel="icon" href="/favicon.ico">
  <meta name="robots" content="index,follow">
  <meta name="pinterest-rich-pin" content="true">

  <!-- Open Graph Article Rich Pin Metadata -->
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{GUIDE_CANONICAL}">
  <meta property="og:title" content="{html.escape(guide_pin['title'])}">
  <meta property="og:description" content="{html.escape(guide_pin['description'])}">
  <meta property="og:image" content="{CANONICAL}{guide_pin['stem']}.png">
  <meta property="og:image:width" content="1400">
  <meta property="og:image:height" content="2100">
  <meta property="og:image:alt" content="{html.escape(guide_pin['alt'])}">
  <meta property="article:author" content="Ben (benthepythondev)">
  <meta property="article:section" content="Wedding Planning &amp; Budgeting">
  <meta property="article:published_time" content="{PUBLISHED_ISO}">
  <meta property="article:modified_time" content="{PUBLISHED_ISO}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(guide_pin['pinTitle'])}">
  <meta name="twitter:description" content="{html.escape(guide_pin['description'])}">
  <meta name="twitter:image" content="{CANONICAL}{guide_pin['stem']}.png">

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700;800&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap">
  <link rel="stylesheet" href="../../packs.css">
  <style>
    :root {{
      --ground: #F7F5F2;
      --surface: #FFFFFF;
      --surface-alt: #EDEAE4;
      --ink: #18181B;
      --ink-muted: #52525B;
      --rule: #18181B;
      --rule-soft: #D6D1C8;
      --accent: #7C2634;
      --accent-hover: #5E1A25;
      --code-bg: #181517;
      --code-ink: #F4F1EC;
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
    .guide-article h1 {{ font-size: clamp(1.85rem, 3.2vw, 2.8rem); line-height: 1.07; margin: 0 0 16px; }}
    .guide-meta {{ font-size: 0.92rem; color: var(--ink-muted); margin: 0 0 28px; }}
    .guide-article h2 {{ font-size: 1.48rem; margin: 34px 0 12px; }}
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

    @media (max-width: 900px) {{ .guide-layout {{ grid-template-columns: 1fr; }} }}
    @media (max-width: 600px) {{
      .wrap {{ padding: 0 16px; }}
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
        <a href="../#forecaster">Live Forecaster</a>
        <a href="../{STARTER_FILENAME}" download>Free Budget .xlsx</a>
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite (${PRICE_USD})</a>
      </nav>
    </div>
  </header>

  <main id="main-content">
    <div class="wrap guide-layout">
      <article class="guide-article">
        <h1>Set up a 14-tab wedding budget and planning spreadsheet in 15 minutes</h1>
        <p class="guide-meta">By Ben (benthepythondev) | Updated {TODAY} | Microsoft Excel, Google Sheets &amp; A4 Print</p>

        <p>
          Couples often switch away from free wedding apps once vendor deposits start overlapping with
          guest-count changes. This guide walks through configuring the 14-tab Cellwork Wedding Budget &amp;
          Planning Suite (225 live formulas, zero macros) in Microsoft Excel or Google Sheets, plus how to
          print the included 100-page A4 binder in English or German.
        </p>

        <h2>1. Unzip your language folder and open in Excel or Google Sheets</h2>
        <p>
          Download and extract <code>cellwork-wedding-suite.zip</code> (250,853 bytes). Choose either the
          English or German folder. Open the <code>.xlsx</code> file directly in Microsoft Excel, or open a
          blank Google Sheet and choose <strong>File -&gt; Import -&gt; Upload -&gt; Create new spreadsheet</strong>.
          Because all 225 formulas use universal spreadsheet functions with zero VBA macros, every tab
          calculates offline without security warnings.
        </p>

        <h2>2. Lock total budget, guest count and your 10% contingency reserve</h2>
        <p>
          Start on <code>01_Dashboard</code> and <code>02_Budget_Master</code>. Enter your hard budget cap,
          estimated guest count, and per-guest food and beverage rate. Keep a 10% contingency reserve so
          overtime fees, tax, or last-minute rentals do not push the plan into debt. Enter the full contracted
          price in the Actual column once booked (never just the deposit) so the forecast stays accurate.
        </p>
        <pre>Budget Cap    : $25,000   | Reserve (10%) : $2,500
Allocatable   : $22,500   | Guests        : 120 ($208.33/guest)
Rule          : Actual cell empty -> keeps Estimate in Forecast
                Actual cell filled -> replaces Estimate cleanly</pre>

        <h2>3. Connect RSVPs, seating tables, vendor bids and deposit due dates</h2>
        <p>
          Log every invited household in <code>03_Guest_List</code> with meal choices and dietary notes,
          then assign tables in <code>04_Seating_Chart</code>. Score venues in <code>07_Venue_Scorecard</code>,
          compare quotes side by side in <code>05_Vendor_Bids</code>, and move signed contracts into
          <code>06_Payment_Schedule</code> so upcoming deposit and final-balance dates never collide.
        </p>

        <h2>4. Print the 100-page A4 binder for venue walk-throughs and wedding week</h2>
        <p>
          Use the included 100-page A4 PDF workbook (English or German) when touring venues or handing off
          <code>09_DayOf_RunSheet</code>, <code>10_Ceremony_Reception</code>, <code>11_Photo_ShotList</code>,
          and <code>13_Emergency_Kit</code> to your coordinator or wedding party. Your $39 one-time purchase
          covers personal and single-business use with a 60-day money-back guarantee.
        </p>

        <h2>Try the free starter workbook before purchasing</h2>
        <p>
          Want to verify the per-guest forecast formulas first? Download the ungated
          <a href="../{STARTER_FILENAME}" download>{STARTER_FILENAME}</a> directly, or read the standalone
          <a href="{OWNED_STARTER_GUIDE_URL}">free wedding budget starter walkthrough</a>.
        </p>
      </article>

      <aside class="pin-aside">
        <picture>
          <source srcset="../{guide_pin['stem']}.webp" type="image/webp">
          <img src="../{guide_pin['stem']}.png" alt="{html.escape(guide_pin['alt'])}" width="1000" height="1500">
        </picture>
        <p>
          Save this 2:3 setup blueprint to your wedding planning board, download the free Excel starter, or
          get the complete 14-tab suite and 100-page A4 binder in English and German.
        </p>
        <div class="aside-actions">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="{PRICE_USD}">Get Full Suite (${PRICE_USD} once)</a>
          <a class="btn-secondary" href="../{STARTER_FILENAME}" download>Download Free Budget .xlsx</a>
          <a class="btn-secondary" href="{html.escape(pinterest_save_url(guide_pin))}" target="_blank" rel="noopener">Save Guide on Pinterest</a>
          <a class="btn-secondary" href="../">Back to Suite Overview</a>
        </div>
      </aside>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap">
      <p>
        <a href="../">Cellwork Wedding Suite</a> |
        <a href="{OWNED_STARTER_GUIDE_URL}">Free Starter Guide</a> |
        <a href="../../">All Listingrail Packs</a> |
        <a href="../../{SLUG}.md">Markdown Twin</a> |
        <a href="/privacy/">Privacy</a> |
        <a href="/terms/">Terms</a>
      </p>
      <p style="margin-top:8px;">
        Powered by Listingrail (listingrail.com). Planning estimate, not legal or financial advice.
        Not affiliated with Microsoft, Google LLC, Vertex42, The Knot, Zola, Tiller, Notion, or Canva.
      </p>
    </div>
  </footer>

  <script defer src="../../packs.js"></script>
</body>
</html>"""


def render_markdown_twin() -> str:
    tabs_md = "\n".join(f"- `{name}`: {desc}" for name, desc in TABS_ENGLISH)
    comp_md = "\n".join(
        f"- **{r['name']}** ({r['price']}): {r['formats']}. {r['scope']}. Tradeoff: {r['tradeoff']}."
        for r in COMPETITOR_ROWS
    )
    faq_md = "\n\n".join(f"### {q}\n\n{a}" for q, a in FAQS)
    pins_md = "\n".join(
        f"- Pin {i + 1} ({p['richPinType']}): {p['pinTitle']} | PNG: {CANONICAL}{p['stem']}.png | WebP: {CANONICAL}{p['stem']}.webp"
        for i, p in enumerate(PIN_SPECS)
    )
    return f"""# {PRODUCT_NAME}

> Offline wedding budget and planning suite: 14 linked Microsoft Excel and Google Sheets tabs with 225 verified live formulas plus a 100-page printable A4 planning binder PDF in both English and German. One-time $39 purchase with a 60-day money-back guarantee.

- Canonical product page: {CANONICAL}
- Setup guide (Article Rich Pin): {GUIDE_CANONICAL}
- Free ungated wedding budget starter (.xlsx): {STARTER_URL}
- Standalone starter walkthrough: {OWNED_STARTER_GUIDE_URL}
- Direct Gumroad checkout: {GUMROAD_URL}
- Complete 3-Suite Bundle ($79, saves $18 vs $97 solo): {BUNDLE_GUMROAD_URL}
- Storefront: {GUMROAD_STOREFRONT}
- Price: ${PRICE_STR} one-time ({GUARANTEE_DAYS}-day money-back guarantee)
- License: Personal and single-business use, zero subscription, no resale or redistribution
- Archive size: {ZIP_SIZE} (40 entries, English + German folders, 0 macros, 0 external links, 0 error cells)
- Verified: {TODAY}

## 14 Linked Spreadsheet Tabs (225 Formulas per Edition)

{tabs_md}

## Honest Competitor Comparison (Verified Dec 2026)

{comp_md}

## Pinterest Visual Catalog & Feeds

{pins_md}
- Pinterest Catalog CSV: {CANONICAL}pinterest-catalog.csv
- Pinterest Catalog RSS/XML: {CANONICAL}catalog.xml
- Visual Catalog JSON Manifest: {CANONICAL}pinterest-catalog.json

## FAQ

{faq_md}

Independent spreadsheet suite by Cellwork. Planning estimate, not legal or financial advice. Not affiliated with Microsoft, Google LLC, Vertex42, The Knot, Zola, Tiller, Notion, or Canva.
"""


def write_catalog_feeds(out_dir: Path, pin_meta: dict[str, dict[str, Any]]) -> None:
    csv_path = out_dir / "pinterest-catalog.csv"
    fieldnames = [
        "id", "title", "description", "link", "image_link",
        "price", "availability", "condition", "brand", "google_product_category",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for spec in PIN_SPECS:
            writer.writerow(
                {
                    "id": spec["id"],
                    "title": spec["pinTitle"],
                    "description": spec["description"],
                    "link": spec["link"],
                    "image_link": f"{CANONICAL}{spec['stem']}.png",
                    "price": f"{PRICE_STR} USD",
                    "availability": "in stock",
                    "condition": "new",
                    "brand": "Cellwork",
                    "google_product_category": "Software > Business & Productivity Software",
                }
            )

    rss = ET.Element("rss", {"version": "2.0", "xmlns:g": "http://base.google.com/ns/1.0"})
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = f"{SHORT_NAME} Visual Catalog"
    ET.SubElement(channel, "link").text = CANONICAL
    ET.SubElement(channel, "description").text = PIN_SPECS[0]["description"]
    for spec in PIN_SPECS:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "g:id").text = spec["id"]
        ET.SubElement(item, "title").text = spec["pinTitle"]
        ET.SubElement(item, "description").text = spec["description"]
        ET.SubElement(item, "link").text = spec["link"]
        ET.SubElement(item, "g:image_link").text = f"{CANONICAL}{spec['stem']}.png"
        ET.SubElement(item, "g:price").text = f"{PRICE_STR} USD"
        ET.SubElement(item, "g:availability").text = "in stock"
        ET.SubElement(item, "g:condition").text = "new"
        ET.SubElement(item, "g:brand").text = "Cellwork"
    ET.indent(rss, space="  ")
    (out_dir / "catalog.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding="unicode") + "\n",
        encoding="utf-8",
    )

    pins_json = []
    for idx, spec in enumerate(PIN_SPECS):
        m = pin_meta[spec["stem"]]
        pins_json.append(
            {
                "index": idx,
                "id": spec["id"],
                "stem": spec["stem"],
                "richPinType": spec["richPinType"],
                "title": spec["title"],
                "pinTitle": spec["pinTitle"],
                "description": spec["description"],
                "alt": spec["alt"],
                "link": spec["link"],
                "imageUrl": f"{CANONICAL}{spec['stem']}.png",
                "webpUrl": f"{CANONICAL}{spec['stem']}.webp",
                "saveButtonUrl": pinterest_save_url(spec),
                "pngDimensions": list(PNG_SIZE),
                "webpDimensions": list(WEBP_SIZE),
                "pngBytes": m["png_bytes"],
                "webpBytes": m["webp_bytes"],
                "sha256": m["sha256"],
                "dhash": m["dhash"],
            }
        )
    catalog_doc = {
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
        "ownedStarterGuideUrl": OWNED_STARTER_GUIDE_URL,
        "gumroadUrl": GUMROAD_URL,
        "bundleGumroadUrl": BUNDLE_GUMROAD_URL,
        "storefrontUrl": GUMROAD_STOREFRONT,
        "catalogCsvUrl": f"{CANONICAL}pinterest-catalog.csv",
        "catalogXmlUrl": f"{CANONICAL}catalog.xml",
        "markdownTwinUrl": MD_URL,
        "pins": pins_json,
    }
    (out_dir / "pinterest-catalog.json").write_text(
        json.dumps(catalog_doc, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )


def verify_artifacts(out_dir: Path) -> list[str]:
    errors: list[str] = []
    for rel in (
        "index.html",
        "guide/index.html",
        STARTER_FILENAME,
        "pinterest-catalog.csv",
        "catalog.xml",
        "pinterest-catalog.json",
    ):
        if not (out_dir / rel).is_file():
            errors.append(f"missing {rel}")
    if not MD_TWIN.is_file():
        errors.append(f"missing {MD_TWIN.name}")
    xlsx = out_dir / STARTER_FILENAME
    if xlsx.is_file() and not zipfile.is_zipfile(xlsx):
        errors.append(f"{STARTER_FILENAME} is not a valid zip/xlsx")
    hashes: list[tuple[str, str]] = []
    for spec in PIN_SPECS:
        png = out_dir / f"{spec['stem']}.png"
        webp = out_dir / f"{spec['stem']}.webp"
        if not png.is_file():
            errors.append(f"missing {png.name}")
            continue
        if not webp.is_file():
            errors.append(f"missing {webp.name}")
            continue
        with Image.open(png) as im:
            if im.size != PNG_SIZE:
                errors.append(f"{png.name} size {im.size} != {PNG_SIZE}")
        with Image.open(webp) as im:
            if im.size != WEBP_SIZE:
                errors.append(f"{webp.name} size {im.size} != {WEBP_SIZE}")
        if webp.stat().st_size > MAX_WEBP_BYTES:
            errors.append(f"{webp.name} bytes {webp.stat().st_size} > {MAX_WEBP_BYTES}")
        h = dhash(png)
        hashes.append((spec["stem"], h))
        for sib, sib_h in EXISTING_COVER_DHASHES.items():
            if hamming(h, sib_h) < DHASH_MIN_DISTANCE:
                errors.append(f"{spec['stem']} too close to {sib}")
    for i in range(len(hashes)):
        for j in range(i + 1, len(hashes)):
            if hamming(hashes[i][1], hashes[j][1]) < DHASH_MIN_DISTANCE:
                errors.append(f"{hashes[i][0]} too close to {hashes[j][0]}")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()

    if args.verify:
        errs = verify_artifacts(OUT_DIR)
        if errs:
            for e in errs:
                print(f"FAIL {e}", file=sys.stderr)
            sys.exit(1)
        print(f"OK verified all artifacts under {OUT_DIR}")
        return

    if args.dry_run:
        print(f"[DRY-RUN] Would write {OUT_DIR}/index.html, guide/index.html, 3 pins, feeds, {STARTER_FILENAME}, and {MD_TWIN}")
        return

    if not args.write:
        parser.error("Pass --dry-run, --write, or --verify")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    GUIDE_DIR.mkdir(parents=True, exist_ok=True)
    if not STARTER_SOURCE.is_file():
        raise FileNotFoundError(f"Missing starter workbook source: {STARTER_SOURCE}")
    shutil.copyfile(STARTER_SOURCE, OUT_DIR / STARTER_FILENAME)
    pin_meta = render_pins(OUT_DIR)
    (OUT_DIR / "index.html").write_text(render_product_page(), encoding="utf-8")
    (GUIDE_DIR / "index.html").write_text(render_guide_page(), encoding="utf-8")
    MD_TWIN.write_text(render_markdown_twin(), encoding="utf-8")
    write_catalog_feeds(OUT_DIR, pin_meta)
    errs = verify_artifacts(OUT_DIR)
    if errs:
        for e in errs:
            print(f"FAIL {e}", file=sys.stderr)
        sys.exit(1)
    print(f"Wrote and verified all Cellwork Wedding Suite assets under {OUT_DIR}")


if __name__ == "__main__":
    main()
