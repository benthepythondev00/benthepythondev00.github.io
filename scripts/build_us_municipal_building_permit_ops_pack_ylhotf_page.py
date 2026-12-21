#!/usr/bin/env python3
"""Build the Listingrail buyer-answer page for the US Municipal Building Permit Ops Pack
Gumroad listing (/l/ylhotf).

Generates:
  packs/us-municipal-building-permit-ops-pack/index.html

Usage:
  python3 scripts/build_us_municipal_building_permit_ops_pack_ylhotf_page.py --dry-run
  python3 scripts/build_us_municipal_building_permit_ops_pack_ylhotf_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "us-municipal-building-permit-ops-pack"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-21"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/ylhotf"
ENRICHED_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/best-us-municipal-building-permit-ops-n8n-workflow-template/"
)
ACTOR_URL = (
    "https://apify.com/benthepythondev/us-municipal-building-permits-scraper"
    "?utm_source=listingrail&utm_medium=packs_us_municipal_building_permit_ylhotf"
)
PACK_SLUG = "us-municipal-building-permit-ops-pack"
PACK_PRICE_USD = 119
PRODUCT_NAME = "US Municipal Building Permit Ops Pack"

TITLE = "US Municipal Building Permit Ops Pack ($119 n8n Workflow)"
META_DESC = (
    "US Municipal Building Permit Ops Pack ($119): 3-node offline n8n permit diff, "
    "600 synthetic rows, 2 verified outputs, Notion blueprint and ROI CSV."
)

KEYWORDS = [
    "US Municipal Building Permit Ops Pack",
    "municipal building permit ops pack",
    "municipal building permit n8n workflow",
    "building permit n8n workflow",
    "municipal permit issuance vs corrections",
    "municipal building permit data",
    "building permit csv dataset",
    "building permit notion template",
    "construction permit data automation",
    "municipal permit tracker",
    "building permit tracker spreadsheet",
    "n8n construction ops workflow",
]

LISTING_SUMMARY = (
    "Offline n8n municipal permit diff for Construction Ops teams: separates newly "
    "issued permits from later status or address amendments so revisions never inflate "
    "new permit counts. Includes a 3-node importable workflow, 600 synthetic rows, 2 "
    "expected output items, Notion blueprint and ROI calculator."
)

DIRECT_ANSWER = (
    "US Municipal Building Permit Ops Pack is a $119 one-time ZIP on Gumroad for "
    "Construction Ops teams: an offline 3-node n8n workflow that compares dated "
    "municipal permit snapshots. It keys permits by authority and permit_id, reports "
    "newly issued permits as new_permit, and reports later status or address amendments "
    "as permit_correction, so revisions never inflate new permit counts. The 6.82 KB ZIP "
    "includes the importable workflow, a 600-row synthetic CSV with columns permit_id, "
    "authority, address_key, issue_date, status and snapshot_date, expected_output.json "
    "with 2 verified items, a Notion blueprint with Newly Issued Permits, Permit "
    "Corrections and Authority Summary views, an ROI calculator CSV and PLAYBOOK.md. In "
    "the built-in example PRM-101 changes from issued to amended and becomes a "
    "permit_correction, while PRM-102 appears as a new_permit. All permit records are "
    "synthetic; no live municipal portal connection, enrichment API, live data or vendor "
    "integration is included. Checked 2026-12-21 against the live listing; no reviews, "
    "ratings or performance numbers are claimed."
)

DELIVERABLES = [
    (
        "Importable n8n workflow",
        "us-municipal-building-permit-ops-pack_workflow.json: 3-node offline workflow "
        "implementing Municipal Permit Issuance vs Corrections.",
    ),
    (
        "Structured sample dataset",
        "us-municipal-building-permit-ops-pack_sample_600.csv: 600 synthetic "
        "observations across columns permit_id, authority, address_key, issue_date, "
        "status and snapshot_date.",
    ),
    (
        "Expected sample output",
        "us-municipal-building-permit-ops-pack_expected_output.json: 2 verified output "
        "items for offline self-check.",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: pre-structured views for Newly Issued Permits, Permit "
        "Corrections and Authority Summary.",
    ),
    (
        "ROI spreadsheet calculator",
        "us-municipal-building-permit-ops-pack_calculator.csv: editable capacity and "
        "monthly savings model for your ops team.",
    ),
    (
        "Quickstart setup playbook",
        "PLAYBOOK.md: domain rules, exception handling and instructions for your own export.",
    ),
]

FIXTURE_ROWS = [
    ("2026-12-18", "Austin-TX", "PRM-101", "ADDR-10", "2026-12-10", "issued"),
    ("2026-12-19", "Austin-TX", "PRM-101", "ADDR-10", "2026-12-10", "amended"),
    ("2026-12-19", "Austin-TX", "PRM-101", "ADDR-10", "2026-12-10", "amended"),
    ("2026-12-19", "Austin-TX", "PRM-102", "ADDR-11", "2026-12-19", "issued"),
]

OUTPUT_EVENTS = [
    ("PRM-101", "permit_correction", "issued", "amended", "1", "1"),
    ("PRM-102", "new_permit", "null", "issued", "1", "1"),
]

EDGE_CASES = [
    (
        "Flat repeat (same status, address_key and issue_date in both snapshots)",
        "Returns [] with 0 events.",
    ),
    (
        "Conflicting revision for one (authority, permit_id) on one snapshot_date",
        "Throws \"Conflicting permit revision\".",
    ),
    (
        "Fewer than two snapshot dates",
        "Throws \"Need at least two permit snapshots\".",
    ),
    (
        "Duplicate identical rows on one snapshot_date",
        "Deduplicated; the built-in fixture has two identical amended rows and still "
        "yields 2 events.",
    ),
    (
        "600-row sample CSV",
        "Yields 449 events: 299 new_permit and 150 permit_correction, with integer "
        "counts 299 and 150 on each row.",
    ),
]

FACTS = [
    (
        "Live Gumroad listing",
        "The live Gumroad listing at https://benthepythondev.gumroad.com/l/ylhotf is US "
        "Municipal Building Permit Ops Pack, priced at $119 one-time. Live check on "
        "2026-12-21: GET and HEAD returned HTTP 200. The raw HTML includes the product "
        "title, description, What's Included and How to Get Started sections, and Product "
        "JSON-LD with price 119.0 USD and url https://benthepythondev.gumroad.com/l/ylhotf. "
        f"{LISTING_SUMMARY}",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Included files",
        "The live listing names six files in the 6.82 KB ZIP (6,987 bytes in the listing "
        "product data): us-municipal-building-permit-ops-pack_workflow.json, "
        "us-municipal-building-permit-ops-pack_sample_600.csv, "
        "us-municipal-building-permit-ops-pack_expected_output.json, "
        "us-municipal-building-permit-ops-pack_calculator.csv, NOTION_TEMPLATE.md and "
        "PLAYBOOK.md.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Offline scope",
        "The live listing says to import the workflow into n8n and run the built-in "
        "synthetic example offline without credentials. It states: \"All permit records "
        "are synthetic. No live municipal portal connection or enrichment API is "
        "included. No live data or vendor integration is included.\"",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Tested example",
        "The 2026-12-21 audit ran the delivered workflow node Separate new permits from "
        "corrections with node scripts/run_n8n_code_node.mjs. The built-in 4-row fixture "
        "produces 2 events matching expected_output.json: PRM-101 as permit_correction "
        "and PRM-102 as new_permit, with new_permit_count 1 and correction_count 1. The "
        "600-row sample CSV produces 449 events: 299 new_permit and 150 permit_correction.",
        GUMROAD_URL,
        "Gumroad listing and delivered workflow audit",
    ),
    (
        "Separate listings",
        "The existing Listingrail buyer guide at "
        "/packs/best-us-municipal-building-permit-ops-n8n-workflow-template/ covers the "
        "separate US Municipal Building Permit & Enriched Ops Pack at /l/otfdxn. This "
        "page covers the US Municipal Building Permit Ops Pack at /l/ylhotf; the two "
        "listings have different titles, file prefixes and listed contents.",
        ENRICHED_GUIDE_URL,
        "Listingrail guide",
    ),
]

FIRST_USE = [
    "Download and unzip the instant digital bundle archive right after checkout.",
    "Import us-municipal-building-permit-ops-pack_workflow.json into n8n and run the "
    "built-in synthetic example offline without credentials.",
    "Compare the output to us-municipal-building-permit-ops-pack_expected_output.json, "
    "then load us-municipal-building-permit-ops-pack_sample_600.csv or your own mapped CSV.",
]

LIMITS_SCOPE = [
    (
        "<strong>Synthetic data only.</strong> The live listing states: \"All permit "
        "records are synthetic. No live municipal portal connection or enrichment API is "
        "included. No live data or vendor integration is included.\" This page does not "
        "claim the workflow fetches city permit portals or enriches records."
    ),
    (
        "<strong>Offline fixture example.</strong> The tested example above is the "
        "2026-12-21 audit record of the delivered workflow node run offline with node "
        "scripts/run_n8n_code_node.mjs. It is not a benchmark, ranking or performance "
        "result."
    ),
    (
        "<strong>No reviews or numbers.</strong> This page states no reviews, ratings, "
        "user counts, benchmark numbers or performance results. Every pack statement "
        "restates the live Gumroad listing checked on 2026-12-21."
    ),
    (
        "<strong>Separate products.</strong> The Apify US Building Permits Scraper and "
        "the /l/otfdxn Enriched Ops Pack guide are separate products, not included in "
        "this $119 pack."
    ),
]

LIMITS_LISTING = [
    (
        "<strong>Live check.</strong> GET and HEAD at the Gumroad listing returned HTTP "
        "200 when checked on 2026-12-21. Source: "
        f'<a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.'
    ),
    (
        "<strong>Price and contents.</strong> The live listing shows $119 one-time, a "
        "6.82 KB ZIP (6,987 bytes) and the files named above. Confirm current price and "
        "contents on the live listing before checkout; the Gumroad listing was not "
        "edited for this page."
    ),
    (
        "<strong>No unstated claims.</strong> This page does not claim sales, user "
        "counts, reviews, ratings, performance or outcomes for the pack. No third-party "
        "editorial source was found in the recorded audit; links here are owned "
        "Listingrail pages and the live Gumroad listing."
    ),
]

FAQS = [
    (
        "What is the US Municipal Building Permit Ops Pack?",
        "The live listing at https://benthepythondev.gumroad.com/l/ylhotf is a $119 "
        "one-time ZIP for Construction Ops teams: an offline 3-node n8n workflow "
        "implementing Municipal Permit Issuance vs Corrections, a 600-row synthetic "
        "dataset, expected sample output with 2 verified items, a Notion workspace "
        "blueprint, an ROI spreadsheet calculator and PLAYBOOK.md. Checked 2026-12-21 on "
        "the live listing.",
    ),
    (
        "Does the workflow connect to live US municipal building permit data or city portals?",
        "No. The live listing states: \"All permit records are synthetic. No live "
        "municipal portal connection or enrichment API is included. No live data or "
        "vendor integration is included.\" The workflow runs offline on the built-in "
        "synthetic example without credentials. The separate US Building Permits Scraper "
        "on Apify is a different product and is not included in this $119 pack.",
    ),
    (
        "How does the workflow separate new permits from corrections?",
        "It keys permits by authority and permit_id and compares two dated snapshots. "
        "Newly issued permits are reported as new_permit, and later status or address "
        "amendments are reported as permit_correction, with separate integer "
        "new_permit_count and correction_count fields so revisions never inflate new "
        "permit counts. In the built-in example PRM-101 changes from issued to amended "
        "and becomes a permit_correction, while PRM-102 appears as a new_permit. Source: "
        "live listing checked 2026-12-21 and the 2026-12-21 audit test.",
    ),
    (
        "What is the tested example and what did the test find?",
        "The built-in Sample permit snapshots fixture has 4 rows across snapshot dates "
        "2026-12-18 and 2026-12-19 for Austin-TX permits PRM-101 and PRM-102. The audit "
        "ran the delivered Code node Separate new permits from corrections with node "
        "scripts/run_n8n_code_node.mjs: the 2 output events match "
        "us-municipal-building-permit-ops-pack_expected_output.json exactly (1 "
        "new_permit, 1 permit_correction, new_permit_count 1, correction_count 1); the "
        "600-row sample CSV yields 449 events (299 new_permit, 150 permit_correction); "
        "a flat repeat returns []; a conflicting revision throws \"Conflicting permit "
        "revision\"; fewer than two snapshot dates throws \"Need at least two permit "
        "snapshots\"; and duplicate identical rows are deduplicated. Source: 2026-12-21 "
        "product audit of the delivered workflow.",
    ),
    (
        "What are the columns of the 600-row sample CSV?",
        "The live listing names columns permit_id, authority, address_key, issue_date, "
        "status and snapshot_date, with 600 synthetic observations. issue_date and "
        "snapshot_date use YYYY-MM-DD dates; authority, permit_id and address_key are "
        "identifiers; status values in the tested fixture include issued and amended.",
    ),
    (
        "What files are inside the 6.82 KB ZIP?",
        "The live listing names us-municipal-building-permit-ops-pack_workflow.json "
        "(3-node offline workflow), us-municipal-building-permit-ops-pack_sample_600.csv "
        "(600 synthetic rows), us-municipal-building-permit-ops-pack_expected_output.json "
        "(2 verified items), us-municipal-building-permit-ops-pack_calculator.csv (ROI "
        "calculator), NOTION_TEMPLATE.md (Newly Issued Permits, Permit Corrections, "
        "Authority Summary views) and PLAYBOOK.md (domain rules, exception handling and "
        "instructions for your own export). The listing reports a 6.82 KB ZIP, 6,987 bytes.",
    ),
    (
        "How much does the US Municipal Building Permit Ops Pack cost and where do I buy it?",
        "The live listing shows $119 one-time at "
        "https://benthepythondev.gumroad.com/l/ylhotf with instant digital ZIP delivery. "
        "Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at "
        "checkout. Open that Gumroad listing directly to confirm current details and "
        "complete checkout; this Listingrail page links to checkout and does not process "
        "purchases itself. Checked 2026-12-21.",
    ),
    (
        "Is this the same as the US Municipal Building Permit & Enriched Ops Pack guide on Listingrail?",
        "No. The existing guide at "
        "https://listingrail.com/packs/best-us-municipal-building-permit-ops-n8n-workflow-template/ "
        "covers the separate US Municipal Building Permit & Enriched Ops Pack at /l/otfdxn "
        "($119, 7.61 KB ZIP, generic Grants & Funding listing wording and generic CSV "
        "columns). This page covers the US Municipal Building Permit Ops Pack at /l/ylhotf "
        "($119, 6.82 KB ZIP, permit issuance vs corrections workflow and permit CSV columns).",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, user counts, benchmark numbers or "
        "performance results. Every pack statement restates the live Gumroad listing "
        "checked on 2026-12-21 or the recorded 2026-12-21 workflow audit.",
    ),
]

RELATED = [
    (
        "All Listingrail Ops Packs",
        f"{SITE_ORIGIN}/packs/",
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "US Municipal Building Permit & Enriched Ops Pack Guide",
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
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, CSV",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer-answer page for the US Municipal Building Permit Ops Pack "
                    "Gumroad listing: $119 one-time, 6.82 KB ZIP with an offline 3-node "
                    "n8n workflow implementing Municipal Permit Issuance vs Corrections, "
                    "600-row synthetic CSV, expected_output.json with 2 verified items, "
                    "Notion blueprint, ROI calculator CSV and PLAYBOOK.md. All permit "
                    "records are synthetic; no live municipal portal connection, "
                    "enrichment API, live data or vendor integration is included."
                ),
                "featureList": [
                    LISTING_SUMMARY,
                    "Price shown on the live listing: $119 one-time digital ZIP (6.82 KB, 6,987 bytes).",
                    *[f"{head}: {body}" for head, body in DELIVERABLES],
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
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(head)}:</strong> {esc(body)}</li>" for head, body in DELIVERABLES
    )
    fixture_rows = "".join(
        f'<tr><th scope="row">{esc(snapshot)}</th><td data-label="authority">{esc(authority)}</td>'
        f'<td data-label="permit_id"><code>{esc(permit_id)}</code></td><td data-label="address_key"><code>{esc(address_key)}</code></td>'
        f'<td data-label="issue_date">{esc(issue_date)}</td><td data-label="status"><span class="status-tag status-{esc(status)}">{esc(status)}</span></td></tr>'
        for snapshot, authority, permit_id, address_key, issue_date, status in FIXTURE_ROWS
    )
    event_rows = "".join(
        f'<tr><th scope="row"><code>{esc(permit_id)}</code></th>'
        f'<td data-label="Output event"><span class="status-tag status-{status_key(event)}">{esc(event)}</span></td>'
        f'<td data-label="previous_status">{esc(previous_status)}</td><td data-label="current_status">{esc(current_status)}</td>'
        f'<td data-label="new_permit_count" class="num">{esc(new_count)}</td><td data-label="correction_count" class="num">{esc(correction_count)}</td></tr>'
        for permit_id, event, previous_status, current_status, new_count, correction_count in OUTPUT_EVENTS
    )
    edge_rows = "".join(
        f'<tr><th scope="row">{esc(case)}</th><td data-label="Observed result">{esc(result)}</td></tr>'
        for case, result in EDGE_CASES
    )
    first_use_items = "".join(f"<li>{esc(step)}</li>" for step in FIRST_USE)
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
    .status-tag {{ display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); overflow-wrap: anywhere; }}
    .status-new_permit {{ color: var(--ok); }}
    .status-permit_correction {{ color: var(--warn); }}
    .status-issued, .status-amended {{ color: var(--ink); }}
    .ledger-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .ledger-head h3 {{ margin: 0; }}
    .ledger-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .schema-list {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 0; padding: 0; list-style: none; }}
    .schema-list code {{ display: inline-block; background: var(--surface-tint); border: 1px solid var(--rule-soft); padding: 4px 8px; font-family: var(--font-mono); font-size: 0.82rem; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    @media (max-width: 720px) {{
      .ledger-table thead {{ display: none; }}
      .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td {{ display: block; width: 100%; }}
      .ledger-table tr {{ border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }}
      .ledger-table tr:last-child {{ border-bottom: none; }}
      .ledger-table th, .ledger-table td {{ border: none; padding: 4px 0; }}
      .ledger-table td::before {{ content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }}
      .ledger-table th {{ font-family: var(--font-display); font-size: 1rem; }}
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
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> (live check {TODAY}) and the recorded delivered-workflow audit.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open US Municipal Building Permit Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#tested-example">See the tested permit diff</a>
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
          <dt>Workflow</dt><dd>3-node offline n8n</dd>
          <dt>Sample dataset</dt><dd>600 synthetic rows, 6 columns</dd>
          <dt>Expected output</dt><dd>2 verified items</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing checked on {TODAY}. No reviews, ratings or performance numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Sourced listing facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time payment on the live listing</span></div>
    <div class="proof-cell"><span class="proof-val">6.82 KB</span><span class="proof-lbl">ZIP archive (6,987 bytes)</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n permit diff workflow</span></div>
    <div class="proof-cell"><span class="proof-val">449 events</span><span class="proof-lbl">From the 600-row synthetic sample CSV</span></div>
  </section>

  <section class="band" aria-labelledby="why-h">
    <div class="wrap">
      <h2 id="why-h">Why this page exists</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>The buyer question</h3>
          <p>Someone searching for the US Municipal Building Permit Ops Pack or a municipal permit issuance vs corrections workflow needs a live listing to check and a plain statement of what the pack does and does not claim. This page restates the live Gumroad listing for /l/ylhotf, shows the tested permit diff example and links checkout directly. The separate <a href="{ENRICHED_GUIDE_URL}">Enriched Ops Pack guide</a> covers /l/otfdxn, not this listing.</p>
        </div>
        <div class="panel-sheet">
          <h3>What is verified here</h3>
          <ul class="check-list">
            <li>The Gumroad listing returned HTTP 200 on GET and HEAD when checked on {TODAY}.</li>
            <li>Every pack statement below restates the live listing; the tested example restates the recorded 2026-12-21 audit of the delivered workflow node.</li>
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
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY} or the recorded 2026-12-21 workflow audit. Each card pairs the fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="tested-example" aria-labelledby="tested-h">
    <div class="wrap">
      <h2 id="tested-h">Tested example: separating new permits from corrections</h2>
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
          <h3>Input columns in the 600-row sample CSV</h3>
          <ul class="schema-list">
            <li><code>permit_id</code></li><li><code>authority</code></li><li><code>address_key</code></li><li><code>issue_date</code></li><li><code>status</code></li><li><code>snapshot_date</code></li>
          </ul>
          <p class="source-line">The live listing states the 600-row synthetic sample CSV uses these 6 columns. issue_date and snapshot_date are YYYY-MM-DD dates; authority, permit_id and address_key are identifiers.</p>
        </div>
        <div class="panel-sheet">
          <h3>Recorded 600-row CSV measurement</h3>
          <p>The 600-row sample CSV yields 449 events: 299 new_permit and 150 permit_correction, with integer counts 299 and 150 on each row.</p>
          <p class="source-line">Verified 2026-12-21 with node scripts/run_n8n_code_node.mjs on the delivered workflow node.</p>
        </div>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Edge cases tested in the same audit</h3>
          <span class="ledger-tag">Checked {TODAY}</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">Input case</th>
                <th scope="col">Observed result</th>
              </tr>
            </thead>
            <tbody>
              {edge_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">These results come from the recorded 2026-12-21 audit of the delivered workflow node Separate new permits from corrections. They are offline fixture results, not a benchmark or ranking.</p>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview: what the live listing says is in the ZIP</h2>
      <p class="sample-note">The live listing names these six files in the 6.82 KB ZIP (6,987 bytes). This page lists them as a manifest preview and does not reproduce the paid files.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Package manifest</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>Scope and disclosure from the listing</h3>
          <p>The live listing states: "All permit records are synthetic. No live municipal portal connection or enrichment API is included. No live data or vendor integration is included." It also states that Gumroad acts as Merchant of Record and automatically handles EU VAT and sales tax invoices at checkout, and that the pack was designed with the help of AI tools and verified in code.</p>
          <p>The listing presents the pack as a manual offline workflow kit for Construction Ops teams, not a hosted permit portal or scraping service.</p>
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
        "Conflicting permit revision",
        "Need at least two permit snapshots",
        "PRM-101",
        "PRM-102",
        "No live municipal portal connection or enrichment API is included.",
        "No live data or vendor integration is included.",
        "Direct buyer answer",
        "Tested example",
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
        'id="limits"',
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
