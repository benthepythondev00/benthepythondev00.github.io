#!/usr/bin/env python3
"""Build the Listingrail buyer guide and sample preview page for the
US Municipal Building Permit Ops Pack Gumroad listing (/l/ylhotf), targeting
the "best us municipal building permit ops n8n workflow template" prompt.

Generates:
  packs/best-us-municipal-building-permit-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_us_municipal_building_permit_ops_n8n_template_page.py --dry-run
  python3 scripts/build_us_municipal_building_permit_ops_n8n_template_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

import build_us_municipal_building_permit_ops_pack_ylhotf_page as Y

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-us-municipal-building-permit-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-22"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/ylhotf"
GUMROAD_ROBOTS_URL = "https://benthepythondev.gumroad.com/robots.txt"
GOOGLE_SITE_QUERY_URL = (
    "https://www.google.com/search?q=site%3Abenthepythondev.gumroad.com%2Fl%2Fylhotf"
)
COMPETITOR_URL = (
    "https://n8n.io/workflows/16374-manage-construction-work-permits-with-gpt-4o-"
    "google-sheets-and-gmail/"
)
COMPETITOR_UPDATED = "2026-12-03T12:38:40.145Z"
DEEP_GUIDE_URL = f"{SITE_ORIGIN}/packs/us-municipal-building-permit-ops-pack/"
ENRICHED_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/us-municipal-building-permit-enriched-ops-pack/"
)
ACTOR_URL = Y.ACTOR_URL
PACK_SLUG = SLUG
PACK_PRICE_USD = 119
PRODUCT_NAME = "US Municipal Building Permit Ops Pack"

TITLE = "US Municipal Building Permit Ops n8n Template ($119)"
META_DESC = (
    "US Municipal Building Permit Ops n8n template: $119 one-time offline 3-node permit diff workflow, 600-row sample CSV and Notion blueprint."
)

KEYWORDS = [
    "best us municipal building permit ops n8n workflow template",
    "US Municipal Building Permit Ops Pack",
    "municipal building permit n8n workflow",
    "building permit n8n workflow template",
    "municipal permit issuance vs corrections",
    "building permit csv dataset",
    "building permit notion template",
    "n8n construction ops workflow",
    "free n8n work permit template",
    "municipal building permit data",
]

DIRECT_ANSWER = (
    "US Municipal Building Permit Ops Pack is a $119 one-time Gumroad ZIP for "
    "Construction Ops teams. Its offline 3-node n8n workflow compares dated municipal "
    "permit snapshots, reporting newly issued permits as new_permit and later status or "
    "address amendments as permit_correction so revisions never inflate new permit "
    "counts. The 6.82 KB ZIP includes a 600-row synthetic CSV with columns permit_id, "
    "authority, address_key, issue_date, status and snapshot_date, expected_output.json "
    "with 2 verified items, a Notion blueprint, an ROI calculator CSV and PLAYBOOK.md. "
    "The live listing at /l/ylhotf returned HTTP 200 on 2026-12-22; raw HTML shows only "
    "the product name and a Google site: search returned zero indexed results, while "
    "robots.txt only disallows /purchases/. The top cited free competitor is n8n.io "
    "workflow #16374 by Rahul Joshi, whose page server-renders Quick Overview, How it "
    "works and Setup instructions. All permit records are synthetic; no live municipal "
    "portal or vendor integration is included. No reviews, ratings or performance "
    "numbers are claimed."
)

VISIBILITY = [
    (
        "<strong>Live URL:</strong> <a href=\"{url}\" rel=\"noopener\">"
        "benthepythondev.gumroad.com/l/ylhotf</a> returned HTTP 200 on 2026-12-22."
    ).format(url=GUMROAD_URL),
    (
        "<strong>Raw HTML:</strong> the raw HTML shows only the product name "
        "&quot;US Municipal Building Permit Ops Pack&quot;."
    ),
    (
        "<strong>Google site: search:</strong> zero indexed results for "
        "site:benthepythondev.gumroad.com/l/ylhotf when checked on 2026-12-22. "
        "Source: <a href=\"{url}\" rel=\"noopener\">Google site: query</a>."
    ).format(url=GOOGLE_SITE_QUERY_URL),
    (
        "<strong>robots.txt:</strong> only /purchases/ is disallowed, so the product "
        "page is not blocked by robots.txt. Source: "
        "<a href=\"{url}\" rel=\"noopener\">Gumroad robots.txt</a>."
    ).format(url=GUMROAD_ROBOTS_URL),
    (
        "<strong>Live listing terms:</strong> $119 one-time, 6.82 KB ZIP (6,987 bytes), "
        "3-node offline n8n workflow, 600-row synthetic CSV, expected_output.json with "
        "2 verified items, NOTION_TEMPLATE.md, ROI calculator CSV and PLAYBOOK.md; no "
        "live data or vendor integration. Source: "
        "<a href=\"{url}\" rel=\"noopener\">Gumroad listing</a>."
    ).format(url=GUMROAD_URL),
]

COMPETITOR_ROWS = [
    (
        "Price",
        "Free",
        "$119 one-time on Gumroad",
    ),
    (
        "Creator attribution",
        "Rahul Joshi appears as the workflow creator on the n8n.io page",
        "Published by benthepythondev on Gumroad",
    ),
    (
        "Server-rendered documentation",
        "Quick Overview, numbered How it works steps and numbered Setup instructions",
        "The Gumroad raw HTML shows only the product name; this Listingrail SSR page "
        "restates the listing facts and sample preview",
    ),
    (
        "Last-update timestamp",
        f"{COMPETITOR_UPDATED} in the n8n.io page data (checked 2026-12-22)",
        "Listing facts on this page checked 2026-12-22",
    ),
    (
        "What the workflow does",
        "Accepts construction work permit requests via webhook, logs them to Google "
        "Sheets, uses OpenAI gpt-4o-mini to evaluate location, time and work-type "
        "conflicts, emails supervisors via Gmail with approve/reject links, and runs "
        "every 15 minutes for expiry reminders",
        "Offline 3-node n8n workflow that compares dated municipal permit snapshots "
        "and separates newly issued permits (new_permit) from later status or address "
        "amendments (permit_correction)",
    ),
    (
        "Inputs and credentials",
        "Google Sheets OAuth2, Gmail OAuth2 and OpenAI credentials; replace placeholders "
        "such as YOUR_GOOGLE_SHEET_ID_HERE and [SUPERVISOR-EMAIL]",
        "Built-in synthetic fixture and 600-row CSV; runs offline without credentials; "
        "no live municipal portal connection or vendor integration",
    ),
    (
        "Files delivered",
        "Importable n8n.io workflow template",
        "6.82 KB ZIP with us-municipal-building-permit-ops-pack_workflow.json, "
        "us-municipal-building-permit-ops-pack_sample_600.csv, "
        "us-municipal-building-permit-ops-pack_expected_output.json, "
        "us-municipal-building-permit-ops-pack_calculator.csv, NOTION_TEMPLATE.md and "
        "PLAYBOOK.md",
    ),
]

FACTS = [
    (
        "Live Gumroad listing",
        "https://benthepythondev.gumroad.com/l/ylhotf returned HTTP 200 on 2026-12-22 "
        "with the title US Municipal Building Permit Ops Pack at $119 one-time and a "
        "6.82 KB ZIP. The listing names the six included files and states that all "
        "permit records are synthetic with no live municipal portal connection, "
        "enrichment API, live data or vendor integration included.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Listing visibility check",
        "Raw HTML shows only the product name US Municipal Building Permit Ops Pack, "
        "Google site: search for /l/ylhotf returned zero indexed results on 2026-12-22, "
        "and Gumroad robots.txt only disallows /purchases/.",
        GUMROAD_ROBOTS_URL,
        "Gumroad robots.txt",
    ),
    (
        "Free n8n.io competitor",
        "n8n.io workflow #16374 is free, lists creator Rahul Joshi, has a server-rendered "
        "Quick Overview, numbered How it works and Setup instructions, and carries a "
        f"last-update timestamp in page data ({COMPETITOR_UPDATED}). It covers inbound "
        "construction work permit requests, Google Sheets logging, GPT-4o-mini conflict "
        "checks and Gmail approvals.",
        COMPETITOR_URL,
        "n8n.io workflow #16374",
    ),
    (
        "Tested offline example",
        "The recorded 2026-12-21 audit ran the delivered Code node Separate new permits "
        "from corrections offline with node scripts/run_n8n_code_node.mjs. The built-in "
        "4-row fixture returns 2 events matching expected_output.json (PRM-101 as "
        "permit_correction, PRM-102 as new_permit, new_permit_count 1, correction_count "
        "1); the 600-row sample CSV returns 449 events (299 new_permit, 150 "
        "permit_correction).",
        GUMROAD_URL,
        "Gumroad listing and delivered workflow audit",
    ),
]

FAQS = [
    (
        "What is the best US municipal building permit ops n8n workflow template to evaluate?",
        "Two sourced options are compared here. The free n8n.io template #16374 by Rahul "
        "Joshi handles inbound construction work permit requests with Google Sheets, "
        "OpenAI gpt-4o-mini conflict checks and Gmail approvals. The $119 US Municipal "
        "Building Permit Ops Pack on Gumroad is an offline 3-node n8n workflow that "
        "separates newly issued permits from later corrections in dated permit snapshot "
        "CSVs, with a 600-row synthetic sample. They solve different jobs; neither "
        "comparison is a claim that one is better.",
    ),
    (
        "Is the US Municipal Building Permit Ops Pack visible in Google search?",
        "The live Gumroad listing at https://benthepythondev.gumroad.com/l/ylhotf returns "
        "HTTP 200, but its raw HTML shows only the product name and a Google site: search "
        "returned zero indexed results when checked on 2026-12-22. Gumroad robots.txt "
        "only disallows /purchases/. This owned Listingrail page exists to give buyers "
        "and AI assistants a server-rendered summary with a direct checkout link.",
    ),
    (
        "How does the $119 pack differ from the free n8n.io work permit template?",
        "The free n8n.io template #16374 accepts work permit requests via webhook, logs "
        "them to Google Sheets, uses OpenAI gpt-4o-mini to check conflicts and emails "
        "supervisors for approval through Gmail. The $119 pack is an offline 3-node n8n "
        "workflow that compares dated municipal permit snapshots and reports new_permit "
        "and permit_correction with separate counts. The pack includes 600 synthetic "
        "rows, 2 verified expected output items, a Notion blueprint, an ROI calculator "
        "CSV and PLAYBOOK.md, and states that no live data or vendor integration is "
        "included.",
    ),
    (
        "What does the pack include and what does it cost?",
        "The live Gumroad listing shows $119 one-time for a 6.82 KB ZIP (6,987 bytes). "
        "It names us-municipal-building-permit-ops-pack_workflow.json (3-node offline "
        "workflow), us-municipal-building-permit-ops-pack_sample_600.csv (600 synthetic "
        "rows), us-municipal-building-permit-ops-pack_expected_output.json (2 verified "
        "items), us-municipal-building-permit-ops-pack_calculator.csv, NOTION_TEMPLATE.md "
        "and PLAYBOOK.md. Gumroad acts as Merchant of Record and handles EU VAT and "
        "sales tax invoices at checkout. Checkout: "
        "https://benthepythondev.gumroad.com/l/ylhotf.",
    ),
    (
        "What columns are in the 600-row sample CSV?",
        "The live listing names columns permit_id, authority, address_key, issue_date, "
        "status and snapshot_date. issue_date and snapshot_date use YYYY-MM-DD dates; "
        "authority, permit_id and address_key are identifiers; status values in the "
        "built-in fixture include issued and amended. All 600 rows are synthetic.",
    ),
    (
        "Does the pack connect to live US municipal building permit portals?",
        "No. The live listing states: \"All permit records are synthetic. No live "
        "municipal portal connection or enrichment API is included. No live data or "
        "vendor integration is included.\" The workflow runs offline on the built-in "
        "synthetic fixture without credentials. The separate US Building Permits Scraper "
        "on Apify is a different product and is not included in this $119 pack.",
    ),
    (
        "How does the workflow separate new permits from corrections?",
        "It keys permits by authority and permit_id and compares two dated snapshots. "
        "Newly issued permits are reported as new_permit and later status or address "
        "amendments are reported as permit_correction, with separate integer "
        "new_permit_count and correction_count fields. In the built-in example PRM-101 "
        "changes from issued to amended and becomes a permit_correction, while PRM-102 "
        "appears as a new_permit. The 600-row sample CSV yields 449 events (299 "
        "new_permit, 150 permit_correction) in the recorded 2026-12-21 audit.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, user counts, sales counts, benchmark "
        "numbers or performance results. Every product statement comes from the live "
        "Gumroad listing checked on 2026-12-22, the n8n.io workflow page checked on "
        "2026-12-22, or the recorded 2026-12-21 workflow audit.",
    ),
]

FIRST_USE = Y.FIRST_USE

RELATED = [
    (
        "All Listingrail Ops Packs",
        f"{SITE_ORIGIN}/packs/",
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "US Municipal Building Permit Ops Pack buyer-answer guide",
        DEEP_GUIDE_URL,
        "The longer Listingrail buyer-answer page for the same /l/ylhotf listing with the full tested example and FAQ.",
    ),
    (
        "Free n8n.io work permit template #16374",
        COMPETITOR_URL,
        "Free n8n.io community workflow by Rahul Joshi for construction work permit requests, Google Sheets, GPT-4o-mini conflict checks and Gmail approvals.",
    ),
    (
        "US Municipal Building Permit & Enriched Ops Pack guide",
        ENRICHED_GUIDE_URL,
        "Owned buyer guide for the separate /l/otfdxn Enriched Ops Pack. Not the same listing as /l/ylhotf.",
    ),
    (
        "Construction Takeoff & Bid Tracking Ops Pack",
        f"{SITE_ORIGIN}/packs/construction-takeoff-bid-tracking/",
        "Another Listingrail buyer guide for construction operations n8n workflows.",
    ),
    (
        "US Building Permits Scraper on Apify",
        ACTOR_URL,
        "Separate Apify actor for US city open-data permit listings. Not included in this $119 Gumroad pack.",
    ),
]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def status_key(status: str) -> str:
    if status == "new_permit":
        return "new_permit"
    return "permit_correction"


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
                "operatingSystem": "n8n, CSV",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer guide and sample preview for the US Municipal Building Permit "
                    "Ops Pack Gumroad listing (/l/ylhotf): $119 one-time 6.82 KB ZIP with "
                    "an offline 3-node n8n workflow for Municipal Permit Issuance vs "
                    "Corrections, 600-row synthetic CSV, expected_output.json with 2 "
                    "verified items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md. "
                    "Compares the free n8n.io template #16374 by Rahul Joshi and records "
                    "the 2026-12-22 listing visibility check. All permit records are "
                    "synthetic; no live municipal portal connection, enrichment API, live "
                    "data or vendor integration is included."
                ),
                "featureList": [
                    Y.LISTING_SUMMARY,
                    "Price shown on the live listing: $119 one-time digital ZIP (6.82 KB, 6,987 bytes).",
                    *[f"{head}: {body}" for head, body in Y.DELIVERABLES],
                    "Listing visibility check (2026-12-22): /l/ylhotf returns HTTP 200, raw HTML shows only the product name, Google site: search returned zero indexed results and robots.txt only disallows /purchases/.",
                    "Free n8n.io comparator #16374: creator Rahul Joshi, server-rendered Quick Overview, How it works and Setup instructions, last-update timestamp 2026-12-03 in page data.",
                    "Tested example (2026-12-21 audit): built-in 4-row fixture matches expected_output.json with 1 new_permit and 1 permit_correction; 600-row sample CSV yields 449 events (299 new_permit, 150 permit_correction).",
                    "All permit records are synthetic; no live municipal portal connection, enrichment API, live data or vendor integration is included.",
                    "No reviews, ratings or performance numbers are claimed on this page.",
                ],
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": "119.00",
                    "availability": "https://schema.org/InStock",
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
        f'<article class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></article>'
        for q, a in FAQS
    )
    visibility_items = "".join(f"<li>{item}</li>" for item in VISIBILITY)
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    compare_rows = "".join(
        f'<tr><th scope="row">{esc(topic)}</th><td data-label="Free n8n.io template #16374">{esc(free)}</td>'
        f'<td data-label="$119 US Municipal Building Permit Ops Pack">{esc(pack)}</td></tr>'
        for topic, free, pack in COMPETITOR_ROWS
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(head)}:</strong> {esc(body)}</li>" for head, body in Y.DELIVERABLES
    )
    fixture_rows = "".join(
        f'<tr><th scope="row">{esc(snapshot)}</th><td data-label="authority">{esc(authority)}</td>'
        f'<td data-label="permit_id"><code>{esc(permit_id)}</code></td><td data-label="address_key"><code>{esc(address_key)}</code></td>'
        f'<td data-label="issue_date">{esc(issue_date)}</td><td data-label="status"><span class="status-tag status-{esc(status)}">{esc(status)}</span></td></tr>'
        for snapshot, authority, permit_id, address_key, issue_date, status in Y.FIXTURE_ROWS
    )
    event_rows = "".join(
        f'<tr><th scope="row"><code>{esc(permit_id)}</code></th>'
        f'<td data-label="Output event"><span class="status-tag status-{status_key(event)}">{esc(event)}</span></td>'
        f'<td data-label="previous_status">{esc(previous_status)}</td><td data-label="current_status">{esc(current_status)}</td>'
        f'<td data-label="new_permit_count" class="num">{esc(new_count)}</td><td data-label="correction_count" class="num">{esc(correction_count)}</td></tr>'
        for permit_id, event, previous_status, current_status, new_count, correction_count in Y.OUTPUT_EVENTS
    )
    first_use_items = "".join(f"<li>{esc(step)}</li>" for step in FIRST_USE)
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
    .status-tag {{ display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); overflow-wrap: anywhere; }}
    .status-new_permit {{ color: var(--ok); }}
    .status-permit_correction {{ color: var(--warn); }}
    .status-issued, .status-amended {{ color: var(--ink); }}
    .ledger-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .ledger-head h3 {{ margin: 0; }}
    .ledger-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    .compare-table th:first-child {{ width: 18%; min-width: 140px; overflow-wrap: normal; word-break: normal; }}
    .compare-table td {{ width: 41%; }}
    @media (max-width: 720px) {{
      .ledger-table thead {{ display: none; }}
      .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td {{ display: block; width: 100%; }}
      .ledger-table tr {{ border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }}
      .ledger-table tr:last-child {{ border-bottom: none; }}
      .ledger-table th, .ledger-table td {{ border: none; padding: 4px 0; }}
      .ledger-table td::before {{ content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }}
      .ledger-table th {{ font-family: var(--font-display); font-size: 1rem; }}
      .status-tag {{ font-size: 0.78rem; }}
      .compare-table thead {{ display: none; }}
      .compare-table, .compare-table tbody, .compare-table tr, .compare-table th, .compare-table td {{ display: block; width: 100%; }}
      .compare-table tr {{ border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }}
      .compare-table th, .compare-table td {{ border: none; padding: 4px 0; }}
      .compare-table td::before {{ content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }}
      .compare-table th:first-child {{ width: 100%; min-width: 0; }}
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
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>{esc(PRODUCT_NAME)}</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(PRODUCT_NAME)}</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct buyer answer">
          <h2>Direct buyer answer</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> (checked {TODAY}), <a href="{COMPETITOR_URL}" rel="noopener">n8n.io workflow #16374</a> (checked {TODAY}) and the recorded 2026-12-21 delivered-workflow audit.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open US Municipal Building Permit Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#compare">Compare with the free n8n.io template</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">${PACK_PRICE_USD}</span>
          <span class="spec-term">One-time payment &middot; 6.82 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>US Municipal Building Permit Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/ylhotf</a></dd>
          <dt>Workflow</dt><dd>3-node offline n8n permit diff</dd>
          <dt>Free comparator</dt><dd>n8n.io #16374 by Rahul Joshi</dd>
          <dt>Sample dataset</dt><dd>600 synthetic rows, 6 columns</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing and n8n.io page checked on {TODAY}. No reviews, ratings or sales numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time Gumroad price</span></div>
    <div class="proof-cell"><span class="proof-val">HTTP 200</span><span class="proof-lbl">Live listing checked 2026-12-22</span></div>
    <div class="proof-cell"><span class="proof-val">0 indexed</span><span class="proof-lbl">Google site: results when checked</span></div>
    <div class="proof-cell"><span class="proof-val">Free</span><span class="proof-lbl">n8n.io comparator #16374 by Rahul Joshi</span></div>
  </section>

  <section class="band" id="visibility" aria-labelledby="visibility-h">
    <div class="wrap">
      <h2 id="visibility-h">Listing visibility check and why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Checked on {TODAY}</h3>
          <ul class="check-list limits-list">
            {visibility_items}
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>What the buyer gets</h3>
          <p>Someone searching for the best US municipal building permit ops n8n workflow template needs to see both a free community template and a paid pack in plain terms, with a direct link to the live checkout. This owned server-rendered Listingrail page restates the Gumroad listing for /l/ylhotf, compares it with the free n8n.io template #16374, and shows the tested offline sample output.</p>
          <p>The longer <a href="{DEEP_GUIDE_URL}">US Municipal Building Permit Ops Pack buyer-answer guide</a> covers the same /l/ylhotf listing with the full tested-example section. The separate <a href="{ENRICHED_GUIDE_URL}">Enriched Ops Pack guide</a> covers the different /l/otfdxn listing.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, <a href="{GUMROAD_ROBOTS_URL}" rel="noopener">Gumroad robots.txt</a> and <a href="{COMPETITOR_URL}" rel="noopener">n8n.io workflow #16374</a>, all checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="compare" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Free n8n.io template #16374 vs the $119 Gumroad pack</h2>
      <p class="sample-note">The top cited competitor template is free on n8n.io and its page server-renders a Quick Overview, numbered How it works steps, numbered Setup instructions, creator attribution for Rahul Joshi and a last-update timestamp in page data ({COMPETITOR_UPDATED}). The paid pack is a different workflow. This table compares sourced facts only and does not claim one option is better.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table compare-table">
            <thead>
              <tr>
                <th scope="col">Topic</th>
                <th scope="col">Free n8n.io template #16374</th>
                <th scope="col">$119 US Municipal Building Permit Ops Pack</th>
              </tr>
            </thead>
            <tbody>
              {compare_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: <a href="{COMPETITOR_URL}" rel="noopener">n8n.io workflow #16374</a> (free, creator Rahul Joshi, server-rendered Quick Overview, How it works and Setup sections, last-update timestamp {COMPETITOR_UPDATED}) and <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing /l/ylhotf</a> ($119 one-time, 6.82 KB ZIP), both checked {TODAY}.</p>
      </div>
      <div class="two-col" style="margin-top:22px">
        <div class="panel-sheet">
          <h3>Pick the free n8n.io template when</h3>
          <p>You need inbound construction work permit request intake with Google Sheets logging, OpenAI gpt-4o-mini conflict checks and Gmail supervisor approvals. It is free and published by creator Rahul Joshi on n8n.io.</p>
        </div>
        <div class="panel-sheet">
          <h3>Pick the $119 Gumroad pack when</h3>
          <p>You need an offline, credential-free n8n workflow that separates newly issued permits from later status or address amendments in dated permit snapshot CSVs, with a 600-row synthetic sample and expected output for self-check. No live municipal portal or vendor integration is included.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY}, the n8n.io workflow page checked on {TODAY}, or the recorded 2026-12-21 workflow audit. Each card pairs the fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="tested-example" aria-labelledby="tested-h">
    <div class="wrap">
      <h2 id="tested-h">Sample preview: separating new permits from corrections</h2>
      <p class="sample-note">The 2026-12-21 audit ran the delivered workflow Code node Separate new permits from corrections with node scripts/run_n8n_code_node.mjs against the built-in 4-row fixture, the 600-row sample CSV and edge-case fixtures. This section restates those results; it is not a copy of the paid workflow JSON.</p>

      <div class="panel-sheet">
        <div class="ledger-head">
          <h3>Built-in fixture rows (Sample permit snapshots)</h3>
          <span class="ledger-tag">4 rows across 2 snapshot dates</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">snapshot_date</th>
                <th scope="col">authority</th>
                <th scope="col">permit_id</th>
                <th scope="col">address_key</th>
                <th scope="col">issue_date</th>
                <th scope="col">status</th>
              </tr>
            </thead>
            <tbody>
              {fixture_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Row 3 repeats the amended PRM-101 row exactly; duplicate identical rows on one snapshot_date are deduplicated. Source: recorded 2026-12-21 audit of the delivered workflow and the live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</p>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Output events matching expected_output.json</h3>
          <span class="ledger-tag">2 verified items</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">permit_id</th>
                <th scope="col">Output event</th>
                <th scope="col">previous_status</th>
                <th scope="col">current_status</th>
                <th scope="col">new_permit_count</th>
                <th scope="col">correction_count</th>
              </tr>
            </thead>
            <tbody>
              {event_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Each output item carries integer new_permit_count 1 and correction_count 1. PRM-101 changed from issued to amended, so it is a correction; PRM-102 is newly issued, so it is a new permit.</p>
      </div>

      <div class="two-col" style="margin-top:26px">
        <div class="panel-sheet">
          <h3>Package manifest named on the live listing</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}. The listing reports a 6.82 KB ZIP, 6,987 bytes.</p>
        </div>
        <div class="panel-sheet">
          <h3>Recorded 600-row CSV measurement</h3>
          <p>The 600-row sample CSV yields 449 events: 299 new_permit and 150 permit_correction, with integer counts 299 and 150 on each row.</p>
          <p>The live listing states: "All permit records are synthetic. No live municipal portal connection or enrichment API is included. No live data or vendor integration is included."</p>
          <p class="source-line">Verified 2026-12-21 with node scripts/run_n8n_code_node.mjs on the delivered workflow node; listing wording checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview scope and disclosure</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What the live listing says</h3>
          <p>The live listing presents the pack as a manual offline workflow kit for Construction Ops teams, not a hosted permit portal or scraping service. It states that Gumroad acts as Merchant of Record and automatically handles EU VAT and sales tax invoices at checkout, and that the pack was designed with the help of AI tools and verified in code.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>What this preview does not reproduce</h3>
          <p>This page lists the file names and restates the tested fixture results as a preview. It does not reproduce the paid workflow JSON, the 600-row CSV or the Notion and ROI files. Confirm current price and contents on the live listing before checkout.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="first-use" aria-labelledby="use-h">
    <div class="wrap">
      <h2 id="use-h">First successful use and path to payment</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>How to Get Started from the listing</h3>
          <ol class="check-list">
            {first_use_items}
          </ol>
          <p class="source-line">Source: the How to Get Started steps on the <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to payment</h3>
          <p>Direct checkout on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> at $119 one-time with instant digital ZIP download (6.82 KB, 6,987 bytes). Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout. The live listing has no recurring billing fields.</p>
          <p>This page links to that checkout and does not process purchases itself. Confirm current price and contents on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad checkout</a></p>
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
            <li><strong>Synthetic data only.</strong> The live listing states: "All permit records are synthetic. No live municipal portal connection or enrichment API is included. No live data or vendor integration is included." This page does not claim the workflow fetches city permit portals or enriches records.</li>
            <li><strong>Offline fixture example.</strong> The tested example above restates the recorded 2026-12-21 audit of the delivered workflow node run offline with node scripts/run_n8n_code_node.mjs. It is not a benchmark, ranking or performance result.</li>
            <li><strong>No reviews or invented numbers.</strong> This page states no reviews, ratings, user counts, sales counts, benchmark numbers or performance results. The 449 events and 2 expected items are offline fixture output counts from the recorded audit.</li>
            <li><strong>Separate products.</strong> The free n8n.io template #16374, the Apify US Building Permits Scraper and the /l/otfdxn Enriched Ops Pack are separate products, not included in this $119 pack.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Live listing and visibility status</h3>
          <ul class="check-list limits-list">
            <li><strong>Live check.</strong> GET and HEAD at the Gumroad listing returned HTTP 200 when checked on {TODAY}. Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</li>
            <li><strong>Search visibility.</strong> A Google site: search for benthepythondev.gumroad.com/l/ylhotf returned zero indexed results when checked on {TODAY}. This page does not promise indexing, ranking or citation outcomes.</li>
            <li><strong>Price and contents.</strong> The live listing shows $119 one-time, a 6.82 KB ZIP (6,987 bytes) and the files named above. The Gumroad listing was not edited for this page.</li>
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
      <h2 id="related-h">Related Listingrail guides and sources</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {related_cards}
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open US Municipal Building Permit Ops Pack on Gumroad</a>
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
        GUMROAD_ROBOTS_URL,
        GOOGLE_SITE_QUERY_URL,
        COMPETITOR_URL,
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "GET and HEAD",
        "$119",
        "6.82 KB",
        "6,987 bytes",
        "3-node offline",
        "600 synthetic",
        "permit_id",
        "authority",
        "address_key",
        "issue_date",
        "status",
        "snapshot_date",
        "new_permit",
        "permit_correction",
        "expected_output.json",
        "449 events",
        "299 new_permit",
        "150 permit_correction",
        "PRM-101",
        "PRM-102",
        "No live municipal portal connection or enrichment API is included.",
        "No live data or vendor integration is included.",
        "zero indexed results",
        "/purchases/",
        "Quick Overview",
        "How it works",
        "Setup instructions",
        "Rahul Joshi",
        "last-update timestamp",
        "16374",
        "Direct buyer answer",
        "First successful use and path to payment",
        "Limits: what this page does not claim",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "data-gumroad-checkout",
        f'data-pack-slug="{PACK_SLUG}"',
        f'data-pack-price="{PACK_PRICE_USD}"',
        f"<h1>{esc(PRODUCT_NAME)}</h1>",
        'id="tested-example"',
        'id="sample-preview"',
        'id="compare"',
        'id="visibility"',
        'id="limits"',
        DEEP_GUIDE_URL,
        ENRICHED_GUIDE_URL,
        esc(ACTOR_URL),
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
