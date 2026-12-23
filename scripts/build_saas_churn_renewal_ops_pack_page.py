#!/usr/bin/env python3
"""Build the Listingrail buyer-answer and sample preview page for the
SaaS Churn & Renewal Ops Pack Gumroad listing.

Generates:
  packs/best-saas-churn-renewal-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_saas_churn_renewal_ops_pack_page.py --dry-run
  python3 scripts/build_saas_churn_renewal_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-saas-churn-renewal-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-19"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/pclgsc"
N8N_URL = (
    "https://n8n.io/workflows/11469-automate-b2b-saas-renewal-risk-management-"
    "with-crm-support-and-usage-data/"
)
CUSTOMERSCORE_URL = (
    "https://github.com/customerscore/Customerscore---AI-renewal-flow"
    "?ref=blog.customerscore.io"
)
SILENT_URL = "https://github.com/nkatsia/silent-account-risk-detector"
SAAS_BILLING_GUIDE = f"{SITE_ORIGIN}/packs/saas-onboarding-billing-ops-pack/"
SHOPIFY_GUIDE = (
    f"{SITE_ORIGIN}/packs/best-shopify-store-launch-app-change-alerts-ops-"
    "n8n-workflow-template/"
)

PRODUCT_NAME = "SaaS Churn & Renewal Ops Pack"
TITLE = "SaaS Churn & Renewal Ops n8n Workflow Guide"
META_DESC = (
    "Compare n8n workflow 11469, Customerscore AI Renewal Flow and Silent Account Risk Detector with the SaaS Churn & Renewal Ops Gumroad listing."
)

KEYWORDS = [
    "best saas churn renewal ops n8n workflow template",
    "saas churn renewal ops n8n workflow",
    "saas churn renewal ops pack",
    "saas renewal risk management n8n workflow",
    "n8n workflow 11469",
    "customerscore ai renewal flow",
    "silent account risk detector n8n",
    "saas renewal playbook automation",
    "churn risk routing n8n template",
    "saas account health renewal workflow",
]

DIRECT_ANSWER = (
    "Best SaaS churn renewal ops n8n workflow template: three sourced workflows "
    "are worth reviewing before you buy, and this page previews what each source "
    "states. n8n workflow 11469 runs daily, detects J-30 renewals, enriches "
    "accounts with CRM, product usage and support data, computes churn risk, and "
    "routes high, medium, or low playbooks. Customerscore's AI Renewal Flow pulls "
    "customers about to renew, analyzes health data, drafts personalized CSM "
    "emails, and handles low-value accounts with automated campaigns. Silent "
    "Account Risk Detector reads account health, renewal dates, stakeholder "
    "contacts, and interaction history, asks an AI model for a risk tier and "
    "action, and posts high-risk accounts to Slack. Our existing Gumroad listing "
    "for the SaaS Churn & Renewal Ops Pack is linked directly below; this page "
    "does not invent reviews, ratings or performance numbers. Checked on "
    "2026-12-19."
)

N8N_FACT = (
    "n8n workflow 11469 runs daily, detects J-30 renewals, enriches accounts with "
    "CRM, product usage and support data, computes churn risk, and routes high, "
    "medium, or low playbooks."
)
CUSTOMERSCORE_FACT = (
    "Customerscore's AI Renewal Flow pulls customers about to renew, analyzes "
    "health data, drafts personalized CSM emails, and handles low-value accounts "
    "with automated campaigns."
)
SILENT_FACT = (
    "Silent Account Risk Detector reads account health, renewal dates, stakeholder "
    "contacts, and interaction history, asks an AI model for a risk tier and "
    "action, and posts high-risk accounts to Slack."
)
GUMROAD_BRIEF_FACT = (
    "Recorded check: the existing Gumroad listing returns only the title \"SaaS "
    "Churn & Renewal Ops Pack\"."
)
GUMROAD_LIVE_FACT = (
    "A live check on 2026-12-19 returned the page title \"SaaS renewal cohort "
    "review for n8n (manual kit)\" at the same checkout URL."
)

FACTS = [
    (
        "n8n workflow 11469",
        N8N_FACT,
        N8N_URL,
        "n8n workflow 11469",
    ),
    (
        "Customerscore's AI Renewal Flow",
        CUSTOMERSCORE_FACT,
        CUSTOMERSCORE_URL,
        "Customerscore GitHub repository",
    ),
    (
        "Silent Account Risk Detector",
        SILENT_FACT,
        SILENT_URL,
        "Silent Account Risk Detector GitHub repository",
    ),
    (
        "Existing Gumroad listing",
        f"{GUMROAD_BRIEF_FACT} {GUMROAD_LIVE_FACT}",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

COMPARISON = [
    (
        "n8n workflow 11469",
        N8N_FACT,
        N8N_URL,
        "n8n workflow 11469",
    ),
    (
        "Customerscore's AI Renewal Flow",
        CUSTOMERSCORE_FACT,
        CUSTOMERSCORE_URL,
        "Customerscore GitHub repository",
    ),
    (
        "Silent Account Risk Detector",
        SILENT_FACT,
        SILENT_URL,
        "Silent Account Risk Detector GitHub repository",
    ),
    (
        "SaaS Churn & Renewal Ops Pack (our Gumroad listing)",
        f"Recorded check: the existing listing returns only the title \"SaaS Churn "
        f"& Renewal Ops Pack\"; live page title on 2026-12-19: \"SaaS "
        f"renewal cohort review for n8n (manual kit)\". No price, included files, "
        f"reviews, ratings or results are asserted here.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

N8N_STEPS = [
    (
        "Daily run",
        "The workflow runs daily.",
    ),
    (
        "J-30 renewal detection",
        "Detects J-30 renewals.",
    ),
    (
        "Account enrichment",
        "Enriches accounts with CRM, product usage and support data.",
    ),
    (
        "Churn risk",
        "Computes churn risk.",
    ),
    (
        "Playbook routing",
        "Routes high, medium, or low playbooks.",
    ),
]

CUSTOMERSCORE_STEPS = [
    "Pulls customers about to renew.",
    "Analyzes health data.",
    "Drafts personalized CSM emails.",
    "Handles low-value accounts with automated campaigns.",
]

SILENT_STEPS = [
    "Reads account health, renewal dates, stakeholder contacts, and interaction history.",
    "Asks an AI model for a risk tier and action.",
    "Posts high-risk accounts to Slack.",
]

FAQS = [
    (
        "What is the best SaaS churn renewal ops n8n workflow template?",
        "This page does not rank the options with reviews, ratings or performance "
        "numbers, because none are cited. It previews three sourced workflows: "
        "n8n workflow 11469, Customerscore's AI Renewal Flow and Silent Account "
        "Risk Detector, and links the existing Gumroad listing for the SaaS Churn "
        "& Renewal Ops Pack. Read each source before choosing. Source: "
        f"{N8N_URL}, {CUSTOMERSCORE_URL}, {SILENT_URL} and {GUMROAD_URL}.",
    ),
    (
        "What does n8n workflow 11469 do?",
        f"{N8N_FACT} Source: {N8N_URL}.",
    ),
    (
        "What does Customerscore's AI Renewal Flow do?",
        f"{CUSTOMERSCORE_FACT} Source: {CUSTOMERSCORE_URL}.",
    ),
    (
        "What does Silent Account Risk Detector do?",
        f"{SILENT_FACT} Source: {SILENT_URL}.",
    ),
    (
        "What does the SaaS Churn & Renewal Ops Pack Gumroad listing return?",
        f"{GUMROAD_BRIEF_FACT} {GUMROAD_LIVE_FACT} This page does not assert a "
        "price, included files, reviews, ratings or results for the pack. Confirm "
        f"current details on the live listing before checkout: {GUMROAD_URL}.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, user counts or invented "
        "numbers. Every description restates the linked source for that item.",
    ),
    (
        "Where do I buy the SaaS Churn & Renewal Ops Pack?",
        "Open the live Gumroad listing at "
        f"{GUMROAD_URL}. This page links directly to that checkout page and does "
        "not process purchases itself.",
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
                "dateModified": "2026-12-23",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer-answer and sample preview for the SaaS Churn & Renewal "
                    "Ops Pack Gumroad listing, comparing n8n workflow 11469, "
                    "Customerscore's AI Renewal Flow and Silent Account Risk "
                    "Detector with sourced facts."
                ),
                "featureList": [
                    N8N_FACT,
                    CUSTOMERSCORE_FACT,
                    SILENT_FACT,
                    GUMROAD_BRIEF_FACT,
                    GUMROAD_LIVE_FACT,
                    "No reviews, ratings or performance numbers are claimed on this page.",
                ],
                "keywords": ", ".join(KEYWORDS),
            },
            {
                "@type": "ItemList",
                "name": "Sourced SaaS churn and renewal workflow options",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": index,
                        "name": name,
                        "url": url,
                        "description": body,
                    }
                    for index, (name, body, url, _label) in enumerate(COMPARISON, start=1)
                ],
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
    comparison_rows = "".join(
        f'<tr><th scope="row">{esc(name)}</th><td>{esc(body)}</td>'
        f'<td><a href="{esc(url)}" rel="noopener">{esc(label)}</a></td></tr>'
        for name, body, url, label in COMPARISON
    )
    workflow_steps = "".join(
        f'<div class="workflow-step"><span class="workflow-num" aria-hidden="true">{index}</span>'
        f'<h3>{esc(head)}</h3><p>{esc(body)}</p></div>'
        for index, (head, body) in enumerate(N8N_STEPS, start=1)
    )
    customerscore_steps = "".join(f"<li>{esc(step)}</li>" for step in CUSTOMERSCORE_STEPS)
    silent_steps = "".join(f"<li>{esc(step)}</li>" for step in SILENT_STEPS)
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
    main a, main code, main td, main th, .lede, .faq-item p, .panel-sheet p, .check-list li {{ overflow-wrap: anywhere; }}
    .table-wrap th, .table-wrap td {{ overflow-wrap: break-word; }}
    .two-col > * {{ min-width: 0; }}
    .answer-block {{ background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 0 0 22px; max-width: 62ch; }}
    .answer-block h2 {{ font-size: 1.12rem; margin: 0 0 8px; }}
    .answer-block p {{ margin: 0; color: var(--ink); }}
    .answer-src {{ margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }}
    .limits-list {{ margin-top: 10px; }}
    .limits-list li strong {{ font-weight: 600; }}
    .sample-note {{ margin: 0 0 18px; color: var(--ink-muted); max-width: 72ch; }}
    .workflow-strip {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); border: 2px solid var(--rule); background: var(--surface); margin-bottom: 22px; }}
    .workflow-step {{ padding: 18px 16px; border-right: 1px solid var(--rule-soft); min-width: 0; }}
    .workflow-step:last-child {{ border-right: none; }}
    .workflow-num {{ display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--signal); border: 1.5px solid var(--rule); font-family: var(--font-display); font-weight: 700; margin-bottom: 10px; font-variant-numeric: tabular-nums; }}
    .workflow-step h3 {{ font-size: 1rem; margin-bottom: 6px; }}
    .workflow-step p {{ margin: 0; font-size: 0.9rem; color: var(--ink-muted); }}
    .step-list {{ margin-top: 12px; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    @media (max-width: 900px) {{
      .workflow-strip {{ grid-template-columns: 1fr; }}
      .workflow-step {{ border-right: none; border-bottom: 1px solid var(--rule-soft); }}
      .workflow-step:last-child {{ border-bottom: none; }}
    }}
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Best SaaS Churn &amp; Renewal Ops n8n Workflow Template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best SaaS Churn &amp; Renewal Ops n8n Workflow Template</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: <a href="{esc(N8N_URL)}" rel="noopener">n8n workflow 11469</a>, <a href="{esc(CUSTOMERSCORE_URL)}" rel="noopener">Customerscore AI Renewal Flow</a>, <a href="{esc(SILENT_URL)}" rel="noopener">Silent Account Risk Detector</a> and <a href="{GUMROAD_URL}" rel="noopener">SaaS Churn &amp; Renewal Ops Pack listing</a>.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="saas-churn-renewal-ops-pack" rel="noopener">Open the SaaS Churn &amp; Renewal Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Preview the workflow steps</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified sourcing facts">
        <div class="spec-box-head">
          <span class="spec-price">4 sources</span>
          <span class="spec-term">Buyer guide &amp; sample preview</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>SaaS Churn &amp; Renewal Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="saas-churn-renewal-ops-pack" rel="noopener">/l/pclgsc</a></dd>
          <dt>n8n reference</dt><dd>workflow 11469</dd>
          <dt>Open-source references</dt><dd>Customerscore, Silent Account Risk Detector</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="saas-churn-renewal-ops-pack" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the four linked sources and checked on {TODAY}. No price, ratings or results are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced workflow facts at a glance">
    <div class="proof-cell"><span class="proof-val">Daily</span><span class="proof-lbl">Workflow 11469 run cadence</span></div>
    <div class="proof-cell"><span class="proof-val">J-30</span><span class="proof-lbl">Renewal window workflow 11469 detects</span></div>
    <div class="proof-cell"><span class="proof-val">3 tiers</span><span class="proof-lbl">High, medium or low playbook routes</span></div>
    <div class="proof-cell"><span class="proof-val">Slack</span><span class="proof-lbl">Where Silent Account Risk Detector posts high-risk accounts</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for the best SaaS churn renewal ops n8n workflow template needs a live listing to check and a plain preview of what each source says it does. This page restates the sourced facts for three reference workflows and links the live SaaS Churn &amp; Renewal Ops Pack checkout directly.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The four source links returned HTTP 200 when checked on {TODAY}: n8n workflow 11469, Customerscore AI Renewal Flow, Silent Account Risk Detector and the Gumroad listing.</li>
            <li>Every product and workflow description below is a restatement of its linked source.</li>
            <li>No reviews, ratings, user counts, benchmark numbers or performance results are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from one of the four linked sources. The four cards below pair each fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="compare" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Sourced comparison: SaaS churn renewal workflow options</h2>
      <p class="lede">Three external reference workflows plus our own checkout listing, each described only from the linked source. The page does not rank them with reviews, ratings or measured outcomes.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Option</th>
              <th scope="col">What the source states</th>
              <th scope="col">Source</th>
            </tr>
          </thead>
          <tbody>
            {comparison_rows}
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: how the sourced workflows move from renewal signal to action</h2>
      <p class="sample-note">These previews restate the linked source steps. They are not a test run, copy or export of any workflow file, and they make no claim about setup, licenses or results beyond the sources.</p>

      <h3>n8n workflow 11469 pipeline</h3>
      <div class="workflow-strip" aria-label="n8n workflow 11469 sourced steps">
        {workflow_steps}
      </div>
      <p class="source-line">Source: <a href="{esc(N8N_URL)}" rel="noopener">n8n workflow 11469: Automate B2B SaaS renewal risk management with CRM, support &amp; usage data</a>.</p>

      <div class="two-col" style="margin-top:26px">
        <div class="panel-sheet">
          <h3>Customerscore's AI Renewal Flow</h3>
          <ol class="check-list step-list">
            {customerscore_steps}
          </ol>
          <p class="source-line">Source: <a href="{esc(CUSTOMERSCORE_URL)}" rel="noopener">Customerscore AI Renewal Flow repository</a>.</p>
        </div>
        <div class="panel-sheet">
          <h3>Silent Account Risk Detector</h3>
          <ol class="check-list step-list">
            {silent_steps}
          </ol>
          <p class="source-line">Source: <a href="{esc(SILENT_URL)}" rel="noopener">Silent Account Risk Detector repository</a>.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="checkout" aria-labelledby="checkout-h">
    <div class="wrap">
      <h2 id="checkout-h">Checkout path for our SaaS Churn &amp; Renewal Ops Pack</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Live Gumroad listing</h3>
          <p>Open the direct Gumroad listing at <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a>. Recorded check: the existing listing returns only the title "SaaS Churn &amp; Renewal Ops Pack". Live check on {TODAY}: the page title is "SaaS renewal cohort review for n8n (manual kit)".</p>
          <p>This page does not assert a price, included files, reviews, ratings or results. Confirm current details on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="saas-churn-renewal-ops-pack" rel="noopener">Open Gumroad listing</a></p>
        </div>
        <div class="panel-sheet">
          <h3>How to use this guide</h3>
          <ul class="check-list">
            <li>Read the n8n workflow 11469 source for the daily J-30 renewal pipeline, CRM and support enrichment, churn risk scoring and three-tier playbook routing.</li>
            <li>Compare Customerscore's AI Renewal Flow and Silent Account Risk Detector on their own repositories before choosing a starting point.</li>
            <li>Open the live Gumroad listing above to review our SaaS Churn &amp; Renewal Ops Pack and confirm its current details.</li>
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
            <li><strong>No reviews, ratings or numbers.</strong> This page states no fake reviews, ratings, user counts or performance results. Every workflow description restates the linked source.</li>
            <li><strong>Source preview only.</strong> The pipeline and flow steps above are a restatement of the three linked sources, not a test run, audit or ranking of those third-party workflows.</li>
            <li><strong>No affiliation claimed.</strong> n8n workflow 11469, Customerscore's AI Renewal Flow and Silent Account Risk Detector are external sources linked here; each source page governs its own details.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Live Gumroad listing status</h3>
          <ul class="check-list limits-list">
            <li><strong>Recorded title.</strong> Recorded check: the existing Gumroad listing returns only the title "SaaS Churn &amp; Renewal Ops Pack". Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>Live title check.</strong> On {TODAY} the same URL returned the page title "SaaS renewal cohort review for n8n (manual kit)". Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>No unstated pack claims.</strong> This page does not claim a price, ZIP contents, integrations or results for our pack; confirm them on the live listing before checkout.</li>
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
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SAAS_BILLING_GUIDE}">SaaS Onboarding &amp; Billing Ops Pack</a></h3>
          <p>Another SaaS operations buyer guide from Listingrail.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SHOPIFY_GUIDE}">Shopify Store Launch &amp; App-Change Alerts Ops Pack</a></h3>
          <p>Another n8n workflow buyer guide with sourced listing facts.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="saas-churn-renewal-ops-pack" rel="noopener">Open the SaaS Churn &amp; Renewal Ops Pack on Gumroad</a>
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
        CUSTOMERSCORE_URL,
        SILENT_URL,
        CANONICAL,
        PRODUCT_NAME,
        "SaaS Churn &amp; Renewal Ops Pack",
        "SaaS renewal cohort review for n8n (manual kit)",
        "HTTP 200",
        "Direct buyer answer",
        "How to use this guide",
        "n8n workflow 11469",
        "Customerscore's AI Renewal Flow",
        "Silent Account Risk Detector",
        "J-30 renewals",
        "CRM, product usage and support data",
        "high, medium, or low playbooks",
        "drafts personalized CSM emails",
        "automated campaigns",
        "asks an AI model for a risk tier and",
        "posts high-risk accounts to Slack",
        "returns only the title",
        "SaaS Churn &amp; Renewal Ops Pack",
        "SaaS renewal cohort review for n8n (manual kit)",
        "Sample preview",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "ItemList",
        "data-gumroad-checkout",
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
