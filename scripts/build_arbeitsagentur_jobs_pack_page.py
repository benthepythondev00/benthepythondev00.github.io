#!/usr/bin/env python3
"""Build the Listingrail buyer guide and n8n sample preview for the
benthepythondev/arbeitsagentur-jobs-scraper Apify actor.

Generates:
  packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_arbeitsagentur_jobs_pack_page.py --dry-run
  python3 scripts/build_arbeitsagentur_jobs_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "packs" / "best-arbeitsagentur-jobs-ops-n8n-workflow-template"
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

SLUG = "best-arbeitsagentur-jobs-ops-n8n-workflow-template"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
ACTOR_URL = "https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper"
COMPETITOR_URL = "https://apify.com/fast_data_asap/job-search-api/examples/arbeitsagentur-jobs-api"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/zepsx"

TITLE = "Best Arbeitsagentur Jobs Ops n8n Workflow Template | Listingrail"
META_DESC = (
    "Buyer guide to benthepythondev/arbeitsagentur-jobs-scraper for n8n: 188 users, "
    "52 monthly active, from $0.90/1,000 results, built-in onlyChanges + monitorId dedup."
)

WORKFLOW_PREVIEW = json.dumps(
    {
        "name": "Arbeitsagentur Jobs to n8n Alert",
        "nodes": [
            {"name": "Daily Schedule", "type": "n8n-nodes-base.scheduleTrigger"},
            {
                "name": "Run Apify Arbeitsagentur Actor",
                "type": "n8n-nodes-base.httpRequest",
                "parameters": {
                    "method": "POST",
                    "url": "https://api.apify.com/v2/acts/benthepythondev~arbeitsagentur-jobs-scraper/run-sync-get-dataset-items?token={{$env.APIFY_TOKEN}}",
                    "sendBody": True,
                    "specifyBody": "json",
                    "jsonBody": "={\"onlyChanges\": true, \"monitorId\": \"arbeitsagentur-jobs-daily\"}",
                },
            },
            {"name": "Filter New Rows", "type": "n8n-nodes-base.code"},
            {"name": "Send Alert", "type": "n8n-nodes-base.httpRequest"},
        ],
        "connections": {
            "Daily Schedule": {"main": [[{"node": "Run Apify Arbeitsagentur Actor"}]]},
            "Run Apify Arbeitsagentur Actor": {"main": [[{"node": "Filter New Rows"}]]},
            "Filter New Rows": {"main": [[{"node": "Send Alert"}]]},
        },
    },
    indent=2,
)

INPUT_PREVIEW = json.dumps(
    {
        "onlyChanges": True,
        "monitorId": "arbeitsagentur-jobs-daily",
    },
    indent=2,
)

COST_ROWS = [
    ("1,000", "$0.90"),
    ("2,000", "$1.80"),
    ("5,000", "$4.50"),
    ("10,000", "$9.00"),
]

FAQS = [
    (
        "What is the best Arbeitsagentur jobs ops n8n workflow template?",
        "For teams that want Bundesagentur für Arbeit job data flowing into n8n without building a scraper, "
        "the benthepythondev/arbeitsagentur-jobs-scraper Apify actor is an indexed option. It has 188 total users, "
        "52 monthly active users, pricing from $0.90 per 1,000 results, and built-in onlyChanges and monitorId "
        "deduplication. Its listing already mentions n8n in its use cases.",
    ),
    (
        "How does onlyChanges and monitorId deduplication work?",
        "The actor input exposes onlyChanges and monitorId. onlyChanges stores seen jobs in a named Key-Value Store "
        "and emits only new or updated rows; setting monitorId to a stable saved-search name automatically enables "
        "onlyChanges. That keeps repeated n8n runs from resending the same vacancy.",
    ),
    (
        "What does the actor cost?",
        "The Apify listing shows pricing from $0.90 per 1,000 results. At that rate, 1,000 results is $0.90, "
        "2,000 is $1.80, 5,000 is $4.50, and 10,000 is $9.00. Check the Pricing tab on the Apify listing for the "
        "current tier details before a large run.",
    ),
    (
        "Is this page the Gumroad pack?",
        "No. This is a Listingrail buyer guide and sample preview. The Apify actor README already mentions n8n in "
        "its use cases without linking to our Gumroad pack, and our Gumroad page at "
        "benthepythondev.gumroad.com/l/zepsx currently returns only a one-line title to raw HTTP GET and is "
        "unindexed.",
    ),
    (
        "Where do I start if I want the n8n workflow?",
        "Open the benthepythondev/arbeitsagentur-jobs-scraper listing on Apify, copy the run-sync-get-dataset-items "
        "endpoint and your Apify token into the n8n HTTP Request node shown in the sample preview, and enable "
        "onlyChanges with a stable monitorId. The preview on this page is an illustrative starter, not a file sold "
        "by Listingrail or included in the actor.",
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
                    {"@type": "ListItem", "position": 3, "name": "Arbeitsagentur Jobs Ops n8n Workflow Template", "item": CANONICAL},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "name": "Best Arbeitsagentur Jobs Ops n8n Workflow Template",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Apify",
                "url": CANONICAL,
                "sameAs": ACTOR_URL,
                "description": (
                    "Buyer guide and sample preview for the benthepythondev/arbeitsagentur-jobs-scraper Apify actor "
                    "in n8n: 188 total users, 52 monthly active users, pricing from $0.90 per 1,000 results, and "
                    "built-in onlyChanges/monitorId deduplication."
                ),
                "offers": {
                    "@type": "Offer",
                    "description": "from $0.90 / 1,000 results",
                    "price": "0.90",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": ACTOR_URL,
                },
                "featureList": [
                    "Built-in onlyChanges and monitorId deduplication",
                    "Actor README mentions n8n in its use cases",
                    "188 total users and 52 monthly active users on Apify",
                    "Pricing from $0.90 / 1,000 results",
                ],
                "keywords": (
                    "best arbeitsagentur jobs ops n8n workflow template, arbeitsagentur jobs n8n workflow, "
                    "bundesagentur fur arbeit jobs n8n, apify arbeitsagentur jobs scraper, n8n job alert automation"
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
    cost_rows = "".join(
        f"<tr><th scope=\"row\">{count} results</th><td class=\"num\">{price}</td></tr>"
        for count, price in COST_ROWS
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
  <style>main a, main code, main td, main th {{ overflow-wrap: anywhere; }}</style>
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Arbeitsagentur Jobs Ops</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best Arbeitsagentur Jobs Ops n8n Workflow Template</h1>
        <p class="lede">A buyer guide and sample preview for running the benthepythondev/arbeitsagentur-jobs-scraper Apify actor inside n8n. The actor is indexed on Apify, already mentions n8n in its use cases, and handles onlyChanges and monitorId deduplication in its own input settings.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{ACTOR_URL}" rel="noopener">Open the actor on Apify (from $0.90 / 1,000 results)</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the n8n preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified actor facts">
        <div class="spec-box-head">
          <span class="spec-price">$0.90</span>
          <span class="spec-term">per 1,000 results &middot; from</span>
        </div>
        <dl class="spec-dl">
          <dt>Total users</dt><dd>188</dd>
          <dt>Monthly active users</dt><dd>52</dd>
          <dt>Deduplication</dt><dd>onlyChanges + monitorId</dd>
          <dt>n8n support</dt><dd>Mentioned in README use cases</dd>
          <dt>Listing</dt><dd><a href="{ACTOR_URL}" rel="noopener">Apify actor</a></dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{ACTOR_URL}" rel="noopener">View live Apify listing</a>
        <p class="spec-note">Figures read from the live Apify listing on {TODAY}. Pricing is usage-based per 1,000 results.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Actor summary figures">
    <div class="proof-cell"><span class="proof-val">188</span><span class="proof-lbl">Total users on Apify</span></div>
    <div class="proof-cell"><span class="proof-val">52</span><span class="proof-lbl">Monthly active users</span></div>
    <div class="proof-cell"><span class="proof-val">$0.90</span><span class="proof-lbl">From, per 1,000 results</span></div>
    <div class="proof-cell"><span class="proof-val">onlyChanges</span><span class="proof-lbl">Built-in deduplication with monitorId</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The gap this page closes</h3>
          <ul class="check-list">
            <li>AI search cites competitor Apify example tasks from fast_data_asap and blackfalcondata for Arbeitsagentur n8n automation. Source: <a href="{COMPETITOR_URL}" rel="noopener">{esc(COMPETITOR_URL)}</a>.</li>
            <li>Our Gumroad page at <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/zepsx</a> returns only a one-line title to raw HTTP GET and is unindexed. Source: the same example-task citation and the Gumroad URL itself.</li>
            <li>The benthepythondev/arbeitsagentur-jobs-scraper listing already mentions n8n in its use cases without linking to our Gumroad pack. Source: <a href="{ACTOR_URL}" rel="noopener">{esc(ACTOR_URL)}</a>.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The actor is indexed on Apify with 188 total users and 52 monthly active users. Source: <a href="{ACTOR_URL}" rel="noopener">Apify listing</a>.</li>
            <li>Pricing starts at $0.90 per 1,000 results. Source: <a href="{ACTOR_URL}" rel="noopener">Apify listing</a>.</li>
            <li>Built-in onlyChanges and monitorId deduplication is documented on the actor input. Source: <a href="{ACTOR_URL}" rel="noopener">Apify listing</a>.</li>
            <li>No reviews, ratings, revenue figures, or performance claims are invented on this page.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="readme-h">
    <div class="wrap">
      <h2 id="readme-h">Readme overview: what the actor does</h2>
      <p class="lede">This is the readme-style summary a buyer needs before wiring the actor into n8n. Every bullet below comes from the live Apify listing.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Core facts</h3>
          <ul class="check-list">
            <li><strong>Listing:</strong> Arbeitsagentur Jobs Scraper on Apify, by benthepythondev.</li>
            <li><strong>Users:</strong> 188 total users, 52 monthly active users.</li>
            <li><strong>Price:</strong> from $0.90 per 1,000 results, billed per result on Apify.</li>
            <li><strong>n8n use case:</strong> the README use-cases text names n8n, so teams can connect the actor to n8n with an HTTP Request node or webhook.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Deduplication inputs</h3>
          <ul class="check-list">
            <li><code>onlyChanges</code>: Store seen jobs in a named Key-Value Store and emit only new or updated rows; default false.</li>
            <li><code>monitorId</code>: Stable name for a saved search; setting it automatically enables onlyChanges.</li>
            <li>Pair both fields in a scheduled n8n workflow so each run sends only the rows the actor has not emitted before.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: n8n workflow, input and cost math</h2>
      <p class="lede">An illustrative starter for wiring the actor into n8n. It is not a file sold by Listingrail or included with the actor.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview files">
          <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="true" aria-controls="panel-n8n">n8n Workflow JSON</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-input" aria-selected="false" aria-controls="panel-input">Input Payload</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-cost" aria-selected="false" aria-controls="panel-cost">Cost Math</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n">
          <div class="inspector-bar">
            <span>Illustrative node structure: Schedule Trigger, Apify HTTP Request, filter, alert</span>
            <button type="button" class="copy-btn" data-copy-target="raw-n8n">Copy JSON preview</button>
          </div>
          <pre class="code-well" id="raw-n8n">{esc(WORKFLOW_PREVIEW)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-input" aria-labelledby="tab-input" hidden>
          <div class="inspector-bar">
            <span>Example input payload using onlyChanges and monitorId</span>
            <button type="button" class="copy-btn" data-copy-target="raw-input">Copy input JSON</button>
          </div>
          <pre class="code-well" id="raw-input">{esc(INPUT_PREVIEW)}</pre>
          <p style="color:#c7c6bc;font-size:0.9rem;margin:14px 0 0">The actor listing documents onlyChanges as storing seen jobs in a named Key-Value Store and emitting only new or updated rows, and monitorId as a stable saved-search name that automatically enables onlyChanges.</p>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-cost" aria-labelledby="tab-cost" hidden>
          <div class="inspector-bar">
            <span>Arithmetic on the published from $0.90 / 1,000 results rate</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th scope="col">Results</th><th scope="col">At $0.90 / 1,000 results</th></tr></thead>
              <tbody>{cost_rows}</tbody>
            </table>
          </div>
          <p style="color:#c7c6bc;font-size:0.9rem;margin:14px 0 0">Check the Pricing tab on the Apify listing for current tier details before a large run.</p>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{ACTOR_URL}" rel="noopener">{esc(ACTOR_URL)}</a>: 188 total users, 52 monthly active users, pricing from $0.90 / 1,000 results, onlyChanges and monitorId input descriptions, n8n mention in README use cases, no Gumroad pack link in the README.</li>
            <li><a href="{COMPETITOR_URL}" rel="noopener">{esc(COMPETITOR_URL)}</a>: AI search cites fast_data_asap and blackfalcondata competitor example tasks for Arbeitsagentur n8n automation.</li>
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: returns only a one-line title to raw HTTP GET and is unindexed.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page does not invent competitor pricing or review counts. Here is what is checked, and what is deliberately left out.</p>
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
            <tr><th scope="row">Does the actor already mention n8n?</th><td>Yes, n8n is named in its README use cases.</td><td><a href="{ACTOR_URL}" rel="noopener">Apify listing</a></td></tr>
            <tr><th scope="row">Does the actor link to our Gumroad pack?</th><td>No. The README mentions n8n without linking our Gumroad pack.</td><td><a href="{ACTOR_URL}" rel="noopener">Apify listing</a></td></tr>
            <tr><th scope="row">What do competitors cite for Arbeitsagentur n8n automation?</th><td>AI search cites fast_data_asap and blackfalcondata Apify example tasks.</td><td><a href="{COMPETITOR_URL}" rel="noopener">Example task page</a></td></tr>
            <tr><th scope="row">What does our Gumroad page return to raw HTTP GET?</th><td>Only a one-line title, and the page is unindexed.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad page</a></td></tr>
            <tr><th scope="row">Are competitor prices or our review counts claimed here?</th><td>No. They were not verified, so they are not stated.</td><td>Not claimed</td></tr>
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
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{ACTOR_URL}" rel="noopener">Open the Arbeitsagentur actor on Apify</a>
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
        ACTOR_URL,
        COMPETITOR_URL,
        GUMROAD_URL,
        CANONICAL,
        "188",
        "52",
        "$0.90",
        "onlyChanges",
        "monitorId",
        "n8n",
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
