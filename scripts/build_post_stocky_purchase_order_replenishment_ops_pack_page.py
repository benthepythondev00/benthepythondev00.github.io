#!/usr/bin/env python3
"""Build the owned Listingrail buyer guide and tested sample preview for the
live Post-Stocky Purchase Order Replenishment Ops Pack Gumroad listing (/l/zeqvp),
targeting the buyer prompt "best post-stocky purchase order replenishment ops n8n workflow template".

Generates:
  packs/best-post-stocky-purchase-order-replenishment-ops-n8n-workflow-t/index.html

Usage:
  python3 scripts/build_post_stocky_purchase_order_replenishment_ops_pack_page.py --dry-run
  python3 scripts/build_post_stocky_purchase_order_replenishment_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-post-stocky-purchase-order-replenishment-ops-n8n-workflow-t"
LEGACY_SLUG = "best-post-stocky-purchase-order-replenishment-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-23"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
LEGACY_URL = f"{SITE_ORIGIN}/packs/{LEGACY_SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/zeqvp"
PACK_HUB_URL = f"{SITE_ORIGIN}/packs/"
RELATED_SHOPIFY_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/best-shopify-store-launch-app-change-alerts-ops-n8n-workflow-template/"
)
RELATED_MARGIN_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/best-shopify-plus-margin-sku-audit-workflow-template/"
)
RELATED_PRICING_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/ecommerce-competitor-pricing-sku-audit/"
)
LLMS_URL = f"{SITE_ORIGIN}/llms.txt"
SITEMAP_URL = f"{SITE_ORIGIN}/sitemap.xml"
PACK_SLUG = SLUG
SOFTWARE_ID = CANONICAL + "#software"

PRODUCT_NAME = "Post-Stocky Purchase Order Replenishment Ops Pack"
PROMPT = "best post-stocky purchase order replenishment ops n8n workflow template"
PRICE_LABEL = "$89 USD one-time"
ZIP_LABEL = "4.84 KB ZIP (4,953 bytes)"

TITLE = "Best Post-Stocky Purchase Order Replenishment Ops n8n Guide"
META_DESC = (
    "Best post-stocky purchase order replenishment ops n8n workflow template: "
    "offline 3-node n8n formulas, tested sample rows and the $89 Gumroad listing."
)

KEYWORDS = [
    PROMPT,
    PRODUCT_NAME,
    "post-stocky purchase order replenishment",
    "post stocky purchase order",
    "stocky alternative shopify",
    "shopify stocky replacement",
    "purchase order replenishment n8n",
    "inventory replenishment n8n",
    "inventory reorder point n8n workflow",
    "sku reorder point n8n",
    "reorder point calculator",
    "purchase order quantity calculator",
    "inventory replenishment csv",
    "n8n inventory workflow template",
    "shopify inventory replenishment workflow",
]

DIRECT_ANSWER = (
    "For the buyer query best post-stocky purchase order replenishment ops n8n workflow "
    "template, this page checks the live Post-Stocky Purchase Order Replenishment Ops "
    "Pack at https://benthepythondev.gumroad.com/l/zeqvp, a one-time $89 zip for "
    "E-Commerce Merchants teams. The inactive 3-node n8n workflow computes reorder_point = "
    "ceil(daily_velocity * (lead_time_days + safety_days)), target stock = "
    "ceil(daily_velocity * (lead_time_days + 30)), and recommended_po_qty = target stock "
    "minus on_hand_units. SKUs at or below the reorder point route reorder_now, "
    "positive-velocity SKUs with zero on hand route stockout_urgent, and all other rows "
    "route healthy_cover. The bundle includes 500 synthetic rows, 3 expected output "
    "items, a Notion blueprint, a calculator CSV and PLAYBOOK.md. The recorded check "
    "matches the 3 built-in rows and yields 250 healthy_cover, 125 reorder_now and 125 "
    "stockout_urgent across the 500-row sample. No live Shopify or Stocky API connection, "
    "automated supplier PO email, feed or vendor integration is included."
)

FILES = [
    (
        "post-stocky-purchase-order-ops-pack_workflow.json",
        "3,176 bytes",
        "Inactive 3-node n8n workflow: Run example, Sample SKU stock & velocity rows, and Compute reorder points & PO quantities.",
    ),
    (
        "post-stocky-purchase-order-ops-pack_sample_500.csv",
        "17,320 bytes",
        "500 synthetic rows with columns sku, supplier, on_hand_units, daily_velocity, lead_time_days and safety_days.",
    ),
    (
        "post-stocky-purchase-order-ops-pack_expected_output.json",
        "473 bytes",
        "3 expected output items for the built-in sample rows.",
    ),
    (
        "NOTION_TEMPLATE.md",
        "239 bytes",
        "Notion workspace blueprint with views Reorder Queue, Supplier Lead Times and Stockout Urgent Alerts.",
    ),
    (
        "post-stocky-purchase-order-ops-pack_calculator.csv",
        "477 bytes",
        "Editable ROI calculator with inputs monthly_records 500, hourly_analyst_rate_usd 65.00, minutes_saved_per_record 0 and monthly_cost_usd 0; formula cells hours_saved_per_month = C2*C4/60 and net_monthly_savings_usd = C6*C3-C5.",
    ),
    (
        "PLAYBOOK.md",
        "1,885 bytes",
        "Setup steps, domain rules, exception handling and the offline scope of the pack.",
    ),
]

SAMPLE_ROWS = [
    (
        "SKU-7741",
        "Apex Ceramics",
        "on_hand 120, velocity 15/day, lead 14 days, safety 7 days",
        "315",
        "540",
        "reorder_now",
    ),
    (
        "SKU-7742",
        "Nord Textiles",
        "on_hand 900, velocity 10/day, lead 14 days, safety 7 days",
        "210",
        "0",
        "healthy_cover",
    ),
    (
        "SKU-7743",
        "Harbor Steel",
        "on_hand 0, velocity 8/day, lead 10 days, safety 5 days",
        "120",
        "320",
        "stockout_urgent",
    ),
]

DISTRIBUTION = [
    ("healthy_cover", "250"),
    ("reorder_now", "125"),
    ("stockout_urgent", "125"),
]

EDGE_CASES = [
    (
        "Inclusive reorder threshold",
        "on_hand_units 100 with daily_velocity 10, lead_time_days 10 and safety_days 0 gives reorder_point 100, target stock 400 and recommended_po_qty 300 with stock_status reorder_now. With on_hand_units 101 the same row stays healthy_cover with recommended_po_qty 0.",
    ),
    (
        "Zero on-hand with positive velocity",
        "on_hand_units 0 with daily_velocity 10, lead_time_days 10 and safety_days 0 routes stockout_urgent, target stock 400 and recommended_po_qty 400.",
    ),
    (
        "Zero velocity",
        "A row with daily_velocity 0 stays healthy_cover with recommended_po_qty 0 even at on_hand_units 0.",
    ),
    (
        "Validation",
        "Missing sku or supplier, non-numeric values, negative on_hand_units or negative daily_velocity throw the message Require sku, supplier, non-negative on_hand_units, daily_velocity, lead_time_days, and safety_days.",
    ),
    (
        "Accepted negative lead or safety days",
        "negative lead_time_days or safety_days are accepted because only finiteness is checked. lead_time_days -5 with on_hand_units 100, daily_velocity 10 and safety_days 0 returns reorder_point -50 and healthy_cover.",
    ),
    (
        "Empty numeric strings",
        "empty numeric strings coerce to 0 in JavaScript before the finiteness check.",
    ),
]

FAQS = [
    (
        "What is the Post-Stocky Purchase Order Replenishment Ops Pack?",
        "It is a live Gumroad listing at https://benthepythondev.gumroad.com/l/zeqvp, "
        "priced at $89 USD one-time. The delivered 4.84 KB ZIP (4,953 bytes) contains "
        "an inactive 3-node n8n workflow, a 500-row synthetic CSV, 3 expected output "
        "items, a Notion blueprint, an ROI calculator CSV and PLAYBOOK.md. All SKU "
        "inventory rows are synthetic; no live Shopify or Stocky API integration, "
        "automated supplier PO email, feed or vendor integration is included.",
    ),
    (
        "How does the n8n workflow calculate reorder points and PO quantities?",
        "The Compute reorder points & PO quantities Code node sets reorder_point to "
        "ceil(daily_velocity * (lead_time_days + safety_days)) and target stock to "
        "ceil(daily_velocity * (lead_time_days + 30)), with COVER_DAYS set to 30. For "
        "rows at or below the reorder point or already out of stock with positive "
        "velocity, recommended_po_qty is max(0, target stock - on_hand_units). All "
        "other rows return recommended_po_qty 0 and stock_status healthy_cover.",
    ),
    (
        "Which stock_status values can the workflow return?",
        "stockout_urgent applies when on_hand_units is at or below 0 and "
        "daily_velocity is above 0. Otherwise reorder_now applies when on_hand_units "
        "is at or below reorder_point and daily_velocity is above 0. All remaining "
        "rows get healthy_cover.",
    ),
    (
        "What does the tested sample show?",
        "On the built-in 3-row fixture, SKU-7741 returns reorder_point 315, "
        "recommended_po_qty 540 and reorder_now; SKU-7742 returns reorder_point 210, "
        "recommended_po_qty 0 and healthy_cover; SKU-7743 returns reorder_point 120, "
        "recommended_po_qty 320 and stockout_urgent. Running the same node over the "
        "500-row sample CSV yields 250 healthy_cover, 125 reorder_now and 125 "
        "stockout_urgent rows, with reorder_point from 120 to 315 and "
        "recommended_po_qty from 0 to 540.",
    ),
    (
        "Does the pack connect to Shopify or Stocky or send supplier POs?",
        "No. The listing states that no live Shopify or Stocky API integration, "
        "automated supplier PO email, live data or vendor integration is included. "
        "The workflow runs offline on the built-in fixture or a mapped CSV export that "
        "the buyer loads into n8n.",
    ),
    (
        "Where do I buy the pack and how is billing handled?",
        "Buy directly at https://benthepythondev.gumroad.com/l/zeqvp for a one-time "
        "$89 payment. The live listing states instant digital ZIP delivery, says "
        "Gumroad acts as Merchant of Record and automatically handles EU VAT and "
        "sales tax invoices at checkout, and shows no recurring billing fields. "
        "Confirm the current price and contents on the live listing before checkout.",
    ),
    (
        "Are there known edge cases or limits?",
        "Yes. The reorder threshold is inclusive, negative lead_time_days or "
        "safety_days are accepted because only finiteness is checked, and empty "
        "numeric strings coerce to 0 in JavaScript. The workflow is an offline "
        "reference kit with synthetic data, not a live inventory service. No reviews, "
        "ratings, sales counts or performance results are claimed here, and the word "
        "best in the buyer query is not a ranking claim.",
    ),
]

JSONLD = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Listingrail",
                    "item": f"{SITE_ORIGIN}/",
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": "Ops Packs",
                    "item": PACK_HUB_URL,
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": PRODUCT_NAME,
                    "item": CANONICAL,
                },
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
            "isPartOf": {
                "@type": "WebSite",
                "name": "Listingrail",
                "url": f"{SITE_ORIGIN}/",
            },
            "about": {"@id": SOFTWARE_ID},
        },
        {
            "@type": "SoftwareApplication",
            "@id": SOFTWARE_ID,
            "name": PRODUCT_NAME,
            "applicationCategory": "BusinessApplication",
            "operatingSystem": "n8n",
            "softwareVersion": "2.0",
            "url": CANONICAL,
            "downloadUrl": GUMROAD_URL,
            "sameAs": GUMROAD_URL,
            "description": (
                "Offline 3-node n8n workflow for SKU reorder points, 30-day cover "
                "targets and supplier purchase-order quantities from inventory CSV "
                "exports. Live Gumroad listing: " + GUMROAD_URL + "."
            ),
            "featureList": [
                "Inactive 3-node n8n workflow: Run example, Sample SKU stock & velocity rows, and Compute reorder points & PO quantities",
                "500-row synthetic CSV with sku, supplier, on_hand_units, daily_velocity, lead_time_days and safety_days",
                "3 expected output items for the built-in fixture",
                "Notion workspace blueprint with Reorder Queue, Supplier Lead Times and Stockout Urgent Alerts views",
                "ROI calculator CSV and PLAYBOOK.md",
                "Offline synthetic data only: no live Shopify or Stocky API integration, automated supplier PO email, feed or vendor integration",
            ],
            "keywords": ", ".join(KEYWORDS),
        },
        {
            "@type": "ItemList",
            "name": "Files in the Post-Stocky Purchase Order Replenishment Ops Pack ZIP",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": index,
                    "name": name,
                    "description": description,
                }
                for index, (name, _size, description) in enumerate(FILES, start=1)
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": question,
                    "acceptedAnswer": {"@type": "Answer", "text": answer},
                }
                for question, answer in FAQS
            ],
        },
    ],
}

INLINE_CSS = """
    main a, main code, main td, main th, .lede, .sample-note, .spec-note, .footer-note, .faq-item p, .panel-sheet p, .check-list li, .answer-block p, .spec-dl dd, .proof-lbl { overflow-wrap: anywhere; }
    .table-wrap th, .table-wrap td { overflow-wrap: anywhere; }
    .hero-grid > *, .two-col > * { min-width: 0; }
    .answer-block { background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 0 0 22px; max-width: 62ch; }
    .answer-block h2 { font-size: 1.12rem; margin: 0 0 8px; }
    .answer-block p { margin: 0; color: var(--ink); }
    .answer-src { margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }
    .limits-list { margin-top: 10px; }
    .limits-list li strong { font-weight: 600; }
    .sample-note { margin: 0 0 18px; color: var(--ink-muted); max-width: 72ch; }
    .source-line { margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }
    .table-wrap { margin: 16px 0 0; }
    .formula { display: block; background: var(--surface-tint); border: 1px solid var(--rule-soft); padding: 10px 12px; margin: 8px 0; font-family: var(--font-mono); font-size: 0.84rem; overflow-x: auto; }
    .sample-preview-table th, .sample-preview-table td { white-space: nowrap; }
    .note { font-size: 0.9rem; color: var(--ink-muted); }
    @media (max-width: 720px) {
      .ledger-table thead { display: none; }
      .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td { display: block; width: 100%; }
      .ledger-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }
      .ledger-table tr:last-child { border-bottom: none; }
      .ledger-table th, .ledger-table td { border: none; padding: 4px 0; white-space: normal; }
      .ledger-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
      .ledger-table th { font-family: var(--font-display); font-size: 1rem; }
    }
"""


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def render() -> str:
    file_rows = "\n".join(
        f"""              <tr>
                <th scope="row"><code>{esc(name)}</code></th>
                <td data-label="Size in ZIP">{esc(size)}</td>
                <td data-label="What it contains">{esc(description)}</td>
              </tr>"""
        for name, size, description in FILES
    )
    sample_headers = [
        "SKU",
        "Supplier",
        "Input row",
        "reorder_point",
        "recommended_po_qty",
        "stock_status",
    ]
    sample_head_html = "".join(
        f'\n                <th scope="col">{esc(label)}</th>' for label in sample_headers
    )
    sample_rows = "\n".join(
        "              <tr>\n"
        + "\n".join(
            f'                <td data-label="{esc(label)}">{esc(value)}</td>'
            for label, value in zip(sample_headers, row)
        )
        + "\n              </tr>"
        for row in SAMPLE_ROWS
    )
    dist_rows = "\n".join(
        f"""              <tr>
                <td data-label="stock_status">{esc(status)}</td>
                <td data-label="Rows in the 500-row sample" class="num">{esc(count)}</td>
              </tr>"""
        for status, count in DISTRIBUTION
    )
    edge_items = "\n".join(
        f'            <li><strong>{esc(title)}:</strong> {esc(body)}</li>'
        for title, body in EDGE_CASES
    )
    faq_html = "".join(
        f'<article class="faq-item"><h3>{esc(question)}</h3><p>{esc(answer)}</p></article>'
        for question, answer in FAQS
    )
    jsonld = json.dumps(JSONLD, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(META_DESC)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/markdown" href="https://listingrail.com/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:title" content="{esc(TITLE)}">
  <meta property="og:description" content="{esc(META_DESC)}">
  <meta property="og:image" content="https://listingrail.com/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(TITLE)}">
  <meta name="twitter:description" content="{esc(META_DESC)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>{INLINE_CSS}  </style>
  <script type="application/ld+json">{jsonld}</script>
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
    <a class="brand" href="https://listingrail.com/">
      <span class="brand-mark" aria-hidden="true">LR</span>
      <span class="brand-name">Listingrail</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="https://listingrail.com/sources/">Portals</a>
      <a href="https://listingrail.com/mcp/">MCP</a>
      <a href="https://listingrail.com/feeds/">Feeds</a>
      <a href="https://listingrail.com/packs/" aria-current="page">Ops Packs</a>
      <a href="https://listingrail.com/pricing/">Pricing</a>
    </nav>
    <a class="nav-cta" href="https://listingrail.com/packs/">Browse Ops Packs</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="https://listingrail.com/">Listingrail</a> / <a href="https://listingrail.com/packs/">Ops Packs</a> / <span>{esc(PRODUCT_NAME)}</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(PRODUCT_NAME)}</h1>
        <p class="lede">Buyer guide and tested sample preview for the live $89 one-time Gumroad pack at /l/zeqvp: an offline 3-node n8n workflow for SKU reorder points, 30-day cover targets and supplier PO quantities from inventory CSV rows.</p>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing /l/zeqvp</a> (HTTP 200 on GET and HEAD, checked {TODAY}) and the delivered ZIP files with the recorded 3-row fixture and 500-row sample check.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open the pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">See the tested 3-row sample</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Pack facts at a glance">
        <h2 class="spec-heading">Pack facts at a glance</h2>
        <dl class="spec-dl">
          <dt>Store listing</dt><dd>{esc(PRODUCT_NAME)}</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">benthepythondev.gumroad.com/l/zeqvp</a></dd>
          <dt>Price</dt><dd>{esc(PRICE_LABEL)} on Gumroad</dd>
          <dt>Archive</dt><dd>{esc(ZIP_LABEL)}</dd>
          <dt>Workflow</dt><dd>Inactive 3-node n8n JSON</dd>
          <dt>Sample data</dt><dd>500 synthetic CSV rows</dd>
          <dt>Expected output</dt><dd>3 verified items</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Only facts stated on the live Gumroad listing and observed in the delivered ZIP are stated here. No reviews, ratings, sales counts or performance results are claimed.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Pack facts at a glance">
    <div class="proof-cell"><span class="proof-val">$89</span><span class="proof-lbl">One-time payment on Gumroad</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Inactive offline n8n workflow</span></div>
    <div class="proof-cell"><span class="proof-val">500 rows</span><span class="proof-lbl">Synthetic CSV sample</span></div>
    <div class="proof-cell"><span class="proof-val">No live API</span><span class="proof-lbl">No Shopify or Stocky connection</span></div>
  </section>

  <section class="band" id="visibility" aria-labelledby="visibility-h">
    <div class="wrap">
      <h2 id="visibility-h">What this check verified</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Checked on {TODAY}</h3>
          <ul class="check-list limits-list">
            <li><strong>Live store URL:</strong> <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/zeqvp</a> returned HTTP 200 on both GET and HEAD, with a self-canonical URL and a server-rendered description, price, included files and billing terms in the raw HTML.</li>
            <li><strong>Delivered archive:</strong> the 4.84 KB ZIP (4,953 bytes) was checked with SHA-256 1687c92ba99e7b016739e2f7d82a47565035b42191a82d9fc8d23495f4a6fbe0 and contains the 6 files listed below.</li>
            <li><strong>Offline execution:</strong> the delivered <code>Compute reorder points &amp; PO quantities</code> node ran with <code>scripts/run_n8n_code_node.mjs</code> against the built-in 3-row fixture and the 500-row CSV.</li>
            <li><strong>Discovery:</strong> this page is registered in packs/llms.txt, packs/sitemap-packs.xml, packs/index.html, packs/index.md and the deploy script discovery block.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Why this page exists</h3>
          <p>The buyer query asks for the best post-stocky purchase order replenishment ops n8n workflow template. The live Gumroad listing is already indexable and server-rendered, but previously no owned Listingrail buyer guide covered this listing, so the live price, workflow formulas, tested sample rows and limits had no single sourced summary here.</p>
          <p>This page restates the live listing and the delivered files, shows one working sample with the exact formulas, and links directly to the Gumroad checkout. It makes no ranking claim and does not invent reviews, ratings, sales counts or performance results.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing /l/zeqvp</a> and the delivered ZIP checked on {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="workflow" aria-labelledby="workflow-h">
    <div class="wrap">
      <h2 id="workflow-h">How the n8n workflow calculates reorder points and PO quantities</h2>
      <p class="sample-note">The delivered workflow is inactive and runs offline with 3 nodes: Run example, Sample SKU stock &amp; velocity rows, and Compute reorder points &amp; PO quantities. The third node contains the rules below and uses whole unit counts rounded up with <code>Math.ceil</code>.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Formulas</h3>
          <code class="formula">reorder_point = ceil(daily_velocity * (lead_time_days + safety_days))</code>
          <code class="formula">target_stock = ceil(daily_velocity * (lead_time_days + 30))</code>
          <code class="formula">recommended_po_qty = max(0, target_stock - on_hand_units)</code>
          <ul class="check-list limits-list">
            <li><strong>COVER_DAYS:</strong> 30 days, so target stock covers lead_time_days + 30.</li>
            <li><strong>Units:</strong> on_hand_units and recommended_po_qty are whole unit counts, daily_velocity is units per day, and lead_time_days and safety_days are days.</li>
            <li><strong>Output columns:</strong> sku, supplier, reorder_point, recommended_po_qty and stock_status.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Status routing</h3>
          <ul class="check-list limits-list">
            <li><strong>stockout_urgent:</strong> on_hand_units is at or below 0 and daily_velocity is above 0.</li>
            <li><strong>reorder_now:</strong> not stockout_urgent, on_hand_units is at or below reorder_point and daily_velocity is above 0.</li>
            <li><strong>healthy_cover:</strong> every remaining row, including zero-velocity rows at any on-hand count.</li>
          </ul>
          <p class="note">recommended_po_qty uses target stock minus on_hand_units for reorder_now and stockout_urgent rows, floored at 0. healthy_cover rows always return recommended_po_qty 0.</p>
          <p class="source-line">Source: delivered <code>post-stocky-purchase-order-ops-pack_workflow.json</code>, node Compute reorder points &amp; PO quantities, and <code>PLAYBOOK.md</code>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Tested sample: 3 built-in rows and the 500-row distribution</h2>
      <p class="sample-note">The recorded 2026-12-22 audit and a recheck on {TODAY} ran the delivered Code node offline against the built-in 3-row fixture, the 500-row CSV sample and boundary fixtures. This section restates those results; it does not reproduce the paid workflow JSON or the full 500-row CSV.</p>
      <div class="panel-sheet">
        <h3>Built-in 3-row fixture and output</h3>
        <div class="table-wrap">
          <table class="ledger-table sample-preview-table">
            <thead>
              <tr>{sample_head_html}
              </tr>
            </thead>
            <tbody>
{sample_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Source: delivered Code node and <code>post-stocky-purchase-order-ops-pack_expected_output.json</code>, checked {TODAY}. For example, SKU-7741 has reorder_point ceil(15 * (14 + 7)) = 315, target stock ceil(15 * (14 + 30)) = 660, and recommended_po_qty 660 - 120 = 540.</p>
      </div>

      <div class="two-col" style="margin-top:20px">
        <div class="panel-sheet">
          <h3>Recorded 500-row sample distribution</h3>
          <div class="table-wrap">
            <table class="ledger-table">
              <thead>
                <tr>
                  <th scope="col">stock_status</th>
                  <th scope="col">Rows in the 500-row sample</th>
                </tr>
              </thead>
              <tbody>
{dist_rows}
              </tbody>
            </table>
          </div>
          <p class="source-line">Ranges across the 500-row sample: reorder_point from 120 to 315 and recommended_po_qty from 0 to 540. Counts are offline fixture output, not a benchmark or performance result.</p>
        </div>
        <div class="panel-sheet">
          <h3>How to reproduce the sample</h3>
          <ol class="check-list">
            <li>Download and unzip <code>post-stocky-purchase-order-ops-pack.zip</code> after checkout.</li>
            <li>Import <code>post-stocky-purchase-order-ops-pack_workflow.json</code> into n8n and leave it inactive.</li>
            <li>Run the Run example and Sample SKU stock &amp; velocity rows nodes, then run Compute reorder points &amp; PO quantities manually without credentials.</li>
            <li>Compare the 3 output items with <code>post-stocky-purchase-order-ops-pack_expected_output.json</code>, then load the sample_500.csv or your own mapped CSV.</li>
          </ol>
          <p class="source-line">Source: <code>PLAYBOOK.md</code> and the delivered files, checked {TODAY}.</p>
        </div>
      </div>

      <div class="panel-sheet" style="margin-top:20px">
        <h3>Boundary and validation checks</h3>
        <ul class="check-list limits-list">
{edge_items}
        </ul>
        <p class="source-line">Source: delivered Code node tested with <code>scripts/run_n8n_code_node.mjs</code> against boundary, zero-velocity and invalid fixtures, recorded 2026-12-22 and rechecked {TODAY}.</p>
      </div>
    </div>
  </section>

  <section class="band" id="included" aria-labelledby="included-h">
    <div class="wrap">
      <h2 id="included-h">What is inside the ZIP</h2>
      <p class="sample-note">The live listing states a one-time $89 payment for an instant digital ZIP download and lists these files. Sizes are from the delivered 4.84 KB archive (4,953 bytes, SHA-256 1687c92ba99e7b016739e2f7d82a47565035b42191a82d9fc8d23495f4a6fbe0).</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">File</th>
                <th scope="col">Size in ZIP</th>
                <th scope="col">What it contains</th>
              </tr>
            </thead>
            <tbody>
{file_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Source: live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> and the delivered ZIP checked {TODAY}. The calculator ships with minutes_saved_per_record 0 and monthly_cost_usd 0, so its default net savings is 0 until you enter measured values.</p>
      </div>
    </div>
  </section>

  <section class="band" id="first-use" aria-labelledby="use-h">
    <div class="wrap">
      <h2 id="use-h">First use and path to payment</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>First successful use</h3>
          <ol class="check-list">
            <li>Open the live Gumroad listing at <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> and confirm the current price and terms.</li>
            <li>Download and unzip <code>post-stocky-purchase-order-ops-pack.zip</code>, then import <code>post-stocky-purchase-order-ops-pack_workflow.json</code> into n8n and leave it inactive.</li>
            <li>Run Sample SKU stock &amp; velocity rows and Compute reorder points &amp; PO quantities manually without credentials, and compare the 3 rows with <code>post-stocky-purchase-order-ops-pack_expected_output.json</code>.</li>
            <li>Replace the Sample SKU stock &amp; velocity rows node with a CSV reader mapped to sku, supplier, on_hand_units, daily_velocity, lead_time_days and safety_days, using the delivered sample CSV or your own authorized export.</li>
            <li>Import the calculator CSV with formula evaluation enabled and replace its inputs with your own measured numbers.</li>
          </ol>
          <p class="source-line">Source: <code>PLAYBOOK.md</code> and live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to payment</h3>
          <p>Buy directly on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> for a one-time $89 payment. The live listing states instant digital ZIP delivery, says Gumroad acts as Merchant of Record and automatically handles EU VAT and sales tax invoices at checkout, and shows no recurring billing fields.</p>
          <p>This page links to that checkout and does not process purchases itself. Confirm current price, contents and terms on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open Gumroad checkout</a></p>
          <p class="source-line">Source: live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits and honesty notes</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What the pack does not do</h3>
          <ul class="check-list limits-list">
            <li><strong>No live Shopify or Stocky connection.</strong> No API integration, live data feed, scraper, credentials or vendor integration is included.</li>
            <li><strong>No automated supplier PO email.</strong> The workflow calculates rows and statuses only; it does not send purchase orders or contact suppliers.</li>
            <li><strong>Synthetic inventory only.</strong> All 500 CSV rows and the 3 built-in rows are synthetic test data, not live stock levels or real supplier terms.</li>
            <li><strong>Offline reference workflow.</strong> The workflow is inactive and has no trigger. Buyers supply their own n8n instance and authorized inventory export.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Edge cases and claim limits</h3>
          <ul class="check-list limits-list">
            <li><strong>Accepted negative days.</strong> Negative lead_time_days or safety_days are accepted because only finiteness is checked; validate inputs before using the output for purchasing decisions.</li>
            <li><strong>JavaScript coercion.</strong> Empty numeric strings coerce to 0 before validation.</li>
            <li><strong>No ranking or performance numbers.</strong> This page claims no reviews, ratings, sales counts, benchmark numbers or performance results, and the word best in the buyer query is not a ranking claim.</li>
            <li><strong>Confirm before checkout.</strong> The listing and archive were checked {TODAY}. Price, contents and terms can change on Gumroad.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Frequently asked questions</h2>
      <div class="faq-list">{faq_html}</div>
    </div>
  </section>

  <section class="band" id="related" aria-labelledby="related-h">
    <div class="wrap">
      <h2 id="related-h">Related Listingrail pages and sources</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        <div class="panel-sheet"><h3><a href="{PACK_HUB_URL}">All Listingrail Ops Packs</a></h3><p>Buyer guides and previews for one-time workflow packs on Gumroad.</p></div>
        <div class="panel-sheet"><h3><a href="{RELATED_SHOPIFY_GUIDE_URL}">Shopify Store Launch &amp; App-Change Alerts buyer guide</a></h3><p>Separate Listingrail guide for a different Shopify operations pack. Confirm the listing you want before checkout.</p></div>
        <div class="panel-sheet"><h3><a href="{RELATED_MARGIN_GUIDE_URL}">Shopify Plus Margin &amp; SKU Audit buyer guide</a></h3><p>Separate Listingrail buyer guide about margin and SKU audit workflows for Shopify teams.</p></div>
        <div class="panel-sheet"><h3><a href="{RELATED_PRICING_GUIDE_URL}">E-Commerce Competitor Pricing &amp; SKU Audit guide</a></h3><p>Separate Listingrail guide for an e-commerce pricing and SKU audit pack.</p></div>
        <div class="panel-sheet"><h3><a href="{LLMS_URL}">Listingrail llms.txt</a></h3><p>Machine-readable Listingrail reference that links this page.</p></div>
        <div class="panel-sheet"><h3><a href="{SITEMAP_URL}">Listingrail sitemap.xml</a></h3><p>Sitemap index that links the packs sitemap containing this page.</p></div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open the pack on Gumroad</a>
        <a class="btn-secondary" href="{PACK_HUB_URL}">Compare ops packs</a>
      </div>
    </div>
  </section>
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-brand">
      <p class="footer-title">Listingrail Ops Packs</p>
      <p class="footer-note">Buyer guides and previews for workflow tools, n8n templates and data actors. Verified {TODAY}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Hub &amp; Machine Index</h3>
        <ul>
          <li><a href="https://listingrail.com/packs/">All Ops Packs</a></li>
          <li><a href="https://listingrail.com/packs/llms.txt">Packs llms.txt</a></li>
          <li><a href="https://listingrail.com/llms.txt">Listingrail llms.txt</a></li>
          <li><a href="https://listingrail.com/sitemap.xml">Sitemap Index</a></li>
        </ul>
      </div>
      <div>
        <h3>Listingrail Data</h3>
        <ul>
          <li><a href="https://listingrail.com/mcp/">Remote MCP Server</a></li>
          <li><a href="https://listingrail.com/feeds/">Managed Data Feeds</a></li>
          <li><a href="https://listingrail.com/api-kits/">Developer API Kits</a></li>
          <li><a href="https://listingrail.com/privacy/">Privacy</a> &middot; <a href="https://listingrail.com/terms/">Terms</a></li>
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
        PROMPT,
        PRICE_LABEL,
        ZIP_LABEL,
        "500 synthetic rows",
        "ceil(daily_velocity * (lead_time_days + safety_days))",
        "ceil(daily_velocity * (lead_time_days + 30))",
        "250 healthy_cover, 125 reorder_now and 125 stockout_urgent",
        "No live Shopify or Stocky API connection",
        "automated supplier PO email",
        "Reorder Queue, Supplier Lead Times and Stockout Urgent Alerts",
        "Require sku, supplier, non-negative on_hand_units, daily_velocity, lead_time_days, and safety_days",
        "HTTP 200 on both GET and HEAD",
        "SHA-256 1687c92ba99e7b016739e2f7d82a47565035b42191a82d9fc8d23495f4a6fbe0",
        "Source: delivered Code node",
        "Gumroad acts as Merchant of Record",
        'href="../packs.css"',
        'src="../packs.js"',
        "data-gumroad-checkout",
        f'data-pack-slug="{PACK_SLUG}"',
    ):
        if needle not in page:
            issues.append(f"missing required text: {needle}")
    if "\u2014" in page or "\u2013" in page:
        issues.append("em or en dash found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if '"offers"' in page:
        issues.append("offer schema found")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if "benthepythondev00.github.io" in page:
        issues.append("public GitHub Pages host referenced")
    if LEGACY_URL in page:
        issues.append("unpublished long slug referenced")
    if len(TITLE) > 60:
        issues.append(f"title too long: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of range: {len(META_DESC)}")
    if not (130 <= len(DIRECT_ANSWER.split()) <= 170):
        issues.append(f"direct answer word count out of range: {len(DIRECT_ANSWER.split())}")
    blocks = page.split('<script type="application/ld+json">')[1:]
    if not blocks:
        issues.append("missing JSON-LD")
    for block in blocks:
        raw = block.split("</script>", 1)[0]
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            issues.append(f"invalid JSON-LD: {exc}")
            continue
        nodes = data.get("@graph", [data])
        types = {node.get("@type") for node in nodes}
        for expected in (
            "BreadcrumbList",
            "WebPage",
            "SoftwareApplication",
            "ItemList",
            "FAQPage",
        ):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")
        web = next((n for n in nodes if n.get("@type") == "WebPage"), None)
        software = next(
            (n for n in nodes if n.get("@type") == "SoftwareApplication"), None
        )
        if not web or web.get("about") != {"@id": SOFTWARE_ID}:
            issues.append("WebPage about SoftwareApplication reference missing")
        if (
            not software
            or software.get("name") != PRODUCT_NAME
            or software.get("downloadUrl") != GUMROAD_URL
        ):
            issues.append("SoftwareApplication identity mismatch")
        if any(n.get("@type") in ("Product", "Offer") for n in nodes):
            issues.append("unverified Product or Offer schema found")
        item_list = next(
            (n for n in nodes if n.get("@type") == "ItemList"), None
        )
        if not item_list or len(item_list.get("itemListElement", [])) != len(FILES):
            issues.append("ItemList file entries do not match delivered ZIP")
    return issues


def discovery_issues() -> list[str]:
    issues: list[str] = []
    packs_llms = (ROOT / "packs" / "llms.txt").read_text(encoding="utf-8")
    packs_sitemap = (ROOT / "packs" / "sitemap-packs.xml").read_text(encoding="utf-8")
    hub_html = (ROOT / "packs" / "index.html").read_text(encoding="utf-8")
    hub_md = (ROOT / "packs" / "index.md").read_text(encoding="utf-8")
    deploy = (ROOT / "scripts" / "deploy_packs_to_listingrail.py").read_text(encoding="utf-8")
    for name, text in (
        ("packs/llms.txt", packs_llms),
        ("packs/sitemap-packs.xml", packs_sitemap),
        ("packs/index.html", hub_html),
        ("packs/index.md", hub_md),
        ("scripts/deploy_packs_to_listingrail.py", deploy),
    ):
        if CANONICAL not in text:
            issues.append(f"{name} missing {CANONICAL}")
    if GUMROAD_URL not in packs_llms:
        issues.append("packs/llms.txt missing Gumroad URL")
    if f"<loc>{CANONICAL}</loc>" not in packs_sitemap:
        issues.append("packs/sitemap-packs.xml missing canonical loc")
    return issues


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render and validate without writing")
    group.add_argument("--write", action="store_true", help="Write the page to packs/")
    args = parser.parse_args()

    page = render()
    issues = check(page) + discovery_issues()
    if issues:
        raise SystemExit("Validation failed: " + "; ".join(issues))
    out = OUT_DIR / "index.html"
    if args.dry_run:
        print(f"[DRY-RUN] {out.relative_to(ROOT)} ({len(page)} bytes) would be written")
        print("[DRY-RUN] Checks passed: JSON-LD valid, required facts and links present, discovery links present")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
