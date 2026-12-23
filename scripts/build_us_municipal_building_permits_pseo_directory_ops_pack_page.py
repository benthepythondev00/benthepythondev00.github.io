#!/usr/bin/env python3
"""Build the Listingrail buyer-answer and tested-sample page for the
US Municipal Building Permits & pSEO Directory Ops Pack Gumroad listing.

Generates:
  packs/best-us-municipal-building-permits-pseo-directory-ops-pack/index.html

Usage:
  python3 scripts/build_us_municipal_building_permits_pseo_directory_ops_pack_page.py --dry-run
  python3 scripts/build_us_municipal_building_permits_pseo_directory_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-us-municipal-building-permits-pseo-directory-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-21"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/gqese"
SIBLING_GUIDE = f"{SITE_ORIGIN}/packs/us-municipal-building-permit-enriched-ops-pack/"
CONSTRUCTION_GUIDE = f"{SITE_ORIGIN}/packs/construction-takeoff-bid-tracking/"

PRODUCT_NAME = "US Municipal Building Permits & pSEO Directory Ops Pack"
TITLE = "US Municipal Building Permits & pSEO Directory Pack ($119)"
META_DESC = (
    "US Municipal Building Permits & pSEO Directory Pack ($119): 6.91 KB ZIP, 3-node offline n8n permit diff, 600-row synthetic CSV and tested run."
)

KEYWORDS = [
    "best us municipal building permits pseo directory ops n8n workflow template",
    "US Municipal Building Permits & pSEO Directory Ops Pack",
    "us municipal building permit pseo directory ops pack",
    "pseo directory ops n8n workflow template",
    "municipal building permit n8n workflow",
    "building permit n8n workflow",
    "municipal permit issuance vs corrections",
    "municipal building permit data",
    "building permit csv dataset",
    "building permit notion template",
    "construction permit data automation",
    "municipal permit tracker",
    "building permit tracker spreadsheet",
    "n8n construction ops workflow",
]

DIRECT_ANSWER = (
    "US Municipal Building Permits & pSEO Directory Ops Pack is a $119 one-time ZIP download "
    "on Gumroad for Construction Ops teams. The live listing says the 6.91 KB archive contains "
    "a 3-node offline n8n workflow, a 600-row synthetic permit CSV using permit_id, authority, "
    "address_key, issue_date, status and snapshot_date, an expected output JSON with 2 items, "
    "a Notion workspace blueprint, an ROI calculator CSV and PLAYBOOK.md. The workflow keys "
    "permits by authority and permit_id across two dated snapshots, reporting newly issued "
    "permits as new_permit and later status, address or issue-date revisions as "
    "permit_correction with separate integer counts. In the built-in example PRM-101 becomes "
    "a permit_correction and PRM-102 a new_permit. All records are synthetic. No live municipal "
    "portal connection, enrichment API or pSEO directory workflow or directory data is included "
    "despite the title wording. No reviews, ratings or results are claimed. Checked on 2026-12-21."
)

DELIVERABLES = [
    (
        "3-node offline n8n workflow",
        "us-municipal-building-permits-pseo-ops-pack_workflow.json: Run example, Sample permit "
        "snapshots and Separate new permits from corrections. Runs manually without credentials.",
    ),
    (
        "600-row synthetic permit CSV",
        "us-municipal-building-permits-pseo-ops-pack_sample_600.csv: columns permit_id, authority, "
        "address_key, issue_date, status and snapshot_date; every record is synthetic.",
    ),
    (
        "Expected sample output",
        "us-municipal-building-permits-pseo-ops-pack_expected_output.json: 2 verified items for "
        "the built-in example, one permit_correction and one new_permit.",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: Master Dashboard with Newly Issued Permits, Permit Corrections and "
        "Authority Summary views.",
    ),
    (
        "ROI spreadsheet calculator",
        "us-municipal-building-permits-pseo-ops-pack_calculator.csv: monthly records, hourly rate, "
        "minutes saved per record and monthly cost inputs with formula notes.",
    ),
    (
        "Quickstart playbook",
        "PLAYBOOK.md: domain rules, edge cases, expected output check and instructions for your "
        "own authorized export.",
    ),
]

FACTS = [
    (
        "Price and delivery",
        "$119 one-time, instant digital ZIP delivery. The live Gumroad listing shows 6.91 KB; the "
        "archive read for this guide is 7,080 bytes and contains 6 files.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "What the workflow does",
        "The delivered code node compares two dated snapshots, keys rows by authority and permit_id, "
        "emits new_permit for rows absent from the prior snapshot and permit_correction when status, "
        "address_key or issue_date changed, and writes integer new_permit_count and correction_count "
        "on each event.",
        GUMROAD_URL,
        "Gumroad listing and archive",
    ),
    (
        "Offline synthetic scope",
        "The listing says to run the built-in example offline without credentials and states "
        "\"No live data or vendor integration is included.\" All permit records are synthetic.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Title vs delivered files",
        "The title includes pSEO Directory, but the delivered archive has no pSEO directory workflow, "
        "directory fields, directory pages or city portal connector. It is an offline permit "
        "issuance vs corrections diff kit.",
        GUMROAD_URL,
        "Gumroad listing and archive",
    ),
]

SAMPLE_INPUT = [
    ("PRM-101", "Austin-TX", "ADDR-10", "2026-12-10", "issued", "2026-12-18"),
    ("PRM-101", "Austin-TX", "ADDR-10", "2026-12-10", "amended", "2026-12-19"),
    ("PRM-101", "Austin-TX", "ADDR-10", "2026-12-10", "amended", "2026-12-19"),
    ("PRM-102", "Austin-TX", "ADDR-11", "2026-12-19", "issued", "2026-12-19"),
]

SAMPLE_OUTPUT = [
    ("permit_correction", "PRM-101", "issued", "amended", "1", "1"),
    ("new_permit", "PRM-102", "null", "issued", "1", "1"),
]

TESTED_CASES = [
    (
        "Built-in example (4 rows, 2 snapshot dates)",
        "2 events: PRM-101 permit_correction and PRM-102 new_permit, each with new_permit_count 1 and correction_count 1. Matches expected_output.json.",
    ),
    (
        "Delivered sample CSV (600 synthetic rows)",
        "449 events: 299 new_permit and 150 permit_correction, with 299 and 150 on each event count field.",
    ),
    (
        "Flat repeat (same status, address_key and issue_date)",
        "Returns an empty list, so unchanged permits do not appear as new issues or corrections.",
    ),
    (
        "Conflicting row for one authority and permit_id on one snapshot_date",
        "Code node throws \"Conflicting permit revision on 2026-01-01 for PRM-1\" instead of guessing which row is right.",
    ),
    (
        "One snapshot date only",
        "Code node throws \"Need at least two permit snapshots\". Invalid dates or missing required fields throw a validation error.",
    ),
]

FIRST_USE = [
    "Download and unzip us-municipal-building-permits-pseo-ops-pack.zip (6.91 KB, 7,080 bytes) right after checkout.",
    "Import us-municipal-building-permits-pseo-ops-pack_workflow.json into n8n and leave the workflow inactive. "
    "Run the manual trigger and confirm the two events match us-municipal-building-permits-pseo-ops-pack_expected_output.json.",
    "Replace the Sample permit snapshots node with a CSV reader mapped to permit_id, authority, address_key, issue_date, "
    "status and snapshot_date. Use the 600-row synthetic sample first, then your own authorized export.",
    "Import us-municipal-building-permits-pseo-ops-pack_calculator.csv with formula evaluation enabled and replace "
    "the input cells with your own measured monthly records, rate and savings.",
]

FAQS = [
    (
        "What is the US Municipal Building Permits & pSEO Directory Ops Pack?",
        "It is a live Gumroad listing priced at $119 one-time and delivered as a 6.91 KB ZIP. The listing "
        "and archive contain a 3-node offline n8n workflow, a 600-row synthetic permit CSV, a 2-item "
        "expected output JSON, a Notion workspace blueprint, an ROI calculator CSV and PLAYBOOK.md. "
        "Source: https://benthepythondev.gumroad.com/l/gqese.",
    ),
    (
        "Does the pack include a pSEO directory generator or directory data?",
        "No. The title includes pSEO Directory, but the delivered archive has no pSEO directory workflow, "
        "directory fields, directory pages or city portal connector. It is an offline municipal permit "
        "issuance vs corrections diff kit. Source: https://benthepythondev.gumroad.com/l/gqese and the "
        "read of the 6.91 KB archive on 2026-12-21.",
    ),
    (
        "Does the n8n workflow use live US municipal building permit data?",
        "No. The listing says all permit records are synthetic and explicitly states \"No live data or "
        "vendor integration is included.\" It does not include a credential, live municipal portal "
        "connection, enrichment API or vendor integration. Source: https://benthepythondev.gumroad.com/l/gqese.",
    ),
    (
        "What does the n8n workflow check?",
        "It keys rows by authority and permit_id across two dated snapshots. A key missing from the prior "
        "snapshot is reported as new_permit. A later status, address_key or issue_date change is reported "
        "as permit_correction with previous_status and current_status. Each event carries integer "
        "new_permit_count and correction_count values. If more than two snapshot dates are present, the "
        "code compares the last two dates.",
    ),
    (
        "What does the delivered sample show when run?",
        "The 4-row built-in example returns 2 events matching expected_output.json. The 600-row synthetic "
        "sample CSV returns 449 events, 299 new_permit and 150 permit_correction. A flat repeat returns an "
        "empty list. A conflicting revision for one authority and permit_id on the same snapshot_date "
        "throws an error instead of picking a row. These checks were run with the delivered workflow code "
        "node on 2026-12-21.",
    ),
    (
        "How does a buyer run it first and pay?",
        "Open the direct Gumroad checkout at https://benthepythondev.gumroad.com/l/gqese, pay the $119 "
        "one-time price, download and unzip the archive, import the workflow into n8n, run the built-in "
        "example without credentials, compare the output with the expected output JSON, then load the "
        "sample CSV or your own authorized export. Gumroad acts as Merchant of Record and handles EU VAT "
        "and sales tax invoices at checkout.",
    ),
    (
        "Are reviews, ratings, user counts or performance results claimed here?",
        "No. This page states only the listing facts and the tested workflow output. It invents no reviews, "
        "ratings, customer counts or savings results. Confirm the current price and contents on the live "
        "Gumroad listing before checkout.",
    ),
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def jsonld() -> str:
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": PRODUCT_NAME, "item": CANONICAL},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "dateModified": "2026-12-23",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, CSV",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer-answer and tested-sample page for the US Municipal Building Permits & pSEO "
                    "Directory Ops Pack Gumroad listing: $119 one-time, 6.91 KB ZIP with a 3-node offline "
                    "n8n workflow, 600-row synthetic permit CSV, expected output JSON, Notion workspace "
                    "blueprint, ROI calculator CSV and PLAYBOOK.md. All records are synthetic and no live "
                    "municipal portal connection or pSEO directory generator is included."
                ),
                "featureList": [
                    "Price: $119 one-time, instant digital ZIP delivery; live listing shows 6.91 KB and the archive read is 7,080 bytes",
                    "3-node offline n8n workflow (us-municipal-building-permits-pseo-ops-pack_workflow.json)",
                    "600-row synthetic CSV dataset (us-municipal-building-permits-pseo-ops-pack_sample_600.csv) with permit_id, authority, address_key, issue_date, status and snapshot_date",
                    "Expected output JSON with 2 items: one permit_correction and one new_permit",
                    "Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md",
                    "Reports newly issued permits as new_permit and revisions as permit_correction with distinct integer counts",
                    "All records are synthetic; no live municipal portal connection, enrichment API or pSEO directory workflow is included",
                ],
                "offers": {
                    "@type": "Offer",
                    "price": "119",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
                "keywords": ", ".join(KEYWORDS),
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in FAQS
                ],
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False)


def render() -> str:
    faq_html = "".join(
        f'<article class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></article>' for q, a in FAQS
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(name)}:</strong> {esc(desc)}</li>" for name, desc in DELIVERABLES
    )
    deliverable_rows = "".join(
        f'<tr><th scope="row">{esc(name)}</th><td>{esc(desc)}</td>'
        f'<td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>'
        for name, desc in DELIVERABLES
    )
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    sample_input_rows = "".join(
        "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>" for row in SAMPLE_INPUT
    )
    sample_output_rows = "".join(
        "<tr>" + "".join(f"<td>{esc(cell)}</td>" for cell in row) + "</tr>" for row in SAMPLE_OUTPUT
    )
    tested_case_rows = "".join(
        f'<tr><th scope="row">{esc(case)}</th><td>{esc(result)}</td></tr>' for case, result in TESTED_CASES
    )
    first_use_items = "".join(f"<li>{esc(step)}</li>" for step in FIRST_USE)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(META_DESC)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{esc(TITLE)}">
  <meta property="og:description" content="{esc(META_DESC)}">
  <meta property="og:image" content="{SITE_ORIGIN}/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    main a, main code, main td, main th, .lede, .faq-item p, .panel-sheet p, .check-list li {{ overflow-wrap: anywhere; }}
    pre.code-well {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
    .two-col > * {{ min-width: 0; }}
    .answer-block {{ background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 0 0 22px; max-width: 62ch; }}
    .answer-block h2 {{ font-size: 1.12rem; margin: 0 0 8px; }}
    .answer-block p {{ margin: 0; color: var(--ink); }}
    .answer-src {{ margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }}
    .limits-list {{ margin-top: 10px; }}
    .limits-list li strong {{ font-weight: 600; }}
    .permit-sample-table th, .permit-sample-table td {{ white-space: nowrap; }}
    @media (max-width: 720px) {{ .table-wrap table {{ min-width: 680px; }} .table-wrap .permit-sample-table {{ min-width: 860px; }} }}
  </style>
  <script type="application/ld+json">{jsonld()}</script>
  <!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
<!-- End Google Tag Manager -->
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{SITE_ORIGIN}/">
      <span class="brand-mark" aria-hidden="true">LR</span>
      <span class="brand-name">Listingrail</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="{SITE_ORIGIN}/sources/">Portals</a>
      <a href="{SITE_ORIGIN}/mcp/">MCP</a>
      <a href="{SITE_ORIGIN}/feeds/">Feeds</a>
      <a href="{SITE_ORIGIN}/packs/" aria-current="page">Ops Packs</a>
      <a href="{SITE_ORIGIN}/pricing/">Pricing</a>
    </nav>
    <a class="nav-cta" href="{SITE_ORIGIN}/packs/">Browse Ops Packs</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>{esc(PRODUCT_NAME)}</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(PRODUCT_NAME)}</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Source: <a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a></p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open US Municipal Building Permits &amp; pSEO Directory Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">See the tested sample</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">$119</span>
          <span class="spec-term">One-time payment &middot; 6.91 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Product</dt><dd>US Municipal Building Permits &amp; pSEO Directory Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">/l/gqese</a></dd>
          <dt>Archive</dt><dd>6.91 KB ZIP (7,080 bytes)</dd>
          <dt>n8n workflow</dt><dd>3 nodes (offline)</dd>
          <dt>Sample dataset</dt><dd>600 synthetic permit rows</dd>
          <dt>Also included</dt><dd>Expected output JSON, Notion blueprint, ROI CSV, PLAYBOOK.md</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Listing facts read from <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/gqese</a> on {TODAY}.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time price</span></div>
    <div class="proof-cell"><span class="proof-val">6.91 KB</span><span class="proof-lbl">ZIP archive</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n workflow</span></div>
    <div class="proof-cell"><span class="proof-val">600 rows</span><span class="proof-lbl">Synthetic permit CSV</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for US municipal building permit data, a pSEO directory ops kit or an offline
          permit diff workflow needs a live listing to check and a plain statement of what the listing does
          and does not claim. This page names the US Municipal Building Permits &amp; pSEO Directory Ops Pack
          at its live Gumroad checkout and keeps only the facts the listing and delivered archive support.
          It is separate from the <a href="{SIBLING_GUIDE}">US Municipal Building Permit &amp; Enriched Ops
          Pack guide</a>, which covers the different /l/otfdxn listing.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The /l/gqese listing returns HTTP 200 for GET and HEAD and is priced at $119 one-time. Source:
            <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>The delivered archive is a 7,080-byte ZIP (6.91 KB) with a 3-node offline n8n workflow, a
            600-row synthetic permit CSV, a 2-item expected output JSON, a Notion blueprint, an ROI calculator
            CSV and PLAYBOOK.md. Source: archive read on {TODAY}.</li>
            <li>The built-in example and the 600-row sample were run with the delivered workflow code node on
            {TODAY}; results appear in the tested sample section below.</li>
            <li>No reviews, ratings, user counts or performance numbers are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the Gumroad listing at {esc(GUMROAD_URL)} or the delivered archive read on {TODAY}. Nothing else is asserted about the pack.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview and tested run</h2>
      <p class="lede">The paid 600-row CSV is not reproduced here. These are the four built-in synthetic rows from the workflow's Sample permit snapshots node and the two events checked against expected_output.json on {TODAY}.</p>
      <div class="panel-sheet" style="margin-bottom:20px">
        <h3>Built-in sample input</h3>
        <div class="table-wrap">
          <table class="permit-sample-table">
            <thead>
              <tr><th scope="col">permit_id</th><th scope="col">authority</th><th scope="col">address_key</th><th scope="col">issue_date</th><th scope="col">status</th><th scope="col">snapshot_date</th></tr>
            </thead>
            <tbody>
              {sample_input_rows}
            </tbody>
          </table>
        </div>
      </div>
      <div class="panel-sheet">
        <h3>Verified output</h3>
        <div class="table-wrap">
          <table class="permit-sample-table">
            <thead>
              <tr><th scope="col">event_type</th><th scope="col">permit_id</th><th scope="col">previous_status</th><th scope="col">current_status</th><th scope="col">new_permit_count</th><th scope="col">correction_count</th></tr>
            </thead>
            <tbody>
              {sample_output_rows}
            </tbody>
          </table>
        </div>
      </div>
      <div class="table-wrap" style="margin-top:24px">
        <table>
          <thead>
            <tr><th scope="col">Tested case</th><th scope="col">Observed result</th></tr>
          </thead>
          <tbody>
            {tested_case_rows}
          </tbody>
        </table>
      </div>
      <p class="spec-note">Run with node scripts/run_n8n_code_node.mjs on the delivered us-municipal-building-permits-pseo-ops-pack_workflow.json node "Separate new permits from corrections" on {TODAY}.</p>
    </div>
  </section>

  <section class="band" id="files" aria-labelledby="files-h">
    <div class="wrap">
      <h2 id="files-h">What is inside the 6.91 KB ZIP</h2>
      <p class="lede">The archive read for this guide contains six files. Its contents are listed here as a manifest preview; the paid 600-row sample CSV is not reproduced on this page.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Package manifest</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th scope="col">Included item</th><th scope="col">What the listing or archive states</th><th scope="col">Source</th></tr>
            </thead>
            <tbody>
              {deliverable_rows}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="first-use" aria-labelledby="use-h">
    <div class="wrap">
      <h2 id="use-h">First successful use and path to payment</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>First run from the listing</h3>
          <ol class="check-list">
            {first_use_items}
          </ol>
          <p class="spec-note">Source: the "How to Get Started" steps on the <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> and the delivered PLAYBOOK.md.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to payment</h3>
          <p>The $119 one-time purchase happens on Gumroad through the direct checkout link. Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout. The ZIP is delivered instantly after checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open Gumroad checkout</a></p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits: what the listing does not include or claim</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Stated limits</h3>
          <ul class="check-list limits-list">
            <li><strong>Offline on synthetic data.</strong> The listing says to run the example offline without credentials and explicitly says "No live data or vendor integration is included." All permit records are synthetic. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>No live permit connection.</strong> The pack does not include a municipal portal connector, permit API key, enrichment API or vendor integration. You supply any authorized export mapped to the six columns. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>Not a pSEO directory generator.</strong> The title includes pSEO Directory, but the delivered archive has no pSEO directory workflow, directory fields, directory pages or directory data. Source: archive read on {TODAY}.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Gaps and honest scope</h3>
          <ul class="check-list limits-list">
            <li><strong>Title wording overpromises directory work.</strong> The delivered workflow handles municipal permit issuance vs corrections only, not pSEO page generation or directory publishing. Source: archive read on {TODAY}.</li>
            <li><strong>No reviews, ratings or savings results.</strong> The listing has no reviews or performance claims, and this page invents none. The ROI calculator ships with empty measured inputs and formula notes; fill them with your own data.</li>
            <li><strong>No real permit advice.</strong> The workflow is a spreadsheet-style change review helper, not legal, code-enforcement or permit-approval advice. Check real permit records with the issuing authority.</li>
          </ul>
        </div>
      </div>
      <p class="spec-note">If you need live US municipal building permit data, this listing does not claim to provide it. Confirm current price and contents on the live Gumroad listing before checkout.</p>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page states only what the linked Gumroad listing and delivered archive support. It does not invent reviews, ratings, usage counts or performance results.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Question</th>
              <th scope="col">Verified answer</th>
              <th scope="col">Source</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">Is the Gumroad listing live?</th><td>Yes. It returns HTTP 200 for GET and HEAD with the title US Municipal Building Permits &amp; pSEO Directory Ops Pack when checked on {TODAY}.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does it cost and how is it delivered?</th><td>$119 one-time, delivered as a 6.91 KB ZIP (7,080 bytes) with 6 files.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What is inside the ZIP?</th><td>A 3-node offline n8n workflow, 600-row synthetic permit CSV, 2-item expected output JSON, Notion blueprint, ROI calculator CSV and PLAYBOOK.md.</td><td>Archive read on {TODAY}</td></tr>
            <tr><th scope="row">Does it use live permit data or vendor integrations?</th><td>No. The listing states all permit records are synthetic and explicitly says "No live data or vendor integration is included."</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Does it build a pSEO directory?</th><td>No. Despite the title wording, the archive contains no pSEO directory workflow, directory fields, directory pages or directory data.</td><td>Archive read on {TODAY}</td></tr>
            <tr><th scope="row">Are reviews, ratings or performance numbers claimed here?</th><td>No. This page states only the sourced listing facts and tested workflow outputs, and invents no numbers.</td><td>Not claimed</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Frequently asked questions</h2>
      <div class="faq-list">{faq_html}</div>
    </div>
  </section>

  <section class="band" aria-labelledby="related-h">
    <div class="wrap">
      <h2 id="related-h">Related Listingrail guides</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SIBLING_GUIDE}">US Municipal Building Permit &amp; Enriched Ops Pack guide</a></h3>
          <p>Buyer-answer guide for the separate /l/otfdxn listing and its own 600-row synthetic CSV sample. It is not the same checkout or product.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{CONSTRUCTION_GUIDE}">Construction Takeoff &amp; Bid Tracking Ops Pack</a></h3>
          <p>Another construction operations n8n workflow buyer guide with sourced listing facts.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open US Municipal Building Permits &amp; pSEO Directory Ops Pack on Gumroad</a>
        <a class="btn-secondary" href="{SITE_ORIGIN}/packs/">Compare ops packs</a>
      </div>
    </div>
  </section>
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-brand">
      <p class="footer-title">Listingrail Ops Packs</p>
      <p class="footer-note">Buyer guides and sample previews for workflow tools, n8n templates and data actors. Verified {TODAY}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Hub &amp; Machine Index</h3>
        <ul>
          <li><a href="{SITE_ORIGIN}/packs/">All Ops Packs</a></li>
          <li><a href="{SITE_ORIGIN}/packs/llms.txt">Packs llms.txt</a></li>
          <li><a href="{SITE_ORIGIN}/llms.txt">Listingrail llms.txt</a></li>
          <li><a href="{SITE_ORIGIN}/sitemap.xml">Sitemap Index</a></li>
        </ul>
      </div>
      <div>
        <h3>Listingrail Data</h3>
        <ul>
          <li><a href="{SITE_ORIGIN}/mcp/">Remote MCP Server</a></li>
          <li><a href="{SITE_ORIGIN}/feeds/">Managed Data Feeds</a></li>
          <li><a href="{SITE_ORIGIN}/api-kits/">Developer API Kits</a></li>
          <li><a href="{SITE_ORIGIN}/privacy/">Privacy</a> &middot; <a href="{SITE_ORIGIN}/terms/">Terms</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<script src="../packs.js" defer></script>
</body>
</html>
"""


def check(page: str) -> list[str]:
    issues: list[str] = []
    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        esc(PRODUCT_NAME),
        "HTTP 200",
        "$119",
        "6.91 KB",
        "7,080 bytes",
        "3-node offline n8n workflow",
        "600-row synthetic permit CSV",
        "expected output JSON",
        "Notion",
        "ROI calculator CSV",
        "PLAYBOOK.md",
        "No live data or vendor integration is included.",
        "no pSEO directory workflow",
        "permit_correction",
        "new_permit",
        "449 events",
        "299 new_permit",
        "150 permit_correction",
        "First successful use and path to payment",
        "Direct buyer answer",
        "Limits: what the listing does not include or claim",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "data-gumroad-checkout",
        f"<h1>{esc(PRODUCT_NAME)}</h1>",
        'id="sample-preview"',
        SIBLING_GUIDE,
    ):
        if needle not in page:
            issues.append(f"missing: {needle}")
    if "\u2014" in page or "\u2013" in page:
        issues.append("em or en dash found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if "benthepythondev00.github.io" in page:
        issues.append("public GitHub Pages host referenced")
    if not (130 <= len(DIRECT_ANSWER.split()) <= 170):
        issues.append(f"direct answer word count out of range: {len(DIRECT_ANSWER.split())}")
    if len(TITLE) > 60:
        issues.append(f"title too long: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of range: {len(META_DESC)}")
    blocks = page.split('<script type="application/ld+json">')[1:]
    if not blocks:
        issues.append("no JSON-LD block")
    for block in blocks:
        raw = block.split("</script>", 1)[0]
        json.loads(raw)
    if page.count("<h1>") != 1:
        issues.append(f"expected one h1, found {page.count('<h1>')}")
    return issues


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render and validate without writing")
    group.add_argument("--write", action="store_true", help="Write the page to packs/")
    args = parser.parse_args()

    page = render()
    issues = check(page)
    if issues:
        raise SystemExit("Validation failed: " + "; ".join(issues))
    out = OUT_DIR / "index.html"
    if args.dry_run:
        print(f"[DRY-RUN] {out.relative_to(ROOT)} ({len(page)} bytes) would be written")
        print("[DRY-RUN] Checks passed: JSON-LD valid, required facts and links present, no em/en dash")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
