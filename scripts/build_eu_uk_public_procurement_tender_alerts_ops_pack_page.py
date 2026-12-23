#!/usr/bin/env python3
"""Build the Listingrail buyer-answer and sample preview page for the
EU & UK Public Procurement Tender Alerts Ops Pack Gumroad listing (/l/uxzeiu),
targeting the "best eu uk public procurement tender alerts ops n8n workflow template"
prompt.

Generates:
  packs/best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_eu_uk_public_procurement_tender_alerts_ops_pack_page.py --dry-run
  python3 scripts/build_eu_uk_public_procurement_tender_alerts_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-22"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/uxzeiu"
GUMROAD_ROBOTS_URL = "https://benthepythondev.gumroad.com/robots.txt"
GOOGLE_SITE_QUERY_URL = "https://www.google.com/search?q=site%3Abenthepythondev.gumroad.com%2Fl%2Fuxzeiu"
PACK_SLUG = SLUG
PACK_PRICE_USD = 119
PRODUCT_NAME = "EU & UK Public Procurement Tender Alerts Ops Pack"

TENDERLEDGER_URL = "https://tenders.listingrail.com/"
TENDERLEDGER_PARSER_URL = "https://github.com/benthepythondev00/tenderledger-ocds-parser"
TED_FTS_CLIENT_URL = "https://github.com/benthepythondev00/ted-fts-client"
CONSTRUCTION_GUIDE_URL = f"{SITE_ORIGIN}/packs/construction-takeoff-bid-tracking/"
FEDERAL_GUIDE_URL = f"{SITE_ORIGIN}/packs/federal-sled-grant-pipeline/"

TITLE = "EU & UK Public Procurement Tender Alerts Ops Pack ($119)"
META_DESC = (
    "EU & UK Public Procurement Tender Alerts Ops Pack ($119): offline 3-node n8n alert workflow, 600-row synthetic CSV and 100,000 value threshold."
)

KEYWORDS = [
    "best eu uk public procurement tender alerts ops n8n workflow template",
    "EU & UK Public Procurement Tender Alerts Ops Pack",
    "eu uk public procurement tender alerts ops pack",
    "eu uk public procurement tender alerts",
    "public procurement tender alerts",
    "procurement tender alerts",
    "tender alerts n8n",
    "eu ted tender alerts n8n",
    "uk find a tender alerts n8n",
    "cpv code tender filter n8n",
    "public procurement n8n workflow template",
    "procurement ops n8n workflow",
    "eu tender alerts csv dataset",
    "uk tender alerts csv dataset",
]

DIRECT_ANSWER = (
    "EU & UK Public Procurement Tender Alerts Ops Pack is a $119 one-time Gumroad ZIP "
    "(7.14 KB, 7,313 bytes) for Procurement Ops teams. Its offline 3-node n8n workflow "
    "filters EU TED and UK Find a Tender export rows by CPV prefix 72 or 48, an "
    "estimated_value of at least 100,000 in the row's currency and days_open of at "
    "least 7 days, labeling every row pursue_qualified, skip_cpv_mismatch, "
    "skip_below_threshold or skip_short_deadline. The archive includes 600 synthetic "
    "rows with columns tender_id, authority, cpv_code, estimated_value, currency and "
    "days_open, 3 expected output items, a Notion blueprint (Qualified Tenders Feed, "
    "CPV Match Queue, Bid Deadlines Calendar), an ROI calculator CSV and PLAYBOOK.md. "
    "All tender notices are synthetic; no live TED EU or UK Find a Tender API "
    "connection, credentials, feed, scraper or vendor integration is included. No "
    "reviews, ratings or performance numbers are claimed."
)

VISIBILITY = [
    (
        "<strong>Live URL:</strong> <a href=\"{url}\" rel=\"noopener\">"
        "benthepythondev.gumroad.com/l/uxzeiu</a> returned HTTP 200 on 2026-12-22 with "
        "the title EU &amp; UK Public Procurement Tender Alerts Ops Pack, a 49-character "
        "meta title, a 157-character meta description, 2,226 server-rendered text "
        "characters and 268 visible words."
    ).format(url=GUMROAD_URL),
    (
        "<strong>Google site query:</strong> "
        "<a href=\"{google}\" rel=\"noopener\">site:benthepythondev.gumroad.com/l/uxzeiu</a> "
        "returned 0 indexed results in Google when checked on 2026-12-22."
    ).format(google=GOOGLE_SITE_QUERY_URL),
    (
        "<strong>Indexability:</strong> meta robots is empty and the page is "
        "self-canonical to /l/uxzeiu. Gumroad robots.txt disallows only /purchases/, "
        "so Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed "
        "on /l/*. The listing is linked from the Gumroad profile with 2 internal links. "
        "Source: <a href=\"{robots}\" rel=\"noopener\">Gumroad robots.txt</a>."
    ).format(robots=GUMROAD_ROBOTS_URL),
    (
        "<strong>Crawler user agents:</strong> Googlebot, Googlebot-Mobile, "
        "OAI-SearchBot, PerplexityBot, Claude-SearchBot and Applebot each returned "
        "HTTP 200 when checked on 2026-12-22."
    ),
    (
        "<strong>Gumroad sitemap:</strong> the listing was absent from all 13 shards of "
        "the December 2026 Gumroad monthly product sitemap index read on 2026-12-22. "
        "The latest shard lastmod was 2026-12-21T19:05:47+00:00, before the listing "
        "was created at 2026-12-22T20:03:26Z, so this is a pending next sitemap build "
        "rather than a proven exclusion."
    ),
    (
        "<strong>Gumroad Discover:</strong> queries for the 14 tracked buyer terms "
        "returned 0 to 2 products on 2026-12-22 and none returned the uxzeiu listing. "
        "This is a visibility observation, not an indexability defect, and no rank is "
        "claimed."
    ),
    (
        "<strong>Owned page:</strong> the Listingrail buyer-answer URL and the GitHub "
        "Pages mirror both returned 404 before this publish. This server-rendered "
        "Listingrail page restates the live listing facts, exact thresholds, recorded "
        "sample output and first-use steps."
    ),
]

FACTS = [
    (
        "Price and delivery",
        "$119 one-time with instant digital ZIP download (7.14 KB, 7,313 bytes). "
        "Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices "
        "at checkout. The live listing has no recurring billing fields "
        "(is_recurring_billing false, recurrences null).",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Included files",
        "The archive contains eu-uk-public-procurement-tender-alerts-ops-pack_workflow.json, "
        "eu-uk-public-procurement-tender-alerts-ops-pack_sample_600.csv, "
        "eu-uk-public-procurement-tender-alerts-ops-pack_expected_output.json, "
        "NOTION_TEMPLATE.md, eu-uk-public-procurement-tender-alerts-ops-pack_calculator.csv "
        "and PLAYBOOK.md.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Verified workflow rules",
        "An inactive 3-node n8n workflow (Run example, Sample EU/UK tender notices and "
        "Filter matching CPV tenders & deadlines) filters export rows by CPV prefix 72 "
        "or 48, estimated_value of at least 100,000 in the row's currency and days_open "
        "of at least 7 days. Every row is labeled pursue_qualified, skip_cpv_mismatch, "
        "skip_below_threshold or skip_short_deadline.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-22 workflow audit",
    ),
    (
        "Recorded test results",
        "The 2026-12-22 audit ran the delivered Code node Filter matching CPV tenders & "
        "deadlines offline with node scripts/run_n8n_code_node.mjs. The 3 built-in rows "
        "match expected_output.json, and the 600-row sample CSV yields 289 "
        "pursue_qualified, 150 skip_short_deadline, 150 skip_cpv_mismatch and 11 "
        "skip_below_threshold rows.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-22 workflow audit",
    ),
    (
        "Offline scope and limits",
        "All tender notices are synthetic. No live TED EU or UK Find a Tender or "
        "Contracts Finder API connection, credentials, feed, scraper or vendor "
        "integration is included. The listing says the workflow filters EU TED and UK "
        "Find a Tender exports offline, does not fetch live notices or send live alerts, "
        "and includes no live data or vendor integration.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Tags and process disclosure",
        "Gumroad product API tags are n8n workflow, csv dataset, automation kit, data "
        "template, b2b ops pack and procurement ops. The listing states it was designed "
        "with the help of AI tools and verified in code.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FIXTURE_ROWS = [
    ("TED-8821", "UK Crown Cloud", "72200000", "480000", "GBP", "14"),
    ("TED-8822", "Berlin Data Ops", "72300000", "45000", "EUR", "21"),
    ("TED-8823", "Lyon Fleet Supply", "34100000", "310000", "EUR", "18"),
]

OUTPUT_ITEMS = [
    ("TED-8821", "pursue_qualified", "cpv_and_value_match"),
    ("TED-8822", "skip_below_threshold", "below_min_value_100k"),
    ("TED-8823", "skip_cpv_mismatch", "non_target_cpv_prefix"),
]

SAMPLE_DISTRIBUTION = [
    ("pursue_qualified", "289"),
    ("skip_short_deadline", "150"),
    ("skip_cpv_mismatch", "150"),
    ("skip_below_threshold", "11"),
]

EDGE_ROWS = [
    (
        "CPV prefix",
        "cpv_code starts with 72 or 48.",
        "Prefixes 72 or 48 qualify; prefixes 73 and 49 are labeled skip_cpv_mismatch.",
    ),
    (
        "Estimated value",
        "estimated_value is at least 100,000, compared as a raw number in the row "
        "currency with no FX conversion.",
        "100000 qualifies; 99999.99 is labeled skip_below_threshold; an empty numeric "
        "string coerces to 0 and is labeled skip_below_threshold instead of throwing.",
    ),
    (
        "Days open",
        "days_open is at least 7 days.",
        "7 qualifies; 6.99 is labeled skip_short_deadline; an empty numeric string "
        "coerces to 0 and is labeled skip_short_deadline instead of throwing.",
    ),
    (
        "Required fields",
        "tender_id, authority, cpv_code, currency, estimated_value and days_open.",
        "Missing or non-numeric values throw: Require tender_id, authority, cpv_code, "
        "currency, estimated_value, and days_open",
    ),
]

DELIVERABLES = [
    (
        "3-node offline n8n workflow",
        "eu-uk-public-procurement-tender-alerts-ops-pack_workflow.json: inactive workflow "
        "with Run example, Sample EU/UK tender notices and Filter matching CPV tenders & "
        "deadlines. Runs offline without credentials.",
    ),
    (
        "600-row synthetic CSV sample",
        "eu-uk-public-procurement-tender-alerts-ops-pack_sample_600.csv: 600 synthetic rows "
        "across tender_id, authority, cpv_code, estimated_value, currency and days_open.",
    ),
    (
        "3 verified expected outputs",
        "eu-uk-public-procurement-tender-alerts-ops-pack_expected_output.json: 3 items "
        "matching the built-in sample rows.",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: views for Qualified Tenders Feed, CPV Match Queue and Bid "
        "Deadlines Calendar.",
    ),
    (
        "ROI calculator CSV",
        "eu-uk-public-procurement-tender-alerts-ops-pack_calculator.csv: inputs "
        "records/month (600), USD/hour (65.00), minutes saved per record and USD/month.",
    ),
    (
        "Quickstart playbook",
        "PLAYBOOK.md: first-run steps, threshold rules and instructions for your own "
        "authorized export.",
    ),
]

COMPETITORS = [
    (
        "Procurement Contract & Renewal Tracker (Excel dashboard)",
        "https://logisticssystemshub.gumroad.com/l/kvvbh",
        "$29 one-time USD",
        "Excel dashboard for supplier contract deadlines, owners and auto-renewals.",
        "No EU TED or UK Find a Tender export filtering and no n8n workflow.",
    ),
    (
        "Renewal Radar: Stop Unwanted Auto-Renewals and Price Hikes",
        "https://hubflowca.gumroad.com/l/renewal-radar-contracts-subscriptions-n8n",
        "EUR 129 one-time",
        "n8n and Claude system that tracks contract notice deadlines and subscriptions.",
        "Renewal alerts rather than CPV, value and bid-deadline triage of EU or UK "
        "tender exports.",
    ),
    (
        "Tender Pricing & Costing OS",
        "https://notion4agencies.gumroad.com/l/zituqg",
        "$149 one-time USD",
        "Notion workspace for tender pricing, costs and approvals.",
        "No tender alert feed or n8n workflow.",
    ),
    (
        "Procurement process maps: 66 editable processes, strategy to payment",
        "https://procupedia.gumroad.com/l/procurementprocesses",
        "$149 one-time USD",
        "66 editable PowerPoint swimlane process maps plus an Excel process register.",
        "Not an n8n workflow or EU or UK tender data filter.",
    ),
    (
        "All our standard templates",
        "https://ultimatepurchasing.gumroad.com/l/starterpack",
        "GBP 49 one-time",
        "8 procurement templates including Pareto, savings thermometer and supplier "
        "evaluation.",
        "Not an n8n workflow or tender feed.",
    ),
    (
        "Logistics Automation Vault (100+ n8n Workflows)",
        "https://adithyan574.gumroad.com/l/eppll",
        "$0+ USD",
        "100+ logistics and supply-chain outreach n8n workflows.",
        "Broader n8n library rather than EU or UK public procurement tender filtering.",
    ),
]

FIRST_USE = [
    "Open the delivered eu-uk-public-procurement-tender-alerts-ops-pack.zip archive.",
    "Import eu-uk-public-procurement-tender-alerts-ops-pack_workflow.json into n8n and "
    "leave it inactive.",
    "Run Sample EU/UK tender notices, then Filter matching CPV tenders & deadlines, "
    "manually without credentials.",
    "Compare the 3 rows with "
    "eu-uk-public-procurement-tender-alerts-ops-pack_expected_output.json.",
    "Replace Sample EU/UK tender notices with a CSV reader mapped to tender_id, "
    "authority, cpv_code, estimated_value, currency and days_open, using the sample CSV "
    "or your own authorized export.",
]

FAQS = [
    (
        "What is the EU & UK Public Procurement Tender Alerts Ops Pack?",
        "It is a live Gumroad listing priced at $119 one-time and delivered as a 7.14 KB "
        "ZIP (7,313 bytes). The listing says it contains a 3-node offline n8n workflow, "
        "a 600-row synthetic CSV sample, 3 expected output items, a Notion workspace "
        "blueprint, an ROI calculator CSV and PLAYBOOK.md. Source: "
        "https://benthepythondev.gumroad.com/l/uxzeiu.",
    ),
    (
        "Which tender rows are labeled pursue_qualified?",
        "Rows whose cpv_code starts with 72 or 48, whose estimated_value is at least "
        "100,000 in the row's currency, and whose days_open is at least 7 days. The "
        "thresholds are inclusive, so 100000 and 7 qualify. Rows that do not match are "
        "labeled skip_cpv_mismatch, skip_below_threshold or skip_short_deadline. Source: "
        "recorded 2026-12-22 workflow audit and https://benthepythondev.gumroad.com/l/uxzeiu.",
    ),
    (
        "Does the n8n workflow fetch live EU TED or UK Find a Tender notices?",
        "No. The workflow filters export rows offline. The listing states that no live "
        "TED EU or UK Find a Tender or Contracts Finder API connection, credentials, "
        "feed, scraper or vendor integration is included, and that the workflow does not "
        "fetch live notices or send live alerts. Supply your own authorized export through "
        "a CSV reader. Source: https://benthepythondev.gumroad.com/l/uxzeiu.",
    ),
    (
        "What is in the 600-row synthetic CSV?",
        "The 600 rows use columns tender_id, authority, cpv_code, estimated_value, "
        "currency and days_open. cpv_code is an 8-digit CPV string, estimated_value is a "
        "numeric amount in the row's 3-letter currency code (GBP or EUR in the sample) "
        "and days_open is numeric days (5 to 21 in the sample). Estimated values are "
        "compared as raw numbers without FX conversion. All rows are synthetic.",
    ),
    (
        "What did the recorded 2026-12-22 test show?",
        "The built-in 3 rows match expected_output.json: TED-8821 is pursue_qualified "
        "(cpv_and_value_match), TED-8822 is skip_below_threshold (below_min_value_100k) "
        "and TED-8823 is skip_cpv_mismatch (non_target_cpv_prefix). The 600-row sample "
        "yields 289 pursue_qualified, 150 skip_short_deadline, 150 skip_cpv_mismatch and "
        "11 skip_below_threshold rows. Verified with node scripts/run_n8n_code_node.mjs.",
    ),
    (
        "How does a buyer make the first run and pay for the pack?",
        "Open the delivered ZIP, import "
        "eu-uk-public-procurement-tender-alerts-ops-pack_workflow.json into n8n, leave it "
        "inactive, run Sample EU/UK tender notices and Filter matching CPV tenders & "
        "deadlines manually without credentials, then compare the 3 rows with "
        "expected_output.json. Pay the $119 one-time price at "
        "https://benthepythondev.gumroad.com/l/uxzeiu. Gumroad acts as Merchant of Record "
        "and handles EU VAT and sales tax invoices.",
    ),
    (
        "What happens at the inclusive threshold boundaries?",
        "CPV prefixes 72 or 48, estimated_value 100000 and days_open 7 qualify. A value "
        "of 99999.99 is labeled skip_below_threshold, 6.99 days is labeled "
        "skip_short_deadline, and prefixes 73 and 49 are labeled skip_cpv_mismatch. "
        "Missing or non-numeric fields throw 'Require tender_id, authority, cpv_code, "
        "currency, estimated_value, and days_open'; empty numeric strings coerce to 0 "
        "and are labeled skip_below_threshold or skip_short_deadline instead of throwing.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, sales counts, benchmark numbers or "
        "performance results. The 289, 150, 150 and 11 counts are recorded offline "
        "fixture output from the 2026-12-22 workflow audit, not a performance claim.",
    ),
]

RELATED = [
    (
        "All Listingrail Ops Packs",
        f"{SITE_ORIGIN}/packs/",
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "TenderLedger live EU TED and UK Find a Tender board",
        TENDERLEDGER_URL,
        "Owned live EU TED and UK Find a Tender board and paid alert feed. Separate from this $119 offline pack and not included.",
    ),
    (
        "TenderLedger OCDS parser",
        TENDERLEDGER_PARSER_URL,
        "Related owned developer source for EU TED Search API v3 and UK Find a Tender OCDS notices. Not included in this pack.",
    ),
    (
        "TED and UK Find a Tender API client",
        TED_FTS_CLIENT_URL,
        "Related owned dependency-free EU TED and UK Find a Tender API client. Not included in this pack.",
    ),
    (
        "Construction Takeoff & Bid Tracking Ops Pack",
        CONSTRUCTION_GUIDE_URL,
        "Another Listingrail buyer guide for construction bid tracking operations. Separate product.",
    ),
    (
        "Federal & SLED Grant Pipeline Ops Pack",
        FEDERAL_GUIDE_URL,
        "Another Listingrail buyer guide for public funding pipeline operations. Separate product.",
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
                "operatingSystem": "n8n, Notion, CSV",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer-answer guide and sample preview for the EU & UK Public "
                    "Procurement Tender Alerts Ops Pack Gumroad listing (/l/uxzeiu): "
                    "$119 one-time 7.14 KB ZIP (7,313 bytes) with an offline 3-node n8n "
                    "workflow that filters EU TED and UK Find a Tender export rows by "
                    "CPV prefix 72 or 48, estimated_value of at least 100,000 in the row "
                    "currency and days_open of at least 7 days, labeling rows "
                    "pursue_qualified, skip_cpv_mismatch, skip_below_threshold or "
                    "skip_short_deadline. Includes 600 synthetic rows, 3 verified "
                    "expected output items, Notion blueprint, ROI calculator CSV and "
                    "PLAYBOOK.md. All tender notices are synthetic; no live TED EU or UK "
                    "Find a Tender API connection, credentials, feed, scraper or vendor "
                    "integration is included."
                ),
                "featureList": [
                    "Price shown on the live listing: $119 one-time digital ZIP (7.14 KB, 7,313 bytes).",
                    *[f"{head}: {body}" for head, body in DELIVERABLES],
                    "Verified workflow rules (2026-12-22 audit): CPV prefix 72 or 48, estimated_value at least 100,000 in row currency with no FX conversion, days_open at least 7 days; thresholds inclusive.",
                    "Recorded tested example (2026-12-22 audit): built-in 3 rows match expected_output.json (TED-8821 pursue_qualified, TED-8822 skip_below_threshold, TED-8823 skip_cpv_mismatch); 600-row sample yields 289 pursue_qualified, 150 skip_short_deadline, 150 skip_cpv_mismatch and 11 skip_below_threshold.",
                    "All tender notices are synthetic; no live TED EU or UK Find a Tender or Contracts Finder API connection, credentials, feed, scraper or vendor integration is included.",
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
    fixture_rows = "".join(
        f'<tr><th scope="row"><code>{esc(tender_id)}</code></th>'
        f'<td data-label="authority">{esc(authority)}</td>'
        f'<td data-label="cpv_code"><code>{esc(cpv_code)}</code></td>'
        f'<td data-label="estimated_value" class="num">{esc(estimated_value)}</td>'
        f'<td data-label="currency">{esc(currency)}</td>'
        f'<td data-label="days_open" class="num">{esc(days_open)}</td></tr>'
        for tender_id, authority, cpv_code, estimated_value, currency, days_open in FIXTURE_ROWS
    )
    output_rows = "".join(
        f'<tr><th scope="row"><code>{esc(tender_id)}</code></th>'
        f'<td data-label="Output label"><span class="status-tag status-{esc(label)}">{esc(label)}</span></td>'
        f'<td data-label="reason"><code>{esc(reason)}</code></td></tr>'
        for tender_id, label, reason in OUTPUT_ITEMS
    )
    edge_rows = "".join(
        f'<tr><th scope="row">{esc(rule)}</th><td data-label="Threshold">{esc(threshold)}</td>'
        f'<td data-label="Tested boundary and result">{esc(boundary)}</td></tr>'
        for rule, threshold, boundary in EDGE_ROWS
    )
    distribution_rows = "".join(
        f'<tr><th scope="row"><span class="status-tag status-{esc(label)}">{esc(label)}</span></th>'
        f'<td data-label="Rows in the 600-row sample" class="num">{esc(count)}</td></tr>'
        for label, count in SAMPLE_DISTRIBUTION
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(head)}:</strong> {esc(body)}</li>" for head, body in DELIVERABLES
    )
    competitor_rows = "".join(
        f'<tr><th scope="row"><a href="{esc(url)}" rel="noopener">{esc(name)}</a></th>'
        f'<td data-label="Price on 2026-12-22">{esc(price)}</td>'
        f'<td data-label="What it covers">{esc(covers)}</td>'
        f'<td data-label="Difference from this $119 pack">{esc(diff)}</td></tr>'
        for name, url, price, covers, diff in COMPETITORS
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
    .status-pursue_qualified {{ color: var(--ok); }}
    .status-skip_below_threshold, .status-skip_short_deadline {{ color: var(--warn); }}
    .status-skip_cpv_mismatch {{ color: var(--ink-muted); }}
    .ledger-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .ledger-head h3 {{ margin: 0; }}
    .ledger-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    .compare-table th:first-child {{ width: 22%; min-width: 180px; overflow-wrap: normal; word-break: normal; }}
    .compare-table td {{ width: 26%; }}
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
      .compare-table td {{ width: 100%; }}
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
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> (checked {TODAY}) and the recorded 2026-12-22 delivered-workflow audit.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open EU &amp; UK Public Procurement Tender Alerts Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#tested-example">See the tested 3-row sample</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">${PACK_PRICE_USD}</span>
          <span class="spec-term">One-time payment &middot; 7.14 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>EU &amp; UK Public Procurement Tender Alerts Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/uxzeiu</a></dd>
          <dt>Workflow</dt><dd>3-node offline n8n filter</dd>
          <dt>CPV prefixes</dt><dd>72 or 48</dd>
          <dt>Thresholds</dt><dd>Inclusive 100,000 value, 7 days</dd>
          <dt>Sample dataset</dt><dd>600 synthetic rows, 6 columns</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing and recorded 2026-12-22 workflow audit. No reviews, ratings or sales numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time Gumroad price</span></div>
    <div class="proof-cell"><span class="proof-val">7.14 KB</span><span class="proof-lbl">ZIP archive (7,313 bytes)</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n workflow</span></div>
    <div class="proof-cell"><span class="proof-val">600 rows</span><span class="proof-lbl">Synthetic CSV sample</span></div>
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
          <h3>Why this page answers the buyer prompt</h3>
          <p>Someone searching for the best EU and UK public procurement tender alerts ops n8n workflow template needs a plain answer grounded in the live $119 listing and a tested sample, not unsupported rankings. This server-rendered Listingrail page restates what the listing claims, shows the 3 verified expected output items and the 600-row sample labels, states the limits, lists first-use steps and links directly to Gumroad checkout.</p>
          <p>The listing says it filters EU TED and UK Find a Tender exports offline. It does not fetch live notices or send live alerts, and it includes no live data or vendor integration. All 600 sample rows are synthetic.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, <a href="{GUMROAD_ROBOTS_URL}" rel="noopener">Gumroad robots.txt</a> and the recorded 2026-12-22 workflow audit.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="facts" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY} or the recorded 2026-12-22 delivered-workflow audit. Each card pairs the fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="tested-example" aria-labelledby="tested-h">
    <div class="wrap">
      <h2 id="tested-h">Sample preview: how the filter labels 3 built-in rows and 600 synthetic rows</h2>
      <p class="sample-note">The recorded 2026-12-22 audit ran the delivered Code node Filter matching CPV tenders &amp; deadlines offline with node scripts/run_n8n_code_node.mjs against the built-in 3-row fixture, sample_600.csv, and boundary and invalid fixtures. This section restates those results; it does not reproduce the paid workflow JSON or CSV.</p>

      <div class="panel-sheet">
        <div class="ledger-head">
          <h3>Built-in fixture rows (Sample EU/UK tender notices)</h3>
          <span class="ledger-tag">3 rows</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">tender_id</th>
                <th scope="col">authority</th>
                <th scope="col">cpv_code</th>
                <th scope="col">estimated_value</th>
                <th scope="col">currency</th>
                <th scope="col">days_open</th>
              </tr>
            </thead>
            <tbody>
              {fixture_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Source: recorded 2026-12-22 audit of the delivered workflow node and the live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</p>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Output labels matching expected_output.json</h3>
          <span class="ledger-tag">3 verified items</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">tender_id</th>
                <th scope="col">Output label</th>
                <th scope="col">reason</th>
              </tr>
            </thead>
            <tbody>
              {output_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">TED-8821 meets the CPV prefix and 100,000 value checks; TED-8822 is below 100,000 in EUR; TED-8823 has a CPV code starting 34 rather than 72 or 48. Source: recorded 2026-12-22 audit.</p>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Inclusive threshold rules and tested boundaries</h3>
          <span class="ledger-tag">CPV 72 or 48, 100,000 value, 7 days</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">Rule</th>
                <th scope="col">Threshold</th>
                <th scope="col">Tested boundary and result</th>
              </tr>
            </thead>
            <tbody>
              {edge_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Source: recorded 2026-12-22 audit of the delivered workflow node with node scripts/run_n8n_code_node.mjs.</p>
      </div>

      <div class="two-col" style="margin-top:26px">
        <div class="panel-sheet">
          <div class="ledger-head">
            <h3>Recorded 600-row sample distribution</h3>
            <span class="ledger-tag">600 rows total</span>
          </div>
          <div class="table-wrap">
            <table class="ledger-table">
              <thead>
                <tr>
                  <th scope="col">Output label</th>
                  <th scope="col">Rows in the 600-row sample</th>
                </tr>
              </thead>
              <tbody>
                {distribution_rows}
              </tbody>
            </table>
          </div>
          <p class="source-line">Running the same filter node over sample_600.csv yields 600 labeled rows. Counts are offline fixture output, not a benchmark or performance result.</p>
        </div>
        <div class="panel-sheet">
          <h3>Package manifest named on the live listing</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}. The listing reports a 7.14 KB ZIP, 7,313 bytes.</p>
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
          <p>The live listing presents the pack as an offline workflow kit for Procurement Ops teams, not a hosted tender portal or scraping service. It says the workflow filters EU TED and UK Find a Tender exports offline, does not fetch live notices or send live alerts, and includes no live data or vendor integration. It states that Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout, that the listing has no recurring billing fields, and that the pack was designed with the help of AI tools and verified in code.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>What this preview does not reproduce</h3>
          <p>This page lists the file names and restates the tested fixture results as a preview. It does not reproduce the paid workflow JSON, the 600-row CSV, the Notion blueprint, the ROI calculator CSV or PLAYBOOK.md. Confirm current price and contents on the live listing before checkout.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="compare" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Related procurement templates checked on 2026-12-22</h2>
      <p class="sample-note">Six other Gumroad listings in procurement and automation were checked on 2026-12-22 to answer the "best" part of the prompt with sourced facts rather than a ranking. None is a substitute for this offline EU TED and UK Find a Tender export filter; each covers a different job. Prices and descriptions are as shown on each listing on 2026-12-22, and no claim is made that one option is better.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table compare-table">
            <thead>
              <tr>
                <th scope="col">Listing</th>
                <th scope="col">Price on 2026-12-22</th>
                <th scope="col">What it covers</th>
                <th scope="col">Difference from this $119 pack</th>
              </tr>
            </thead>
            <tbody>
              {competitor_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: each linked Gumroad listing, read on 2026-12-22, and the recorded competitor research in the 2026-12-22 audit.</p>
      </div>
      <div class="two-col" style="margin-top:22px">
        <div class="panel-sheet">
          <h3>Pick this pack when</h3>
          <p>You want an offline 3-node n8n workflow that filters EU TED and UK Find a Tender export rows by CPV prefix 72 or 48, estimated_value at least 100,000 in the row currency and days_open at least 7 days, with 600 synthetic sample rows, 3 expected output items and a Notion blueprint. No live feed or vendor integration is included.</p>
        </div>
        <div class="panel-sheet">
          <h3>Pick a listed alternative when</h3>
          <p>You need supplier contract renewal tracking, a Notion tender pricing workspace, PowerPoint process maps or a broader logistics n8n library. Check each linked listing for current price and contents.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="first-use" aria-labelledby="use-h">
    <div class="wrap">
      <h2 id="use-h">First successful use and path to payment</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>First run from the listing</h3>
          <ol class="check-list">
            {first_use_items}
          </ol>
          <p class="source-line">Source: the first-use steps on the <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> and the recorded 2026-12-22 audit.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to payment</h3>
          <p>Direct checkout on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> at $119 one-time with instant digital ZIP download (7.14 KB, 7,313 bytes). Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout. The live listing has no recurring billing fields (is_recurring_billing false, recurrences null).</p>
          <p>This page links to that checkout and does not process purchases itself. Confirm current price and contents on the live listing before checkout.</p>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad checkout</a></p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="limits" aria-labelledby="limits-h">
    <div class="wrap">
      <h2 id="limits-h">Limits: what the listing does not include or claim</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Stated limits</h3>
          <ul class="check-list limits-list">
            <li><strong>Offline and synthetic only.</strong> All tender notices are synthetic. No live TED EU or UK Find a Tender or Contracts Finder API connection, credentials, feed, scraper or vendor integration is included.</li>
            <li><strong>Not a live alert service.</strong> The workflow filters export rows offline. The listing says it filters EU TED and UK Find a Tender exports offline and does not fetch live notices or send live alerts.</li>
            <li><strong>Raw currency comparison.</strong> estimated_value is compared as a raw number in the row currency without FX conversion, so 100,000 in GBP and 100,000 in EUR both meet the numeric threshold.</li>
            <li><strong>Empty numeric strings.</strong> Missing or non-numeric fields throw "Require tender_id, authority, cpv_code, currency, estimated_value, and days_open"; empty numeric strings coerce to 0 in JavaScript and are labeled skip_below_threshold or skip_short_deadline instead of throwing.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Gaps in the listing and this page</h3>
          <ul class="check-list limits-list">
            <li><strong>No live data source.</strong> The listing does not include a live EU TED or UK Find a Tender data feed, credentials, scraper or vendor integration. Buyers supply their own authorized export through a CSV reader.</li>
            <li><strong>No reviews or invented numbers.</strong> This page states no reviews, ratings, sales counts, benchmark numbers or performance results. The 3 expected items and the 600-row label counts are recorded offline fixture output.</li>
            <li><strong>No ranking claim.</strong> The six related Gumroad listings compared above are sourced descriptions checked on 2026-12-22. This page does not rank them or claim a "best" pick.</li>
            <li><strong>No Gumroad copy edit.</strong> The Gumroad listing title, description and tags were not edited for this page. Confirm current price and contents on the live listing before checkout.</li>
          </ul>
        </div>
      </div>
      <p class="spec-note">If you need live EU TED or UK Find a Tender notices or alerts, this $119 listing does not claim to provide them. The listing is a 3-node offline n8n filter with synthetic sample data. Check the live Gumroad listing before checkout.</p>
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
      <h2 id="related-h">Related Listingrail guides and owned sources</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
        {related_cards}
      </div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open EU &amp; UK Public Procurement Tender Alerts Ops Pack on Gumroad</a>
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
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "0 indexed results in Google",
        "Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed on /l/*",
        "$119",
        "7.14 KB",
        "7,313 bytes",
        "3-node offline n8n workflow",
        "600 synthetic rows",
        "tender_id",
        "authority",
        "cpv_code",
        "estimated_value",
        "currency",
        "days_open",
        "CPV prefix 72 or 48",
        "100,000",
        "7 days",
        "inclusive",
        "100000",
        "99999.99",
        "6.99",
        "72 or 48",
        "73 and 49",
        "pursue_qualified",
        "skip_cpv_mismatch",
        "skip_below_threshold",
        "skip_short_deadline",
        "TED-8821",
        "TED-8822",
        "TED-8823",
        "289",
        "150",
        "11",
        "expected_output.json",
        "NOTION_TEMPLATE.md",
        "Qualified Tenders Feed",
        "CPV Match Queue",
        "Bid Deadlines Calendar",
        "PLAYBOOK.md",
        "no live TED EU or UK Find a Tender API connection, credentials, feed, scraper or vendor integration is included.",
        "filters EU TED and UK Find a Tender exports offline",
        "does not fetch live notices or send live alerts",
        "First successful use and path to payment",
        "Limits: what the listing does not include or claim",
        "Direct buyer answer",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "data-gumroad-checkout",
        f'data-pack-slug="{PACK_SLUG}"',
        f'data-pack-price="{PACK_PRICE_USD}"',
        f"<h1>{esc(PRODUCT_NAME)}</h1>",
        'id="buyer-answer"',
        'id="visibility"',
        'id="facts"',
        'id="tested-example"',
        'id="sample-preview"',
        'id="compare"',
        'id="first-use"',
        'id="limits"',
        'id="related"',
        TENDERLEDGER_URL,
        TENDERLEDGER_PARSER_URL,
        TED_FTS_CLIENT_URL,
        CONSTRUCTION_GUIDE_URL,
        FEDERAL_GUIDE_URL,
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
