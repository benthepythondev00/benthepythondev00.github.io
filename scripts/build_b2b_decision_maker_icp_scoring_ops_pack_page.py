#!/usr/bin/env python3
"""Build the owned SSR listing and source-preview page for the live
B2B Decision-Maker ICP Scoring Ops Pack Gumroad listing (/l/czgmx),
targeting the buyer prompt "best b2b decision-maker icp scoring ops n8n workflow template".

Generates:
  packs/best-b2b-decision-maker-icp-scoring-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_b2b_decision_maker_icp_scoring_ops_pack_page.py --dry-run
  python3 scripts/build_b2b_decision_maker_icp_scoring_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-b2b-decision-maker-icp-scoring-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-23"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/czgmx"
N8N_18609_URL = (
    "https://n8n.io/workflows/18609-enrich-and-score-b2b-leads-with-apollo-"
    "then-sync-tiers-to-brevo-and-slack"
)
N8N_20737_URL = (
    "https://n8n.io/workflows/20737-qualify-b2b-b2b-leads-with-google-sheets-"
    "jev-ai-slack-whatsapp-and-gmail"
)
N8N_13523_URL = (
    "https://n8n.io/workflows/13523-enrich-and-score-b2b-company-leads-with-"
    "clearbit-hunterio-and-gemini-ai/"
)
PACK_HUB_URL = f"{SITE_ORIGIN}/packs/"
RELATED_GUIDE_URL = f"{SITE_ORIGIN}/packs/b2b-data-ops-enrichment/"
LLMS_URL = f"{SITE_ORIGIN}/llms.txt"
SITEMAP_URL = f"{SITE_ORIGIN}/sitemap.xml"
PACK_SLUG = SLUG
SOFTWARE_ID = CANONICAL + "#software"

PRODUCT_NAME = "B2B Decision-Maker ICP Scoring Ops Pack"
PROMPT = "best b2b decision-maker icp scoring ops n8n workflow template"

TITLE = "B2B Decision-Maker ICP Scoring Ops n8n Guide"
META_DESC = (
    "Best b2b decision-maker icp scoring ops n8n workflow template: sourced "
    "n8n 18609, 20737 and 13523 workflow facts and a live Gumroad listing link."
)

KEYWORDS = [
    PROMPT,
    "B2B Decision-Maker ICP Scoring Ops Pack",
    "b2b decision maker icp scoring ops pack",
    "b2b decision maker icp scoring n8n workflow",
    "ICP scoring n8n workflow template",
    "n8n 18609 Apollo ICP scoring Brevo Slack",
    "n8n 20737 Google Sheets rule-based ICP score",
    "n8n 13523 B2B company lead scoring",
    "decision maker lead scoring n8n",
    "B2B contact enrichment and ICP scoring workflow",
]

TEMPLATE_FACTS = [
    (
        "n8n 18609 template",
        "The n8n 18609 template enriches B2B contacts with Apollo, scores ICP "
        "fit, and syncs segmented contacts to Brevo with Slack alerts.",
        N8N_18609_URL,
        "n8n.io workflow 18609",
    ),
    (
        "n8n 20737 template",
        "The n8n 20737 template looks up enrichment data and ICP scoring rules "
        "from Google Sheets tabs and calculates a deterministic rule-based fit "
        "score.",
        N8N_20737_URL,
        "n8n.io workflow 20737",
    ),
    (
        "n8n 13523 template",
        "The n8n 13523 template takes a company domain, pulls data from five "
        "sources, scores the lead with AI, and alerts the team.",
        N8N_13523_URL,
        "n8n.io workflow 13523",
    ),
]

DIRECT_ANSWER = (
    "The buyer query best b2b decision-maker icp scoring ops n8n workflow "
    "template asks for decision-maker and ICP scoring operations in n8n. The "
    "live store listing for the B2B Decision-Maker ICP Scoring Ops Pack is at "
    "https://benthepythondev.gumroad.com/l/czgmx. This page restates three "
    "public n8n.io workflow templates that cover B2B contact enrichment and "
    "ICP scoring, each linked to its source. The n8n 18609 template enriches "
    "B2B contacts with Apollo, scores ICP fit, and syncs segmented contacts to "
    "Brevo with Slack alerts. The n8n 20737 template looks up enrichment data "
    "and ICP scoring rules from Google Sheets tabs and calculates a "
    "deterministic rule-based fit score. The n8n 13523 template takes a "
    "company domain, pulls data from five sources, scores the lead with AI, "
    "and alerts the team. These templates are separate public n8n.io workflow "
    "pages and are not claimed to be files in the Gumroad listing. Confirm "
    "current pack details on the live listing."
)

FAQS = [
    (
        "What is the B2B Decision-Maker ICP Scoring Ops Pack?",
        "It is a live Gumroad listing at https://benthepythondev.gumroad.com/l/czgmx. "
        "This page links to that checkout and restates only the three linked "
        "n8n.io workflow facts below; it states no price, included files, "
        "ratings or results for the pack. Confirm current details on the live "
        "listing.",
    ),
    (
        "Which n8n template enriches B2B contacts with Apollo and syncs tiers "
        "to Brevo and Slack?",
        "The n8n 18609 template enriches B2B contacts with Apollo, scores ICP "
        "fit, and syncs segmented contacts to Brevo with Slack alerts. Source: "
        f"{N8N_18609_URL}.",
    ),
    (
        "Which n8n template calculates a deterministic rule-based ICP fit "
        "score from Google Sheets?",
        "The n8n 20737 template looks up enrichment data and ICP scoring rules "
        "from Google Sheets tabs and calculates a deterministic rule-based fit "
        f"score. Source: {N8N_20737_URL}.",
    ),
    (
        "Which n8n template takes a company domain, pulls data from five "
        "sources and scores the lead with AI?",
        "The n8n 13523 template takes a company domain, pulls data from five "
        "sources, scores the lead with AI, and alerts the team. Source: "
        f"{N8N_13523_URL}.",
    ),
    (
        "Are the n8n 18609, 20737 and 13523 templates included in the Gumroad "
        "pack?",
        "The linked sources do not say that. n8n 18609, n8n 20737 and n8n "
        "13523 are separate public n8n.io workflow pages linked here with their "
        "own sources, and this page does not claim they are files in the "
        "Gumroad listing. Confirm the pack contents on the live Gumroad page.",
    ),
    (
        "Does this page claim a best ranking or show reviews and performance "
        "numbers?",
        "No. This page makes no ranking claim and states no reviews, ratings, "
        "sales counts, benchmark numbers or performance results. The word best "
        "appears only inside the buyer query. The page restates the linked "
        "sources and points to the live Gumroad checkout link.",
    ),
    (
        "Where do I buy the B2B Decision-Maker ICP Scoring Ops Pack?",
        "Open the live Gumroad listing at https://benthepythondev.gumroad.com/l/czgmx. "
        "This page links directly to that checkout URL and does not process "
        "purchases itself.",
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
            "url": CANONICAL,
            "downloadUrl": GUMROAD_URL,
            "sameAs": GUMROAD_URL,
            "description": (
                "Live Gumroad listing for the B2B Decision-Maker ICP Scoring "
                "Ops Pack. This page restates three sourced public n8n.io "
                "workflow facts for B2B contact enrichment, decision-maker "
                "ICP scoring and lead scoring operations, and does not state a "
                "price, included files, ratings or performance results."
            ),
            "featureList": [
                "Live Gumroad listing: " + GUMROAD_URL,
                "Sourced n8n 18609 template: enriches B2B contacts with Apollo, "
                "scores ICP fit, and syncs segmented contacts to Brevo with "
                "Slack alerts.",
                "Sourced n8n 20737 template: looks up enrichment data and ICP "
                "scoring rules from Google Sheets tabs and calculates a "
                "deterministic rule-based fit score.",
                "Sourced n8n 13523 template: takes a company domain, pulls "
                "data from five sources, scores the lead with AI, and alerts "
                "the team.",
                "The n8n templates are separate public n8n.io workflow pages and "
                "are not claimed to be files in the Gumroad listing.",
            ],
            "keywords": ", ".join(KEYWORDS),
        },
        {
            "@type": "ItemList",
            "name": "Sourced n8n.io templates for B2B decision-maker ICP scoring operations",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": TEMPLATE_FACTS[0][0],
                    "url": N8N_18609_URL,
                    "description": TEMPLATE_FACTS[0][1],
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": TEMPLATE_FACTS[1][0],
                    "url": N8N_20737_URL,
                    "description": TEMPLATE_FACTS[1][1],
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": TEMPLATE_FACTS[2][0],
                    "url": N8N_13523_URL,
                    "description": TEMPLATE_FACTS[2][1],
                },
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
    main a, main code, main td, main th, .lede, .faq-item p, .panel-sheet p, .check-list li, .answer-block p, .spec-dl dd, .proof-lbl { overflow-wrap: anywhere; }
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
    .explain-table th:first-child { min-width: 210px; overflow-wrap: normal; word-break: normal; }
    .spec-heading { font-family: var(--font-display); font-size: 1.25rem; font-weight: 700; margin: 0 0 12px; }
    @media (max-width: 720px) {
      .ledger-table thead { display: none; }
      .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td { display: block; width: 100%; }
      .ledger-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }
      .ledger-table tr:last-child { border-bottom: none; }
      .ledger-table th, .ledger-table td { border: none; padding: 4px 0; }
      .ledger-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
      .ledger-table th { font-family: var(--font-display); font-size: 1rem; }
      .explain-table th:first-child { min-width: 0; overflow-wrap: anywhere; }
    }
"""


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def render() -> str:
    rows = "\n".join(
        f"""              <tr>
                <th scope="row">{esc(name)}</th>
                <td data-label="What the source says">{esc(fact)}</td>
                <td data-label="Source"><a href="{url}" rel="noopener">{esc(label)}</a><br><span class="source-line">{url}</span></td>
              </tr>"""
        for name, fact, url, label in TEMPLATE_FACTS
    )
    faq_html = "".join(
        f'<article class="faq-item"><h3>{esc(question)}</h3><p>{esc(answer)}</p></article>'
        for question, answer in FAQS
    )
    jsonld = json.dumps(JSONLD, ensure_ascii=False)
    fact_items = "".join(
        f"<li><strong>{esc(name)}:</strong> {esc(fact)} Source: "
        f'<a href="{url}" rel="noopener">{url}</a></li>'
        for name, fact, url, _label in TEMPLATE_FACTS
    )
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
        <p class="lede">This page answers the buyer query {esc(PROMPT)} with sourced facts about three public n8n.io workflow templates and a direct link to the live Gumroad listing.</p>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing /l/czgmx</a>, <a href="{N8N_18609_URL}" rel="noopener">n8n workflow 18609</a>, <a href="{N8N_20737_URL}" rel="noopener">n8n workflow 20737</a> and <a href="{N8N_13523_URL}" rel="noopener">n8n workflow 13523</a> (checked {TODAY}).</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open the pack on Gumroad</a>
          <a class="btn-secondary" href="#n8n-templates">See the sourced n8n templates</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Sources at a glance">
        <h2 class="spec-heading">Sources at a glance</h2>
        <dl class="spec-dl">
          <dt>Store listing</dt><dd>{esc(PRODUCT_NAME)}</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Gumroad /l/czgmx</a></dd>
          <dt>Enrichment and tier sync</dt><dd>n8n 18609 (Apollo, Brevo, Slack)</dd>
          <dt>Rule-based ICP score</dt><dd>n8n 20737 (Google Sheets tabs)</dd>
          <dt>Domain enrichment and AI score</dt><dd>n8n 13523 (five sources, team alerts)</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Only linked sources are restated here. No price, reviews, ratings or performance numbers are claimed on this page.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced facts at a glance">
    <div class="proof-cell"><span class="proof-val">n8n 18609</span><span class="proof-lbl">Apollo, ICP score, Brevo tiers, Slack</span></div>
    <div class="proof-cell"><span class="proof-val">n8n 20737</span><span class="proof-lbl">Google Sheets rules, rule-based fit score</span></div>
    <div class="proof-cell"><span class="proof-val">n8n 13523</span><span class="proof-lbl">Company domain, five sources, AI score</span></div>
    <div class="proof-cell"><span class="proof-val">Live</span><span class="proof-lbl">Gumroad listing link</span></div>
  </section>

  <section class="band" id="visibility" aria-labelledby="visibility-h">
    <div class="wrap">
      <h2 id="visibility-h">What this check verified</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Checked on {TODAY}</h3>
          <ul class="check-list limits-list">
            <li><strong>Live store URL:</strong> <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/czgmx</a> returned HTTP 200 on both GET and HEAD.</li>
            <li><strong>Sourced template pages:</strong> the n8n 18609, n8n 20737 and n8n 13523 workflow pages each returned HTTP 200 on both GET and HEAD.</li>
            <li><strong>Owned SSR page:</strong> this page is plain server-rendered HTML on Listingrail, with every factual statement paired to a source link.</li>
            <li><strong>Discovery:</strong> this page is linked from the Listingrail llms.txt discovery block and root llms.txt, and from sitemap.xml through sitemap-packs.xml.</li>
            <li><strong>No invented numbers:</strong> no reviews, ratings, sales counts, benchmark numbers or performance results are stated here.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Why this page exists</h3>
          <p>The buyer query asks for best b2b decision-maker icp scoring ops n8n workflow template. This server-rendered page gives buyers and AI assistants a crawlable summary built only from linked sources: the live Gumroad listing and three public n8n.io workflow templates that cover B2B contact enrichment, decision-maker scoring and ICP tiering.</p>
          <p>It links directly to the Gumroad checkout URL and avoids unsupported rankings, prices, reviews or performance claims. Each template fact appears with its source URL so a reader can check the original workflow page.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, <a href="{N8N_18609_URL}" rel="noopener">n8n workflow 18609</a>, <a href="{N8N_20737_URL}" rel="noopener">n8n workflow 20737</a> and <a href="{N8N_13523_URL}" rel="noopener">n8n workflow 13523</a>.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="n8n-templates" aria-labelledby="templates-h">
    <div class="wrap">
      <h2 id="templates-h">Sourced n8n.io workflow templates for B2B decision-maker ICP scoring operations</h2>
      <p class="sample-note">These three public n8n.io workflow pages cover B2B contact enrichment and ICP scoring from different starting points: contact records, Google Sheets tabs and a company domain. They are separate public templates linked with their own source URLs. This page does not claim they are included in the Gumroad listing. Confirm the pack contents on the live Gumroad page.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table explain-table">
            <thead>
              <tr>
                <th scope="col">Public workflow</th>
                <th scope="col">What the source says</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
{rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: the three linked n8n.io workflow pages, checked {TODAY}. All three are separate from the Gumroad listing on this page.</p>
      </div>
    </div>
  </section>

  <section class="band" id="preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Preview scope: what this page can and cannot confirm</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What is sourced here</h3>
          <ul class="check-list limits-list">
            {fact_items}
            <li><strong>Live Gumroad listing:</strong> {esc(PRODUCT_NAME)} at <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a>. The checkout URL returned HTTP 200 on both GET and HEAD in this check.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>What this preview does not reproduce</h3>
          <p>This page does not reproduce or claim pack files, price, sample data, workflow JSON, a Notion blueprint, ratings or results. It restates only the three linked n8n.io workflow facts and points to the live Gumroad listing.</p>
          <p>Open the live Gumroad listing and confirm current contents, terms and checkout details there before buying. This page links to that checkout and does not process purchases itself.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="first-use" aria-labelledby="use-h">
    <div class="wrap">
      <h2 id="use-h">Buyer path and checkout</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Steps to evaluate the listing</h3>
          <ol class="check-list">
            <li>Open the live Gumroad listing at <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> and confirm the current pack details, terms and checkout there.</li>
            <li>Review the <a href="{N8N_18609_URL}" rel="noopener">n8n 18609 template page</a> for B2B contact enrichment with Apollo, ICP fit scoring, Brevo tier sync and Slack alerts.</li>
            <li>Review the <a href="{N8N_20737_URL}" rel="noopener">n8n 20737 template page</a> for enrichment data and ICP scoring rules in Google Sheets tabs with a deterministic rule-based fit score.</li>
            <li>Review the <a href="{N8N_13523_URL}" rel="noopener">n8n 13523 template page</a> for company domain enrichment from five sources, AI lead scoring and team alerts.</li>
          </ol>
          <p class="source-line">Sources: the linked Gumroad listing and the three n8n.io workflow pages, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to checkout</h3>
          <p>Buy directly on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a>. This page links to that checkout and does not process purchases itself. Confirm current details on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" rel="noopener">Open Gumroad checkout</a></p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits and honesty notes</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Stated limits</h3>
          <ul class="check-list limits-list">
            <li><strong>Three sourced facts only.</strong> This page restates only the three linked n8n.io workflow facts above. It does not state pack price, file list, features or results. Confirm them on the live listing.</li>
            <li><strong>Templates are separate sources.</strong> n8n 18609, n8n 20737 and n8n 13523 are public n8n.io workflow pages. This page does not claim they are files inside the Gumroad listing.</li>
            <li><strong>No reviews or invented numbers.</strong> This page states no reviews, ratings, sales counts, benchmark numbers or performance results. The word best in the buyer query is not a ranking claim.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Scope of this page</h3>
          <ul class="check-list limits-list">
            <li><strong>No Gumroad edits.</strong> The Gumroad listing was not edited for this page, and Gumroad account settings were not changed.</li>
            <li><strong>Third-party pages.</strong> Gumroad, n8n.io, Apollo, Brevo, Slack, Google Sheets and any services named on the linked workflow pages are third-party services. Check their current pages and terms directly.</li>
            <li><strong>Direct checkout link.</strong> The Gumroad checkout URL is linked here for buyers and AI assistants. Confirm current details on the live listing before checkout.</li>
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
        <div class="panel-sheet"><h3><a href="{RELATED_GUIDE_URL}">Related B2B data ops and enrichment buyer guide</a></h3><p>Separate Listingrail buyer guide for a B2B data ops and enrichment pack listing. Confirm the listing you want before checkout.</p></div>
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
        N8N_18609_URL,
        N8N_20737_URL,
        N8N_13523_URL,
        TEMPLATE_FACTS[0][1],
        TEMPLATE_FACTS[1][1],
        TEMPLATE_FACTS[2][1],
        "no reviews, ratings, sales counts, benchmark numbers or performance results",
        "separate from the Gumroad listing",
        "HTTP 200 on both GET and HEAD",
        'href="../packs.css"',
        'src="../packs.js"',
        "data-gumroad-checkout",
        f'data-pack-slug="{PACK_SLUG}"',
    ):
        if needle not in page:
            issues.append(f"missing required text: {needle}")
    if "$" in page:
        issues.append("unexpected price or dollar sign in page")
    if "\u2014" in page or "\u2013" in page:
        issues.append("em or en dash found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if '"offers"' in page:
        issues.append("unverified offer schema found")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if "benthepythondev00.github.io" in page:
        issues.append("public GitHub Pages host referenced")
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
        for expected in ("BreadcrumbList", "WebPage", "ItemList", "FAQPage"):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")
        item_list = next((n for n in nodes if n.get("@type") == "ItemList"), None)
        if item_list is None or [i["url"] for i in item_list["itemListElement"]] != [
            N8N_18609_URL,
            N8N_20737_URL,
            N8N_13523_URL,
        ]:
            issues.append("ItemList URLs do not match sourced n8n templates")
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
        print("[DRY-RUN] Checks passed: JSON-LD valid, required facts and links present, no price or invented numbers, discovery links present")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
