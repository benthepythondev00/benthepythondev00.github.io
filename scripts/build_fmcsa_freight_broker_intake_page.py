#!/usr/bin/env python3
"""Build the Listingrail buyer guide and sample preview for the FMCSA Freight
Broker Intake & Carrier Ops Pack Gumroad listing (benthepythondev.gumroad.com/l/wycmc).

Generates:
  packs/best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa/index.html

Usage:
  python3 scripts/build_fmcsa_freight_broker_intake_page.py --dry-run
  python3 scripts/build_fmcsa_freight_broker_intake_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "packs" / "best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa"
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"

SLUG = "best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa"
CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/wycmc"
WORKFLOW_22715_URL = (
    "https://n8n.io/workflows/22715-log-new-fmcsa-trucking-carriers-daily-with-apify-and-google-sheets/"
)
WORKFLOW_20910_URL = (
    "https://n8n.io/workflows/20910-score-new-us-trucking-carrier-leads-from-apify-with-openai-sheets-and-slack/"
)
ALPHALOOPS_URL = "https://runalphaloops.com/integrations/n8n"
RELATED_PACK_URL = f"{SITE_ORIGIN}/packs/fmcsa-freight-broker-intake-pack/"

TITLE = "Best FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template | Listingrail"
META_DESC = (
    "Buyer guide for the FMCSA Freight Broker Intake & Carrier Ops Pack on Gumroad (/l/wycmc), "
    "compared with n8n #22715, n8n #20910 and AlphaLoops for n8n using sourced facts only."
)

WORKFLOW_PREVIEW = json.dumps(
    {
        "name": "FMCSA Carrier Intake Starter (illustrative)",
        "nodes": [
            {"name": "Daily Schedule", "type": "n8n-nodes-base.scheduleTrigger"},
            {"name": "Pull New FMCSA Carriers", "type": "n8n-nodes-base.httpRequest"},
            {"name": "Score Carrier", "type": "n8n-nodes-base.code"},
            {"name": "Append Google Sheets", "type": "n8n-nodes-base.googleSheets"},
            {"name": "Post Slack Digest", "type": "n8n-nodes-base.slack"},
        ],
        "connections": {
            "Daily Schedule": {"main": [[{"node": "Pull New FMCSA Carriers"}]]},
            "Pull New FMCSA Carriers": {"main": [[{"node": "Score Carrier"}]]},
            "Score Carrier": {"main": [[{"node": "Append Google Sheets"}]]},
            "Append Google Sheets": {"main": [[{"node": "Post Slack Digest"}]]},
        },
    },
    indent=2,
)

COMPARE_ROWS = [
    (
        "This pack: FMCSA Freight Broker Intake & Carrier Ops Pack",
        "One-time pack sold on Gumroad. Open the live listing for current contents, price and terms.",
        GUMROAD_URL,
        "Gumroad listing /l/wycmc",
    ),
    (
        "n8n #22715 Log new FMCSA trucking carriers daily with Apify and Google Sheets",
        "Pulls newly added FMCSA carriers daily from an Apify actor into Google Sheets and requires a phone number in its default filter.",
        WORKFLOW_22715_URL,
        "n8n #22715",
    ),
    (
        "n8n #20910 Score new US trucking carrier leads from Apify with OpenAI, Sheets and Slack",
        "Scores carriers by reachability, fleet size, registration freshness and state, and posts results to Sheets and Slack.",
        WORKFLOW_20910_URL,
        "n8n #20910",
    ),
    (
        "AlphaLoops for n8n",
        "Advertises 13 verified node operations across carriers, contacts, fleet, crashes and inspections.",
        ALPHALOOPS_URL,
        "AlphaLoops for n8n",
    ),
]

FAQS = [
    (
        "What is the best FMCSA freight broker intake carrier ops n8n workflow template?",
        "There is no single ranking here. This page compares the FMCSA Freight Broker Intake & Carrier Ops Pack on "
        "Gumroad with n8n #22715, n8n #20910 and AlphaLoops for n8n using only facts from their own pages. Pick "
        "n8n #22715 for a daily new-carrier pull into Google Sheets, n8n #20910 for carrier scoring into Sheets and "
        "Slack, or AlphaLoops for n8n if you want its advertised 13 verified node operations across carriers, "
        "contacts, fleet, crashes and inspections.",
    ),
    (
        "What does n8n #22715 do?",
        "n8n #22715 pulls newly added FMCSA carriers daily from an Apify actor into Google Sheets and requires a "
        "phone number in its default filter. It is a public community template on n8n.io, not a file sold on this page.",
    ),
    (
        "What does n8n #20910 do?",
        "n8n #20910 scores carriers by reachability, fleet size, registration freshness and state, and posts "
        "results to Sheets and Slack. It is a public community template on n8n.io, not a file sold on this page.",
    ),
    (
        "What does AlphaLoops for n8n advertise?",
        "AlphaLoops for n8n advertises 13 verified node operations across carriers, contacts, fleet, crashes and "
        "inspections. Check its integration page for the current operation list and pricing.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states only the facts listed in its sources tab: the live Gumroad checkout link and the "
        "three sourced descriptions above. No reviews, ratings, revenue or time-saved figures are claimed.",
    ),
    (
        "Where do I get the FMCSA Freight Broker Intake & Carrier Ops Pack?",
        "Open the live Gumroad listing at benthepythondev.gumroad.com/l/wycmc. This page links straight to that "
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
                    {
                        "@type": "ListItem",
                        "position": 3,
                        "name": "FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template",
                        "item": CANONICAL,
                    },
                ],
            },
            {
                "@type": "SoftwareApplication",
                "name": "Best FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template",
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Google Sheets, Slack, Apify",
                "url": CANONICAL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide for the FMCSA Freight Broker Intake & Carrier Ops Pack on Gumroad "
                    "(/l/wycmc), compared with n8n #22715, n8n #20910 and AlphaLoops for n8n using sourced facts."
                ),
                "featureList": [
                    "Direct link to the live Gumroad checkout /l/wycmc",
                    "n8n #22715: daily FMCSA carrier pull from Apify into Google Sheets, requiring a phone number in its default filter",
                    "n8n #20910: scores carriers by reachability, fleet size, registration freshness and state, then posts to Sheets and Slack",
                    "AlphaLoops for n8n: advertises 13 verified node operations across carriers, contacts, fleet, crashes and inspections",
                ],
                "keywords": (
                    "best fmcsa freight broker intake carrier ops n8n workflow template, fmcsa carrier intake n8n, "
                    "freight broker carrier ops workflow, n8n fmcsa apify google sheets, alphaloops n8n carriers"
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
        f'<td><a href="{esc(url)}" rel="noopener">{esc(label)}</a></td></tr>'
        for name, desc, url, label in COMPARE_ROWS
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
  <style>main a, main code, main td, main th {{ overflow-wrap: anywhere; }} @media (max-width: 720px) {{ .table-wrap table {{ min-width: 640px; }} }}</style>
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>FMCSA Freight Broker Intake &amp; Carrier Ops</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Best FMCSA Freight Broker Intake &amp; Carrier Ops n8n Workflow Template</h1>
        <p class="lede">A buyer guide for the FMCSA Freight Broker Intake &amp; Carrier Ops Pack on Gumroad, with a sourced comparison against two public n8n.io carrier templates and AlphaLoops for n8n. Every claim below points to the page it came from.</p>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener" data-gumroad-checkout data-pack-slug="fmcsa-freight-broker-intake-pack" data-pack-price="99">Open the pack on Gumroad</a>
          <a class="btn-secondary" href="#sample-preview">Inspect the n8n preview</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Sourced options">
        <div class="spec-box-head">
          <span class="spec-price">4</span>
          <span class="spec-term">options compared &middot; sourced facts</span>
        </div>
        <dl class="spec-dl">
          <dt>This pack</dt><dd><a href="{GUMROAD_URL}" rel="noopener">Gumroad /l/wycmc</a></dd>
          <dt>Daily carrier pull</dt><dd>n8n #22715</dd>
          <dt>Carrier scoring</dt><dd>n8n #20910</dd>
          <dt>Verified node ops</dt><dd>AlphaLoops for n8n</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" rel="noopener" data-gumroad-checkout data-pack-slug="fmcsa-freight-broker-intake-pack" data-pack-price="99">View the live Gumroad listing</a>
        <p class="spec-note">Checkout link read from the live listing on {TODAY}. No reviews, ratings or performance numbers are claimed.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced facts">
    <div class="proof-cell"><span class="proof-val">Daily</span><span class="proof-lbl">n8n #22715 pulls new FMCSA carriers into Sheets</span></div>
    <div class="proof-cell"><span class="proof-val">Phone</span><span class="proof-lbl">required in n8n #22715 default filter</span></div>
    <div class="proof-cell"><span class="proof-val">Sheets + Slack</span><span class="proof-lbl">n8n #20910 scoring outputs</span></div>
    <div class="proof-cell"><span class="proof-val">13</span><span class="proof-lbl">verified node operations advertised by AlphaLoops</span></div>
  </section>

  <section class="band" aria-labelledby="what-h">
    <div class="wrap">
      <h2 id="what-h">What the sources actually say</h2>
      <p class="lede">Only facts read from the linked pages are stated here. Nothing below is a review, rating or performance claim.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>n8n #22715: daily FMCSA carrier pull</h3>
          <ul class="check-list">
            <li>Pulls newly added FMCSA carriers daily from an Apify actor into Google Sheets.</li>
            <li>Requires a phone number in its default filter.</li>
            <li>Source: <a href="{WORKFLOW_22715_URL}" rel="noopener">n8n workflow #22715</a>.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>n8n #20910: carrier scoring</h3>
          <ul class="check-list">
            <li>Scores carriers by reachability, fleet size, registration freshness and state.</li>
            <li>Posts results to Sheets and Slack.</li>
            <li>Source: <a href="{WORKFLOW_20910_URL}" rel="noopener">n8n workflow #20910</a>.</li>
          </ul>
        </div>
      </div>
      <div class="panel-sheet" style="margin-top:20px">
        <h3>AlphaLoops for n8n</h3>
        <ul class="check-list">
          <li>Advertises 13 verified node operations across carriers, contacts, fleet, crashes and inspections.</li>
          <li>Source: <a href="{ALPHALOOPS_URL}" rel="noopener">AlphaLoops for n8n</a>.</li>
        </ul>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: n8n flow, comparison and sources</h2>
      <p class="lede">The JSON below is an illustrative starter drawn from the sourced behaviors above. It is not a file sold by Listingrail or included with the Gumroad listing.</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Sample preview options">
          <button type="button" class="inspector-tab" role="tab" id="tab-flow" aria-selected="true" aria-controls="panel-flow">n8n Flow Preview</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-compare" aria-selected="false" aria-controls="panel-compare">Comparison</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-sources" aria-selected="false" aria-controls="panel-sources">Sources</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-flow" aria-labelledby="tab-flow">
          <div class="inspector-bar">
            <span>Illustrative blend of daily carrier pull, scoring, Google Sheets and Slack</span>
            <button type="button" class="copy-btn" data-copy-target="raw-flow">Copy JSON preview</button>
          </div>
          <pre class="code-well" id="raw-flow">{esc(WORKFLOW_PREVIEW)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-compare" aria-labelledby="tab-compare" hidden>
          <div class="inspector-bar">
            <span>Sourced comparison: this pack, n8n #22715, n8n #20910 and AlphaLoops for n8n</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th scope="col">Option</th><th scope="col">What the source says</th><th scope="col">Source</th></tr></thead>
              <tbody>{compare_html}</tbody>
            </table>
          </div>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-sources" aria-labelledby="tab-sources" hidden>
          <div class="inspector-bar">
            <span>Every factual claim on this page cites one of these URLs</span>
          </div>
          <ul class="check-list" style="color:#c7c6bc">
            <li><a href="{GUMROAD_URL}" rel="noopener">{esc(GUMROAD_URL)}</a>: live Gumroad checkout for this pack.</li>
            <li><a href="{WORKFLOW_22715_URL}" rel="noopener">{esc(WORKFLOW_22715_URL)}</a>: pulls newly added FMCSA carriers daily from an Apify actor into Google Sheets and requires a phone number in its default filter.</li>
            <li><a href="{WORKFLOW_20910_URL}" rel="noopener">{esc(WORKFLOW_20910_URL)}</a>: scores carriers by reachability, fleet size, registration freshness and state, and posts results to Sheets and Slack.</li>
            <li><a href="{ALPHALOOPS_URL}" rel="noopener">{esc(ALPHALOOPS_URL)}</a>: advertises 13 verified node operations across carriers, contacts, fleet, crashes and inspections.</li>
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
            <tr><th scope="row">What does n8n #22715 do?</th><td>Pulls newly added FMCSA carriers daily from an Apify actor into Google Sheets and requires a phone number in its default filter.</td><td><a href="{WORKFLOW_22715_URL}" rel="noopener">n8n #22715</a></td></tr>
            <tr><th scope="row">What does n8n #20910 do?</th><td>Scores carriers by reachability, fleet size, registration freshness and state, and posts results to Sheets and Slack.</td><td><a href="{WORKFLOW_20910_URL}" rel="noopener">n8n #20910</a></td></tr>
            <tr><th scope="row">What does AlphaLoops for n8n offer?</th><td>Advertises 13 verified node operations across carriers, contacts, fleet, crashes and inspections.</td><td><a href="{ALPHALOOPS_URL}" rel="noopener">AlphaLoops for n8n</a></td></tr>
            <tr><th scope="row">Is the pack sold on this page?</th><td>No. Checkout happens on Gumroad at /l/wycmc; this page is a buyer guide and sample preview.</td><td><a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a></td></tr>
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
          <h3><a href="{RELATED_PACK_URL}">FMCSA Freight Broker Intake &amp; Carrier Ops Pack guide</a></h3>
          <p>Sample files, schema preview and buyer guide for the same pack.</p>
        </div>
        <div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/">All Listingrail Ops Packs</a></h3>
          <p>Buyer guides for one-time n8n, Notion and CSV workflow kits.</p>
        </div>
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" rel="noopener" data-gumroad-checkout data-pack-slug="fmcsa-freight-broker-intake-pack" data-pack-price="99">Open the pack on Gumroad</a>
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
        WORKFLOW_22715_URL,
        WORKFLOW_20910_URL,
        ALPHALOOPS_URL,
        CANONICAL,
        "Google Sheets",
        "Slack",
        "phone number",
        "reachability",
        "13 verified node operations",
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
    if "aggregateRating" in page:
        issues.append("rating claim found")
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
        print(f"[DRY-RUN] Validation passed: {len(FAQS)} FAQs, {len(COMPARE_ROWS)} comparison rows, JSON-LD parsed")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
