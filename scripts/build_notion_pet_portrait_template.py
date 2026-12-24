#!/usr/bin/env python3
"""Build the free Notion template kit and public preview page for the
Instant-Preview AI Pet Portrait Studio Ops Pack (Gumroad /l/lnempj, $79).

Outputs:
  products/instant-preview-ai-pet-portrait-studio-ops-pack/notion/template/*
  products/instant-preview-ai-pet-portrait-studio-ops-pack/notion/{listing.json,status.json,README.md,notion-template.zip}
  notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/{index.html,style.css,rule.js,app.js,attrib.js,llms.txt,
      start-here.md,custom-agent-print-triage-watch.md,print-order-triage-sample.csv,
      pet-portrait-print-readiness-notion-template.zip}

Usage:
  python3 scripts/build_notion_pet_portrait_template.py --dry-run
  python3 scripts/build_notion_pet_portrait_template.py --write
  python3 scripts/build_notion_pet_portrait_template.py --check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import math
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "instant-preview-ai-pet-portrait-studio-ops-pack"
PRODUCT_DIR = ROOT / "products" / SLUG
NOTION_DIR = PRODUCT_DIR / "notion"
PUBLIC_DIR = ROOT / "notion-templates" / SLUG
SOURCE_CSV = PRODUCT_DIR / f"{SLUG}_sample_450.csv"
EXPECTED_JSON = PRODUCT_DIR / f"{SLUG}_expected_output.json"
WORKFLOW_JSON = PRODUCT_DIR / f"{SLUG}_workflow_v2.json"
ZIP_PATH = PRODUCT_DIR / "files" / f"{SLUG}.zip"
REFRESH_ZIP_PATH = PRODUCT_DIR / "files" / f"V2-{SLUG}.zip"

ENGINE_PRODUCT_ID = "prd_c1e85d2447db4d21"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/lnempj"
CANONICAL = f"https://benthepythondev00.github.io/notion-templates/{SLUG}/"
SITE_ORIGIN = "https://benthepythondev00.github.io"
TODAY = "2026-12-24"
GTM_ID = "GTM-PQG7BMFT"
PACK_NAME = "Instant-Preview AI Pet Portrait Studio Ops Pack"
TEMPLATE_NAME = "Pet Portrait Print-Readiness Triage Board"
DATABASE_NAME = "Print Order Triage"
AGENT_NAME = "Print Triage Watch"
AGENT_PAGE = "Custom Agent - Print Triage Watch.md"
ZIP_FILENAME = "pet-portrait-print-readiness-notion-template.zip"
SAMPLE_CSV_NAME = "print-order-triage-sample.csv"
SAMPLE_ROWS = 24
PACK_PRICE_USD = 79

ORIGINAL_ZIP_BYTES = 6602
ORIGINAL_ZIP_SHA256 = "a50e7bf509621a829a1001c10e340ada9dfef0f94432884014a22bb01806c41a"
REFRESH_ZIP_BYTES = 5255
REFRESH_ZIP_SHA256 = "51964923b4ae11b9290839de4628a3211db3c67ed8b966633f40b5f9e03a304c"
SHIPPED_STUB_BYTES = 228
SHIPPED_STUB_LINES = 6
SHIPPED_STUB_SHA256 = "d4abee919e85d2f4bc30e24b963d5810c841c8138ce479b1eea480b087fbfd1c"

TITLE = "Free Notion Pet Portrait Print-Readiness Template"
META_DESC = (
    "Free Notion template for pet portrait studios: triage print orders into print_ready, "
    "insufficient_resolution or manual_review using exact PPI formulas."
)

DIRECT_ANSWER = (
    "This is a free Notion workspace template for pet portrait studios. It pairs with the $79 "
    "Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad. The template contains one Print "
    "Order Triage database seeded with 24 synthetic sample rows, three formulas, and setup steps "
    "for three views: Print-Ready Queue, Undersized Orders and Manual Review. Each row compares "
    "explicit image pixel dimensions with the ordered print size in inches and the minimum PPI. "
    "Effective PPI is the larger of the direct and rotated orientation matches, rounded to 2 "
    "decimals. A present image at or above Min PPI becomes print_ready. A present image below "
    "Min PPI becomes insufficient_resolution. An absent image or missing pixel dimensions becomes "
    "manual_review and is never marked print-ready. It also includes a read-only Custom Agent "
    "page for daily triage. It ships with synthetic data only and includes no AI image generator, "
    "print-fulfillment API or visual quality inspection model. Download the files, import the CSV "
    "into Notion, then add the companion n8n workflow for offline automation."
)

SHORT_DESCRIPTION = (
    "Free Notion tracker for pet portrait studios: triage orders into print_ready, "
    "insufficient_resolution or manual_review with 24 synthetic rows and 3 formulas."
)

FULL_DESCRIPTION = (
    "A free Notion workspace template for pet portrait studios and print order teams that check "
    "image resolution before printing. It pairs with the $79 Instant-Preview AI Pet Portrait "
    "Studio Ops Pack on Gumroad. The template contains one Print Order Triage database seeded "
    "with 24 synthetic sample rows, three formula properties (Effective PPI, Print Status, "
    "Reason), setup steps for three views (Print-Ready Queue, Undersized Orders, Manual Review), "
    "and a read-only Custom Agent instruction page for a daily triage brief. A row with image "
    "dimensions whose effective PPI meets Min PPI becomes print_ready; a present image below Min "
    "PPI becomes insufficient_resolution; an absent image or missing pixel dimensions becomes "
    "manual_review with reason absent_image. Synthetic data only. No AI image generator, "
    "print-fulfillment API or visual quality inspection model is included. The companion pack "
    f"link is {GUMROAD_URL}."
)

TAGS = [
    "pet portrait studio",
    "print resolution",
    "order triage",
    "print on demand",
    "studio operations",
    "print ready",
    "Notion template",
]

NOTE = "Pixel dimensions only; no visual or print quality inferred."
ERROR_TEXT = "Require order_id and positive print_width_in, print_height_in, min_ppi"

EFFECTIVE_PPI_FORMULA = (
    'if(prop("Image Present") and !empty(prop("Image Width (px)")) and '
    '!empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and '
    'prop("Print Height (in)") > 0 and prop("Min PPI") > 0, '
    'round(max(min(prop("Image Width (px)") / prop("Print Width (in)"), '
    'prop("Image Height (px)") / prop("Print Height (in)")), '
    'min(prop("Image Width (px)") / prop("Print Height (in)"), '
    'prop("Image Height (px)") / prop("Print Width (in)"))), 2), "")'
)
PRINT_STATUS_FORMULA = (
    'if(prop("Image Present") and !empty(prop("Image Width (px)")) and '
    '!empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and '
    'prop("Print Height (in)") > 0 and prop("Min PPI") > 0, '
    'if(prop("Effective PPI") >= prop("Min PPI"), "print_ready", "insufficient_resolution"), '
    '"manual_review")'
)
REASON_FORMULA = (
    'if(prop("Print Status") == "print_ready", "meets_dimension_threshold", '
    'if(prop("Print Status") == "insufficient_resolution", "below_minimum_ppi", "absent_image"))'
)

PROPERTIES = [
    ("Order ID", "Title", "Stable order key; trimmed and required."),
    ("Image Present", "Checkbox", "Checked when the source image exists in the export."),
    ("Image Width (px)", "Number", "Pixel width of the delivered image; blank when absent."),
    ("Image Height (px)", "Number", "Pixel height of the delivered image; blank when absent."),
    ("Print Width (in)", "Number", "Ordered print width in inches; must be greater than 0."),
    ("Print Height (in)", "Number", "Ordered print height in inches; must be greater than 0."),
    ("Min PPI", "Number", "Minimum pixels per inch for the print product; must be greater than 0."),
    ("Effective PPI", "Formula", EFFECTIVE_PPI_FORMULA),
    ("Print Status", "Formula", PRINT_STATUS_FORMULA),
    ("Reason", "Formula", REASON_FORMULA),
    ("Quality Note", "Text", f"Fixed note: {NOTE}"),
    ("Review Status", "Select", "To review, In progress, Resolved."),
    ("Owner", "Text", "Person or team responsible for the follow-up."),
    ("Notes", "Text", "Short evidence note or next action."),
]

CSV_COLUMNS = [
    "Order ID",
    "Image Present",
    "Image Width (px)",
    "Image Height (px)",
    "Print Width (in)",
    "Print Height (in)",
    "Min PPI",
    "Effective PPI",
    "Print Status",
    "Reason",
    "Quality Note",
    "Review Status",
    "Owner",
    "Notes",
]

VIEWS = [
    {
        "name": "Print-Ready Queue",
        "filter": "Print Status is print_ready",
        "sort": "Order ID ascending",
        "purpose": "Orders whose explicit pixel dimensions meet the minimum PPI for the ordered print size.",
    },
    {
        "name": "Undersized Orders",
        "filter": "Print Status is insufficient_resolution",
        "sort": "Effective PPI ascending",
        "purpose": "Present images below the minimum PPI, lowest effective PPI first.",
    },
    {
        "name": "Manual Review",
        "filter": "Print Status is manual_review",
        "sort": "Order ID ascending",
        "purpose": "Orders with an absent image or missing pixel dimensions, never marked print-ready.",
    },
]

FIXTURE_ROWS = [
    {
        "order_id": "ORD-1001",
        "image_present": "True",
        "image_width_px": "2400",
        "image_height_px": "3000",
        "print_width_in": "8",
        "print_height_in": "10",
        "min_ppi": "300",
    },
    {
        "order_id": "ORD-1002",
        "image_present": "True",
        "image_width_px": "800",
        "image_height_px": "1000",
        "print_width_in": "8",
        "print_height_in": "10",
        "min_ppi": "300",
    },
    {
        "order_id": "ORD-1003",
        "image_present": "False",
        "image_width_px": "",
        "image_height_px": "",
        "print_width_in": "8",
        "print_height_in": "10",
        "min_ppi": "300",
    },
]

PRINT_SPECS = [
    ("8 x 10 in", "300 PPI", "2400 x 3000 px"),
    ("12 x 16 in", "300 PPI", "3600 x 4800 px"),
    ("16 x 20 in", "200 PPI", "3200 x 4000 px"),
]

FAQ = [
    (
        "What is this free Notion template?",
        "It is a free Notion workspace template that pairs with the $79 Instant-Preview AI Pet Portrait "
        "Studio Ops Pack. It contains one Print Order Triage database with 24 synthetic sample rows, "
        "three formulas, setup steps for three views and a read-only Custom Agent instruction page.",
    ),
    (
        "How does the template decide between print_ready, insufficient_resolution and manual_review?",
        "It compares explicit image pixel dimensions with the ordered print size in inches and the "
        "minimum PPI. Effective PPI is the larger of the direct and rotated orientation matches, rounded "
        "to 2 decimals. If the image is present and effective PPI is at least Min PPI, the row is "
        "print_ready. If the image is present below the threshold, the row is insufficient_resolution. "
        "An absent image or missing pixel dimensions becomes manual_review with reason absent_image and "
        "is never marked print-ready.",
    ),
    (
        "Does this template generate pet portraits or connect to a print-fulfillment API?",
        "No. It ships with synthetic sample rows and accepts your own authorized CSV export. No AI image "
        "generator, print-fulfillment API, visual quality inspection model, live data feed, credentials "
        "or vendor integration is included.",
    ),
    (
        "What is in the 24-row sample and the paid 450-row pack?",
        "The free sample has 24 synthetic rows: 13 print_ready, 8 insufficient_resolution and 3 "
        "manual_review. The $79 pack adds the full 450-row synthetic CSV (269 print_ready, 135 "
        "insufficient_resolution, 46 manual_review), the offline 3-node n8n workflow, 3 expected output "
        "items, the ROI calculator CSV and PLAYBOOK.md.",
    ),
    (
        "Do I need a paid Notion plan to use the template?",
        "No paid Notion plan is needed to import the Markdown and CSV files and use the database and "
        "formulas. Notion Custom Agents and Notion AI features depend on your Notion plan and AI credits.",
    ),
    (
        "Is the Notion Marketplace listing live, and how do I buy the full pack?",
        "The Notion Marketplace listing is staged and needs the creator account login before submission, "
        "so direct download from this page is the tested kit. The full pack is a live $79 one-time "
        f"purchase at {GUMROAD_URL}.",
    ),
    (
        "Does the template measure blur, lighting or color profile?",
        "No. It evaluates explicit pixel dimensions against print size and target minimum PPI only. It "
        "never infers blur, lighting, color profile or aesthetic quality, and the Quality Note field "
        "repeats that limit on every row.",
    ),
    (
        "Is the template legal or print-quality advice?",
        "No. It is an operational order-triage helper. Print specifications and minimum PPI requirements "
        "come from your own print vendor or production plan, and you should confirm them before routing "
        "orders.",
    ),
]

RULE_JS = """(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.PrintTriageRule = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var NOTE = 'Pixel dimensions only; no visual or print quality inferred.';
  var ERROR = 'Require order_id and positive print_width_in, print_height_in, min_ppi';

  function classify(row) {
    row = row || {};
    var orderId = String(row.order_id || '').trim();
    var pw = row.print_width_in === '' || row.print_width_in === null || row.print_width_in === undefined ? NaN : Number(row.print_width_in);
    var ph = row.print_height_in === '' || row.print_height_in === null || row.print_height_in === undefined ? NaN : Number(row.print_height_in);
    var minPpi = row.min_ppi === '' || row.min_ppi === null || row.min_ppi === undefined ? NaN : Number(row.min_ppi);
    if (!orderId || !Number.isFinite(pw) || pw <= 0 || !Number.isFinite(ph) || ph <= 0 || !Number.isFinite(minPpi) || minPpi <= 0) {
      return { ok: false, error: ERROR };
    }
    var presentFlag = row.image_present;
    var absentFlag = presentFlag === false || String(presentFlag).trim().toLowerCase() === 'false' || String(presentFlag).trim() === '0';
    var rawW = row.image_width_px;
    var rawH = row.image_height_px;
    var w = rawW === '' || rawW === null || rawW === undefined ? NaN : Number(rawW);
    var h = rawH === '' || rawH === null || rawH === undefined ? NaN : Number(rawH);
    if (absentFlag || !Number.isFinite(w) || !Number.isFinite(h) || w <= 0 || h <= 0) {
      return {
        ok: true,
        order_id: orderId,
        print_status: 'manual_review',
        reason: 'absent_image',
        effective_ppi: null,
        required_min_ppi: minPpi,
        note: NOTE
      };
    }
    var directPpi = Math.min(w / pw, h / ph);
    var rotatedPpi = Math.min(w / ph, h / pw);
    var effectivePpi = +Math.max(directPpi, rotatedPpi).toFixed(2);
    var ready = effectivePpi >= minPpi;
    return {
      ok: true,
      order_id: orderId,
      print_status: ready ? 'print_ready' : 'insufficient_resolution',
      reason: ready ? 'meets_dimension_threshold' : 'below_minimum_ppi',
      effective_ppi: effectivePpi,
      required_min_ppi: minPpi,
      note: NOTE
    };
  }

  function parseCsv(text) {
    var lines = String(text || '').replace(/\\r\\n/g, '\\n').replace(/\\r/g, '\\n').split('\\n').filter(function (line) { return line.trim() !== ''; });
    if (!lines.length) return { rows: [], error: 'Empty CSV' };
    var headers = lines[0].split(',').map(function (h) { return h.trim().toLowerCase(); });
    var required = ['order_id', 'image_present', 'image_width_px', 'image_height_px', 'print_width_in', 'print_height_in', 'min_ppi'];
    for (var i = 0; i < required.length; i++) {
      if (headers.indexOf(required[i]) === -1) return { rows: [], error: 'Missing column: ' + required[i] };
    }
    var rows = [];
    for (var r = 1; r < lines.length; r++) {
      var cells = lines[r].split(',');
      var row = {};
      for (var c = 0; c < headers.length; c++) row[headers[c]] = (cells[c] || '').trim();
      var out = classify(row);
      if (!out.ok) return { rows: rows, error: out.error };
      rows.push(out);
    }
    return { rows: rows, error: null };
  }

  return { classify: classify, parseCsv: parseCsv, NOTE: NOTE, ERROR: ERROR };
});
"""

APP_JS = """(function () {
  'use strict';
  var R = window.PrintTriageRule;
  if (!R) return;
  var form = document.getElementById('rule-check-form');
  if (!form) return;
  var presentEl = document.getElementById('rc-present');
  var widthEl = document.getElementById('rc-width');
  var heightEl = document.getElementById('rc-height');
  var pwEl = document.getElementById('rc-pw');
  var phEl = document.getElementById('rc-ph');
  var minEl = document.getElementById('rc-minppi');
  var ppiOut = document.getElementById('rc-ppi');
  var statusOut = document.getElementById('rc-status');
  var reasonOut = document.getElementById('rc-reason');
  var noteOut = document.getElementById('rc-note');
  var errorOut = document.getElementById('rc-error');

  function render() {
    var out = R.classify({
      order_id: 'PRECHECK',
      image_present: presentEl.value,
      image_width_px: widthEl.value,
      image_height_px: heightEl.value,
      print_width_in: pwEl.value,
      print_height_in: phEl.value,
      min_ppi: minEl.value
    });
    if (!out.ok) {
      ppiOut.textContent = '-';
      statusOut.textContent = 'error';
      reasonOut.textContent = '-';
      noteOut.textContent = 'Fix the inputs to classify this order.';
      errorOut.textContent = out.error;
      return;
    }
    errorOut.textContent = '';
    ppiOut.textContent = out.effective_ppi === null ? '-' : String(out.effective_ppi);
    statusOut.textContent = out.print_status;
    reasonOut.textContent = out.reason;
    noteOut.textContent = out.note;
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
"""

ATTRIB_JS = """(function () {
  'use strict';
  var KEEP = ['gclid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var COOKIE = 'ie_attr_notion_template';
  var KEY = 'ie_attr_notion_template';

  function clean(value, max) {
    return String(value || '').replace(/[\\x00-\\x1f\\x7f]/g, '').slice(0, max || 150);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parse(raw) {
    try { var obj = JSON.parse(raw || ''); return obj && typeof obj === 'object' ? obj : null; } catch (_e) { return null; }
  }

  var stored = parse(readCookie(COOKIE)) || parse(localStorage.getItem(KEY)) || parse(sessionStorage.getItem(KEY)) || {};
  var params = new URLSearchParams(window.location.search);
  var incoming = {};
  KEEP.forEach(function (k) {
    var v = params.get(k);
    if (v) incoming[k] = clean(v);
  });
  var touch = Object.assign({}, stored, incoming);
  touch.landing_path = touch.landing_path || clean(window.location.pathname, 300);
  if (Object.keys(incoming).length || !stored.landing_path) {
    var serialized = JSON.stringify(touch);
    document.cookie = COOKIE + '=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
    try { localStorage.setItem(KEY, serialized); } catch (_e) {}
    try { sessionStorage.setItem(KEY, serialized); } catch (_e) {}
  }

  function push(name, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, payload || {}));
  }

  push('template_view', Object.assign({ template: 'pet-portrait-print-readiness-notion-template' }, touch));

  document.querySelectorAll('a[data-gumroad-checkout]').forEach(function (link) {
    try {
      var u = new URL(link.href);
      KEEP.forEach(function (k) {
        if (touch[k] && !u.searchParams.has(k)) u.searchParams.set(k, touch[k]);
      });
      link.href = u.toString();
    } catch (_e) {}
    link.addEventListener('click', function () {
      push('checkout_start', Object.assign({
        cta: link.getAttribute('data-cta') || 'checkout',
        product: 'instant-preview-ai-pet-portrait-studio-ops-pack',
        price: 79,
        currency: 'USD',
        template: 'pet-portrait-print-readiness-notion-template'
      }, touch));
    });
  });
})();
"""

STYLE_CSS = """/* Free Notion Pet Portrait Print-Readiness Template: architectural print-ticket ledger system */
:root {
  --paper: #f5f4ef;
  --surface: #ffffff;
  --surface-tint: #eceae1;
  --ink: #171715;
  --ink-muted: #4b4b45;
  --ink-subtle: #66665e;
  --rule: #171715;
  --rule-soft: #cfcdc2;
  --signal: #f5be2e;
  --signal-hover: #ffd14d;
  --code-bg: #141413;
  --code-ink: #ecebe4;
  --code-key: #f5be2e;
  --link: #124e38;
  --ok: #1b6345;
  --warn: #9a4a12;
  --danger: #8a1c1c;
  --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'Public Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --max-w: 1180px;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font-body); font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased; }
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.skip-link { position: absolute; left: -9999px; top: 0; background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 100; }
.skip-link:focus { left: 12px; top: 12px; }
.wrap { max-width: var(--max-w); margin: 0 auto; padding: 0 24px; }
.site-header { border-bottom: 2px solid var(--rule); background: var(--paper); }
.header-inner { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 68px; flex-wrap: wrap; padding-top: 10px; padding-bottom: 10px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; }
.brand-mark { display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--ink); color: var(--signal); font-size: 0.85rem; letter-spacing: 0.04em; }
.site-nav { display: flex; gap: 20px; flex-wrap: wrap; align-items: center; }
.site-nav a { color: var(--ink); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 6px 2px; }
.site-nav a:hover { text-decoration: underline; }
.nav-cta { display: inline-flex; align-items: center; justify-content: center; background: var(--ink); color: var(--surface); text-decoration: none; font-weight: 600; font-size: 0.9rem; padding: 10px 16px; min-height: 44px; }
.nav-cta:hover { background: #2c2c28; }
.crumb { margin: 24px 0 0; font-size: 0.9rem; color: var(--ink-muted); }
.crumb a { color: var(--ink-muted); }
.hero { padding: 44px 0 36px; border-bottom: 2px solid var(--rule); }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr); gap: 36px; align-items: start; }
.hero-grid > *, .two-col > * { min-width: 0; }
h1, h2, h3 { font-family: var(--font-display); letter-spacing: -0.025em; line-height: 1.08; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.1rem, 1.4rem + 2.6vw, 3.3rem); font-weight: 700; }
h2 { font-size: clamp(1.55rem, 1.2rem + 1.1vw, 2.1rem); font-weight: 700; margin-bottom: 14px; }
h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.lede { font-size: 1.08rem; color: var(--ink-muted); max-width: 62ch; margin: 18px 0 24px; }
.answer-block { background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 20px 0 22px; max-width: 68ch; }
.answer-block h2 { font-size: 1.12rem; margin: 0 0 8px; }
.answer-block p { margin: 0; color: var(--ink); }
.answer-src { margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }
.cta-row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.hero .cta-row { margin: 18px 0 0; }
.btn-primary { display: inline-flex; align-items: center; justify-content: center; background: var(--signal); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 1rem; padding: 12px 20px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease, transform 120ms ease; }
.btn-primary:hover { background: var(--signal-hover); }
.btn-primary:active { transform: translateY(1px); }
.btn-secondary { display: inline-flex; align-items: center; justify-content: center; background: var(--surface); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 600; font-size: 0.95rem; padding: 11px 18px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease; }
.btn-secondary:hover { background: var(--surface-tint); }
.spec-box { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.spec-box-head { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px; gap: 12px; }
.spec-price { font-family: var(--font-display); font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.spec-term { font-size: 0.9rem; color: var(--ink-muted); }
.spec-dl { margin: 0 0 18px; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.94rem; }
.spec-dl dt { color: var(--ink-subtle); font-weight: 500; }
.spec-dl dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.spec-note { font-size: 0.85rem; color: var(--ink-muted); margin: 12px 0 0; }
.proof-strip { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 2px solid var(--rule); background: var(--surface); }
.proof-cell { padding: 18px 20px; border-right: 1px solid var(--rule-soft); }
.proof-cell:last-child { border-right: none; }
.proof-val { display: block; font-family: var(--font-display); font-weight: 700; font-size: 1.45rem; font-variant-numeric: tabular-nums; line-height: 1.15; }
.proof-lbl { display: block; font-size: 0.88rem; color: var(--ink-muted); margin-top: 4px; }
.band { padding: 48px 0; border-bottom: 1px solid var(--rule-soft); }
.two-col { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.panel-sheet { background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px; }
.panel-sheet p { margin: 0 0 12px; }
.panel-sheet p:last-child { margin-bottom: 0; }
.check-list { margin: 12px 0 0; padding-left: 20px; }
.check-list li { margin-bottom: 10px; overflow-wrap: anywhere; }
.table-wrap { overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }
table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--rule-soft); vertical-align: top; overflow-wrap: anywhere; }
thead th { background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 0.88rem; }
.ledger-table th, .ledger-table td { padding: 9px 8px; }
.ledger-table thead th { white-space: normal; overflow-wrap: normal; }
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
.num { font-family: var(--font-mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ledger-head { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }
.ledger-head h3 { margin: 0; }
.ledger-tag { font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }
.status-tag { display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); white-space: nowrap; }
.status-print_ready { color: var(--ok); }
.status-insufficient_resolution { color: var(--warn); }
.status-manual_review { color: var(--danger); }
.code-well { background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; overflow-x: auto; font-family: var(--font-mono); font-size: 0.78rem; line-height: 1.65; margin: 12px 0 16px; white-space: pre-wrap; overflow-wrap: anywhere; }
.code-well code { font-family: inherit; }
.rule-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 28px; align-items: start; }
.rule-grid > * { min-width: 0; }
.source-line, .ledger-tag, .spec-dl dd, .check-list li, p, li { overflow-wrap: anywhere; }
.fixture-list { display: grid; gap: 12px; }
.fixture-ticket { border: 2px solid var(--rule); background: var(--paper); padding: 12px 14px; }
.ticket-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.ticket-head strong { font-family: var(--font-display); font-size: 1.02rem; }
.ticket-spec { margin: 6px 0 0; font-size: 0.9rem; color: var(--ink-muted); }
.ticket-result { margin: 4px 0 0; font-family: var(--font-mono); font-size: 0.82rem; overflow-wrap: anywhere; }
.print-check { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.print-check h3 { margin: 0 0 8px; }
.print-check .hint { margin: 0 0 16px; font-size: 0.9rem; color: var(--ink-muted); }
.check-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin-bottom: 16px; }
.check-field label { display: block; font-size: 0.82rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }
.check-field input, .check-field select { width: 100%; min-height: 44px; padding: 8px 10px; border: 2px solid var(--rule); background: var(--paper); color: var(--ink); font-family: var(--font-mono); font-size: 0.92rem; }
.check-output { display: grid; gap: 8px; border-top: 2px solid var(--rule); padding-top: 14px; }
.check-output div { display: grid; grid-template-columns: 132px minmax(0, 1fr); gap: 10px; align-items: baseline; }
.check-output strong { display: block; font-family: var(--font-mono); font-size: 0.98rem; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.check-output span { display: block; font-size: 0.82rem; color: var(--ink-muted); }
.check-note { margin: 12px 0 0; font-size: 0.86rem; color: var(--ink-muted); }
.form-error { margin: 8px 0 0; color: var(--danger); font-size: 0.9rem; font-weight: 600; min-height: 1.4em; }
.ruler { margin-top: 16px; border: 2px solid var(--rule); background: var(--surface-tint); }
.ruler h3 { margin: 0; padding: 10px 14px; font-size: 0.95rem; border-bottom: 2px solid var(--rule); }
.ruler-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.ruler-cell { padding: 12px 14px; border-right: 1px solid var(--rule-soft); }
.ruler-cell:last-child { border-right: none; }
.ruler-cell strong { display: block; font-family: var(--font-display); font-size: 1.02rem; }
.ruler-cell span { display: block; font-family: var(--font-mono); font-size: 0.82rem; color: var(--ink-muted); }
.sub-h { margin: 28px 0 12px; }
.views-table { min-width: 640px; }
.properties-table { min-width: 600px; }
.properties-table th:nth-child(1), .properties-table td:nth-child(1) { width: 22%; white-space: nowrap; }
.properties-table th:nth-child(2), .properties-table td:nth-child(2) { width: 12%; white-space: nowrap; }
.reason-code { overflow-wrap: normal; }
.ledger-table .num { white-space: nowrap; }
.faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-top: 20px; }
.faq-item { background: var(--surface); border: 1.5px solid var(--rule); padding: 18px 20px; }
.faq-item h3 { font-size: 1.02rem; margin-bottom: 8px; }
.faq-item p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); }
.site-footer { background: var(--ink); color: #d9d8cf; padding: 40px 0; }
.footer-inner { display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; }
.footer-title { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--surface); margin: 0 0 8px; }
.footer-note { font-size: 0.9rem; color: #b4b3a8; max-width: 52ch; margin: 0; }
.footer-links { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.footer-links h3 { color: var(--signal); font-size: 0.92rem; margin-bottom: 10px; }
.footer-links ul { list-style: none; margin: 0; padding: 0; }
.footer-links li { margin-bottom: 6px; font-size: 0.9rem; }
.footer-links a { color: #ecebe4; text-decoration: none; overflow-wrap: anywhere; }
.footer-links a:hover { text-decoration: underline; }
@media (max-width: 900px) {
  .hero-grid, .two-col, .faq-list, .footer-inner, .rule-grid { grid-template-columns: 1fr; }
  .proof-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .proof-cell { border-bottom: 1px solid var(--rule-soft); }
}
@media (max-width: 520px) {
  .wrap { padding: 0 16px; }
  .hero { padding: 24px 0 22px; }
  .header-inner { min-height: 0; gap: 8px; }
  .site-nav { gap: 8px 14px; }
  .proof-strip { grid-template-columns: 1fr; }
  .nav-cta { display: none; }
  .footer-links { grid-template-columns: 1fr; }
  .ruler-grid { grid-template-columns: 1fr; }
  .ruler-cell { border-right: none; border-bottom: 1px solid var(--rule-soft); }
  .ruler-cell:last-child { border-bottom: none; }
  .ledger-table thead { display: none; }
  .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td { display: block; width: 100%; }
  .ledger-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }
  .ledger-table tr:last-child { border-bottom: none; }
  .ledger-table th, .ledger-table td { border: none; padding: 4px 0; }
  .ledger-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .btn-primary, .btn-secondary { transition: none; } }
"""

GTM_HEAD = """  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-PQG7BMFT');</script>
  <!-- End Google Tag Manager -->"""

GTM_NOSCRIPT = """<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-PQG7BMFT" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>"""


def to_bool(value) -> bool:
    if value is True:
        return True
    return str(value or "").strip().lower() in {"true", "1", "yes"}


def _num(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    text = str(value).strip()
    if text == "":
        return None
    try:
        parsed = float(text)
    except ValueError:
        return None
    return parsed if math.isfinite(parsed) else None


def classify(row: dict) -> dict:
    """Exact rule from the delivered workflow's Check pixel dimensions & print PPI node."""
    order_id = str(row.get("order_id") or "").strip()
    pw = _num(row.get("print_width_in"))
    ph = _num(row.get("print_height_in"))
    min_ppi = _num(row.get("min_ppi"))
    if (
        not order_id
        or pw is None
        or ph is None
        or min_ppi is None
        or pw <= 0
        or ph <= 0
        or min_ppi <= 0
    ):
        raise ValueError(ERROR_TEXT)
    present = row.get("image_present")
    absent = present is False or (
        not isinstance(present, bool) and str(present).strip().lower() in {"false", "0"}
    )
    w = _num(row.get("image_width_px"))
    h = _num(row.get("image_height_px"))
    if absent or w is None or h is None or w <= 0 or h <= 0:
        return {
            "order_id": order_id,
            "print_status": "manual_review",
            "reason": "absent_image",
            "effective_ppi": None,
            "required_min_ppi": int(min_ppi) if float(min_ppi).is_integer() else min_ppi,
            "quality_note": NOTE,
        }
    direct = min(w / pw, h / ph)
    rotated = min(w / ph, h / pw)
    effective = float(f"{max(direct, rotated):.2f}")
    ready = effective >= min_ppi
    return {
        "order_id": order_id,
        "print_status": "print_ready" if ready else "insufficient_resolution",
        "reason": "meets_dimension_threshold" if ready else "below_minimum_ppi",
        "effective_ppi": effective,
        "required_min_ppi": int(min_ppi) if float(min_ppi).is_integer() else min_ppi,
        "quality_note": NOTE,
    }


def load_raw_rows() -> list[dict]:
    with SOURCE_CSV.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load_sample_rows(limit: int = SAMPLE_ROWS) -> list[dict]:
    rows = []
    for raw in load_raw_rows()[:limit]:
        out = classify(raw)
        out["raw"] = raw
        out["review_status"] = "To review" if out["print_status"] != "print_ready" else ""
        out["owner"] = ""
        out["notes"] = ""
        rows.append(out)
    return rows


def load_all_rows() -> list[dict]:
    return [classify(raw) for raw in load_raw_rows()]


def count_statuses(rows: list[dict]) -> dict:
    return {
        status: sum(1 for r in rows if r["print_status"] == status)
        for status in ("print_ready", "insufficient_resolution", "manual_review")
    }


def fmt_num(value) -> str:
    if value is None or value == "":
        return ""
    number = float(value)
    if number == 0:
        return "0"
    if number.is_integer():
        return str(int(number))
    return f"{number:.2f}".rstrip("0").rstrip(".")


def render_triage_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for r in rows:
        raw = r["raw"]
        writer.writerow([
            r["order_id"],
            "true" if to_bool(raw.get("image_present")) else "false",
            fmt_num(raw.get("image_width_px")),
            fmt_num(raw.get("image_height_px")),
            fmt_num(raw.get("print_width_in")),
            fmt_num(raw.get("print_height_in")),
            fmt_num(raw.get("min_ppi")),
            fmt_num(r["effective_ppi"]),
            r["print_status"],
            r["reason"],
            r["quality_note"],
            r["review_status"],
            r["owner"],
            r["notes"],
        ])
    return buf.getvalue()


def render_start_here(rows: list[dict]) -> str:
    counts = count_statuses(rows)
    fixture_lines = []
    for raw in FIXTURE_ROWS:
        out = classify(raw)
        fixture_lines.append(
            f"| {out['order_id']} | {'true' if to_bool(raw.get('image_present')) else 'false'} | "
            f"{fmt_num(raw.get('image_width_px')) or '-'} x {fmt_num(raw.get('image_height_px')) or '-'} | "
            f"{fmt_num(raw.get('print_width_in'))} x {fmt_num(raw.get('print_height_in'))} | "
            f"{fmt_num(raw.get('min_ppi'))} | "
            f"{fmt_num(out['effective_ppi']) or '-'} | {out['print_status']} | {out['reason']} |"
        )
    prop_lines = [f"| {name} | {kind} | {note} |" for name, kind, note in PROPERTIES]
    view_lines = [f"| {v['name']} | {v['filter']} | {v['sort']} | {v['purpose']} |" for v in VIEWS]
    return f"""# {TEMPLATE_NAME}

> Free Notion workspace template for pet portrait studios. Companion to the {PACK_NAME} on Gumroad ($79 one-time).

## What this template includes
- One database, **{DATABASE_NAME}**, seeded with {len(rows)} synthetic sample rows ({counts['print_ready']} `print_ready`, {counts['insufficient_resolution']} `insufficient_resolution`, {counts['manual_review']} `manual_review`).
- Three formula properties for Effective PPI, Print Status and Reason.
- Three views to add: **Print-Ready Queue**, **Undersized Orders** and **Manual Review**.
- One companion page, **Custom Agent - Print Triage Watch**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the files from the template zip: `Start Here.md`, `{AGENT_PAGE}` and `{DATABASE_NAME}.csv`. Notion creates this page, the agent page and a database page from the CSV.
2. Drag the **{DATABASE_NAME}** database into this page.
3. Set the property types from the table below. The imported CSV already contains computed values so the queues work immediately.
4. Replace the three computed columns with live formulas: change **Effective PPI**, **Print Status** and **Reason** to Formula properties and paste the expressions from the Formulas section. Notion then calculates new rows automatically.
5. Add the three views with the filters and sorts in the Views section.
6. Optional: open **Custom Agent - Print Triage Watch** and paste its instructions into a Notion Custom Agent connected to this page and the {DATABASE_NAME} database.

## Properties
| Property | Type | Notes |
| --- | --- | --- |
{chr(10).join(prop_lines)}

## Formulas
Paste these expressions into Notion Formula properties:

```
Effective PPI = {EFFECTIVE_PPI_FORMULA}
Print Status = {PRINT_STATUS_FORMULA}
Reason = {REASON_FORMULA}
```

The rule in prose: `effective_ppi = round(max(min(width / print_width, height / print_height), min(width / print_height, height / print_width)), 2)`. The direct and rotated orientation matches are both checked, and the larger effective PPI wins.

## Views
| View | Filter | Sort | Purpose |
| --- | --- | --- | --- |
{chr(10).join(view_lines)}

## How the rule works
1. Validate the row: require `order_id` and positive `print_width_in`, `print_height_in` and `min_ppi`. The companion n8n workflow stops on bad print dimensions with: `{ERROR_TEXT}`.
2. If the image is absent, or the pixel width or height is missing or not positive, the row becomes `manual_review` with reason `absent_image` and a blank Effective PPI.
3. Otherwise compute effective PPI from the width and height against the ordered print size in inches, testing both direct and rotated orientation.
4. If effective PPI is greater than or equal to Min PPI, the row becomes `print_ready` with reason `meets_dimension_threshold`.
5. If effective PPI is below Min PPI, the row becomes `insufficient_resolution` with reason `below_minimum_ppi`.

## Built-in test rows
| Order ID | Image Present | Image (px) | Print (in) | Min PPI | Effective PPI | Print Status | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(fixture_lines)}

These three rows match `expected_output.json` in the $79 pack: ORD-1001 is 300 PPI and print_ready, ORD-1002 is 100 PPI and insufficient_resolution, and ORD-1003 has no image and is manual_review with reason absent_image.

## Use your own authorized export
Map your CSV export to these columns: `order_id, image_present, image_width_px, image_height_px, print_width_in, print_height_in, min_ppi`. Keep one row per order. Use an authorized export or your own production records; do not pull images from sites that forbid it. `print_width_in`, `print_height_in` and `min_ppi` must be greater than 0. Blank dimensions are allowed only when `image_present` is false. A row with an order ID and invalid print dimensions should be fixed before import because the companion n8n workflow stops with `{ERROR_TEXT}`.

## Quality Note
Every output row carries the fixed note: `{NOTE}`. The template checks pixel dimensions against print size only. It does not open image files and does not measure sharpness, lighting, color profile or aesthetic quality.

## Limits and disclosure
- The {len(rows)} sample rows are synthetic and fictional. The $79 pack ships the full 450-row synthetic sample ({269} print_ready, {135} insufficient_resolution, {46} manual_review).
- No AI image generator, print-fulfillment API, visual quality inspection model, live data feed, credentials or vendor integration is included.
- Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.
- Print specifications and minimum PPI requirements vary by print vendor and product. Confirm them before routing orders.
- Designed with the help of AI tools and verified in code.

## Attribution and full pack
The companion $79 one-time pack includes the offline 3-node n8n workflow, the 450-row synthetic CSV, 3 expected output items, the Notion blueprint, the ROI calculator CSV and `PLAYBOOK.md`: [Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad]({GUMROAD_URL})

Template version 1.0, checked {TODAY}.
"""


def render_agent_page(rows: list[dict]) -> str:
    counts = count_statuses(rows)
    return f"""# Custom Agent - Print Triage Watch

Use this page as the instruction source for a Notion Custom Agent that reviews the **{DATABASE_NAME}** database. Create the agent in Notion, connect this page and the database, then paste the Instructions section below into the agent instructions field.

## Instructions for the Notion Custom Agent
You are {AGENT_NAME}, a read-only print-readiness assistant for the {DATABASE_NAME} database on this page.

### Scope
- Read only the {DATABASE_NAME} database and the pages in this workspace template.
- Do not browse the web, open external images, call image generators or print-fulfillment APIs, or use outside numbers unless the user explicitly connects them and asks for it.
- Never invent an order ID, pixel dimension, print size, minimum PPI, effective PPI, status or reason.

### Daily triage steps
1. Read every row in {DATABASE_NAME}. Use the stored values as written.
2. Re-check the rule on the rows you report: effective PPI is the larger of min(width / print width, height / print height) and min(width / print height, height / print width), rounded to 2 decimals. An absent image or missing pixel dimensions is `manual_review` with reason `absent_image`. A present image with effective PPI at least Min PPI is `print_ready` with reason `meets_dimension_threshold`. A present image below Min PPI is `insufficient_resolution` with reason `below_minimum_ppi`.
3. Report counts for all three statuses.
4. List `Undersized Orders` sorted by Effective PPI ascending, up to 10 rows, with Order ID, pixel dimensions, print size, Min PPI, Effective PPI and a suggested next step marked as a draft.
5. List every `Manual Review` row with Order ID, print size and what is missing (absent image, missing width or missing height).
6. If a row has a missing Order ID or a non-positive Print Width (in), Print Height (in) or Min PPI, put it under `Needs data check` and do not classify it.

### Output format
Return four short sections: `Summary` (status counts), `Print-ready queue` (Order ID list), `Undersized orders to review` (markdown table) and `Manual review` (markdown table). Add `Needs data check` only when such rows exist. Keep each suggested next step as a draft for a human, not an instruction that the agent itself will execute.

### Guardrails
- Read-only by default. Do not edit statuses, owners or notes, and do not send email, Slack messages or notices without explicit approval from a person in the conversation.
- Do not claim visual print quality, sharpness, lighting, color profile or aesthetic quality. Say that the status is based on pixel dimensions only.
- Do not say the data is live or scraped. Say it is the data in {DATABASE_NAME}, which is synthetic in the sample and comes from the user's own export when replaced.
- Do not recommend an image generator or print vendor unless the user asks; you do not have access to their production plan.
- If asked for a recommendation, separate the observed dimensions from the suggested action.

### Tested example (built-in fixture rows)
For the 3-row fixture the expected summary is: 1 `print_ready` (ORD-1001, 2400 x 3000 px for 8 x 10 in, 300 PPI, reason meets_dimension_threshold), 1 `insufficient_resolution` (ORD-1002, 800 x 1000 px for 8 x 10 in, 100 PPI, reason below_minimum_ppi) and 1 `manual_review` (ORD-1003, no image, reason absent_image).

## Sample prompts
- Run the daily print triage on {DATABASE_NAME}.
- Which orders fall below their minimum PPI right now, and by how much?
- Draft an internal replacement-image request list for the undersized orders. Do not send anything.

## Limits
- Notion Custom Agents and AI features depend on your Notion plan and available AI credits.
- The agent works on the rows in {DATABASE_NAME}. It does not open image files or measure print quality.
- The {len(rows)} sample rows contain {counts['print_ready']} print_ready, {counts['insufficient_resolution']} insufficient_resolution and {counts['manual_review']} manual_review rows.
"""


def render_readme(rows: list[dict]) -> str:
    counts = count_statuses(rows)
    full = count_statuses(load_all_rows())
    return f"""# Notion Marketplace package: {PACK_NAME}

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `{ENGINE_PRODUCT_ID}`, target asset `{SLUG}`, live checkout {GUMROAD_URL}).

## Why this package exists
The live $79 Gumroad listing already promises a "Notion Blueprint & ROI Calculator" with
structured review views, and the delivered V2 `NOTION_TEMPLATE.md` is a {SHIPPED_STUB_BYTES}-byte,
{SHIPPED_STUB_LINES}-line outline naming Print-Ready Queue, Undersized Orders and Manual Review
with no database properties, formulas, sample rows, setup steps or duplicable Notion page. This
package replaces that gap with a production-ready free Notion template kit and a public
preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property types, formulas, view definitions, the tested rule, limits and one clean attribution link.
- `template/{DATABASE_NAME}.csv`: 24 synthetic sample rows (first 24 rows of the delivered 450-row synthetic sample: {counts['print_ready']} print_ready, {counts['insufficient_resolution']} insufficient_resolution, {counts['manual_review']} manual_review).
- `template/{AGENT_PAGE}`: read-only Notion Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the three import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
{CANONICAL}
Files are published there on merge (GitHub Pages).

## Verified facts
- Live Gumroad listing read through the Gumroad API on {TODAY}: {PACK_NAME}, $79 one-time, published true, 0 sales, original ZIP {ORIGINAL_ZIP_BYTES} bytes ({ORIGINAL_ZIP_SHA256}) and V2 ZIP {REFRESH_ZIP_BYTES} bytes ({REFRESH_ZIP_SHA256}).
- Delivered V2 `NOTION_TEMPLATE.md` hash: {SHIPPED_STUB_SHA256} ({SHIPPED_STUB_BYTES} bytes, {SHIPPED_STUB_LINES} lines).
- Delivered workflow node `Check pixel dimensions & print PPI` run offline with `scripts/run_n8n_code_node.mjs` on the built-in 3-row fixture matches `expected_output.json` (ORD-1001 print_ready 300; ORD-1002 insufficient_resolution 100; ORD-1003 manual_review absent_image).
- The same node labels all 450 sample rows: {full['print_ready']} print_ready, {full['insufficient_resolution']} insufficient_resolution, {full['manual_review']} manual_review.
- The Notion formula mirror was checked against the workflow on the 24-row template sample and all 450 rows (see `tests/test_notion_pet_portrait_template.py`).

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `{TEMPLATE_NAME}`, import the three files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, and add the three views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout {GUMROAD_URL}.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to {GUMROAD_URL} ($79 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on {TODAY}: original content, standalone page, clear instructions, no spam or advertisements, accurate description and screenshots, free listing allowed, third-party payment links supported. See `docs/notion-templates/{SLUG}/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $79).
"""


def render_listing(rows: list[dict]) -> dict:
    counts = count_statuses(rows)
    return {
        "destination": "Notion Marketplace (Templates and Community AI Agents)",
        "creatorProfile": "https://app.notion.com/profile",
        "creatorDashboard": "https://app.notion.com/profile/templates",
        "updatedAt": TODAY,
        "product": {
            "source": "factory_bundles",
            "slug": SLUG,
            "engineProductId": ENGINE_PRODUCT_ID,
            "name": PACK_NAME,
            "priceUsd": PACK_PRICE_USD,
            "checkoutUrl": GUMROAD_URL,
            "gumroadPermalink": "lnempj",
            "liveAsset": GUMROAD_URL,
        },
        "submission": {
            "status": "staged",
            "type": "free",
            "templateName": TEMPLATE_NAME,
            "templateSiteUrl": None,
            "marketplaceUrl": None,
            "category": "Work",
            "categoryCandidate": "Operations",
            "language": "en-US",
            "priceUsd": 0,
            "sellWith": None,
            "thirdPartyPaymentSupported": True,
            "accessLocking": "Open",
            "emailRequirement": "None",
            "shortDescription": SHORT_DESCRIPTION,
            "fullDescription": FULL_DESCRIPTION,
            "tags": TAGS,
            "screenshots": [],
            "screenshotPlan": [
                "Published template home with the Start Here callout and attribution block (desktop 1920x1200 and mobile 1125x2436).",
                "Print Order Triage table view with the Print Status column visible.",
                "Print-Ready Queue view filtered to print_ready orders, sorted by Order ID.",
                "Undersized Orders and Manual Review views with Effective PPI and Reason visible.",
            ],
            "attributionUrl": GUMROAD_URL,
            "attributionPlacement": "One clean link in the Start Here attribution section and visible links to the exact offer on the public preview page.",
        },
        "template": {
            "name": TEMPLATE_NAME,
            "pageType": "standalone page",
            "database": {
                "name": DATABASE_NAME,
                "sampleRows": SAMPLE_ROWS,
                "sampleSource": "first 24 rows of the delivered 450-row synthetic sample",
                "columns": CSV_COLUMNS,
            },
            "formulas": {
                "Effective PPI": EFFECTIVE_PPI_FORMULA,
                "Print Status": PRINT_STATUS_FORMULA,
                "Reason": REASON_FORMULA,
            },
            "views": VIEWS,
            "agent": {
                "name": AGENT_NAME,
                "page": AGENT_PAGE,
                "readOnly": True,
            },
            "downloadZip": CANONICAL + ZIP_FILENAME,
        },
        "premise": {
            "checkedOn": TODAY,
            "duplicateCheck": {
                "method": "Live Notion template search __NEXT_DATA__ read on 2026-12-24 for templates, agents, skills and creators",
                "queries": {
                    "benthepythondev": {"templates": 0, "agents": 0, "skills": 0, "creators": 0},
                    "instant preview ai pet portrait": {"templates": 0, "agents": 0, "skills": 0},
                    "pet portrait print readiness": {"templates": 0, "agents": 0, "skills": 0},
                    "pet portrait order tracker": {"templates": 0, "agents": 0, "skills": 0},
                    "pet portrait studio": {"templates": 0, "agents": 0, "skills": 0},
                    "pet portrait": {"templates": 1, "agents": 0, "skills": 0, "matching": 0},
                    "pet business": {"templates": 95, "agents": 0, "skills": 0, "matching": 0},
                    "print order": {"templates": 246, "agents": 1, "skills": 18, "matching": 0},
                    "print resolution check": {"templates": 23, "agents": 0, "skills": 0, "matching": 0},
                    "print ready orders": {"templates": 89, "agents": 0, "skills": 0, "matching": 0},
                },
                "result": "No existing Notion template or agent for pet portrait print-readiness triage from this pack or creator. One generic pet-portrait result (Artist Commission Tracker) and generic print-on-demand trackers exist, but none implements the pixel-dimension and PPI classifier.",
            },
            "newListing": True,
        },
        "rulesChecked": [
            "https://www.notion.com/help/selling-on-marketplace",
            "https://www.notion.com/help/template-gallery-guidelines-and-terms",
            "https://www.notion.com/help/getting-featured-in-the-template-gallery",
            "https://www.notion.com/help/template-localization-on-marketplace",
            "https://www.notion.com/help/import-data-into-notion",
            "https://www.notion.com/help/duplicate-public-pages",
            "https://www.notion.com/help/formula-syntax",
        ],
        "rightsAndCompliance": {
            "originalContent": True,
            "rights": "Synthetic sample rows and original template text from our own $79 pack; no third-party brand, logo, screenshot or copied template content.",
            "spamFree": True,
            "standalonePage": True,
            "clearInstructions": True,
            "limitationsDisclosed": True,
            "aiAssisted": True,
        },
        "blocker": {
            "reason": "Notion Marketplace publish and creator-dashboard submission require a signed-in Notion account; no Notion token, cookie session or saved browser profile exists in the engine.",
            "owner": "Ben",
            "needsBenStep": "Log in to Notion once (cookies session web_notion_com)",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
        "templateSampleCounts": counts,
    }


def render_status(rows: list[dict]) -> dict:
    sample_counts = count_statuses(rows)
    full_counts = count_statuses(load_all_rows())
    fixture = [classify(raw) for raw in FIXTURE_ROWS]
    return {
        "product": SLUG,
        "source": "factory_bundles",
        "engineProductId": ENGINE_PRODUCT_ID,
        "destination": "Notion Marketplace Templates & Community AI Agents",
        "updatedAt": TODAY,
        "lifecycle": {
            "staged": {
                "status": True,
                "path": f"products/{SLUG}/notion/",
                "publicPreview": CANONICAL,
                "verifiedBy": "tests/test_notion_pet_portrait_template.py",
            },
            "submitted": {
                "status": False,
                "submittedAt": None,
                "destinationTemplateId": None,
                "note": "No upload, post, signup or outreach was performed. Submission needs a signed-in Notion account in the engine live browser (session web_notion_com).",
            },
            "verified_public": {
                "status": False,
                "verifiedAt": None,
                "publicBuyerUrl": None,
                "note": "Only a public https://www.notion.com/templates/<slug> page for this exact template counts as live. Direct GitHub Pages preview is not a Notion Marketplace listing.",
            },
        },
        "outcomes": {
            "referral": {
                "count": 0,
                "sourceParam": "utm_source=notion_template_kit",
            },
            "first_use": {
                "count": 0,
                "definition": "Notion template duplications (public marketplaceListing.installation_count) plus direct kit downloads; record separately once live.",
            },
            "paid": {
                "count": 0,
                "currency": "USD",
                "grossRevenue": 0,
            },
        },
        "eligibility": {
            "fit": True,
            "fitReason": "The paid pack names a Notion workspace blueprint with Print-Ready Queue, Undersized Orders and Manual Review; the delivered 6-line stub was replaced with a real importable database, three formulas, views setup and a Custom Agent brief. Free listing is eligible with passive native search discovery and no Stripe onboarding.",
            "platformLimits": "Free listing, standalone page, clear instructions, no spam, third-party payment link supported via Sell with; paid direct checkout needs waitlist and Stripe onboarding, which this package deliberately avoids by listing free with one clean attribution link.",
            "duplicateListing": "No matching template or agent on Notion Marketplace search (2026-12-24); see listing.json premise.",
            "approvalsPauses": "Listing review by Notion and Ben's Notion login are external; no account, token or listing was created in this job.",
        },
        "verified": {
            "liveGumroad": {
                "url": GUMROAD_URL,
                "priceUsd": PACK_PRICE_USD,
                "published": True,
                "salesCount": 0,
                "originalZipBytes": ORIGINAL_ZIP_BYTES,
                "originalZipSha256": ORIGINAL_ZIP_SHA256,
                "refreshZipBytes": REFRESH_ZIP_BYTES,
                "refreshZipSha256": REFRESH_ZIP_SHA256,
                "notionStubBytes": SHIPPED_STUB_BYTES,
                "notionStubLines": SHIPPED_STUB_LINES,
                "notionStubSha256": SHIPPED_STUB_SHA256,
                "checkedOn": TODAY,
            },
            "workflowParity": {
                "builtInRows": 3,
                "fullSampleRows": 450,
                "counts": full_counts,
                "fixture": [
                    {
                        "order_id": r["order_id"],
                        "print_status": r["print_status"],
                        "reason": r["reason"],
                        "effective_ppi": r["effective_ppi"],
                    }
                    for r in fixture
                ],
                "harness": "scripts/run_n8n_code_node.mjs",
            },
            "templateSample": {
                "rows": len(rows),
                "counts": sample_counts,
            },
        },
        "blocker": {
            "reason": "Notion login is not held by the engine; publish and submission need Ben's Notion account.",
            "owner": "Ben",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def render_llms() -> str:
    return f"""# {TITLE}

> Free Notion workspace template for pet portrait studios that triages print orders by explicit pixel dimensions and target minimum PPI. Pairs with the $79 {PACK_NAME} on Gumroad.

Canonical URL: {CANONICAL}
Companion pack: {GUMROAD_URL} ($79 one-time)
Checked: {TODAY}

## What it does
- One Notion database, {DATABASE_NAME}, seeded with 24 synthetic sample rows.
- Three Notion formulas: Effective PPI, Print Status and Reason.
- Three views: Print-Ready Queue, Undersized Orders and Manual Review.
- One read-only Custom Agent instruction page, Custom Agent - Print Triage Watch.
- Rule: effective PPI is the larger of min(width / print width, height / print height) and min(width / print height, height / print width), rounded to 2 decimals. If the image is present and effective PPI is at least Min PPI, the row is print_ready (meets_dimension_threshold). If the image is present below Min PPI, the row is insufficient_resolution (below_minimum_ppi). An absent image or missing pixel dimensions becomes manual_review (absent_image).
- 24-row sample counts: 13 print_ready, 8 insufficient_resolution, 3 manual_review.
- Full 450-row sample in the $79 pack: 269 print_ready, 135 insufficient_resolution, 46 manual_review.

## Files
- [Start Here]({CANONICAL}start-here.md): setup steps, properties, formulas, views, tested rows and limits.
- [Print Order Triage sample CSV]({CANONICAL}{SAMPLE_CSV_NAME}): 24 synthetic rows with computed columns.
- [Custom Agent - Print Triage Watch]({CANONICAL}custom-agent-print-triage-watch.md): read-only Notion Custom Agent instructions.
- [Notion template zip]({CANONICAL}{ZIP_FILENAME}): three-file import kit for Notion Settings -> Import -> Markdown & CSV.
- [Full pack on Gumroad]({GUMROAD_URL}): $79 one-time V2 pack with the offline 3-node n8n workflow, 450-row synthetic CSV, 3 expected output items, ROI calculator CSV and PLAYBOOK.md.

## Limits
Synthetic sample only. No AI image generator, print-fulfillment API, visual quality inspection model, live data feed, credentials or vendor integration is included. Evaluates pixel dimensions against print size only; never infers blur, lighting, color profile or aesthetic quality. The Notion Marketplace listing is staged and is not yet live.
"""


def render_page(rows: list[dict]) -> str:
    counts = count_statuses(rows)
    full_counts = count_statuses(load_all_rows())
    fixture = [classify(raw) for raw in FIXTURE_ROWS]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": TITLE, "item": CANONICAL},
                ],
            },
            {
                "@type": "WebPage",
                "@id": CANONICAL,
                "url": CANONICAL,
                "name": TITLE,
                "description": META_DESC,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "inLanguage": "en-US",
                "about": {"@id": CANONICAL + "#template"},
                "mainEntity": {"@id": CANONICAL + "#faq"},
                "isPartOf": {"@type": "WebSite", "name": "benthepythondev00.github.io", "url": f"{SITE_ORIGIN}/"},
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#template",
                "name": TEMPLATE_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Notion",
                "url": CANONICAL,
                "downloadUrl": CANONICAL + ZIP_FILENAME,
                "description": DIRECT_ANSWER,
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": CANONICAL,
                },
                "featureList": [
                    f"{DATABASE_NAME} Notion database with 24 synthetic sample rows",
                    "Three Notion formulas: Effective PPI, Print Status and Reason",
                    "Three view definitions: Print-Ready Queue, Undersized Orders, Manual Review",
                    "Custom Agent - Print Triage Watch read-only triage instructions",
                    "Start Here setup page and deterministic import zip",
                ],
                "keywords": ", ".join(TAGS),
                "mentions": {"@id": GUMROAD_URL},
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#companion-pack",
                "name": PACK_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, CSV",
                "url": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": "Live $79 one-time Gumroad pack with an offline 3-node n8n workflow, 450 synthetic rows, 3 expected output items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md. All orders are synthetic; no AI image generator, print-fulfillment API or visual quality inspection model is included.",
                "offers": {
                    "@type": "Offer",
                    "price": "79.00",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "FAQPage",
                "@id": CANONICAL + "#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in FAQ
                ],
            },
        ],
    }
    json_ld = json.dumps(graph, ensure_ascii=False)
    fixture_rows_html = []
    for raw, out in zip(FIXTURE_ROWS, fixture):
        if to_bool(raw.get("image_present")):
            spec_text = (
                f"image present: {fmt_num(raw.get('image_width_px'))} x {fmt_num(raw.get('image_height_px'))} px "
                f"for {fmt_num(raw.get('print_width_in'))} x {fmt_num(raw.get('print_height_in'))} in print "
                f"at min {fmt_num(raw.get('min_ppi'))} PPI"
            )
        else:
            spec_text = (
                f"no image supplied for {fmt_num(raw.get('print_width_in'))} x {fmt_num(raw.get('print_height_in'))} in "
                f"print at min {fmt_num(raw.get('min_ppi'))} PPI"
            )
        fixture_rows_html.append(
            "<article class=\"fixture-ticket\">"
            f"<div class=\"ticket-head\"><strong>{html.escape(out['order_id'])}</strong>"
            f"<span class=\"status-tag status-{out['print_status']}\">{out['print_status']}</span></div>"
            f"<p class=\"ticket-spec\">{spec_text}</p>"
            f"<p class=\"ticket-result\">Effective PPI: {fmt_num(out['effective_ppi']) or '-'} | Reason: {out['reason']}</p>"
            "</article>"
        )
    sample_rows_html = []
    for r in rows:
        raw = r["raw"]
        sample_rows_html.append(
            "<tr>"
            f"<td data-label=\"Order ID\" class=\"num\">{html.escape(r['order_id'])}</td>"
            f"<td data-label=\"Image Present\">{'true' if to_bool(raw.get('image_present')) else 'false'}</td>"
            f"<td data-label=\"Image Width (px)\" class=\"num\">{fmt_num(raw.get('image_width_px')) or '-'}</td>"
            f"<td data-label=\"Image Height (px)\" class=\"num\">{fmt_num(raw.get('image_height_px')) or '-'}</td>"
            f"<td data-label=\"Print Width (in)\" class=\"num\">{fmt_num(raw.get('print_width_in'))}</td>"
            f"<td data-label=\"Print Height (in)\" class=\"num\">{fmt_num(raw.get('print_height_in'))}</td>"
            f"<td data-label=\"Min PPI\" class=\"num\">{fmt_num(raw.get('min_ppi'))}</td>"
            f"<td data-label=\"Effective PPI\" class=\"num\">{fmt_num(r['effective_ppi']) or '-'}</td>"
            f"<td data-label=\"Print Status\"><span class=\"status-tag status-{r['print_status']}\">{r['print_status']}</span></td>"
            f"<td data-label=\"Reason\"><span class=\"reason-code\">{html.escape(r['reason']).replace('_', '_<wbr>')}</span></td>"
            "</tr>"
        )
    spec_cells = "".join(
        f"<div class=\"ruler-cell\"><strong>{spec}</strong><span>{ppi}</span><span>needs {px}</span></div>"
        for spec, ppi, px in PRINT_SPECS
    )
    prop_lines = "\n".join(
        f"<tr><td><strong>{html.escape(name)}</strong></td><td>{html.escape(kind)}</td><td>{html.escape(note)}</td></tr>"
        for name, kind, note in PROPERTIES
    )
    view_lines = "\n".join(
        f"<tr><td><strong>{html.escape(v['name'])}</strong></td><td>{html.escape(v['filter'])}</td><td>{html.escape(v['sort'])}</td><td>{html.escape(v['purpose'])}</td></tr>"
        for v in VIEWS
    )
    faq_html = "\n".join(
        f"<article class=\"faq-item\"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></article>"
        for q, a in FAQ
    )
    formulas_html = html.escape(
        f"Effective PPI = {EFFECTIVE_PPI_FORMULA}\nPrint Status = {PRINT_STATUS_FORMULA}\nReason = {REASON_FORMULA}"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(TITLE)}</title>
  <meta name="description" content="{html.escape(META_DESC)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/plain" href="{CANONICAL}llms.txt" title="LLM summary">
  <link rel="alternate" type="text/markdown" href="{CANONICAL}start-here.md" title="Notion Start Here page">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(TITLE)}">
  <meta property="og:description" content="{html.escape(META_DESC)}">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:image" content="{CANONICAL}og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(TITLE)}">
  <meta name="twitter:description" content="{html.escape(META_DESC)}">
  <meta name="twitter:image" content="{CANONICAL}og.png">
  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="style.css">
  <script type="application/ld+json">{json_ld}</script>
{GTM_HEAD}
</head>
<body>
{GTM_NOSCRIPT}
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{SITE_ORIGIN}/">
      <span class="brand-mark" aria-hidden="true">PP</span>
      <span class="brand-name">Pet Portrait Print Ops</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="#rule">Rule</a>
      <a href="#sample">Sample ledger</a>
      <a href="#setup">Notion setup</a>
      <a href="#agent">Custom Agent</a>
      <a href="#pack">Full pack</a>
    </nav>
    <a class="nav-cta" href="{ZIP_FILENAME}" download>Download free kit</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Home</a> / <span>Free Notion pet portrait print-readiness template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Print-ready pet portraits in Notion</h1>
        <div class="cta-row">
          <a class="btn-primary" href="{ZIP_FILENAME}" download data-cta="download-kit-hero">Download the free Notion kit (.zip)</a>
          <a class="btn-secondary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-hero" data-pack-slug="{SLUG}" data-pack-price="79" rel="noopener">Get the full $79 pack on Gumroad</a>
        </div>
        <div class="answer-block" id="buyer-answer" aria-label="Direct answer">
          <h2>What is this free Notion template?</h2>
          <p>{html.escape(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: live Gumroad listing <a href="{GUMROAD_URL}" rel="noopener">/l/lnempj</a> (checked {TODAY}) and the delivered V2 workflow audit ({TODAY}).</p>
        </div>
      </div>

      <aside class="spec-box" aria-label="Template facts">
        <div class="spec-box-head">
          <span class="spec-price">Free</span>
          <span class="spec-term">Notion template kit</span>
        </div>
        <dl class="spec-dl">
          <dt>Template</dt><dd>{TEMPLATE_NAME}</dd>
          <dt>Database seed</dt><dd>24 synthetic sample rows</dd>
          <dt>Views</dt><dd>3 queues (setup steps included)</dd>
          <dt>Formulas</dt><dd>Effective PPI, Print Status, Reason</dd>
          <dt>Agent brief</dt><dd>{AGENT_NAME}, read-only triage</dd>
          <dt>Companion pack</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-spec" data-pack-slug="{SLUG}" data-pack-price="79" rel="noopener">$79 one-time on Gumroad</a></dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{ZIP_FILENAME}" download data-cta="download-kit-spec">Download the template files</a>
        <p class="spec-note">Synthetic sample only. The Notion Marketplace listing is staged until account login; this direct kit is the same tested files.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">24 rows</span><span class="proof-lbl">Synthetic sample rows in the CSV</span></div>
    <div class="proof-cell"><span class="proof-val">3 views</span><span class="proof-lbl">Print-ready, undersized, manual review</span></div>
    <div class="proof-cell"><span class="proof-val">450 rows</span><span class="proof-lbl">Full synthetic sample in the $79 pack</span></div>
    <div class="proof-cell"><span class="proof-val">$79</span><span class="proof-lbl">One-time companion pack on Gumroad</span></div>
  </section>

  <section class="band" id="rule" aria-labelledby="rule-h">
    <div class="wrap">
      <h2 id="rule-h">Test the exact rule on one print order</h2>
      <p class="lede">Prefilled with built-in order ORD-1001. This uses the same arithmetic as the delivered n8n Code node and the Notion formulas. It runs in your browser and sends nothing.</p>
      <div class="rule-grid">
        <div class="print-check">
          <h3>Print-readiness checker</h3>
          <p class="hint">Enter explicit pixel dimensions and the ordered print size. Missing dimensions or an absent image route to manual_review.</p>
          <form id="rule-check-form" novalidate>
            <div class="check-grid">
              <div class="check-field"><label for="rc-present">Image present</label><select id="rc-present" name="image_present"><option value="true" selected>true</option><option value="false">false</option></select></div>
              <div class="check-field"><label for="rc-width">Image width (px)</label><input id="rc-width" name="image_width_px" type="number" step="1" min="1" value="2400"></div>
              <div class="check-field"><label for="rc-height">Image height (px)</label><input id="rc-height" name="image_height_px" type="number" step="1" min="1" value="3000"></div>
              <div class="check-field"><label for="rc-pw">Print width (in)</label><input id="rc-pw" name="print_width_in" type="number" step="0.01" min="0.01" value="8"></div>
              <div class="check-field"><label for="rc-ph">Print height (in)</label><input id="rc-ph" name="print_height_in" type="number" step="0.01" min="0.01" value="10"></div>
              <div class="check-field"><label for="rc-minppi">Min PPI</label><input id="rc-minppi" name="min_ppi" type="number" step="1" min="1" value="300"></div>
            </div>
            <div class="check-output" aria-live="polite">
              <div><span>Effective PPI</span><strong id="rc-ppi">300</strong></div>
              <div><span>Print Status</span><strong id="rc-status">print_ready</strong></div>
              <div><span>Reason</span><strong id="rc-reason">meets_dimension_threshold</strong></div>
            </div>
            <p class="check-note" id="rc-note">{NOTE}</p>
            <p class="form-error" id="rc-error" role="alert"></p>
          </form>
        </div>

        <div class="panel-sheet">
          <div class="ledger-head">
            <h3>Built-in 3-row fixture output</h3>
            <span class="ledger-tag">matches expected_output.json</span>
          </div>
          <div class="fixture-list">
            {''.join(fixture_rows_html)}
          </div>
          <p class="source-line">ORD-1001 is present at 2400 x 3000 px for an 8 x 10 in print with a 300 PPI minimum, so it is 300 PPI and print_ready. ORD-1002 is 800 x 1000 px, so it is 100 PPI and insufficient_resolution. ORD-1003 has no image, so it is manual_review with reason absent_image. Expected output read from the delivered pack file.</p>
          <div class="ruler">
            <h3>Print-size reference from the delivered sample specs</h3>
            <div class="ruler-grid">{spec_cells}</div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample" aria-labelledby="sample-h">
    <div class="wrap">
      <h2 id="sample-h">The 24-row synthetic sample ledger</h2>
      <p class="lede">First 24 rows of the delivered 450-row synthetic sample, already labeled with the exact rule. Counts: {counts['print_ready']} print_ready, {counts['insufficient_resolution']} insufficient_resolution, {counts['manual_review']} manual_review. Download the same data as CSV: <a href="{SAMPLE_CSV_NAME}" download>{SAMPLE_CSV_NAME}</a>.</p>
      <div class="table-wrap">
        <table class="ledger-table" id="sample-ledger">
          <thead>
            <tr>
              <th scope="col">Order ID</th>
              <th scope="col">Image Present</th>
              <th scope="col">Image Width (px)</th>
              <th scope="col">Image Height (px)</th>
              <th scope="col">Print Width (in)</th>
              <th scope="col">Print Height (in)</th>
              <th scope="col">Min PPI</th>
              <th scope="col">Effective PPI</th>
              <th scope="col">Print Status</th>
              <th scope="col">Reason</th>
            </tr>
          </thead>
          <tbody>
            {''.join(sample_rows_html)}
          </tbody>
        </table>
      </div>
      <p class="source-line">All rows are synthetic and fictional. The $79 pack carries the full 450-row sample ({full_counts['print_ready']} print_ready, {full_counts['insufficient_resolution']} insufficient_resolution, {full_counts['manual_review']} manual_review), the offline 3-node n8n workflow, 3 expected output items, the ROI calculator CSV and PLAYBOOK.md.</p>
    </div>
  </section>

  <section class="band" id="setup" aria-labelledby="setup-h">
    <div class="wrap">
      <h2 id="setup-h">Set up the template in Notion</h2>
      <p class="lede">Import three files, set the property types, paste three formulas and add the three views. About five minutes in Notion on desktop or web.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Import and setup steps</h3>
          <ol class="check-list">
            <li>Open <strong>Settings -&gt; Import -&gt; Markdown &amp; CSV</strong> in Notion and import the files from the template zip: <code>Start Here.md</code>, <code>{AGENT_PAGE}</code> and <code>{DATABASE_NAME}.csv</code>. Notion creates this page, the agent page and a database page from the CSV.</li>
            <li>Drag the <strong>{DATABASE_NAME}</strong> database into this page.</li>
            <li>Set the property types from the table below. The imported CSV already contains computed values so the queues work immediately.</li>
            <li>Replace the three computed columns with live formulas: change <strong>Effective PPI</strong>, <strong>Print Status</strong> and <strong>Reason</strong> to Formula properties and paste the expressions beside this list. Notion then calculates new rows automatically.</li>
            <li>Add the three views with the filters and sorts in the Views table below.</li>
            <li>Optional: open <strong>{AGENT_PAGE}</strong> and paste its instructions into a Notion Custom Agent connected to this page and the {DATABASE_NAME} database.</li>
          </ol>
        </div>
        <div class="panel-sheet">
          <h3>Formulas</h3>
          <p>Paste these expressions into Notion Formula properties:</p>
          <pre class="code-well"><code>{formulas_html}</code></pre>
          <p>The direct and rotated orientation matches are both checked, and the larger effective PPI wins. The result is rounded to 2 decimals.</p>
          <p>The formula rule is <code>effective_ppi = round(max(min(width / print_width, height / print_height), min(width / print_height, height / print_width)), 2)</code>.</p>
        </div>
      </div>
      <h3 class="sub-h">Views</h3>
      <div class="table-wrap">
        <table class="data-table views-table">
          <thead>
            <tr><th scope="col">View</th><th scope="col">Filter</th><th scope="col">Sort</th><th scope="col">Purpose</th></tr>
          </thead>
          <tbody>
            {view_lines}
          </tbody>
        </table>
      </div>
      <h3 class="sub-h">Properties</h3>
      <div class="table-wrap">
        <table class="data-table properties-table">
          <thead>
            <tr><th scope="col">Property</th><th scope="col">Type</th><th scope="col">Notes</th></tr>
          </thead>
          <tbody>
            {prop_lines}
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" id="agent" aria-labelledby="agent-h">
    <div class="wrap">
      <h2 id="agent-h">A read-only Custom Agent brief for daily triage</h2>
      <p class="lede">The kit includes <a href="custom-agent-print-triage-watch.md">Custom Agent - Print Triage Watch.md</a>, a read-only instruction page for a Notion Custom Agent connected to {DATABASE_NAME}.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What the agent does</h3>
          <ul class="check-list">
            <li>Reads every row in {DATABASE_NAME} and reports counts for print_ready, insufficient_resolution and manual_review.</li>
            <li>Lists Undersized Orders sorted by Effective PPI ascending with a suggested next step marked as a draft for a person.</li>
            <li>Lists Manual Review rows and calls out an absent image or missing pixel dimensions.</li>
          </ul>
          <h3>Guardrails built into the brief</h3>
          <ul class="check-list">
            <li>Read-only by default: no edits, emails or notices without explicit human approval.</li>
            <li>No web browsing, image generation or print-fulfillment calls; never invents an order, dimension, status or reason.</li>
            <li>States that data is the user's own export or the synthetic sample, not live or scraped.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Tested example (built-in fixture rows)</h3>
          <div class="fixture-list">
            <article class="fixture-ticket"><div class="ticket-head"><strong>ORD-1001</strong><span class="status-tag status-print_ready">print_ready</span></div><p class="ticket-result">Effective PPI: 300 | Reason: meets_dimension_threshold</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>ORD-1002</strong><span class="status-tag status-insufficient_resolution">insufficient_resolution</span></div><p class="ticket-result">Effective PPI: 100 | Reason: below_minimum_ppi</p></article>
            <article class="fixture-ticket"><div class="ticket-head"><strong>ORD-1003</strong><span class="status-tag status-manual_review">manual_review</span></div><p class="ticket-result">Effective PPI: - | Reason: absent_image</p></article>
          </div>
          <p class="source-line">Expected summary for those 3 rows: 1 print_ready (ORD-1001, 300 PPI), 1 insufficient_resolution (ORD-1002, 100 PPI) and 1 manual_review (ORD-1003, absent_image). Download the agent page: <a href="custom-agent-print-triage-watch.md">custom-agent-print-triage-watch.md</a>.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="pack" aria-labelledby="pack-h">
    <div class="wrap">
      <h2 id="pack-h">What the $79 pack adds</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>{PACK_NAME}</h3>
          <p>The live $79 one-time Gumroad pack ships the V2 Domain Release archive:</p>
          <ul class="check-list">
            <li><strong>Importable n8n workflow</strong> (<code>{SLUG}_workflow_v2.json</code>): offline 3-node workflow for Print Resolution Readiness Check.</li>
            <li><strong>Synthetic sample dataset</strong> (<code>{SLUG}_sample_450.csv</code>): 450 rows with columns order_id, image_present, image_width_px, image_height_px, print_width_in, print_height_in and min_ppi.</li>
            <li><strong>Expected sample output</strong> (<code>{SLUG}_expected_output.json</code>): 3 verified reference results.</li>
            <li><strong>Notion blueprint and ROI calculator</strong>: structured review views and editable time/cost sheet.</li>
          </ul>
          <p>The full 450-row synthetic sample labels as {full_counts['print_ready']} print_ready, {full_counts['insufficient_resolution']} insufficient_resolution and {full_counts['manual_review']} manual_review.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-pack" data-pack-slug="{SLUG}" data-pack-price="79" rel="noopener">Open the $79 pack on Gumroad</a></p>
        </div>
        <div class="spec-box">
          <div class="spec-box-head">
            <span class="spec-price">$79</span>
            <span class="spec-term">One-time digital kit</span>
          </div>
          <dl class="spec-dl">
            <dt>Format</dt><dd>V2 ZIP + original archive</dd>
            <dt>Rows</dt><dd>450 synthetic</dd>
            <dt>Workflow</dt><dd>Offline 3-node n8n</dd>
            <dt>Notion kit</dt><dd>24-row sample + 3 formulas</dd>
            <dt>Disclosure</dt><dd>Synthetic data only; no live integration</dd>
          </dl>
          <p class="spec-note">Open the V2 ZIP first; the original archive remains attached for reference. All orders are synthetic. No AI image generator, print-fulfillment API, visual quality inspection model, live data or vendor integration is included. Created with AI assistance and verified in code.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Questions buyers ask before importing</h2>
      <div class="faq-list">
        {faq_html}
      </div>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-title">{TEMPLATE_NAME}</p>
      <p class="footer-note">Free Notion workspace template paired with the $79 {PACK_NAME}. Synthetic sample only; checks are in the delivered workflow and test suite. Checked {TODAY}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Free kit files</h3>
        <ul>
          <li><a href="{ZIP_FILENAME}" download>Notion template kit (.zip)</a></li>
          <li><a href="start-here.md">Start Here.md</a></li>
          <li><a href="{SAMPLE_CSV_NAME}">Print Order Triage sample CSV</a></li>
          <li><a href="custom-agent-print-triage-watch.md">Custom Agent - Print Triage Watch.md</a></li>
          <li><a href="llms.txt">llms.txt</a></li>
        </ul>
      </div>
      <div>
        <h3>Companion pack</h3>
        <ul>
          <li><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-footer" data-pack-slug="{SLUG}" data-pack-price="79" rel="noopener">{PACK_NAME} ($79)</a></li>
          <li><a href="{CANONICAL}">Public preview page</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<script src="rule.js"></script>
<script src="app.js"></script>
<script src="attrib.js"></script>
</body>
</html>
"""


def deterministic_zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[name])
    return buf.getvalue()


def build_outputs() -> dict[str, bytes]:
    rows = load_sample_rows()
    start_here = render_start_here(rows)
    agent_page = render_agent_page(rows)
    triage_csv = render_triage_csv(rows)
    zip_files = {
        "Start Here.md": start_here.encode("utf-8"),
        AGENT_PAGE: agent_page.encode("utf-8"),
        f"{DATABASE_NAME}.csv": triage_csv.encode("utf-8"),
    }
    template_zip = deterministic_zip(zip_files)
    listing = render_listing(rows)
    status = render_status(rows)
    outputs: dict[str, bytes] = {
        f"products/{SLUG}/notion/template/Start Here.md": start_here.encode("utf-8"),
        f"products/{SLUG}/notion/template/{AGENT_PAGE}": agent_page.encode("utf-8"),
        f"products/{SLUG}/notion/template/{DATABASE_NAME}.csv": triage_csv.encode("utf-8"),
        f"products/{SLUG}/notion/notion-template.zip": template_zip,
        f"products/{SLUG}/notion/listing.json": (json.dumps(listing, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/status.json": (json.dumps(status, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/README.md": render_readme(rows).encode("utf-8"),
        f"notion-templates/{SLUG}/index.html": render_page(rows).encode("utf-8"),
        f"notion-templates/{SLUG}/style.css": STYLE_CSS.encode("utf-8"),
        f"notion-templates/{SLUG}/rule.js": RULE_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/app.js": APP_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/attrib.js": ATTRIB_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/llms.txt": render_llms().encode("utf-8"),
        f"notion-templates/{SLUG}/start-here.md": start_here.encode("utf-8"),
        f"notion-templates/{SLUG}/custom-agent-print-triage-watch.md": agent_page.encode("utf-8"),
        f"notion-templates/{SLUG}/{SAMPLE_CSV_NAME}": triage_csv.encode("utf-8"),
        f"notion-templates/{SLUG}/{ZIP_FILENAME}": template_zip,
    }
    return outputs


def check(outputs: dict[str, bytes]) -> list[str]:
    issues: list[str] = []
    page = outputs[f"notion-templates/{SLUG}/index.html"].decode("utf-8")
    if len(TITLE) > 60:
        issues.append(f"title too long: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of range: {len(META_DESC)}")
    if not (120 <= len(SHORT_DESCRIPTION) <= 160):
        issues.append(f"short description length out of range: {len(SHORT_DESCRIPTION)}")
    answer_words = len(DIRECT_ANSWER.split())
    if not (130 <= answer_words <= 170):
        issues.append(f"direct answer word count {answer_words} out of 130-170")
    for label, blob in list(outputs.items()):
        try:
            decoded = blob.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\u2014" in decoded or "\u2013" in decoded:
            issues.append(f"em or en dash in {label}")
    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        TEMPLATE_NAME,
        "index,follow",
        "data-gumroad-checkout",
        ZIP_FILENAME,
        SAMPLE_CSV_NAME,
        "Start Here.md",
        AGENT_PAGE,
        "llms.txt",
        "print_ready",
        "insufficient_resolution",
        "manual_review",
    ):
        if needle not in page:
            issues.append(f"page missing: {needle}")
    if f'href="{GUMROAD_URL}"' not in page:
        issues.append("exact checkout href missing")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if len(blocks) != 1:
        issues.append("expected one JSON-LD block")
    else:
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as exc:
            issues.append(f"invalid JSON-LD: {exc}")
            data = {}
        nodes = data.get("@graph", [])
        types = {n.get("@type") for n in nodes}
        for expected in ("BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")
    if hashlib.sha256(REFRESH_ZIP_PATH.read_bytes()).hexdigest() != REFRESH_ZIP_SHA256:
        issues.append("delivered V2 zip sha256 mismatch")
    if REFRESH_ZIP_PATH.stat().st_size != REFRESH_ZIP_BYTES:
        issues.append("delivered V2 zip byte size mismatch")
    if hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest() != ORIGINAL_ZIP_SHA256:
        issues.append("delivered original zip sha256 mismatch")
    if ZIP_PATH.stat().st_size != ORIGINAL_ZIP_BYTES:
        issues.append("delivered original zip byte size mismatch")
    rows = load_sample_rows()
    if len(rows) != SAMPLE_ROWS:
        issues.append("sample row count mismatch")
    counts = count_statuses(rows)
    if counts != {"print_ready": 13, "insufficient_resolution": 8, "manual_review": 3}:
        issues.append(f"sample counts mismatch: {counts}")
    og = PUBLIC_DIR / "og.png"
    if not og.is_file():
        issues.append("missing public og.png")
    else:
        raw = og.read_bytes()
        if not raw.startswith(b"\x89PNG\r\n\x1a\n") or len(raw) < 24:
            issues.append("og.png is not a PNG")
        else:
            width = int.from_bytes(raw[16:20], "big")
            height = int.from_bytes(raw[20:24], "big")
            if (width, height) != (1200, 630):
                issues.append(f"og.png dimensions {width}x{height} not 1200x630")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render, validate and print a summary without writing")
    group.add_argument("--write", action="store_true", help="Write generated template files and public page")
    group.add_argument("--check", action="store_true", help="Verify committed files match the builder output")
    args = parser.parse_args(argv)

    outputs = build_outputs()
    issues = check(outputs)
    if issues:
        print("Validation failed: " + "; ".join(issues))
        return 1
    if args.dry_run:
        print(f"[DRY-RUN] {len(outputs)} files would be written")
        for rel in sorted(outputs):
            print(f"[DRY-RUN]   {rel} ({len(outputs[rel])} bytes)")
        counts = count_statuses(load_sample_rows())
        print(f"[DRY-RUN] Checks passed: {SAMPLE_ROWS} sample rows ({counts['print_ready']} print_ready, {counts['insufficient_resolution']} insufficient_resolution, {counts['manual_review']} manual_review), 3 formulas, JSON-LD valid, exact checkout link present")
        return 0
    if args.check:
        bad = []
        for rel, content in sorted(outputs.items()):
            path = ROOT / rel
            if not path.is_file() or path.read_bytes() != content:
                bad.append(rel)
        if bad:
            print("Committed files out of date: " + ", ".join(bad))
            return 1
        print(f"[CHECK] {len(outputs)} generated files match the builder")
        return 0
    for rel, content in sorted(outputs.items()):
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Wrote {len(outputs)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
