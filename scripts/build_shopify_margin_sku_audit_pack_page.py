#!/usr/bin/env python3
"""Build the Listingrail buyer guide and sample preview page for the
Shopify Plus Margin & SKU Audit Kit Gumroad listing.

Generates:
  packs/best-shopify-plus-margin-sku-audit-workflow-template/index.html

Usage:
  python3 scripts/build_shopify_margin_sku_audit_pack_page.py --dry-run
  python3 scripts/build_shopify_margin_sku_audit_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-shopify-plus-margin-sku-audit-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/rshzfi"
N8N_URL = (
    "https://n8n.io/workflows/24637-shield-shopify-order-margins-with-openai-"
    "google-sheets-slack-and-gmail/"
)
SKILL_URL = (
    "https://skillsmp.com/creators/40rty-ai/shopify-admin-skills/skills-"
    "merchandising-shopify-admin-cogs-completeness-audit"
)
MIXTABLE_URL = (
    "https://www.mixtable.com/help-center/user-guide/shopify/"
    "shopify-profit-margin-cogs-analytics/"
)

PRODUCT_NAME = "Shopify Plus Margin & SKU Audit Kit"
N8N_LABEL = "n8n workflow #24637"
SKILL_NAME = "shopify-admin-cogs-completeness-audit"
MIXTABLE_LABEL = "Mixtable Shopify profit, margin and COGS guide"

TITLE = "Best Shopify Plus Margin & SKU Audit Workflow Template | Listingrail"
META_DESC = (
    "Buyer guide to the live Shopify Plus Margin & SKU Audit Kit on Gumroad, with sourced "
    "notes on n8n workflow #24637, the read-only COGS completeness audit skill, and Mixtable "
    "margin formulas."
)

FORMULA_ROWS = [
    (
        "1",
        "COGS",
        "current variant cost times quantity sold",
        "COGS = current variant cost x quantity sold",
        MIXTABLE_URL,
        MIXTABLE_LABEL,
    ),
    (
        "2",
        "Gross profit",
        "sales minus COGS",
        "Gross profit = sales - COGS",
        MIXTABLE_URL,
        MIXTABLE_LABEL,
    ),
    (
        "3",
        "Gross margin",
        "gross profit divided by sales, times 100",
        "Gross margin = (gross profit / sales) x 100",
        MIXTABLE_URL,
        MIXTABLE_LABEL,
    ),
]

WORKFLOW_STEPS = [
    "Audits multi-SKU Shopify orders for carrier surcharges and DIM weight",
    "Applies margin holds",
    "Routes approval",
    "Sends a CFO digest",
]

SKILL_FACTS = [
    "The skill is named shopify-admin-cogs-completeness-audit.",
    "It is read-only.",
    "It scans variants whose inventoryItem.unitCost is missing or zero.",
]

FACTS = [
    (
        "n8n workflow #24637",
        "The n8n workflow audits multi-SKU Shopify orders for carrier surcharges and DIM "
        "weight, applies margin holds, routes approval, and sends a CFO digest.",
        N8N_URL,
        "n8n workflow page",
    ),
    (
        "Read-only COGS completeness audit",
        "shopify-admin-cogs-completeness-audit is read-only and scans variants whose "
        "inventoryItem.unitCost is missing or zero.",
        SKILL_URL,
        "skillsmp skill page",
    ),
    (
        "Margin definitions",
        "Mixtable defines gross profit as sales minus COGS, gross margin as gross profit "
        "divided by sales times 100, and COGS as current variant cost times quantity sold.",
        MIXTABLE_URL,
        "Mixtable help page",
    ),
    (
        "Gumroad listing is live",
        "The existing Gumroad listing returns HTTP 200 and only the title "
        "'Shopify Plus Margin & SKU Audit Kit'.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FAQS = [
    (
        "What is the best Shopify Plus margin and SKU audit workflow template?",
        "The Shopify Plus Margin & SKU Audit Kit is live on Gumroad and returns HTTP 200 with "
        "that title. This page links straight to the Gumroad listing and cites three sourced "
        "references that frame a margin and SKU audit: n8n workflow #24637, the read-only "
        "shopify-admin-cogs-completeness-audit skill, and Mixtable's definitions for gross "
        "profit, gross margin and COGS. Check the Gumroad listing for current price and "
        "package contents.",
    ),
    (
        "Is the Shopify Plus Margin & SKU Audit Kit live?",
        "Yes. On 2026-12-15 the Gumroad listing at https://benthepythondev.gumroad.com/l/rshzfi "
        "returned HTTP 200 with the title Shopify Plus Margin & SKU Audit Kit. The listing "
        "returned only the title in the check for this page, so price and contents are read "
        "on Gumroad.",
    ),
    (
        "What does n8n workflow #24637 do?",
        "It audits multi-SKU Shopify orders for carrier surcharges and DIM weight, applies "
        "margin holds, routes approval, and sends a CFO digest. Source: "
        "https://n8n.io/workflows/24637-shield-shopify-order-margins-with-openai-google-sheets-slack-and-gmail/.",
    ),
    (
        "What does shopify-admin-cogs-completeness-audit scan?",
        "It is read-only and scans variants whose inventoryItem.unitCost is missing or zero. "
        "Source: https://skillsmp.com/creators/40rty-ai/shopify-admin-skills/skills-merchandising-shopify-admin-cogs-completeness-audit.",
    ),
    (
        "How does Mixtable define gross profit, gross margin and COGS?",
        "Mixtable defines gross profit as sales minus COGS, gross margin as gross profit "
        "divided by sales times 100, and COGS as current variant cost times quantity sold. "
        "Source: https://www.mixtable.com/help-center/user-guide/shopify/shopify-profit-margin-cogs-analytics/.",
    ),
    (
        "Does this page state a price, review count, or performance result?",
        "No. This page states only the four sourced facts listed above. It does not invent "
        "reviews, ratings, prices, savings, or usage numbers. The live Gumroad listing shows "
        "the current price and package contents.",
    ),
    (
        "Where do I get the Shopify Plus Margin & SKU Audit Kit?",
        "Open the direct Gumroad checkout link at https://benthepythondev.gumroad.com/l/rshzfi. "
        "This Listingrail page is a buyer guide and does not process the purchase itself.",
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
                "operatingSystem": "n8n, Shopify",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide for the live Shopify Plus Margin & SKU Audit Kit on Gumroad, "
                    "with sourced notes on n8n workflow #24637, the read-only COGS completeness "
                    "audit skill, and Mixtable margin formulas."
                ),
                "featureList": [
                    "Gumroad listing returns HTTP 200 with the title Shopify Plus Margin & SKU Audit Kit",
                    "n8n workflow #24637 audits multi-SKU Shopify orders for carrier surcharges and DIM weight, applies margin holds, routes approval, and sends a CFO digest",
                    "shopify-admin-cogs-completeness-audit is read-only and scans variants whose inventoryItem.unitCost is missing or zero",
                    "Mixtable defines gross profit as sales minus COGS, gross margin as gross profit divided by sales times 100, and COGS as current variant cost times quantity sold",
                ],
                "keywords": (
                    "best shopify plus margin sku audit workflow template, shopify plus margin "
                    "sku audit, shopify order margin n8n workflow, shopify cogs completeness "
                    "audit, shopify dim weight surcharge audit, shopify gross margin template"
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
    formula_rows = "".join(
        f'<tr><td><code>{esc(step)}</code></td><td><strong>{esc(name)}</strong></td>'
        f'<td>{esc(desc)}</td><td><code>{esc(expr)}</code></td>'
        f'<td><a href="{esc(url)}" rel="noopener">{esc(label)}</a></td></tr>'
        for step, name, desc, expr, url, label in FORMULA_ROWS
    )
    workflow_items = "".join(f"<li>{esc(step)}</li>" for step in WORKFLOW_STEPS)
    skill_items = "".join(f"<li>{esc(fact)}</li>" for fact in SKILL_FACTS)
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Shopify Plus Margin &amp; SKU Audit</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best Shopify Plus Margin &amp; SKU Audit Workflow Template</h1>
        <p class="lede">A buyer guide to the Shopify Plus Margin &amp; SKU Audit Kit, live on Gumroad, with the three sourced references behind a margin and SKU audit: n8n workflow #24637, the read-only shopify-admin-cogs-completeness-audit skill, and Mixtable's gross profit, gross margin and COGS definitions.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">Open Shopify Plus Margin &amp; SKU Audit Kit on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the sample preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">Live</span>
          <span class="spec-term">Gumroad listing &middot; HTTP 200</span>
        </div>
        <dl class="spec-dl">
          <dt>Product</dt><dd>Shopify Plus Margin &amp; SKU Audit Kit</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">benthepythondev.gumroad.com/l/rshzfi</a></dd>
          <dt>Related n8n workflow</dt><dd>#24637, Shopify order margin audit to CFO digest</dd>
          <dt>Related COGS skill</dt><dd>shopify-admin-cogs-completeness-audit</dd>
          <dt>Margin definitions</dt><dd>Mixtable gross profit, gross margin and COGS</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">View live Gumroad listing</a>
        <p class="spec-note">The listing returned HTTP 200 with only the title Shopify Plus Margin &amp; SKU Audit Kit when checked on {TODAY}. Current price and package contents are shown on the Gumroad page.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">HTTP 200</span><span class="proof-lbl">Gumroad listing is live</span></div>
    <div class="proof-cell"><span class="proof-val">#24637</span><span class="proof-lbl">n8n workflow for Shopify order margins</span></div>
    <div class="proof-cell"><span class="proof-val">Read-only</span><span class="proof-lbl">COGS completeness audit skill</span></div>
    <div class="proof-cell"><span class="proof-val">3 formulas</span><span class="proof-lbl">Gross profit, gross margin and COGS</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for the best Shopify Plus margin SKU audit workflow template needs a live listing to buy and a clear view of the margin math and audit steps around it. This page points to the live Shopify Plus Margin &amp; SKU Audit Kit on Gumroad and cites the three sourced references that frame the audit.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The Gumroad listing is live and returns HTTP 200 with only the title Shopify Plus Margin &amp; SKU Audit Kit. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>n8n workflow #24637 audits multi-SKU Shopify orders for carrier surcharges and DIM weight, applies margin holds, routes approval, and sends a CFO digest. Source: <a href="{N8N_URL}" rel="noopener">n8n workflow page</a>.</li>
            <li>shopify-admin-cogs-completeness-audit is read-only and scans variants whose inventoryItem.unitCost is missing or zero. Source: <a href="{SKILL_URL}" rel="noopener">skillsmp skill page</a>.</li>
            <li>Mixtable defines gross profit as sales minus COGS, gross margin as gross profit divided by sales times 100, and COGS as current variant cost times quantity sold. Source: <a href="{MIXTABLE_URL}" rel="noopener">Mixtable help page</a>.</li>
            <li>No reviews, ratings, prices, savings, or usage numbers are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from one of these four URLs. Nothing else is asserted about the kit, the workflow, the skill, or the margin definitions.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: margin formulas, workflow steps and COGS scan</h2>
      <p class="lede">A reference view built only from the fields and steps named in the four sources. It is a planning aid, not a copy of the files inside the Gumroad kit.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview tabs">
          <button type="button" class="inspector-tab" role="tab" id="tab-formulas" aria-selected="true" aria-controls="panel-formulas">Margin Formula Ledger</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">n8n Workflow #24637</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-skill" aria-selected="false" aria-controls="panel-skill">COGS Audit Skill</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-formulas" aria-labelledby="tab-formulas">
          <div class="inspector-bar">
            <span>Three margin definitions from Mixtable, shown in calculation order</span>
            <a class="copy-btn" href="{MIXTABLE_URL}" rel="noopener">Open Mixtable help page</a>
          </div>
          <div style="overflow-x:auto; margin-top:18px">
            <table class="sample-table">
              <thead><tr><th scope="col">Step</th><th scope="col">Term</th><th scope="col">Mixtable definition</th><th scope="col">Expression</th><th scope="col">Source</th></tr></thead>
              <tbody>{formula_rows}</tbody>
            </table>
          </div>
          <p style="color:#c7c6bc;font-size:0.9rem;margin:14px 0 0">The order matters: COGS is computed from the current variant cost and quantity sold, gross profit subtracts that COGS from sales, and gross margin divides gross profit by sales and multiplies by 100. This is a reference table from the Mixtable source, not a claim about the Gumroad kit's internal files.</p>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n" hidden>
          <div class="inspector-bar">
            <span>Verified steps of n8n workflow #24637, in order</span>
            <a class="copy-btn" href="{N8N_URL}" rel="noopener">Open n8n workflow</a>
          </div>
          <ol class="check-list" style="color:#c7c6bc">{workflow_items}</ol>
          <ul class="check-list" style="color:#c7c6bc">
            <li>Source: <a href="{N8N_URL}" rel="noopener">{esc(N8N_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-skill" aria-labelledby="tab-skill" hidden>
          <div class="inspector-bar">
            <span>Verified summary of the COGS completeness audit skill</span>
            <a class="copy-btn" href="{SKILL_URL}" rel="noopener">Open skill page</a>
          </div>
          <ul class="check-list" style="color:#c7c6bc">{skill_items}
            <li>Source: <a href="{SKILL_URL}" rel="noopener">{esc(SKILL_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: the listing is live, returns HTTP 200, and has only the title Shopify Plus Margin &amp; SKU Audit Kit.</li>
            <li><a href="{N8N_URL}" rel="noopener">{esc(N8N_URL)}</a>: workflow #24637 audits multi-SKU Shopify orders for carrier surcharges and DIM weight, applies margin holds, routes approval, and sends a CFO digest.</li>
            <li><a href="{SKILL_URL}" rel="noopener">{esc(SKILL_URL)}</a>: shopify-admin-cogs-completeness-audit is read-only and scans variants whose inventoryItem.unitCost is missing or zero.</li>
            <li><a href="{MIXTABLE_URL}" rel="noopener">{esc(MIXTABLE_URL)}</a>: gross profit is sales minus COGS, gross margin is gross profit divided by sales times 100, and COGS is current variant cost times quantity sold.</li>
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
            <tr><th scope="row">Is the Shopify Plus Margin &amp; SKU Audit Kit live?</th><td>Yes. The listing returns HTTP 200 with only the title Shopify Plus Margin &amp; SKU Audit Kit.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does n8n workflow #24637 do?</th><td>Audits multi-SKU Shopify orders for carrier surcharges and DIM weight, applies margin holds, routes approval, and sends a CFO digest.</td><td><a href="{N8N_URL}" rel="noopener">n8n workflow page</a></td></tr>
            <tr><th scope="row">What does shopify-admin-cogs-completeness-audit scan?</th><td>It is read-only and scans variants whose inventoryItem.unitCost is missing or zero.</td><td><a href="{SKILL_URL}" rel="noopener">skillsmp skill page</a></td></tr>
            <tr><th scope="row">How does Mixtable define the margin terms?</th><td>Gross profit is sales minus COGS, gross margin is gross profit divided by sales times 100, and COGS is current variant cost times quantity sold.</td><td><a href="{MIXTABLE_URL}" rel="noopener">Mixtable help page</a></td></tr>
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
          <h3><a href="{SITE_ORIGIN}/packs/ecommerce-competitor-pricing-sku-audit/">E-Commerce Competitor Pricing &amp; SKU Audit Pack</a></h3>
          <p>Buyer guide and sample preview for a Shopify SKU audit and competitor pricing workflow kit.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/">Best SEC Form D Outbound Deal-Flow Spreadsheet Template</a></h3>
          <p>Buyer guide to a live Gumroad kit with sourced workflow notes and a direct checkout link.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{SLUG}" rel="noopener">Open Shopify Plus Margin &amp; SKU Audit Kit on Gumroad</a>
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
        N8N_URL,
        SKILL_URL,
        MIXTABLE_URL,
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "carrier surcharges",
        "DIM weight",
        "margin holds",
        "routes approval",
        "CFO digest",
        "shopify-admin-cogs-completeness-audit",
        "read-only",
        "inventoryItem.unitCost",
        "missing or zero",
        "gross profit",
        "gross margin",
        "COGS",
        "current variant cost times quantity sold",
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
