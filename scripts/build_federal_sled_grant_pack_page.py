#!/usr/bin/env python3
"""Build the Listingrail buyer guide and n8n sample preview for the
Federal & SLED Grant Pipeline Ops Pack Gumroad listing (benthepythondev.gumroad.com/l/cjbfx).

Generates:
  packs/best-federal-sled-grant-pipeline-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_federal_sled_grant_pack_page.py --dry-run
  python3 scripts/build_federal_sled_grant_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "packs" / "best-federal-sled-grant-pipeline-ops-n8n-workflow-template"
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

SLUG = "best-federal-sled-grant-pipeline-ops-n8n-workflow-template"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/cjbfx"
WORKFLOW_21571_URL = (
    "https://n8n.io/workflows/21571-send-daily-federal-grant-digests-to-slack-and-google-sheets-with-specstream/"
)
WORKFLOW_24611_URL = (
    "https://n8n.io/workflows/24611-track-new-government-tenders-and-grants-with-apify-google-sheets-and-slack/"
)
RELATED_PACK_URL = f"{SITE_ORIGIN}/packs/federal-sled-grant-pipeline/"

TITLE = "Best Federal & SLED Grant Pipeline Ops n8n Workflow Template | Listingrail"
META_DESC = (
    "Buyer guide and n8n sample preview for the Federal & SLED Grant Pipeline Ops Pack on Gumroad "
    "(/l/cjbfx, HTTP 200), with two sourced n8n grant digest templates: #21571 and #24611."
)

WORKFLOW_PREVIEW = json.dumps(
    {
        "name": "Daily Federal Grant Digest (illustrative)",
        "nodes": [
            {"name": "Daily 07:00 Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
            {"name": "Query SpecStream", "type": "n8n-nodes-base.httpRequest"},
            {"name": "New Grants Only", "type": "n8n-nodes-base.code"},
            {"name": "Append to Google Sheets", "type": "n8n-nodes-base.googleSheets"},
            {"name": "Post Slack Digest", "type": "n8n-nodes-base.slack"},
        ],
        "connections": {
            "Daily 07:00 Trigger": {"main": [[{"node": "Query SpecStream"}]]},
            "Query SpecStream": {"main": [[{"node": "New Grants Only"}]]},
            "New Grants Only": {"main": [[{"node": "Append to Google Sheets"}]]},
            "Append to Google Sheets": {"main": [[{"node": "Post Slack Digest"}]]},
        },
    },
    indent=2,
)

WEEKDAY_PREVIEW = json.dumps(
    {
        "name": "Weekday Government Tenders and Grants (illustrative)",
        "nodes": [
            {"name": "Weekday 08:30 UTC Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
            {"name": "Run Apify Tenders Actor", "type": "n8n-nodes-base.httpRequest"},
            {"name": "Upsert Google Sheets", "type": "n8n-nodes-base.googleSheets"},
            {"name": "Top-10 Slack Digest", "type": "n8n-nodes-base.slack"},
        ],
        "connections": {
            "Weekday 08:30 UTC Trigger": {"main": [[{"node": "Run Apify Tenders Actor"}]]},
            "Run Apify Tenders Actor": {"main": [[{"node": "Upsert Google Sheets"}]]},
            "Upsert Google Sheets": {"main": [[{"node": "Top-10 Slack Digest"}]]},
        },
    },
    indent=2,
)

COMPARE_ROWS = [
    (
        "n8n #21571 Send daily federal grant digests to Slack and Google Sheets with SpecStream",
        "Runs every day at 07:00, queries SpecStream for open federal grants, appends new grants to Google Sheets and posts a Slack digest with funders and deadlines.",
        WORKFLOW_21571_URL,
    ),
    (
        "n8n #24611 Track new government tenders and grants with Apify, Google Sheets and Slack",
        "Fetches government tenders and grants via Apify on weekdays at 08:30 UTC, upserts to Google Sheets and posts a top-10 Slack digest.",
        WORKFLOW_24611_URL,
    ),
]

FAQS = [
    (
        "What is the Federal & SLED Grant Pipeline Ops Pack?",
        "The Gumroad listing at benthepythondev.gumroad.com/l/cjbfx is live and returns HTTP 200 with the title "
        "Federal & SLED Grant Pipeline Ops Pack. That title is the only product fact verified for this page. Open "
        "the listing for the current contents and price.",
    ),
    (
        "Is there an n8n workflow that sends a daily federal grant digest?",
        "Yes. n8n community template #21571 runs every day at 07:00, queries SpecStream for open federal grants, "
        "appends new grants to Google Sheets, and posts a Slack digest with funders and deadlines. It is a free "
        "n8n.io workflow template, not a file sold on this page.",
    ),
    (
        "How does the Apify government tenders and grants workflow work?",
        "n8n community template #24611 fetches government tenders and grants via Apify on weekdays at 08:30 UTC, "
        "upserts to Google Sheets, and posts a top-10 Slack digest. It is a free n8n.io workflow template, not a "
        "file sold on this page.",
    ),
    (
        "Which n8n template should I start from?",
        "Pick #21571 when you want a daily 07:00 SpecStream search for open federal grants that appends to Google "
        "Sheets and posts a Slack digest with funders and deadlines. Pick #24611 when you want weekday 08:30 UTC "
        "Apify runs for government tenders and grants that upsert to Google Sheets and post a top-10 Slack digest.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states only the three facts listed in its sources tab: the Gumroad listing title and status, "
        "and the two n8n workflow descriptions. No reviews, ratings, revenue or time-saved figures are claimed.",
    ),
    (
        "Where do I get the pack?",
        "Open the live Gumroad listing at benthepythondev.gumroad.com/l/cjbfx. This page links straight to that "
        "checkout and does not edit or mirror the Gumroad store.",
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
                    {"@type": "ListItem", "position": 3, "name": "Federal & SLED Grant Pipeline Ops n8n Workflow Template", "item": CANONICAL},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "name": "Best Federal & SLED Grant Pipeline Ops n8n Workflow Template",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Google Sheets, Slack, Apify",
                "url": CANONICAL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide and n8n sample preview for the Federal & SLED Grant Pipeline Ops Pack Gumroad "
                    "listing (/l/cjbfx, HTTP 200), with two sourced n8n grant digest workflow templates."
                ),
                "featureList": [
                    "Direct link to the live Gumroad listing /l/cjbfx (HTTP 200, title Federal & SLED Grant Pipeline Ops Pack)",
                    "n8n #21571: daily 07:00 SpecStream federal grant digest to Google Sheets and Slack",
                    "n8n #24611: weekday 08:30 UTC Apify government tenders and grants, Google Sheets upsert, top-10 Slack digest",
                ],
                "keywords": (
                    "best federal sled grant pipeline ops n8n workflow template, federal grant pipeline n8n workflow, "
                    "sled grant tracking n8n template, federal grant digest slack google sheets, government tenders apify n8n"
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
    compare_html = "".join(
        f'<tr><th scope="row">{esc(name)}</th><td>{esc(desc)}</td>'
        f'<td><a href="{esc(url)}" rel="noopener">{esc(url)}</a></td></tr>'
        for name, desc, url in COMPARE_ROWS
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>Federal &amp; SLED Grant Pipeline Ops</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best Federal &amp; SLED Grant Pipeline Ops n8n Workflow Template</h1>
        <p class="lede">A buyer guide and sample preview for the Federal &amp; SLED Grant Pipeline Ops Pack on Gumroad, plus the two n8n community templates that already automate federal and government grant digests into Google Sheets and Slack.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener">Open the pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the n8n preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">Live</span>
          <span class="spec-term">Gumroad listing &middot; HTTP 200</span>
        </div>
        <dl class="spec-dl">
          <dt>Listing title</dt><dd>Federal &amp; SLED Grant Pipeline Ops Pack</dd>
          <dt>Store</dt><dd><a href="{GUMROAD_URL}" rel="noopener">/l/cjbfx</a></dd>
          <dt>Daily template</dt><dd>n8n #21571 (07:00)</dd>
          <dt>Weekday template</dt><dd>n8n #24611 (08:30 UTC)</dd>
          <dt>Outputs</dt><dd>Google Sheets, Slack</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" rel="noopener">View the live Gumroad listing</a>
        <p class="spec-note">Listing status and title read from <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/cjbfx</a> on {TODAY}.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts">
    <div class="proof-cell"><span class="proof-val">HTTP 200</span><span class="proof-lbl">Gumroad /l/cjbfx is live</span></div>
    <div class="proof-cell"><span class="proof-val">07:00</span><span class="proof-lbl">n8n #21571 daily grant digest</span></div>
    <div class="proof-cell"><span class="proof-val">08:30 UTC</span><span class="proof-lbl">n8n #24611 weekday Apify run</span></div>
    <div class="proof-cell"><span class="proof-val">Top-10</span><span class="proof-lbl">Slack digest from n8n #24611</span></div>
  </section>

  <section class="band" aria-labelledby="what-h">
    <div class="wrap">
      <h2 id="what-h">What is verified about the pack</h2>
      <p class="lede">Only facts read from the linked sources are stated here. Nothing below is a review, rating or performance claim.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The Gumroad listing</h3>
          <ul class="check-list">
            <li>The listing at <a href="{GUMROAD_URL}" rel="noopener">benthepythondev.gumroad.com/l/cjbfx</a> is live and returns HTTP 200.</li>
            <li>Its title is Federal &amp; SLED Grant Pipeline Ops Pack.</li>
            <li>Source: <a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>, checked {TODAY}.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>What this page adds</h3>
          <ul class="check-list">
            <li>A direct link to the live Gumroad listing without editing or mirroring the Gumroad store.</li>
            <li>Plain-language summaries of two public n8n.io workflow templates for federal and government grants.</li>
            <li>An illustrative n8n preview and a sourced comparison table so a buyer can pick a starting template.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="readme-h">
    <div class="wrap">
      <h2 id="readme-h">Two sourced n8n templates for grant pipelines</h2>
      <p class="lede">Both are public community templates on n8n.io. Each runs on a schedule and writes to Google Sheets and Slack, which fits a federal and SLED grant tracking pipeline.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Daily federal grant digest</h3>
          <ul class="check-list">
            <li>n8n #21571 runs every day at 07:00.</li>
            <li>It queries SpecStream for open federal grants.</li>
            <li>It appends new grants to Google Sheets.</li>
            <li>It posts a Slack digest with funders and deadlines.</li>
            <li>Source: <a href="{WORKFLOW_21571_URL}" rel="noopener">n8n workflow #21571</a>.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Weekday tenders and grants</h3>
          <ul class="check-list">
            <li>n8n #24611 fetches government tenders and grants via Apify on weekdays at 08:30 UTC.</li>
            <li>It upserts the results to Google Sheets.</li>
            <li>It posts a top-10 Slack digest.</li>
            <li>Source: <a href="{WORKFLOW_24611_URL}" rel="noopener">n8n workflow #24611</a>.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: n8n flows, comparison and sources</h2>
      <p class="lede">The JSON below is an illustrative starter drawn from the two sourced workflows. It is not a file sold by Listingrail or included with the Gumroad listing.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview files">
          <button type="button" class="inspector-tab" role="tab" id="tab-daily" aria-selected="true" aria-controls="panel-daily">Daily Grant Digest</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-weekday" aria-selected="false" aria-controls="panel-weekday">Weekday Tenders</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-compare" aria-selected="false" aria-controls="panel-compare">Template Comparison</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-daily" aria-labelledby="tab-daily">
          <div class="inspector-bar">
            <span>Illustrative flow from n8n #21571: 07:00 trigger, SpecStream query, Google Sheets append, Slack digest</span>
            <button type="button" class="copy-btn" data-copy-target="raw-daily">Copy JSON preview</button>
          </div>
          <pre class="code-well" id="raw-daily">{esc(WORKFLOW_PREVIEW)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-weekday" aria-labelledby="tab-weekday" hidden>
          <div class="inspector-bar">
            <span>Illustrative flow from n8n #24611: weekday 08:30 UTC trigger, Apify fetch, Google Sheets upsert, top-10 Slack digest</span>
            <button type="button" class="copy-btn" data-copy-target="raw-weekday">Copy JSON preview</button>
          </div>
          <pre class="code-well" id="raw-weekday">{esc(WEEKDAY_PREVIEW)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-compare" aria-labelledby="tab-compare" hidden>
          <div class="inspector-bar">
            <span>Sourced differences between the two n8n.io templates</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th scope="col">Template</th><th scope="col">Verified behavior</th><th scope="col">Source</th></tr></thead>
              <tbody>{compare_html}</tbody>
            </table>
          </div>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: live, HTTP 200, title Federal &amp; SLED Grant Pipeline Ops Pack.</li>
            <li><a href="{WORKFLOW_21571_URL}" rel="noopener">{esc(WORKFLOW_21571_URL)}</a>: runs every day at 07:00, queries SpecStream for open federal grants, appends new grants to Google Sheets and posts a Slack digest with funders and deadlines.</li>
            <li><a href="{WORKFLOW_24611_URL}" rel="noopener">{esc(WORKFLOW_24611_URL)}</a>: fetches government tenders and grants via Apify on weekdays at 08:30 UTC, upserts to Google Sheets and posts a top-10 Slack digest.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison and limits</h2>
      <p class="lede">This page does not invent competitor prices, review counts or results. Here is what is checked and what is deliberately left out.</p>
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
            <tr><th scope="row">Is the Gumroad listing live?</th><td>Yes. It returns HTTP 200 with the title Federal &amp; SLED Grant Pipeline Ops Pack.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">Does the pack include the two n8n templates shown here?</th><td>Not verified. The templates are public n8n.io workflows linked in the sources; the Gumroad listing contents were not itemized on this page.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
            <tr><th scope="row">What does n8n #21571 do?</th><td>Runs daily at 07:00, queries SpecStream for open federal grants, appends new grants to Google Sheets and posts a Slack digest with funders and deadlines.</td><td><a href="{WORKFLOW_21571_URL}" rel="noopener">n8n #21571</a></td></tr>
            <tr><th scope="row">What does n8n #24611 do?</th><td>Fetches government tenders and grants via Apify on weekdays at 08:30 UTC, upserts to Google Sheets and posts a top-10 Slack digest.</td><td><a href="{WORKFLOW_24611_URL}" rel="noopener">n8n #24611</a></td></tr>
            <tr><th scope="row">Are reviews, ratings or time-saved claims stated here?</th><td>No. They were not verified, so they are not stated.</td><td>Not claimed</td></tr>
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
          <h3><a href="{RELATED_PACK_URL}">Federal &amp; SLED Grant Pipeline Ops Pack guide</a></h3>
          <p>Sample files, schema preview and buyer guide for the same pack.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener">Open the pack on Gumroad</a>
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
        WORKFLOW_21571_URL,
        WORKFLOW_24611_URL,
        CANONICAL,
        "HTTP 200",
        "07:00",
        "08:30 UTC",
        "SpecStream",
        "top-10",
        "Google Sheets",
        "Slack",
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
