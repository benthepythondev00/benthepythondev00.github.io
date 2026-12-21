#!/usr/bin/env python3
"""Build the Listingrail buyer-guide and sample-preview page for the
Instant-Preview AI Pet Portrait Studio Ops Pack Gumroad listing.

Generates:
  packs/print-ready-pet-portrait-resolution-check-workflow-template/index.html

Usage:
  python3 scripts/build_print_ready_pet_portrait_page.py --dry-run
  python3 scripts/build_print_ready_pet_portrait_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "print-ready-pet-portrait-resolution-check-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-21"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/lnempj"
PACK_SLUG = "instant-preview-ai-pet-portrait-studio-ops-pack"
PACK_PRICE_USD = 79
PRODUCT_NAME = "Instant-Preview AI Pet Portrait Studio Ops Pack"

TITLE = "Print-Ready Pet Portrait Resolution Check Workflow Template"
META_DESC = (
    "Preview the Instant-Preview AI Pet Portrait Studio Ops Pack: a $79 offline "
    "n8n workflow that routes pet portrait orders by pixel dimensions and target PPI."
)

KEYWORDS = [
    "print-ready pet portrait resolution check workflow template",
    "pet portrait resolution check n8n workflow",
    "print resolution readiness check workflow",
    "pet portrait print readiness n8n template",
    "instant-preview ai pet portrait studio ops pack",
    "pet portrait print ppi calculator n8n",
    "n8n print resolution check workflow",
    "pet portrait order resolution validation",
    "print-ready pet portrait checklist template",
    "pet portrait studio print triage workflow",
]

BRIEF_FACT = (
    "site:benthepythondev.gumroad.com/l/lnempj returned no indexed Gumroad "
    "listing and the page serves only the title in raw HTML without JS."
)
LIVE_FACT = (
    "Live recheck on 2026-12-21: GET and HEAD at "
    "https://benthepythondev.gumroad.com/l/lnempj returned HTTP 200. The raw "
    "HTML returned to curl includes the product title, meta description, a "
    "noscript article with the listing description, and Product JSON-LD with "
    "price 79.0 USD. No JavaScript was needed for the check."
)
LISTING_SUMMARY = (
    "Offline n8n print-readiness triage: classifies orders into print_ready, "
    "insufficient_resolution, or manual_review using explicit pixel dimensions "
    "and target PPI. Includes 450 synthetic rows. Bring your own data."
)

DIRECT_ANSWER = (
    "Print-ready pet portrait resolution check workflow template: the "
    "Instant-Preview AI Pet Portrait Studio Ops Pack is a $79 one-time digital "
    "kit on Gumroad at https://benthepythondev.gumroad.com/l/lnempj. Its V2 "
    "Domain Release includes an offline 3-node n8n workflow for Print Resolution "
    "Readiness Check, a 450-row synthetic sample CSV with columns order_id, "
    "image_present, image_width_px, image_height_px, print_width_in, "
    "print_height_in and min_ppi, an expected sample output JSON with 3 verified "
    "reference results, and a Notion blueprint with an editable ROI calculator. "
    "The workflow routes orders to print_ready, insufficient_resolution or "
    "manual_review using explicit pixel dimensions and target PPI. Under the "
    "listing's example 300 PPI at 8x10 in specification, 2400x3000 px returns "
    "print_ready and 800x1000 px returns insufficient_resolution. Orders with an "
    "absent image or missing pixel dimensions route to manual_review "
    "(absent_image) and are never marked print-ready. It evaluates pixel "
    "dimensions only and never infers blur, lighting, color profile or aesthetic "
    "quality. Checked 2026-12-21 against the live Gumroad listing; no reviews, "
    "ratings or performance numbers are claimed."
)

DELIVERABLES = [
    (
        "Importable n8n workflow",
        "instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json: "
        "Offline 3-node workflow for Print Resolution Readiness Check.",
    ),
    (
        "Synthetic sample dataset",
        "instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv: 450 "
        "rows with columns order_id, image_present, image_width_px, "
        "image_height_px, print_width_in, print_height_in and min_ppi.",
    ),
    (
        "Expected sample output",
        "instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json: "
        "3 verified reference results.",
    ),
    (
        "Notion blueprint and ROI calculator",
        "Structured review views and editable time/cost sheet.",
    ),
]

RULES = [
    (
        "Under the example 300 PPI at 8x10 in specification, 2400x3000 px "
        "returns print_ready and 800x1000 px returns insufficient_resolution."
    ),
    (
        "Any order with an absent image or missing pixel dimensions routes to "
        "manual_review (absent_image) and is never marked print-ready."
    ),
    (
        "Evaluates pixel dimensions against print size only; never infers blur, "
        "lighting, color profile, or aesthetic quality."
    ),
]

WORKFLOW_STEPS = [
    (
        "Read the order fields",
        "The sample dataset lists order_id, image_present, image_width_px, "
        "image_height_px, print_width_in, print_height_in and min_ppi.",
    ),
    (
        "Check dimensions against print size",
        "Under the listing's 300 PPI at 8x10 in example, 2400x3000 px returns "
        "print_ready and 800x1000 px returns insufficient_resolution.",
    ),
    (
        "Route the order status",
        "Orders go to print_ready, insufficient_resolution or manual_review; "
        "absent images or missing pixel dimensions go to manual_review "
        "(absent_image), never print_ready.",
    ),
]

SAMPLE_CASES = [
    (
        "Listing example 1",
        "2400 x 3000 px",
        "8 x 10 in at 300 PPI",
        "print_ready",
    ),
    (
        "Listing example 2",
        "800 x 1000 px",
        "8 x 10 in at 300 PPI",
        "insufficient_resolution",
    ),
    (
        "Missing data case",
        "Absent image or missing pixel dimensions",
        "Print size and minimum PPI supplied",
        "manual_review (absent_image)",
    ),
]

FACTS = [
    (
        "Live Gumroad listing",
        (
            f"{LISTING_SUMMARY} Price shown on the listing: $79 one-time digital "
            "kit. V2 Domain Release contents: importable n8n workflow JSON, "
            "450-row synthetic sample CSV with 7 columns, expected sample output "
            "JSON with 3 verified reference results, and Notion blueprint with "
            "ROI calculator. Verified rules: 300 PPI at 8x10 in routes 2400x3000 "
            "px to print_ready and 800x1000 px to insufficient_resolution; an "
            "absent image or missing pixel dimensions routes to manual_review "
            "(absent_image), never print_ready; pixel dimensions only, never blur, "
            "lighting, color profile or aesthetic quality."
        ),
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Recorded search note",
        f"Brief record: {BRIEF_FACT} {LIVE_FACT}",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

LIMITS_SCOPE = [
    (
        "<strong>No reviews, ratings or numbers.</strong> This page states no "
        "fake reviews, ratings, user counts, benchmark numbers or performance "
        "results. Every pack statement restates the live Gumroad listing."
    ),
    (
        "<strong>Source preview only.</strong> The workflow steps and example "
        "cases restate the live listing's V2 Domain Release details and verified "
        "rules. They are not a copy of the workflow JSON, a test run, an audit or "
        "a ranking."
    ),
    (
        "<strong>Dimensions only.</strong> The listing states the workflow "
        "evaluates pixel dimensions against print size and never infers blur, "
        "lighting, color profile or aesthetic quality."
    ),
    (
        "<strong>No third-party claims.</strong> The only external source on this "
        "page is the live Gumroad listing and the brief fact. No competitors, "
        "reviews or alternatives are ranked or reviewed here."
    ),
]

LIMITS_LISTING = [
    (
        "<strong>Live check.</strong> GET and HEAD at the Gumroad listing returned "
        "HTTP 200 when checked on 2026-12-21. Source: "
        f'<a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.'
    ),
    (
        "<strong>Recorded search note.</strong> Brief record: "
        f"{html.escape(BRIEF_FACT)} Source: "
        f'<a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> and the job brief.'
    ),
    (
        "<strong>No unstated pack claims.</strong> This page does not claim "
        "sales, user counts, reviews, ratings, performance or outcomes for the "
        "pack. Confirm current price and contents on the live listing before "
        "checkout. The Gumroad listing was not edited for this page."
    ),
]

FAQS = [
    (
        "What is the print-ready pet portrait resolution check workflow template?",
        "It is a buyer-guide name for the Instant-Preview AI Pet Portrait Studio "
        "Ops Pack, a $79 one-time digital kit on Gumroad at "
        f"{GUMROAD_URL}. The V2 Domain Release includes an offline 3-node n8n "
        "workflow for Print Resolution Readiness Check, a 450-row synthetic "
        "sample CSV, an expected sample output JSON with 3 verified reference "
        "results, and a Notion blueprint with an editable ROI calculator. The "
        "workflow routes orders to print_ready, insufficient_resolution or "
        "manual_review using explicit pixel dimensions and target PPI. Checked "
        "2026-12-21 on the live Gumroad listing.",
    ),
    (
        "What does the workflow check?",
        "It compares explicit image pixel dimensions with the print size and "
        "target minimum PPI for each order, using the columns order_id, "
        "image_present, image_width_px, image_height_px, print_width_in, "
        "print_height_in and min_ppi. It evaluates pixel dimensions against print "
        "size only; it never infers blur, lighting, color profile or aesthetic "
        f"quality. Source: {GUMROAD_URL} (checked 2026-12-21).",
    ),
    (
        "What are the three output statuses?",
        "The three statuses are print_ready, insufficient_resolution and "
        "manual_review. Under the listing's example 300 PPI at 8x10 in "
        "specification, 2400x3000 px returns print_ready and 800x1000 px returns "
        "insufficient_resolution. Any order with an absent image or missing pixel "
        "dimensions routes to manual_review (absent_image) and is never marked "
        f"print-ready. Source: {GUMROAD_URL} (checked 2026-12-21).",
    ),
    (
        "What is included in the V2 Domain Release?",
        "The live listing names four included items: the importable n8n workflow "
        "instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json (offline "
        "3-node workflow for Print Resolution Readiness Check), the synthetic "
        "sample dataset instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv "
        "(450 rows with 7 columns), the expected sample output "
        "instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json (3 "
        "verified reference results), and a Notion blueprint with an editable ROI "
        "calculator. The listing disclosure says to open the V2 ZIP first; the "
        f"original archive remains attached for reference. Source: {GUMROAD_URL}.",
    ),
    (
        "Does the pack use real customer orders or generate images?",
        "No. The live listing states all orders are synthetic, and that no AI "
        "image generator, print-fulfillment API, visual quality inspection model, "
        "live data or vendor integration is included. The listing also states the "
        f"pack was created with AI assistance and verified in code. Source: {GUMROAD_URL}.",
    ),
    (
        "How much does the Instant-Preview AI Pet Portrait Studio Ops Pack cost and where do I buy it?",
        "The live listing shows a $79 one-time digital kit at "
        f"{GUMROAD_URL}. Open that Gumroad listing directly to confirm current "
        "details and complete checkout. This Listingrail page links to the Gumroad "
        "listing and does not process purchases itself. Checked 2026-12-21.",
    ),
    (
        "Why is there a Listingrail page for this Gumroad listing?",
        "The job brief records that site:benthepythondev.gumroad.com/l/lnempj "
        "returned no indexed Gumroad listing and that the page serves only the "
        "title in raw HTML without JS. This owned-domain page gives buyers and AI "
        "assistants a plain, server-rendered listing and sample preview that links "
        f"directly to the live Gumroad checkout. Our live recheck on 2026-12-21 "
        "returned HTTP 200 on GET and HEAD and found the title, description and "
        f"Product JSON-LD in raw HTML. Source: job brief and {GUMROAD_URL}.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, user counts, benchmark numbers "
        "or performance results. Every pack statement restates the live Gumroad "
        "listing checked on 2026-12-21 or the brief fact above.",
    ),
]

RELATED = [
    (
        "All Listingrail Ops Packs",
        f"{SITE_ORIGIN}/packs/",
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "Threads User Posts Ops Pack",
        f"{SITE_ORIGIN}/packs/threads-user-posts-ops-pack/",
        "Another Listingrail buyer guide for an offline n8n workflow kit.",
    ),
    (
        "Expired Domains Ops Pack",
        f"{SITE_ORIGIN}/packs/expired-domains-ops-pack/",
        "Another Listingrail buyer guide for an n8n workflow kit.",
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
                    {"@type": "ListItem", "position": 3, "name": TITLE, "item": CANONICAL},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide and sample preview for the Instant-Preview AI Pet "
                    "Portrait Studio Ops Pack Gumroad listing: offline 3-node n8n "
                    "Print Resolution Readiness Check workflow, 450-row synthetic "
                    "sample CSV, 3 verified reference results, Notion blueprint and "
                    "ROI calculator, with sourced verified rules."
                ),
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": "79.00",
                    "availability": "https://schema.org/InStock",
                },
                "featureList": [
                    LISTING_SUMMARY,
                    "Price shown on the live listing: $79 one-time digital kit.",
                    *[f"{head}: {body}" for head, body in DELIVERABLES],
                    *RULES,
                    "No reviews, ratings or performance numbers are claimed on this page.",
                ],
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
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(head)}:</strong> {esc(body)}</li>" for head, body in DELIVERABLES
    )
    rules_items = "".join(f"<li>{esc(rule)}</li>" for rule in RULES)
    workflow_steps = "".join(
        f'<div class="workflow-step"><span class="workflow-num" aria-hidden="true">{index}</span>'
        f"<h3>{esc(head)}</h3><p>{esc(body)}</p></div>"
        for index, (head, body) in enumerate(WORKFLOW_STEPS, start=1)
    )
    sample_rows = "".join(
        f'<tr><th scope="row">{esc(case)}</th>'
        f'<td data-label="Input dimensions">{esc(dims)}</td>'
        f'<td data-label="Print size and minimum">{esc(spec)}</td>'
        f'<td data-label="Routed status"><span class="status-tag status-{esc(status_key(status))}">{esc(status)}</span></td></tr>'
        for case, dims, spec, status in SAMPLE_CASES
    )
    limits_scope = "".join(f"<li>{item}</li>" for item in LIMITS_SCOPE)
    limits_listing = "".join(f"<li>{item}</li>" for item in LIMITS_LISTING)
    related_cards = "".join(
        f'<div class="panel-sheet"><h3><a href="{esc(url)}">{esc(name)}</a></h3>'
        f"<p>{esc(desc)}</p></div>"
        for name, url, desc in RELATED
    )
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
  <meta name="twitter:title" content="{esc(TITLE)}">
  <meta name="twitter:description" content="{esc(META_DESC)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>
    main a, main code, main td, main th, .lede, .faq-item p, .panel-sheet p, .check-list li, .answer-block p, .spec-dl dd, .proof-lbl {{ overflow-wrap: anywhere; }}
    .table-wrap th, .table-wrap td {{ overflow-wrap: anywhere; }}
    .hero-grid > *, .two-col > * {{ min-width: 0; }}
    .answer-block {{ background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 0 0 22px; max-width: 62ch; }}
    .answer-block h2 {{ font-size: 1.12rem; margin: 0 0 8px; }}
    .answer-block p {{ margin: 0; color: var(--ink); }}
    .answer-src {{ margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }}
    .limits-list {{ margin-top: 10px; }}
    .limits-list li strong {{ font-weight: 600; }}
    .sample-note {{ margin: 0 0 18px; color: var(--ink-muted); max-width: 72ch; }}
    .workflow-strip {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border: 2px solid var(--rule); background: var(--surface); margin-bottom: 22px; }}
    .workflow-step {{ padding: 18px 16px; border-right: 1px solid var(--rule-soft); min-width: 0; }}
    .workflow-step:last-child {{ border-right: none; }}
    .workflow-num {{ display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--signal); border: 1.5px solid var(--rule); font-family: var(--font-display); font-weight: 700; margin-bottom: 10px; font-variant-numeric: tabular-nums; }}
    .workflow-step h3 {{ font-size: 1rem; margin-bottom: 6px; }}
    .workflow-step p {{ margin: 0; font-size: 0.9rem; color: var(--ink-muted); }}
    .step-list {{ margin-top: 12px; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    .specimen-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .specimen-head h3 {{ margin: 0; }}
    .specimen-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .status-tag {{ display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); overflow-wrap: anywhere; }}
    .status-print_ready {{ color: var(--ok); }}
    .status-insufficient_resolution {{ color: var(--warn); }}
    .status-manual_review {{ color: var(--ink); }}
    .schema-list {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 0; padding: 0; list-style: none; }}
    .schema-list code {{ display: inline-block; background: var(--surface-tint); border: 1px solid var(--rule-soft); padding: 4px 8px; font-family: var(--font-mono); font-size: 0.82rem; }}
    @media (max-width: 900px) {{
      .workflow-strip {{ grid-template-columns: 1fr; }}
      .workflow-step {{ border-right: none; border-bottom: 1px solid var(--rule-soft); }}
      .workflow-step:last-child {{ border-bottom: none; }}
    }}
    @media (max-width: 720px) {{
      .specimen-table thead {{ display: none; }}
      .specimen-table, .specimen-table tbody, .specimen-table tr, .specimen-table th, .specimen-table td {{ display: block; width: 100%; }}
      .specimen-table tr {{ border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }}
      .specimen-table tr:last-child {{ border-bottom: none; }}
      .specimen-table th, .specimen-table td {{ border: none; padding: 4px 0; }}
      .specimen-table td::before {{ content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }}
      .specimen-table th {{ font-family: var(--font-display); font-size: 1rem; }}
      .status-tag {{ font-size: 0.78rem; }}
    }}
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Print-Ready Pet Portrait Resolution Check Workflow Template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(TITLE)}</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Instant-Preview AI Pet Portrait Studio Ops Pack Gumroad listing</a> (checked {TODAY}) and the job brief recorded search note.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open the Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Preview the resolution rules</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">${PACK_PRICE_USD}</span>
          <span class="spec-term">One-time digital kit</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>Instant-Preview AI Pet Portrait Studio Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/lnempj</a></dd>
          <dt>Workflow</dt><dd>3-node offline n8n</dd>
          <dt>Sample dataset</dt><dd>450 synthetic rows, 7 columns</dd>
          <dt>Statuses</dt><dd>3 print-readiness routes</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing checked on {TODAY}. No reviews, ratings or performance numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced listing facts at a glance">
    <div class="proof-cell"><span class="proof-val">$79</span><span class="proof-lbl">One-time digital kit on the live listing</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n workflow for Print Resolution Readiness Check</span></div>
    <div class="proof-cell"><span class="proof-val">450 rows</span><span class="proof-lbl">Synthetic sample CSV with 7 columns</span></div>
    <div class="proof-cell"><span class="proof-val">3 statuses</span><span class="proof-lbl">print_ready, insufficient_resolution or manual_review</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for a print-ready pet portrait resolution check workflow template needs a live listing to check and a plain preview of what the workflow does. This page restates the live Gumroad listing for the Instant-Preview AI Pet Portrait Studio Ops Pack, previews the listing's verified rules, and links the checkout directly.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The Gumroad listing returned HTTP 200 on GET and HEAD when checked on {TODAY}.</li>
            <li>Every pack statement below is a restatement of that live listing; the discovery note also records the job brief fact and our live recheck.</li>
            <li>No reviews, ratings, user counts, benchmark numbers or performance results are invented or stated on this page.</li>
            <li>The Gumroad listing was not edited for this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY} or the recorded brief fact. The two cards below pair each fact with its source URL.</p>
      <div class="two-col">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: how the resolution check routes an order</h2>
      <p class="sample-note">The live listing describes an offline 3-node n8n workflow for Print Resolution Readiness Check. This preview restates its verified rules and example cases; it is not a copy of the workflow JSON, a test run of the pack or a sample from the 450-row CSV.</p>

      <div class="workflow-strip" aria-label="Print resolution check workflow steps restated from the live listing">
        {workflow_steps}
      </div>
      <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Instant-Preview AI Pet Portrait Studio Ops Pack Gumroad listing</a>, checked {TODAY}.</p>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="specimen-head">
          <h3>Resolution routing specimens</h3>
          <span class="specimen-tag">Checked {TODAY}</span>
        </div>
        <div class="table-wrap">
          <table class="specimen-table">
            <thead>
              <tr>
                <th scope="col">Example case</th>
                <th scope="col">Input dimensions</th>
                <th scope="col">Print size and minimum</th>
                <th scope="col">Routed status</th>
              </tr>
            </thead>
            <tbody>
              {sample_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">These cases restate the verified rules on the live listing. They are not sample rows from the 450-row CSV and do not claim visual or print quality.</p>
      </div>

      <div class="two-col" style="margin-top:26px">
        <div class="panel-sheet">
          <h3>V2 Domain Release contents</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
          <h3 style="margin-top:18px">Sample CSV columns</h3>
          <ul class="schema-list">
            <li><code>order_id</code></li><li><code>image_present</code></li><li><code>image_width_px</code></li><li><code>image_height_px</code></li><li><code>print_width_in</code></li><li><code>print_height_in</code></li><li><code>min_ppi</code></li>
          </ul>
          <p class="source-line">The live listing states the sample dataset has 450 synthetic rows and these 7 columns.</p>
        </div>
        <div class="panel-sheet">
          <h3>Verified rules from the live listing</h3>
          <ul class="check-list">
            {rules_items}
          </ul>
          <h3 style="margin-top:18px">Scope and disclosure</h3>
          <p>The live listing states all orders are synthetic. It also states that no AI image generator, print-fulfillment API or visual quality inspection model is included, and that no live data or vendor integration is included. The listing disclosure says to open the V2 ZIP first; the original archive remains attached for reference. The listing states the pack was created with AI assistance and verified in code.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="checkout" aria-labelledby="checkout-h">
    <div class="wrap">
      <h2 id="checkout-h">Checkout path for the Instant-Preview AI Pet Portrait Studio Ops Pack</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Live Gumroad listing</h3>
          <p>Open the direct Gumroad listing at <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a>. The live listing shows $79 one-time, a V2 Domain Release ZIP, the importable n8n workflow JSON, the 450-row synthetic sample CSV, the expected sample output JSON and the Notion blueprint with ROI calculator.</p>
          <p>This page links to that checkout and does not process purchases itself. Confirm current price and contents on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a></p>
        </div>
        <div class="panel-sheet">
          <h3>How to use this guide</h3>
          <ul class="check-list">
            <li>Read the live listing to confirm the current price, V2 contents and disclosure.</li>
            <li>Use the verified rules preview above to understand the three routing statuses and the 300 PPI at 8x10 in example.</li>
            <li>Open the live Gumroad listing above to confirm details and complete checkout on Gumroad.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits: what this page does not claim</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Stated scope</h3>
          <ul class="check-list limits-list">
            {limits_scope}
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Live Gumroad listing status</h3>
          <ul class="check-list limits-list">
            {limits_listing}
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

  <section class="band" aria-labelledby="related-h">
    <div class="wrap">
      <h2 id="related-h">Related Listingrail guides</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {related_cards}
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open the Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad</a>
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


def status_key(status: str) -> str:
    if status == "print_ready":
        return "print_ready"
    if status == "insufficient_resolution":
        return "insufficient_resolution"
    return "manual_review"


def check(page: str) -> list[str]:
    issues: list[str] = []
    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        PRODUCT_NAME,
        "Instant-Preview AI Pet Portrait Studio Ops Pack",
        "Price shown on the listing: $79 one-time",
        "HTTP 200",
        "GET and HEAD",
        "Direct buyer answer",
        "Sample preview",
        "How to use this guide",
        "print_ready",
        "insufficient_resolution",
        "manual_review",
        "absent_image",
        "2400x3000 px",
        "800x1000 px",
        "300 PPI at 8x10 in",
        "450",
        "order_id",
        "image_present",
        "image_width_px",
        "image_height_px",
        "print_width_in",
        "print_height_in",
        "min_ppi",
        "verified reference results",
        "no AI image generator",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "data-gumroad-checkout",
        'id="sample-preview"',
        'id="limits"',
        "Limits: what this page does not claim",
        "Recorded search note",
        BRIEF_FACT,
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
        issues.append("missing JSON-LD")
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
