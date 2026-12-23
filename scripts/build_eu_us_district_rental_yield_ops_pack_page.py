#!/usr/bin/env python3
"""Build the Listingrail buyer-answer and sample preview page for the
EU & US District Rental Yield Ops Pack Gumroad listing.

Generates:
  packs/best-eu-us-district-rental-yield-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_page.py --dry-run
  python3 scripts/build_eu_us_district_rental_yield_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-eu-us-district-rental-yield-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-19"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/qhehni"
MULTI_PORTAL_GUIDE = f"{SITE_ORIGIN}/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/"
MUNICIPAL_GUIDE = f"{SITE_ORIGIN}/packs/us-municipal-building-permit-enriched-ops-pack/"

PRODUCT_NAME = "EU & US District Rental Yield Ops Pack"
TITLE = "EU & US District Rental Yield Ops Pack ($119)"
META_DESC = (
    "EU & US District Rental Yield Ops Pack ($119 one-time): 7.46 KB ZIP, 3-node n8n workflow, 600-row synthetic CSV, Notion blueprint and ROI calculator."
)

KEYWORDS = [
    "best eu us district rental yield ops n8n workflow template",
    "eu us district rental yield ops pack",
    "district rental yield",
    "eu rental yield data",
    "us rental yield data",
    "rental yield spreadsheet",
    "rental yield calculator",
    "rental yield n8n workflow",
    "rental yield csv dataset",
    "proptech n8n workflow",
]

DIRECT_ANSWER = (
    "EU & US District Rental Yield Ops Pack is a $119 one-time ZIP download on Gumroad. "
    "The listing says the 7.46 KB archive contains a 3-node importable n8n workflow, "
    "a 600-row synthetic CSV dataset with id, entity_name, metric_value, currency and "
    "captured_at columns, a Notion workspace blueprint, an ROI spreadsheet calculator "
    "and a PLAYBOOK.md. It calls the pack \"a manual change-review kit for PropTech & "
    "Real Estate teams\" and states that the workflow runs offline on synthetic data with "
    "the limit \"No live data or vendor integration is included.\" The listing does not "
    "describe EU or US district rental yield calculations, district rent or sale-price "
    "data, or a way to connect live EU or US property data. No reviews, ratings or "
    "performance results are claimed on this page. Every product statement comes from "
    "the linked Gumroad listing; confirm the current price and contents there before "
    "checkout. This page links directly to the live Gumroad checkout and does not "
    "process purchases itself. Checked on 2026-12-19."
)

DELIVERABLES = [
    (
        "3-node importable n8n workflow",
        "eu-us-district-rental-yield-ops-pack_workflow.json: 3-node automation pipeline ready to import "
        "directly into n8n. Run the synthetic example offline without credentials.",
    ),
    (
        "600-row synthetic CSV dataset",
        "eu-us-district-rental-yield-ops-pack_sample_600.csv: 600 synthetic observations across columns id, "
        "entity_name, metric_value, currency and captured_at for schema checks.",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: pre-structured database views for tables, pipelines and "
        "operational alerts.",
    ),
    (
        "ROI spreadsheet calculator",
        "eu-us-district-rental-yield-ops-pack_calculator.csv: editable capacity and monthly savings model "
        "for an ops team.",
    ),
    (
        "Quickstart playbook",
        "PLAYBOOK.md: manual test with expected output and instructions for your own data.",
    ),
]

FACTS = [
    (
        "Price and delivery",
        "$119 one-time, instant digital ZIP delivery. The Gumroad product API lists a "
        "7.46 KB file bundle.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Included files",
        "A 3-node importable n8n workflow, a 600-row synthetic CSV dataset, a Notion "
        "workspace blueprint, an ROI calculator CSV and a PLAYBOOK.md.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Offline scope",
        "The listing says to run the synthetic example offline without credentials and "
        "states \"No live data or vendor integration is included.\"",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Positioning and gaps",
        "The listing calls the pack \"a manual change-review kit for PropTech & Real Estate teams\" "
        "and does not describe EU or US district rental yield calculations, district rent or "
        "sale-price data, or compare it with free n8n community templates.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Listing tags",
        "Gumroad product API tags are n8n workflow, csv dataset, automation kit, data template, "
        "b2b ops pack and proptech real; none name district rental yield or EU or US rental data.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FIRST_USE = [
    "Download and unzip the instant digital bundle archive after checkout.",
    "Import eu-us-district-rental-yield-ops-pack_workflow.json into n8n and run the synthetic example "
    "offline without credentials.",
    "Load eu-us-district-rental-yield-ops-pack_sample_600.csv and eu-us-district-rental-yield-ops-pack_calculator.csv to test "
    "the workflow schema and estimate monthly savings.",
]

FAQS = [
    (
        "What is the EU & US District Rental Yield Ops Pack?",
        "It is a live Gumroad listing priced at $119 one-time and delivered as a 7.46 KB ZIP. "
        "The listing says it contains a 3-node importable n8n workflow, a 600-row synthetic "
        "CSV dataset, a Notion workspace blueprint, an ROI calculator CSV and a PLAYBOOK.md. "
        "Source: https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "Does the n8n workflow use live EU or US district rental yield data or vendor integrations?",
        "No. The listing states that the workflow runs offline on synthetic data and "
        "explicitly says \"No live data or vendor integration is included.\" It does not "
        "describe EU or US district rent or sale-price sources, yield calculations or a way to "
        "connect live property data. Source: https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "Is the pack specific to EU and US district rental yield calculations?",
        "The listing calls the pack \"a manual change-review kit for PropTech & Real Estate teams\" "
        "and does not describe EU or US district rent data, gross or net yield formulas, "
        "district-level operations or EU or US data sources. Source: "
        "https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "How does the listing compare the pack with free n8n community templates?",
        "The listing does not compare the pack with free n8n community templates. This page "
        "does not invent a comparison. Source: https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "What files are in the 7.46 KB ZIP?",
        "The listing names eu-us-district-rental-yield-ops-pack_workflow.json, "
        "eu-us-district-rental-yield-ops-pack_sample_600.csv, NOTION_TEMPLATE.md, "
        "eu-us-district-rental-yield-ops-pack_calculator.csv and PLAYBOOK.md. Source: "
        "https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "What tags does the Gumroad listing carry?",
        "The read-only Gumroad product API lists tags n8n workflow, csv dataset, automation kit, "
        "data template, b2b ops pack and proptech real. None name district rental yield or "
        "EU or US rental data. Source: https://benthepythondev.gumroad.com/l/qhehni.",
    ),
    (
        "How does a buyer make the first successful run and pay for the pack?",
        "Open the direct Gumroad checkout at https://benthepythondev.gumroad.com/l/qhehni, "
        "pay the $119 one-time price, download and unzip the archive, import the workflow "
        "into n8n and run the synthetic example offline, then load the sample and "
        "calculator CSVs. Gumroad acts as Merchant of Record and handles EU VAT and sales "
        "tax invoices at checkout.",
    ),
    (
        "Does this page show reviews, ratings or performance numbers?",
        "No. This page states no reviews, ratings or invented numbers. Every product "
        "statement here comes from the linked Gumroad listing.",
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
                    "Buyer-answer and sample preview for the EU & US District Rental Yield Ops Pack Gumroad listing: "
                    "$119 one-time, 7.46 KB ZIP with a 3-node importable n8n workflow, 600-row "
                    "synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and "
                    "PLAYBOOK.md. Workflow runs offline on synthetic data with no live data or "
                    "vendor integration included."
                ),
                "featureList": [
                    "Price: $119 one-time, instant digital ZIP delivery; Gumroad product API lists a 7.46 KB file bundle",
                    "3-node importable n8n workflow (eu-us-district-rental-yield-ops-pack_workflow.json)",
                    "600-row synthetic CSV dataset (eu-us-district-rental-yield-ops-pack_sample_600.csv)",
                    "Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md",
                    "Runs offline on synthetic data; listing says \"No live data or vendor integration is included.\"",
                    "Listing calls it \"a manual change-review kit for PropTech & Real Estate teams\"",
                    "Listing does not describe EU or US district rental yield calculations, district rent or sale-price data or compare with free n8n community templates",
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
    @media (max-width: 720px) {{ .table-wrap table {{ min-width: 680px; }} }}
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>EU &amp; US District Rental Yield Ops Pack</span>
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
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open EU &amp; US District Rental Yield Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#limits">Read the limits</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">$119</span>
          <span class="spec-term">One-time payment &middot; 7.46 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Product</dt><dd>EU &amp; US District Rental Yield Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">/l/qhehni</a></dd>
          <dt>Archive</dt><dd>7.46 KB ZIP</dd>
          <dt>n8n workflow</dt><dd>3 nodes (importable)</dd>
          <dt>Sample dataset</dt><dd>600 synthetic CSV rows</dd>
          <dt>Also included</dt><dd>Notion blueprint, ROI CSV, PLAYBOOK.md</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Listing facts read from <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/qhehni</a> on {TODAY}.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time price</span></div>
    <div class="proof-cell"><span class="proof-val">7.46 KB</span><span class="proof-lbl">ZIP archive</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Importable n8n workflow</span></div>
    <div class="proof-cell"><span class="proof-val">600 rows</span><span class="proof-lbl">Synthetic CSV dataset</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for EU and US district rental yield data or a rental yield n8n workflow
          needs a live listing to check and a plain statement of what the listing does and does not claim.
          This page names the EU &amp; US District Rental Yield Ops Pack at its live Gumroad checkout and keeps only
          the facts the listing supports.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The listing is live at HTTP 200 and priced at $119 one-time, delivered as a 7.46 KB ZIP. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>The listing says the ZIP contains a 3-node importable n8n workflow, a 600-row synthetic CSV dataset, a Notion workspace blueprint, an ROI calculator CSV and a PLAYBOOK.md. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>No reviews, ratings, user counts or performance numbers are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the Gumroad listing at {esc(GUMROAD_URL)}. Nothing else is asserted about the pack.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: what the listing says is in the 7.46 KB ZIP</h2>
      <p class="lede">The listing names five items in the archive. This page lists them as a manifest preview and does not reproduce the paid files.</p>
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
              <tr>
                <th scope="col">Included item</th>
                <th scope="col">What the listing states</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
              {deliverable_rows}
            </tbody>
          </table>
        </div>
      </div>
      <p class="spec-note">The archive is described as a 7.46 KB ZIP at $119 one-time. The listing names the 3-node n8n workflow, 600-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md.</p>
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
          <p class="spec-note">Source: the "How to Get Started" steps on the <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</p>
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
            <li><strong>Offline on synthetic data.</strong> The listing says to run the synthetic example offline without credentials and explicitly says "No live data or vendor integration is included." Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>Manual change-review kit.</strong> The listing describes the pack as "a manual change-review kit for PropTech &amp; Real Estate teams". Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>Synthetic sample columns.</strong> The 600-row CSV uses id, entity_name, metric_value, currency and captured_at, not EU or US district rent, sale-price or rental-yield fields. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Gaps in the listing</h3>
          <ul class="check-list limits-list">
            <li><strong>No EU or US district rental yield operations.</strong> The listing does not describe EU or US district rent data, gross or net yield formulas, district-level operations or EU or US data sources. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>No live EU or US data connection.</strong> The listing does not describe a live EU or US district rent, sale-price or yield data source or vendor integration. No live data or vendor integration is included in this $119 pack.</li>
            <li><strong>No free-template comparison.</strong> The listing does not compare the pack with free n8n community templates. This page makes no such comparison and invents no competitor prices, reviews or results.</li>
          </ul>
        </div>
      </div>
      <p class="spec-note">If you need live EU or US district rental yield data, this listing does not claim to provide it. Confirm current price and contents on the live Gumroad listing before checkout.</p>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page states only what the linked Gumroad listing says. It does not invent reviews, ratings, usage counts or performance results.</p>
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
            <tr><th scope="row">Is the Gumroad listing live?</th><td>Yes. It returns HTTP 200 with the title EU &amp; US District Rental Yield Ops Pack when checked on {TODAY}.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does it cost and how is it delivered?</th><td>$119 one-time, delivered as a 7.46 KB ZIP.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What is inside the ZIP?</th><td>A 3-node importable n8n workflow, a 600-row synthetic CSV dataset, a Notion workspace blueprint, an ROI calculator CSV and a PLAYBOOK.md.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Does it use live data or vendor integrations?</th><td>No. The listing states the workflow runs offline on synthetic data and explicitly says "No live data or vendor integration is included."</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Does it cover EU or US district rental yield calculations?</th><td>Not according to the listing. It describes the pack as "a manual change-review kit for PropTech &amp; Real Estate teams" and does not describe EU or US district rent data, gross or net yield formulas, district-level operations or EU or US data sources.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Does it compare with free n8n community templates?</th><td>No. The listing does not compare the pack with free n8n community templates.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Are reviews, ratings or performance numbers claimed here?</th><td>No. This page states only the sourced listing facts and invents no numbers.</td><td>Not claimed</td></tr>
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
          <h3><a href="{MULTI_PORTAL_GUIDE}">Multi-Portal Rental Comps &amp; Yield Kit</a></h3>
          <p>Another property yield buyer guide with sourced listing facts and comp definitions.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{MUNICIPAL_GUIDE}">US Municipal Building Permit &amp; Enriched Ops Pack</a></h3>
          <p>Another one-time n8n workflow buyer guide with the same sourced listing format.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" data-pack-price="119" rel="noopener">Open EU &amp; US District Rental Yield Ops Pack on Gumroad</a>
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
        PRODUCT_NAME,
        "HTTP 200",
        "$119",
        "7.46 KB",
        "3-node importable n8n workflow",
        "600-row synthetic CSV dataset",
        "Notion workspace blueprint",
        "ROI calculator CSV",
        "PLAYBOOK.md",
        "runs offline on synthetic data",
        "No live data or vendor integration is included.",
        "a manual change-review kit for PropTech & Real Estate teams",
        "does not describe EU or US district rental yield",
        "does not compare the pack with free n8n community templates",
        "First successful use and path to payment",
        "Direct buyer answer",
        "Limits: what the listing does not include or claim",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "data-gumroad-checkout",
        "<h1>EU &amp; US District Rental Yield Ops Pack</h1>",
        'id="sample-preview"',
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
