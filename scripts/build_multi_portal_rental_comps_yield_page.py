#!/usr/bin/env python3
"""Build the Listingrail buyer guide and sample preview page for the
Multi-Portal Rental Comps & Yield Kit Gumroad listing.

Generates:
  packs/best-multi-portal-rental-comps-yield-spreadsheet-template/index.html

Usage:
  python3 scripts/build_multi_portal_rental_comps_yield_page.py --dry-run
  python3 scripts/build_multi_portal_rental_comps_yield_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-multi-portal-rental-comps-yield-spreadsheet-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/yphvuz"
YIELDZO_URL = "https://yieldzo.com/tools/"
TENXB_URL = "https://learn.10xbnb.com/rental-arbitrage-spreadsheet/"
MONSTERONE_URL = (
    "https://monsterone.com/google-sheets/rental-property-management-spreadsheet-"
    "excel-and-google-sheets-template-o548310/"
)

PRODUCT_NAME = "Multi-Portal Rental Comps & Yield Kit"

TITLE = "Best Multi-Portal Rental Comps & Yield Spreadsheet Template | Listingrail"
META_DESC = (
    "Buyer guide to the Multi-Portal Rental Comps & Yield Kit on Gumroad, with sourced "
    "notes on Yieldzo's rental comp worksheet, 10xbnb's rent-to-revenue analyzer, and "
    "MonsterOne's multi-portal rental management template."
)

YIELDZO_OUTPUTS = [
    "Each comp's rent per square foot",
    "The average across comps",
    "The spread",
    "Target rent at the average and extremes",
    "The asking price per square foot",
]

TENXB_INPUTS = [
    "Monthly rent",
    "Average nightly rate",
    "Occupancy",
    "Utilities",
    "Insurance",
    "Break-even",
    "Rent-to-revenue ratio",
]

MONSTERONE_FACTS = [
    "Supports Zillow, Booking.com, HomeAway, and Airbnb",
    "Supports up to 100+ properties",
    "Includes automatic summaries",
]

FACTS = [
    (
        "Yieldzo free rental comp worksheet",
        "Yieldzo's free worksheet computes each comp's rent per square foot, the "
        "average across comps, the spread, target rent at the average and extremes, "
        "and the asking price per square foot.",
        YIELDZO_URL,
        "Yieldzo tools page",
    ),
    (
        "10xbnb free rental arbitrage analyzer",
        "10xbnb's free analyzer uses monthly rent, average nightly rate, occupancy, "
        "utilities, insurance, break-even, and rent-to-revenue ratio with worked examples.",
        TENXB_URL,
        "10xbnb analyzer page",
    ),
    (
        "MonsterOne rental management template",
        "MonsterOne's rental management template supports Zillow, Booking.com, "
        "HomeAway, and Airbnb and up to 100+ properties with automatic summaries.",
        MONSTERONE_URL,
        "MonsterOne template page",
    ),
    (
        "Gumroad listing is live",
        "The existing Gumroad listing returns only the title "
        "'Multi-Portal Rental Comps & Yield Kit'.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FAQS = [
    (
        "What is the best multi-portal rental comps yield spreadsheet template?",
        "The Multi-Portal Rental Comps & Yield Kit is live on Gumroad and returns only "
        "the title Multi-Portal Rental Comps & Yield Kit. This page links straight to the "
        "Gumroad listing and cites three sourced references that frame the work: Yieldzo's "
        "free rental comp worksheet, 10xbnb's free rental arbitrage analyzer, and "
        "MonsterOne's rental management template. Check the Gumroad listing for current "
        "price and package contents.",
    ),
    (
        "Is the Multi-Portal Rental Comps & Yield Kit live?",
        "Yes. The Gumroad listing at https://benthepythondev.gumroad.com/l/yphvuz "
        "returned HTTP 200 with only the title Multi-Portal Rental Comps & Yield Kit. "
        "Price and contents are read on Gumroad.",
    ),
    (
        "What does Yieldzo's free worksheet compute?",
        "Yieldzo's free worksheet computes each comp's rent per square foot, the average "
        "across comps, the spread, target rent at the average and extremes, and the asking "
        "price per square foot. Source: https://yieldzo.com/tools/.",
    ),
    (
        "What does 10xbnb's free analyzer use?",
        "10xbnb's free analyzer uses monthly rent, average nightly rate, occupancy, "
        "utilities, insurance, break-even, and rent-to-revenue ratio with worked examples. "
        "Source: https://learn.10xbnb.com/rental-arbitrage-spreadsheet/.",
    ),
    (
        "What does MonsterOne's rental management template support?",
        "MonsterOne's rental management template supports Zillow, Booking.com, HomeAway, "
        "and Airbnb and up to 100+ properties with automatic summaries. Source: "
        "https://monsterone.com/google-sheets/rental-property-management-spreadsheet-excel-and-google-sheets-template-o548310/.",
    ),
    (
        "Does this page state a price, review count, or performance result?",
        "No. This page states only the four sourced facts listed above. It does not "
        "invent reviews, ratings, prices, savings, or usage numbers. The live Gumroad "
        "listing shows the current price and package contents.",
    ),
    (
        "Where do I get the Multi-Portal Rental Comps & Yield Kit?",
        "Open the direct Gumroad checkout link at "
        "https://benthepythondev.gumroad.com/l/yphvuz. This Listingrail page is a buyer "
        "guide and does not process the purchase itself.",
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
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Google Sheets, Excel",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide for the Multi-Portal Rental Comps & Yield Kit on Gumroad, "
                    "with sourced notes on Yieldzo's rental comp worksheet, 10xbnb's "
                    "rent-to-revenue analyzer, and MonsterOne's multi-portal rental "
                    "management template."
                ),
                "featureList": [
                    "Gumroad listing returns only the title Multi-Portal Rental Comps & Yield Kit",
                    "Yieldzo's free worksheet computes each comp's rent per square foot, the average across comps, the spread, target rent at the average and extremes, and the asking price per square foot",
                    "10xbnb's free analyzer uses monthly rent, average nightly rate, occupancy, utilities, insurance, break-even, and rent-to-revenue ratio with worked examples",
                    "MonsterOne's rental management template supports Zillow, Booking.com, HomeAway, and Airbnb and up to 100+ properties with automatic summaries",
                ],
                "keywords": (
                    "best multi-portal rental comps yield spreadsheet template, multi-portal "
                    "rental comps spreadsheet, rental comps yield spreadsheet template, "
                    "rental arbitrage spreadsheet, rental property management spreadsheet, "
                    "rental yield calculator"
                ),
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
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    yieldzo_rows = "".join(
        f'<tr><td><code>Output {i}</code></td><td>{esc(item)}</td>'
        f'<td><a href="{esc(YIELDZO_URL)}" rel="noopener">Yieldzo tools page</a></td></tr>'
        for i, item in enumerate(YIELDZO_OUTPUTS, start=1)
    )
    tenxb_items = "".join(f"<li>{esc(item)}</li>" for item in TENXB_INPUTS)
    monsterone_items = "".join(f"<li>{esc(item)}</li>" for item in MONSTERONE_FACTS)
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
  <style>main a, main code, main td, main th, .faq-item p, .panel-sheet p, .check-list li {{ overflow-wrap: anywhere; }} pre.code-well {{ white-space: pre-wrap; overflow-wrap: anywhere; }} .inspector-bar {{ flex-wrap: wrap; }} .sample-table a {{ color: var(--signal); }} .sample-table code {{ color: var(--code-key); }} .sample-table th:first-child, .sample-table td:first-child {{ white-space: nowrap; }} @media (max-width: 720px) {{ .table-wrap table {{ min-width: 680px; }} .sample-table {{ min-width: 640px; }} }}</style>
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Multi-Portal Rental Comps &amp; Yield Kit</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best Multi-Portal Rental Comps &amp; Yield Spreadsheet Template</h1>
        <p class="lede">A buyer guide to the Multi-Portal Rental Comps &amp; Yield Kit, live on Gumroad, with the three sourced references behind rental comps and yield analysis: Yieldzo's free comp worksheet, 10xbnb's free rent-to-revenue analyzer, and MonsterOne's rental management template.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">Open Multi-Portal Rental Comps &amp; Yield Kit on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the sample preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">Live</span>
          <span class="spec-term">Gumroad listing &middot; HTTP 200</span>
        </div>
        <dl class="spec-dl">
          <dt>Product</dt><dd>Multi-Portal Rental Comps &amp; Yield Kit</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">benthepythondev.gumroad.com/l/yphvuz</a></dd>
          <dt>Comp worksheet reference</dt><dd>Yieldzo free worksheet</dd>
          <dt>Yield analyzer reference</dt><dd>10xbnb free analyzer</dd>
          <dt>Portal template reference</dt><dd>MonsterOne rental management template</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">View live Gumroad listing</a>
        <p class="spec-note">The listing returned HTTP 200 with only the title Multi-Portal Rental Comps &amp; Yield Kit when checked on {TODAY}. Current price and package contents are shown on the Gumroad page.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">HTTP 200</span><span class="proof-lbl">Gumroad listing is live</span></div>
    <div class="proof-cell"><span class="proof-val">5 outputs</span><span class="proof-lbl">Yieldzo comp worksheet</span></div>
    <div class="proof-cell"><span class="proof-val">7 inputs</span><span class="proof-lbl">10xbnb rent-to-revenue analyzer</span></div>
    <div class="proof-cell"><span class="proof-val">4 portals</span><span class="proof-lbl">MonsterOne template support</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for the best multi-portal rental comps yield spreadsheet template needs a live listing to buy and a clear view of the comp math and inputs around it. This page points to the live Multi-Portal Rental Comps &amp; Yield Kit on Gumroad and cites the three sourced references that frame the work.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The Gumroad listing is live and returns HTTP 200 with only the title Multi-Portal Rental Comps &amp; Yield Kit. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>Yieldzo's free worksheet computes each comp's rent per square foot, the average across comps, the spread, target rent at the average and extremes, and the asking price per square foot. Source: <a href="{YIELDZO_URL}" rel="noopener">Yieldzo tools page</a>.</li>
            <li>10xbnb's free analyzer uses monthly rent, average nightly rate, occupancy, utilities, insurance, break-even, and rent-to-revenue ratio with worked examples. Source: <a href="{TENXB_URL}" rel="noopener">10xbnb analyzer page</a>.</li>
            <li>MonsterOne's rental management template supports Zillow, Booking.com, HomeAway, and Airbnb and up to 100+ properties with automatic summaries. Source: <a href="{MONSTERONE_URL}" rel="noopener">MonsterOne template page</a>.</li>
            <li>No reviews, ratings, prices, savings, or usage numbers are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from one of these four URLs. Nothing else is asserted about the kit, the worksheet, the analyzer, or the rental management template.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: comp outputs, analyzer inputs and portal template support</h2>
      <p class="lede">A reference view built only from the fields and features named in the four sources. It is a planning aid, not a copy of the files inside the Gumroad kit.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview tabs">
          <button type="button" class="inspector-tab" role="tab" id="tab-yieldzo" aria-selected="true" aria-controls="panel-yieldzo">Yieldzo Comp Worksheet</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-tenxb" aria-selected="false" aria-controls="panel-tenxb">10xbnb Analyzer Inputs</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-monsterone" aria-selected="false" aria-controls="panel-monsterone">MonsterOne Template</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-yieldzo" aria-labelledby="tab-yieldzo">
          <div class="inspector-bar">
            <span>Five outputs named for Yieldzo's free worksheet</span>
            <a class="copy-btn" href="{YIELDZO_URL}" rel="noopener">Open Yieldzo tools page</a>
          </div>
          <div style="overflow-x:auto; margin-top:18px">
            <table class="sample-table">
              <thead><tr><th scope="col">Item</th><th scope="col">Output named by Yieldzo</th><th scope="col">Source</th></tr></thead>
              <tbody>{yieldzo_rows}</tbody>
            </table>
          </div>
          <p style="color:#c7c6bc;font-size:0.9rem;margin:14px 0 0">Yieldzo's worksheet is free. This table lists the outputs stated on the source page and does not claim what files are inside the Gumroad kit.</p>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-tenxb" aria-labelledby="tab-tenxb" hidden>
          <div class="inspector-bar">
            <span>Inputs and outputs named for 10xbnb's free analyzer</span>
            <a class="copy-btn" href="{TENXB_URL}" rel="noopener">Open 10xbnb analyzer</a>
          </div>
          <ul class="check-list" style="color:#c7c6bc">{tenxb_items}
            <li>The analyzer includes worked examples.</li>
            <li>Source: <a href="{TENXB_URL}" rel="noopener">{esc(TENXB_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-monsterone" aria-labelledby="tab-monsterone" hidden>
          <div class="inspector-bar">
            <span>Supported portals and property scale named by MonsterOne</span>
            <a class="copy-btn" href="{MONSTERONE_URL}" rel="noopener">Open MonsterOne template page</a>
          </div>
          <ul class="check-list" style="color:#c7c6bc">{monsterone_items}
            <li>Source: <a href="{MONSTERONE_URL}" rel="noopener">{esc(MONSTERONE_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: the listing is live, returns HTTP 200, and has only the title Multi-Portal Rental Comps &amp; Yield Kit.</li>
            <li><a href="{YIELDZO_URL}" rel="noopener">{esc(YIELDZO_URL)}</a>: the free worksheet computes each comp's rent per square foot, the average across comps, the spread, target rent at the average and extremes, and the asking price per square foot.</li>
            <li><a href="{TENXB_URL}" rel="noopener">{esc(TENXB_URL)}</a>: the free analyzer uses monthly rent, average nightly rate, occupancy, utilities, insurance, break-even, and rent-to-revenue ratio with worked examples.</li>
            <li><a href="{MONSTERONE_URL}" rel="noopener">{esc(MONSTERONE_URL)}</a>: the rental management template supports Zillow, Booking.com, HomeAway, and Airbnb and up to 100+ properties with automatic summaries.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page states only what was verified at the four source URLs. It does not invent competitor pricing, review counts, user numbers, or savings.</p>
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
            <tr><th scope="row">Is the Multi-Portal Rental Comps &amp; Yield Kit live?</th><td>Yes. The listing returns HTTP 200 with only the title Multi-Portal Rental Comps &amp; Yield Kit.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does Yieldzo's free worksheet compute?</th><td>Each comp's rent per square foot, the average across comps, the spread, target rent at the average and extremes, and the asking price per square foot.</td><td><a href="{YIELDZO_URL}" rel="noopener">Yieldzo tools page</a></td></tr>
            <tr><th scope="row">What does 10xbnb's free analyzer use?</th><td>Monthly rent, average nightly rate, occupancy, utilities, insurance, break-even, and rent-to-revenue ratio, with worked examples.</td><td><a href="{TENXB_URL}" rel="noopener">10xbnb analyzer page</a></td></tr>
            <tr><th scope="row">What does MonsterOne's template support?</th><td>Zillow, Booking.com, HomeAway, and Airbnb, and up to 100+ properties with automatic summaries.</td><td><a href="{MONSTERONE_URL}" rel="noopener">MonsterOne template page</a></td></tr>
            <tr><th scope="row">Is this page the Gumroad listing?</th><td>No. It is a Listingrail buyer guide with a direct link to the Gumroad checkout.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Are price, review, rating, or user counts claimed here?</th><td>No. They were not part of the verified brief, so they are not stated. Check the Gumroad listing for current price and contents.</td><td>Not claimed</td></tr>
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
          <h3><a href="{SITE_ORIGIN}/packs/casa-it-ops/">Casa.it Ops Pack</a></h3>
          <p>Buyer guide and sample preview for an Italian real estate portal ops kit.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/real-estate-wholesaler-deal-ops-pack/">Real Estate Wholesaler Deal Pipeline Ops Pack</a></h3>
          <p>Buyer guide and sample preview for a real estate deal pipeline kit.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">Open Multi-Portal Rental Comps &amp; Yield Kit on Gumroad</a>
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
        YIELDZO_URL,
        TENXB_URL,
        MONSTERONE_URL,
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "rent per square foot",
        "average across comps",
        "the spread",
        "target rent at the average and extremes",
        "asking price per square foot",
        "monthly rent",
        "average nightly rate",
        "occupancy",
        "utilities",
        "insurance",
        "break-even",
        "rent-to-revenue ratio",
        "worked examples",
        "Zillow",
        "Booking.com",
        "HomeAway",
        "Airbnb",
        "100+ properties",
        "automatic summaries",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
    ):
        if needle not in page:
            issues.append(f"missing: {needle}")
    if "\u2014" in page or "\u2013" in page:
        issues.append("em or en dash found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    blocks = page.split('<script type="application/ld+json">')[1:]
    for block in blocks:
        raw = block.split("</script>", 1)[0]
        json.loads(raw)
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
