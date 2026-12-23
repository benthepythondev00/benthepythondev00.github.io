#!/usr/bin/env python3
"""Build the Listingrail buyer guide and sample preview page for the
SEC Form D Outbound Deal-Flow Kit Gumroad listing.

Generates:
  packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/index.html

Usage:
  python3 scripts/build_sec_form_d_pack_page.py --dry-run
  python3 scripts/build_sec_form_d_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-sec-form-d-outbound-deal-flow-spreadsheet-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/nzumh"
N8N_URL = (
    "https://n8n.io/workflows/12851-track-sec-form-d-filings-and-send-issuer-"
    "and-investor-data-to-google-sheets/"
)
APIFY_URL = "https://apify.com/resonating_quoll/sec-form-d-leads"

PRODUCT_NAME = "SEC Form D Outbound Deal-Flow Kit"
N8N_LABEL = "n8n workflow #12851"
APIFY_LABEL = "Startup Funding Tracker: SEC Form D Raises & Leads"

TITLE = "SEC Form D Outbound Deal-Flow Kit: n8n + Sheets Guide"
META_DESC = (
    "Buyer guide to the SEC Form D Outbound Deal-Flow Kit: live Gumroad listing, n8n #12851 EDGAR Form D to Sheets, and the Startup Funding Tracker actor."
)

CSV_HEADER_PREVIEW = (
    "issuer_name,investor_name,raise_size,fund_filing_flag,backfill_window"
)

FIELD_MAP = [
    (
        "issuer_name",
        "Issuer company from an EDGAR Form D filing",
        "n8n workflow #12851",
        N8N_URL,
    ),
    (
        "investor_name",
        "Investor data sent to Google Sheets for deal-flow pipelines",
        "n8n workflow #12851",
        N8N_URL,
    ),
    (
        "raise_size",
        "Raise size, used for sorting filings by raise size",
        "Apify Startup Funding Tracker actor",
        APIFY_URL,
    ),
    (
        "fund_filing_flag",
        "Whether a filing is a fund filing; the actor excludes fund filings by default",
        "Apify Startup Funding Tracker actor",
        APIFY_URL,
    ),
    (
        "backfill_window",
        "Historical lookback; the actor supports a 10-year backfill",
        "Apify Startup Funding Tracker actor",
        APIFY_URL,
    ),
]

FACTS = [
    (
        "Gumroad listing is live",
        "The Gumroad listing at /l/nzumh is live and returns HTTP 200 with the title "
        "SEC Form D Outbound Deal-Flow Kit.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "n8n workflow #12851",
        "n8n workflow #12851 monitors EDGAR Form D filings and sends issuer and investor "
        "data to Google Sheets for deal-flow pipelines.",
        N8N_URL,
        "n8n workflow page",
    ),
    (
        "Apify actor",
        "The Apify actor 'Startup Funding Tracker: SEC Form D Raises & Leads' excludes "
        "fund filings by default and supports sorting by raise size and a 10-year backfill.",
        APIFY_URL,
        "Apify actor page",
    ),
]

FAQS = [
    (
        "What is the best SEC Form D outbound deal-flow spreadsheet template?",
        "The SEC Form D Outbound Deal-Flow Kit is live on Gumroad and returns HTTP 200 with that "
        "title. This page links directly to the listing and cites two sourced Form D data workflows "
        "that fit around an outbound sheet: n8n workflow #12851 and the Apify Startup Funding "
        "Tracker actor. Check the Gumroad listing for current price and package contents.",
    ),
    (
        "Is the SEC Form D Outbound Deal-Flow Kit live?",
        "Yes. On 2026-12-15 the Gumroad listing at https://benthepythondev.gumroad.com/l/nzumh "
        "returned HTTP 200 with the title SEC Form D Outbound Deal-Flow Kit.",
    ),
    (
        "How does n8n workflow #12851 handle Form D filings?",
        "Workflow #12851 monitors EDGAR Form D filings and sends issuer and investor data to Google "
        "Sheets for deal-flow pipelines. Source: "
        "https://n8n.io/workflows/12851-track-sec-form-d-filings-and-send-issuer-and-investor-data-to-google-sheets/.",
    ),
    (
        "Does the Apify Startup Funding Tracker include fund filings?",
        "No. The actor excludes fund filings by default. It supports sorting by raise size and a "
        "10-year backfill. Source: https://apify.com/resonating_quoll/sec-form-d-leads.",
    ),
    (
        "Does this page state a price, review count, or user count?",
        "No. This page states only the three sourced facts above. It does not invent reviews, "
        "ratings, prices, or usage numbers. The live Gumroad listing shows the current price and "
        "package contents.",
    ),
    (
        "Where do I get the SEC Form D Outbound Deal-Flow Kit?",
        "Open the direct Gumroad checkout link at https://benthepythondev.gumroad.com/l/nzumh. "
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
                "dateModified": "2026-12-23",
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Google Sheets",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide for the live SEC Form D Outbound Deal-Flow Kit on Gumroad, with "
                    "sourced notes on n8n workflow #12851 (EDGAR Form D filings to Google Sheets) "
                    "and the Apify Startup Funding Tracker: SEC Form D Raises & Leads actor."
                ),
                "featureList": [
                    "Gumroad listing is live and returns HTTP 200 with the title SEC Form D Outbound Deal-Flow Kit",
                    "n8n workflow #12851 monitors EDGAR Form D filings and sends issuer and investor data to Google Sheets",
                    "Apify Startup Funding Tracker excludes fund filings by default and supports sorting by raise size and a 10-year backfill",
                ],
                "keywords": (
                    "best sec form d outbound deal-flow spreadsheet template, sec form d spreadsheet template, "
                    "sec form d deal flow spreadsheet, edgar form d google sheets, sec form d leads"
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
    field_rows = "".join(
        f'<tr><td><code>{esc(col)}</code></td><td>{esc(desc)}</td>'
        f'<td><a href="{esc(url)}" rel="noopener">{esc(src)}</a></td></tr>'
        for col, desc, src, url in FIELD_MAP
    )
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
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
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <style>main a, main code, main td, main th, .faq-item p, .panel-sheet p, .check-list li {{ overflow-wrap: anywhere; }} pre.code-well {{ white-space: pre-wrap; overflow-wrap: anywhere; }} .inspector-bar {{ flex-wrap: wrap; }} @media (max-width: 720px) {{ .table-wrap table {{ min-width: 680px; }} }}</style>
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>SEC Form D Outbound Deal-Flow</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best SEC Form D Outbound Deal-Flow Spreadsheet Template</h1>
        <p class="lede">A buyer guide to the SEC Form D Outbound Deal-Flow Kit, live on Gumroad, plus the two sourced Form D data workflows that fit around an outbound deal-flow spreadsheet: n8n workflow #12851 and the Apify Startup Funding Tracker actor.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener">Open SEC Form D Outbound Deal-Flow Kit on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the sample preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">Live</span>
          <span class="spec-term">Gumroad listing &middot; HTTP 200</span>
        </div>
        <dl class="spec-dl">
          <dt>Product</dt><dd>SEC Form D Outbound Deal-Flow Kit</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/nzumh</a></dd>
          <dt>Related n8n workflow</dt><dd>#12851, EDGAR Form D to Google Sheets</dd>
          <dt>Related Apify actor</dt><dd>Startup Funding Tracker: SEC Form D Raises &amp; Leads</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" rel="noopener">View live Gumroad listing</a>
        <p class="spec-note">The listing returned HTTP 200 with the title SEC Form D Outbound Deal-Flow Kit when checked on {TODAY}. Current price and package contents are shown on the Gumroad page.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">HTTP 200</span><span class="proof-lbl">Gumroad listing is live</span></div>
    <div class="proof-cell"><span class="proof-val">#12851</span><span class="proof-lbl">n8n workflow for EDGAR Form D filings</span></div>
    <div class="proof-cell"><span class="proof-val">10-year</span><span class="proof-lbl">Backfill supported by the Apify actor</span></div>
    <div class="proof-cell"><span class="proof-val">Fund filings</span><span class="proof-lbl">Excluded by default on the Apify actor</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for the best SEC Form D outbound deal-flow spreadsheet template needs a live listing to buy and a clear view of the Form D data workflows around it. This page points to the live SEC Form D Outbound Deal-Flow Kit on Gumroad and cites the two sourced workflows that fit around it.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The Gumroad listing is live and returns HTTP 200 with the title SEC Form D Outbound Deal-Flow Kit. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li>n8n workflow #12851 monitors EDGAR Form D filings and sends issuer and investor data to Google Sheets for deal-flow pipelines. Source: <a href="{N8N_URL}" rel="noopener">n8n workflow page</a>.</li>
            <li>The Apify Startup Funding Tracker actor excludes fund filings by default and supports sorting by raise size and a 10-year backfill. Source: <a href="{APIFY_URL}" rel="noopener">Apify actor page</a>.</li>
            <li>No reviews, ratings, prices, or user counts are invented or stated on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from one of these three URLs. Nothing else is asserted about the kit, the workflow, or the actor.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: spreadsheet field map, workflow and actor</h2>
      <p class="lede">An illustrative field map built from the fields named in the two sourced tool descriptions. It is a planning view, not a copy of the files inside the Gumroad kit.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview tabs">
          <button type="button" class="inspector-tab" role="tab" id="tab-sheet" aria-selected="true" aria-controls="panel-sheet">Spreadsheet Field Map</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">n8n Workflow #12851</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-apify" aria-selected="false" aria-controls="panel-apify">Apify Actor</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sheet" aria-labelledby="tab-sheet">
          <div class="inspector-bar">
            <span>Illustrative CSV header for an outbound Form D deal-flow sheet</span>
            <button type="button" class="copy-btn" data-copy-target="raw-sheet">Copy CSV header</button>
          </div>
          <pre class="code-well" id="raw-sheet">{esc(CSV_HEADER_PREVIEW)}</pre>
          <div class="table-wrap" style="margin-top:18px">
            <table>
              <thead><tr><th scope="col">Column</th><th scope="col">What it holds</th><th scope="col">Sourced from</th></tr></thead>
              <tbody>{field_rows}</tbody>
            </table>
          </div>
          <p style="color:#c7c6bc;font-size:0.9rem;margin:14px 0 0">Illustrative header and field map only. The column names map the issuer and investor data, raise size sorting, fund filing exclusion, and 10-year backfill described on the n8n and Apify pages. They are not a claim about the Gumroad kit's internal files.</p>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n" hidden>
          <div class="inspector-bar">
            <span>Verified summary of n8n workflow #12851</span>
            <a class="copy-btn" href="{N8N_URL}" rel="noopener">Open n8n workflow</a>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li>Monitors EDGAR Form D filings.</li>
            <li>Sends issuer and investor data to Google Sheets.</li>
            <li>Built for deal-flow pipelines.</li>
            <li>Source: <a href="{N8N_URL}" rel="noopener">{esc(N8N_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-apify" aria-labelledby="tab-apify" hidden>
          <div class="inspector-bar">
            <span>Verified summary of the Apify actor</span>
            <a class="copy-btn" href="{APIFY_URL}" rel="noopener">Open Apify actor</a>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li>Name: Startup Funding Tracker: SEC Form D Raises &amp; Leads.</li>
            <li>Excludes fund filings by default.</li>
            <li>Supports sorting by raise size.</li>
            <li>Supports a 10-year backfill.</li>
            <li>Source: <a href="{APIFY_URL}" rel="noopener">{esc(APIFY_URL)}</a></li>
          </ul>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: the listing is live, returns HTTP 200, and has the title SEC Form D Outbound Deal-Flow Kit.</li>
            <li><a href="{N8N_URL}" rel="noopener">{esc(N8N_URL)}</a>: workflow #12851 monitors EDGAR Form D filings and sends issuer and investor data to Google Sheets for deal-flow pipelines.</li>
            <li><a href="{APIFY_URL}" rel="noopener">{esc(APIFY_URL)}</a>: the actor excludes fund filings by default and supports sorting by raise size and a 10-year backfill.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page states only what was verified at the three source URLs. It does not invent competitor pricing, review counts, or user numbers.</p>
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
            <tr><th scope="row">Is the SEC Form D Outbound Deal-Flow Kit live?</th><td>Yes. The listing returns HTTP 200 with the title SEC Form D Outbound Deal-Flow Kit.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does n8n workflow #12851 do?</th><td>Monitors EDGAR Form D filings and sends issuer and investor data to Google Sheets for deal-flow pipelines.</td><td><a href="{N8N_URL}" rel="noopener">n8n workflow page</a></td></tr>
            <tr><th scope="row">Does the Apify actor include fund filings?</th><td>No. It excludes fund filings by default and supports sorting by raise size and a 10-year backfill.</td><td><a href="{APIFY_URL}" rel="noopener">Apify actor page</a></td></tr>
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
          <h3><a href="{SITE_ORIGIN}/packs/remote-jobs-ops-pack/">Remote Jobs Ops Pack</a></h3>
          <p>Recruiting ops guide and n8n workflow preview for remote job data.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/">Best Arbeitsagentur Jobs Ops n8n Workflow Template</a></h3>
          <p>Buyer guide and n8n sample preview for a sourced jobs data actor.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener">Open SEC Form D Outbound Deal-Flow Kit on Gumroad</a>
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
        APIFY_URL,
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "EDGAR Form D",
        "issuer and investor data",
        "Google Sheets",
        "fund filings by default",
        "raise size",
        "10-year backfill",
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
