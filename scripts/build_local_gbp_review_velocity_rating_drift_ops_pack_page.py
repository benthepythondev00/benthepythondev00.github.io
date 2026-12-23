#!/usr/bin/env python3
"""Build the Listingrail buyer-answer and sample preview page for the
Local GBP Review Velocity & Rating Drift Ops Pack Gumroad listing (/l/wnqrugm),
targeting the "best local gbp review velocity rating drift ops n8n workflow template"
prompt.

Generates:
  packs/best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem/index.html
  packs/best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-template/index.html (redirect alias)

Usage:
  python3 scripts/build_local_gbp_review_velocity_rating_drift_ops_pack_page.py --dry-run
  python3 scripts/build_local_gbp_review_velocity_rating_drift_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem"
LEGACY_SLUG = "best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
LEGACY_OUT_DIR = ROOT / "packs" / LEGACY_SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-23"
AUDIT_DAY = "2026-12-23"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/wnqrugm"
GUMROAD_ROBOTS_URL = "https://benthepythondev.gumroad.com/robots.txt"
LOCAL_SEO_GUIDE_URL = f"{SITE_ORIGIN}/packs/local-seo-aeo-agency-audit-pack/"
PACK_SLUG = SLUG
PACK_PRICE_USD = 79
PRODUCT_NAME = "Local GBP Review Velocity & Rating Drift Ops Pack"

TITLE = "Local GBP Review Velocity & Rating Drift Ops Pack ($79)"
META_DESC = (
    "Best local GBP review velocity rating drift ops n8n workflow template: "
    "$79 one-time, offline 3-node n8n, 500 synthetic rows, inclusive -0.2, 4.2, 5 thresholds"
)

KEYWORDS = [
    "best local gbp review velocity rating drift ops n8n workflow template",
    "Local GBP Review Velocity & Rating Drift Ops Pack",
    "local gbp review velocity rating drift ops pack",
    "gbp review velocity tracking",
    "google business profile review velocity",
    "google business profile rating drop alert",
    "gbp review velocity n8n workflow",
    "google reviews rating drop alert n8n",
    "local seo review monitoring n8n",
    "multi-location google business profile reviews",
    "google business profile audit workflow",
    "gbp review monitoring csv",
    "rating drift monitor",
    "review velocity calculator",
    "n8n local seo workflow template",
]

DIRECT_ANSWER = (
    "Local GBP Review Velocity & Rating Drift Ops Pack is a $79 one-time Gumroad ZIP "
    "(4.69 KB, 4,805 bytes) for Agency SEO Ops teams. Its offline 3-node n8n workflow "
    "audits multi-location Google Business Profile export rows, computing rating_delta "
    "= avg_rating - prior_rating rounded to 2 decimals and labeling each row "
    "rating_drop_alert when rating_delta <= -0.2 or avg_rating < 4.2, otherwise "
    "low_review_velocity when new_reviews_30d < 5, and otherwise healthy_growth. The "
    "archive includes 500 synthetic rows with columns location_id, business_name, "
    "avg_rating, prior_rating and new_reviews_30d, 3 expected output items, a Notion "
    "blueprint (Rating Drop Alerts, Low Velocity Locations, Client GBP Scorecards), an "
    "ROI calculator CSV and PLAYBOOK.md. All location review rows are synthetic; no "
    "live Google Business Profile API connection, credentials, feed, scraper, "
    "review-request SMS sender or vendor integration is included. No reviews, ratings "
    "or performance numbers are claimed. Three sourced public GBP review workflows are "
    "summarized below for context; they are separate from this pack."
)

WORKFLOW_FACTS = [
    (
        "n8n template #17596",
        "Runs weekly review tracking across the Google local pack and appends star "
        "rating and review count to Google Sheets.",
        "https://n8n.io/workflows/17596-track-competitor-google-review-ratings-and-counts-with-apify-and-google-sheets",
        "n8n workflow #17596",
    ),
    (
        "AutomationFlows Wf-rev-04",
        "Polls GBP every 15 minutes for new reviews, drafts replies with Claude, "
        "auto-posts 4-5 star replies, and sends 1-3 star reviews to Slack approval.",
        "https://automationflows.io/workflow/wf-rev-04-ai-auto-response-gbp-claude",
        "AutomationFlows Wf-rev-04",
    ),
    (
        "n8n template #17406",
        "Pulls GBP reviews, classifies them with Claude, stores them in Supabase, and "
        "emails a monthly owner digest.",
        "https://n8n.io/workflows/17406-summarize-google-reviews-into-monthly-owner-digests-with-claude-and-supabase",
        "n8n workflow #17406",
    ),
]

VISIBILITY = [
    (
        "<strong>Live URL:</strong> <a href=\"{url}\" rel=\"noopener\">"
        "benthepythondev.gumroad.com/l/wnqrugm</a> returned HTTP 200 on 2026-12-23 with "
        "the title Local GBP Review Velocity &amp; Rating Drift Ops Pack, a 49-character "
        "meta title, a 159-character meta description, 2,158 server-rendered text "
        "characters and 264 visible words."
    ).format(url=GUMROAD_URL),
    (
        "<strong>Indexability:</strong> meta robots is empty and the page is "
        "self-canonical to /l/wnqrugm. Gumroad robots.txt disallows only /purchases/, "
        "so Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed "
        "on /l/*. The listing is linked from the Gumroad profile with 2 internal links. "
        "Source: <a href=\"{robots}\" rel=\"noopener\">Gumroad robots.txt</a>."
    ).format(robots=GUMROAD_ROBOTS_URL),
    (
        "<strong>Crawler user agents:</strong> Googlebot, Googlebot-Mobile, "
        "OAI-SearchBot, PerplexityBot, Claude-SearchBot and Applebot each returned "
        "HTTP 200 when checked on 2026-12-23."
    ),
    (
        "<strong>Gumroad sitemap:</strong> the listing was absent from all 14 shards of "
        "the December 2026 Gumroad monthly product sitemap index read on 2026-12-23 "
        "(654,140 URLs; index lastmod values run 2026-12-23T03:53:47Z to "
        "2026-12-23T05:03:35Z and shard lastmod values run 2026-12-01T00:01:12Z to "
        "2026-12-23T05:03:08Z). The delivered ZIP entries are timestamped "
        "2026-12-23T04:07:38Z and other storefront listings appear in the shards, so "
        "this is recorded as a pending next sitemap rebuild or visibility observation, "
        "not proof of exclusion."
    ),
    (
        "<strong>Gumroad Discover:</strong> queries for the 15 tracked buyer terms "
        "returned 0 to 13 products on 2026-12-23 and none returned the wnqrugm listing. "
        "The listing reports 0 sales and 0 ratings. This is a visibility observation, "
        "not an indexability defect, and no rank is claimed."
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
        "$79 one-time with instant digital ZIP download (4.69 KB, 4,805 bytes). "
        "Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices "
        "at checkout. The live listing has no recurring billing fields "
        "(is_recurring_billing false, recurrences null).",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Included files",
        "The archive contains local-gbp-review-velocity-ops-pack_workflow.json, "
        "local-gbp-review-velocity-ops-pack_sample_500.csv, "
        "local-gbp-review-velocity-ops-pack_expected_output.json, NOTION_TEMPLATE.md, "
        "local-gbp-review-velocity-ops-pack_calculator.csv and PLAYBOOK.md.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Verified workflow rules",
        "An inactive 3-node n8n workflow (Run example, Sample local business review "
        "snapshots and Flag rating drops & low-velocity locations) computes "
        "rating_delta = avg_rating - prior_rating rounded to 2 decimals. It labels a "
        "row rating_drop_alert when rating_delta <= -0.2 or avg_rating < 4.2, "
        "otherwise low_review_velocity when new_reviews_30d < 5, and otherwise "
        "healthy_growth.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-23 workflow audit",
    ),
    (
        "Recorded test results",
        "The 2026-12-23 audit ran the delivered Code node Flag rating drops & "
        "low-velocity locations offline with node scripts/run_n8n_code_node.mjs. The "
        "3 built-in rows match expected_output.json: LOC-301 has rating_delta -0.4 "
        "and rating_drop_alert, LOC-302 has rating_delta 0 and low_review_velocity, "
        "and LOC-303 has rating_delta 0.1 and healthy_growth. The 500-row sample CSV "
        "yields 250 rating_drop_alert, 125 low_review_velocity and 125 healthy_growth "
        "rows, with rating_delta from -0.4 to 0.1 stars.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-23 workflow audit",
    ),
    (
        "Offline scope and limits",
        "All location review rows are synthetic. No live Google Business Profile API "
        "connection, credentials, feed, scraper, review-request SMS sender or vendor "
        "integration is included. The listing states no live Google Business Profile "
        "API credentials or review-request SMS sender is included and no live data or "
        "vendor integration is included.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Tags and process disclosure",
        "Gumroad product API tags are n8n workflow, csv dataset, automation kit, data "
        "template, b2b ops pack and agency seo ops. The listing states it was designed "
        "with the help of AI tools and verified in code.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FIXTURE_ROWS = [
    ("LOC-301", "Summit Dental Austin", "4.4", "4.8", "12"),
    ("LOC-302", "Oakridge HVAC Denver", "4.9", "4.9", "2"),
    ("LOC-303", "Harbor Ortho Raleigh", "4.8", "4.7", "18"),
]

OUTPUT_ITEMS = [
    ("LOC-301", "-0.4", "rating_drop_alert", "rating_delta_lte_minus_0.2"),
    ("LOC-302", "0", "low_review_velocity", "new_reviews_30d_lt_5"),
    ("LOC-303", "0.1", "healthy_growth", "delta_and_velocity_within_thresholds"),
]

SAMPLE_DISTRIBUTION = [
    ("rating_drop_alert", "250"),
    ("low_review_velocity", "125"),
    ("healthy_growth", "125"),
]

EDGE_ROWS = [
    (
        "Rating delta",
        "rating_delta = avg_rating - prior_rating, rounded to 2 decimals. At or below "
        "-0.20 flags rating_drop_alert.",
        "-0.20 exactly (avg_rating 4.6 vs prior_rating 4.8 with 10 reviews) gives "
        "rating_drop_alert; 4.61 vs 4.8 gives -0.19 and healthy_growth.",
    ),
    (
        "Rating floor",
        "avg_rating below 4.2 flags rating_drop_alert.",
        "4.2 exactly with delta 0 and 5 reviews gives healthy_growth; 4.19 gives "
        "rating_drop_alert.",
    ),
    (
        "Review velocity",
        "new_reviews_30d below 5 reviews in the trailing 30-day window flags "
        "low_review_velocity.",
        "4 gives low_review_velocity; 5 gives healthy_growth when rating thresholds pass.",
    ),
    (
        "Precedence",
        "Rating drop is checked before low review velocity.",
        "4.0 vs 4.1 with 1 review gives rating_drop_alert; 5.0 vs 5.0 with 0 reviews "
        "gives low_review_velocity.",
    ),
    (
        "Empty numeric strings",
        "Empty numeric strings coerce to 0 in JavaScript.",
        "Empty avg_rating and prior_rating with new_reviews_30d 0 return rating_delta 0 "
        "and rating_drop_alert because current avg_rating 0 is below 4.2.",
    ),
    (
        "Out-of-range and invalid values",
        "Only finiteness is checked for ratings; missing names or negative review "
        "counts throw.",
        "Out-of-range avg_rating 6 is accepted. Missing location_id or business_name, "
        "non-numeric values or negative new_reviews_30d throw 'Require location_id, "
        "business_name, numeric avg_rating, prior_rating, and non-negative "
        "new_reviews_30d'.",
    ),
]

DELIVERABLES = [
    (
        "3-node offline n8n workflow",
        "local-gbp-review-velocity-ops-pack_workflow.json: inactive workflow with Run "
        "example, Sample local business review snapshots and Flag rating drops & "
        "low-velocity locations. Runs offline without credentials.",
    ),
    (
        "500-row synthetic CSV sample",
        "local-gbp-review-velocity-ops-pack_sample_500.csv: 500 synthetic rows across "
        "location_id, business_name, avg_rating, prior_rating and new_reviews_30d, "
        "with 4 repeated business and value profiles across 125 IDs each.",
    ),
    (
        "3 verified expected outputs",
        "local-gbp-review-velocity-ops-pack_expected_output.json: 3 items matching the "
        "built-in sample rows.",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: views for Rating Drop Alerts, Low Velocity Locations and "
        "Client GBP Scorecards.",
    ),
    (
        "ROI calculator CSV",
        "local-gbp-review-velocity-ops-pack_calculator.csv: inputs records/month (500), "
        "USD/hour (65.00), minutes saved per record and USD/month; "
        "hours_saved_per_month = C2*C4/60 and net_monthly_savings_usd = C6*C3-C5.",
    ),
    (
        "Quickstart playbook",
        "PLAYBOOK.md: first-run steps, threshold rules and instructions for your own "
        "authorized Google Business Profile export.",
    ),
]

COMPETITORS = [
    (
        "Multi-Location AI-Powered Google My Business Review Response System",
        "https://hashirmalick.gumroad.com/l/aireplygooglemybusiness",
        "$5 one-time USD",
        "n8n workflow for agencies and multi-location owners to respond promptly to "
        "Google Business Profile reviews.",
        "No offline CSV review velocity or rating drift audit.",
    ),
    (
        "Automate Google Reviews with n8n: Free WhatsApp Reputation Engine for Local Businesses",
        "https://digitalvelocityco.gumroad.com/l/googlereviews0611",
        "$37 one-time USD",
        "n8n setup guide and JSON to request Google reviews via WhatsApp, filter "
        "negative feedback and alert.",
        "Not a multi-location rating drop or 30-day review velocity CSV workflow.",
    ),
    (
        "Local SEO Brain for AI Agents (Claude, Codex, Gemini)",
        "https://erniseth.gumroad.com/l/localseobrain",
        "$69 one-time USD",
        "Obsidian knowledge base and agent scripts for GBP, citation, review and "
        "geo-grid data audits.",
        "Not an offline 3-node n8n velocity workflow with a 500-row CSV.",
    ),
    (
        "Google Business Profile Hack 2.0 [Audit + Checklist + Guide]",
        "https://localseoguy.gumroad.com/l/gbpblueprint",
        "$30 one-time USD",
        "Step-by-step GBP audit checklist and guide for local business owners.",
        "No n8n workflow or CSV dataset.",
    ),
    (
        "Google Reviews Analyst",
        "https://juliensanson.gumroad.com/l/googlereviewanalyst",
        "EUR 0 free",
        "French-language n8n workflow to fetch the latest reviews, analyze sentiment "
        "and build a statistics report.",
        "Not an offline rating drift or review velocity audit.",
    ),
    (
        "Complete SEO Automation Workflows | 120+ n8n AI SEO Suite",
        "https://automatewithbishal.gumroad.com/l/CompleteSEOAutomation",
        "$89 one-time USD",
        "Broad 120+ n8n SEO workflow suite using OpenAI, Gemini, Bright Data and "
        "SERPAPI.",
        "No multi-location GBP rating drop or 30-day review velocity pack.",
    ),
]

FIRST_USE = [
    "Open the delivered local-gbp-review-velocity-ops-pack.zip archive.",
    "Import local-gbp-review-velocity-ops-pack_workflow.json into n8n and leave it "
    "inactive.",
    "Run Sample local business review snapshots, then Flag rating drops & low-velocity "
    "locations, manually without credentials.",
    "Compare the 3 rows with "
    "local-gbp-review-velocity-ops-pack_expected_output.json.",
    "Replace Sample local business review snapshots with a CSV reader mapped to "
    "location_id, business_name, avg_rating, prior_rating and new_reviews_30d, using "
    "the sample CSV or your own authorized Google Business Profile export, and import "
    "the calculator CSV with formulas enabled.",
]

FAQS = [
    (
        "How do public GBP review velocity and rating drift workflows work?",
        "Three public workflow pages are restated here with their sources, separate "
        "from this offline pack. n8n template 17596 runs weekly review tracking across "
        "the Google local pack and appends star rating and review count to Google "
        "Sheets (https://n8n.io/workflows/17596-track-competitor-google-review-ratings-and-counts-with-apify-and-google-sheets). "
        "AutomationFlows Wf-rev-04 polls GBP every 15 minutes for new reviews, drafts "
        "replies with Claude, auto-posts 4-5 star replies, and sends 1-3 star reviews "
        "to Slack approval (https://automationflows.io/workflow/wf-rev-04-ai-auto-response-gbp-claude). "
        "n8n template 17406 pulls GBP reviews, classifies them with Claude, stores them "
        "in Supabase, and emails a monthly owner digest "
        "(https://n8n.io/workflows/17406-summarize-google-reviews-into-monthly-owner-digests-with-claude-and-supabase).",
    ),
    (
        "What is the Local GBP Review Velocity & Rating Drift Ops Pack?",
        "It is a live Gumroad listing priced at $79 one-time and delivered as a 4.69 KB "
        "ZIP (4,805 bytes). The listing says it contains a 3-node offline n8n workflow, "
        "a 500-row synthetic CSV sample, 3 expected output items, a Notion workspace "
        "blueprint, an ROI calculator CSV and PLAYBOOK.md. Source: "
        "https://benthepythondev.gumroad.com/l/wnqrugm.",
    ),
    (
        "Which locations are labeled rating_drop_alert, low_review_velocity or healthy_growth?",
        "The workflow computes rating_delta = avg_rating - prior_rating rounded to 2 "
        "decimals. It labels a row rating_drop_alert when rating_delta <= -0.2 or "
        "avg_rating < 4.2, otherwise low_review_velocity when new_reviews_30d < 5, and "
        "otherwise healthy_growth. Rating drop is checked before review velocity. "
        "Source: recorded 2026-12-23 workflow audit and "
        "https://benthepythondev.gumroad.com/l/wnqrugm.",
    ),
    (
        "Does the n8n workflow fetch live Google Business Profile data?",
        "No. The workflow audits export rows offline. The listing states no live Google "
        "Business Profile API connection, credentials, feed, scraper, review-request "
        "SMS sender or vendor integration is included, and no live data or vendor "
        "integration is included. Supply your own authorized Google Business Profile "
        "export through a CSV reader. Source: "
        "https://benthepythondev.gumroad.com/l/wnqrugm.",
    ),
    (
        "What is in the 500-row synthetic CSV?",
        "The 500 rows use columns location_id, business_name, avg_rating, prior_rating "
        "and new_reviews_30d, with 4 repeated business and value profiles across 125 "
        "IDs each. avg_rating and prior_rating are star ratings on a 5-star Google "
        "Business Profile scale, rating_delta is stars rounded to 2 decimals, and "
        "new_reviews_30d is a whole review count in the trailing 30-day window. All "
        "rows are synthetic.",
    ),
    (
        "What did the recorded 2026-12-23 test show?",
        "The built-in 3 rows match expected_output.json: LOC-301 has rating_delta -0.4 "
        "and rating_drop_alert, LOC-302 has rating_delta 0 and low_review_velocity, and "
        "LOC-303 has rating_delta 0.1 and healthy_growth. The 500-row sample yields 250 "
        "rating_drop_alert, 125 low_review_velocity and 125 healthy_growth rows, with "
        "rating_delta from -0.4 to 0.1 stars. Verified with node "
        "scripts/run_n8n_code_node.mjs.",
    ),
    (
        "How does a buyer make the first run and pay for the pack?",
        "Open the delivered ZIP, import local-gbp-review-velocity-ops-pack_workflow.json "
        "into n8n, leave it inactive, run Sample local business review snapshots and "
        "Flag rating drops & low-velocity locations manually without credentials, then "
        "compare the 3 rows with expected_output.json. Pay the $79 one-time price at "
        "https://benthepythondev.gumroad.com/l/wnqrugm. Gumroad acts as Merchant of "
        "Record and handles EU VAT and sales tax invoices.",
    ),
    (
        "What happens at the threshold boundaries and with empty numeric strings?",
        "rating_delta -0.20 exactly (avg_rating 4.6 vs prior_rating 4.8 with 10 "
        "reviews) gives rating_drop_alert while 4.61 vs 4.8 gives -0.19 and "
        "healthy_growth. avg_rating 4.2 exactly with delta 0 and 5 reviews gives "
        "healthy_growth while 4.19 gives rating_drop_alert. new_reviews_30d 4 gives "
        "low_review_velocity while 5 gives healthy_growth. Empty numeric strings coerce "
        "to 0, so empty avg_rating and prior_rating with new_reviews_30d 0 return "
        "rating_delta 0 and rating_drop_alert. Out-of-range avg_rating 6 is accepted; "
        "missing location_id or business_name, non-numeric values or negative "
        "new_reviews_30d throw 'Require location_id, business_name, numeric avg_rating, "
        "prior_rating, and non-negative new_reviews_30d'.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, sales counts, benchmark numbers or "
        "performance results. The 250, 125 and 125 counts are recorded offline fixture "
        "output from the 2026-12-23 workflow audit, not a performance claim.",
    ),
]

RELATED = [
    (
        "All Listingrail Ops Packs",
        f"{SITE_ORIGIN}/packs/",
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "Local SEO & AEO Agency Audit Pack",
        LOCAL_SEO_GUIDE_URL,
        "Another Listingrail buyer guide for local SEO and AEO audit operations. Separate product.",
    ),
    (
        "Google Business Profile API review data documentation",
        "https://developers.google.com/my-business/content/review-data",
        "Official Google documentation for the live GBP API. Not included in this offline pack.",
    ),
    (
        "Gumroad seller profile",
        "https://benthepythondev.gumroad.com/",
        "Seller catalog that links the wnqrugm listing from the seller profile.",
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
                "name": PRODUCT_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, CSV",
                "url": CANONICAL,
                "downloadUrl": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Buyer-answer guide and sample preview for the Local GBP Review Velocity "
                    "& Rating Drift Ops Pack Gumroad listing (/l/wnqrugm): $79 one-time "
                    "4.69 KB ZIP (4,805 bytes) with an offline 3-node n8n workflow that "
                    "computes rating_delta = avg_rating - prior_rating rounded to 2 "
                    "decimals and labels multi-location Google Business Profile export rows "
                    "rating_drop_alert when rating_delta <= -0.2 or avg_rating < 4.2, "
                    "otherwise low_review_velocity when new_reviews_30d < 5, and otherwise "
                    "healthy_growth. Includes 500 synthetic rows, 3 verified expected "
                    "output items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md. "
                    "All location review rows are synthetic; no live Google Business "
                    "Profile API connection, credentials, feed, scraper, review-request "
                    "SMS sender or vendor integration is included."
                ),
                "featureList": [
                    "Price shown on the live listing: $79 one-time digital ZIP (4.69 KB, 4,805 bytes).",
                    *[f"{head}: {body}" for head, body in DELIVERABLES],
                    f"Verified workflow rules ({AUDIT_DAY} audit): rating_delta = avg_rating - prior_rating rounded to 2 decimals; rating_drop_alert when rating_delta <= -0.2 or avg_rating < 4.2; low_review_velocity when new_reviews_30d < 5; healthy_growth otherwise; rating drop checked first.",
                    f"Recorded tested example ({AUDIT_DAY} audit): built-in 3 rows match expected_output.json (LOC-301 rating_delta -0.4 rating_drop_alert, LOC-302 rating_delta 0 low_review_velocity, LOC-303 rating_delta 0.1 healthy_growth); 500-row sample yields 250 rating_drop_alert, 125 low_review_velocity and 125 healthy_growth.",
                    "All location review rows are synthetic; no live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration is included.",
                    "No reviews, ratings or performance numbers are claimed on this page.",
                ],
                "offers": {
                    "@type": "Offer",
                    "url": GUMROAD_URL,
                    "priceCurrency": "USD",
                    "price": "79.00",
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
    workflow_rows = "".join(
        f'<tr><th scope="row">{esc(name)}</th>'
        f'<td data-label="What it does">{esc(fact)}</td>'
        f'<td data-label="Source"><a href="{esc(url)}" rel="noopener">{esc(label)}</a>'
        f'<br><span class="source-line">{esc(url)}</span></td></tr>'
        for name, fact, url, label in WORKFLOW_FACTS
    )
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p>Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    fixture_rows = "".join(
        f'<tr><th scope="row"><code>{esc(location_id)}</code></th>'
        f'<td data-label="business_name">{esc(business_name)}</td>'
        f'<td data-label="avg_rating" class="num">{esc(avg_rating)}</td>'
        f'<td data-label="prior_rating" class="num">{esc(prior_rating)}</td>'
        f'<td data-label="new_reviews_30d" class="num">{esc(new_reviews_30d)}</td></tr>'
        for location_id, business_name, avg_rating, prior_rating, new_reviews_30d in FIXTURE_ROWS
    )
    output_rows = "".join(
        f'<tr><th scope="row"><code>{esc(location_id)}</code></th>'
        f'<td data-label="rating_delta" class="num">{esc(rating_delta)}</td>'
        f'<td data-label="Status"><span class="status-tag status-{esc(status)}">{esc(status)}</span></td>'
        f'<td data-label="reason"><code>{esc(reason)}</code></td></tr>'
        for location_id, rating_delta, status, reason in OUTPUT_ITEMS
    )
    edge_rows = "".join(
        f'<tr><th scope="row">{esc(rule)}</th><td data-label="Threshold">{esc(threshold)}</td>'
        f'<td data-label="Tested boundary and result">{esc(boundary)}</td></tr>'
        for rule, threshold, boundary in EDGE_ROWS
    )
    distribution_rows = "".join(
        f'<tr><th scope="row"><span class="status-tag status-{esc(label)}">{esc(label)}</span></th>'
        f'<td data-label="Rows in the 500-row sample" class="num">{esc(count)}</td></tr>'
        for label, count in SAMPLE_DISTRIBUTION
    )
    deliverable_items = "".join(
        f"<li><strong>{esc(head)}:</strong> {esc(body)}</li>" for head, body in DELIVERABLES
    )
    competitor_rows = "".join(
        f'<tr><th scope="row"><a href="{esc(url)}" rel="noopener">{esc(name)}</a></th>'
        f'<td data-label="Price on 2026-12-23">{esc(price)}</td>'
        f'<td data-label="What it covers">{esc(covers)}</td>'
        f'<td data-label="Difference from this $79 pack">{esc(diff)}</td></tr>'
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
    .status-healthy_growth {{ color: var(--ok); }}
    .status-low_review_velocity {{ color: var(--warn); }}
    .status-rating_drop_alert {{ color: var(--ink-muted); }}
    .ledger-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .ledger-head h3 {{ margin: 0; }}
    .ledger-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    .compare-table th:first-child {{ width: 22%; min-width: 180px; overflow-wrap: normal; word-break: normal; }}
    .compare-table td {{ width: 26%; }}
    .explain-table th:first-child {{ min-width: 230px; overflow-wrap: normal; word-break: normal; }}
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
      .explain-table th:first-child {{ min-width: 0; overflow-wrap: anywhere; }}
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
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> (checked {TODAY}) and the recorded 2026-12-23 delivered-workflow audit.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Local GBP Review Velocity &amp; Rating Drift Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#tested-example">See the tested 3-row sample</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">${PACK_PRICE_USD}</span>
          <span class="spec-term">One-time payment &middot; 4.69 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>Local GBP Review Velocity &amp; Rating Drift Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/wnqrugm</a></dd>
          <dt>Workflow</dt><dd>3-node offline n8n review audit</dd>
          <dt>Rating drop rule</dt><dd>delta &lt;= -0.2 or avg &lt; 4.2</dd>
          <dt>Velocity rule</dt><dd>fewer than 5 new reviews in 30 days</dd>
          <dt>Sample dataset</dt><dd>500 synthetic rows, 5 columns</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing and recorded 2026-12-23 workflow audit. No reviews, ratings or sales numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">$79</span><span class="proof-lbl">One-time Gumroad price</span></div>
    <div class="proof-cell"><span class="proof-val">4.69 KB</span><span class="proof-lbl">ZIP archive (4,805 bytes)</span></div>
    <div class="proof-cell"><span class="proof-val">3 nodes</span><span class="proof-lbl">Offline n8n workflow</span></div>
    <div class="proof-cell"><span class="proof-val">500 rows</span><span class="proof-lbl">Synthetic CSV sample</span></div>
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
          <p>Someone searching for the best local GBP review velocity rating drift ops n8n workflow template needs a plain answer grounded in the live $79 listing and a tested sample, not unsupported rankings. This server-rendered Listingrail page restates what the listing claims, shows the 3 verified expected output items and the 500-row sample labels, states the limits, lists first-use steps and links directly to Gumroad checkout.</p>
          <p>The listing says it is an offline n8n workflow that audits multi-location Google Business Profile exports for rating drops and stalled 30-day review velocity. It does not include live Google Business Profile API credentials or a review-request SMS sender, and no live data or vendor integration is included. All 500 sample rows are synthetic.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, <a href="{GUMROAD_ROBOTS_URL}" rel="noopener">Gumroad robots.txt</a> and the recorded 2026-12-23 workflow audit.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="facts" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY}, the recorded 2026-12-23 delivered-workflow audit, or the three linked public workflow pages in the GBP review workflow section below. Each card pairs the fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="explain-gbp" aria-labelledby="explain-gbp-h">
    <div class="wrap">
      <h2 id="explain-gbp-h">GBP review velocity and rating drift in public workflows</h2>
      <p class="sample-note">These three public workflow pages show different ways teams handle Google Business Profile review tracking, replies and monthly digests. They are separate from the $79 offline pack on this page. Each row restates only the fact attributed to its linked source.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table explain-table">
            <thead>
              <tr>
                <th scope="col">Public workflow</th>
                <th scope="col">What it does</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
              {workflow_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: the three linked public workflow pages. No reviews, ratings or performance numbers are claimed here, and these workflows are not included in the paid pack.</p>
      </div>
    </div>
  </section>

  <section class="band" id="tested-example" aria-labelledby="tested-h">
    <div class="wrap">
      <h2 id="tested-h">Sample preview: how the workflow labels 3 built-in rows and 500 synthetic rows</h2>
      <p class="sample-note">The recorded 2026-12-23 audit ran the delivered Code node Flag rating drops &amp; low-velocity locations offline with node scripts/run_n8n_code_node.mjs against the built-in 3-row fixture, sample_500.csv, and boundary, zero-review, empty-string, out-of-range and invalid fixtures. This section restates those results; it does not reproduce the paid workflow JSON or CSV.</p>

      <div class="panel-sheet">
        <div class="ledger-head">
          <h3>Built-in fixture rows (Sample local business review snapshots)</h3>
          <span class="ledger-tag">3 rows</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">location_id</th>
                <th scope="col">business_name</th>
                <th scope="col">avg_rating</th>
                <th scope="col">prior_rating</th>
                <th scope="col">new_reviews_30d</th>
              </tr>
            </thead>
            <tbody>
              {fixture_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Source: recorded 2026-12-23 audit of the delivered workflow node and the live <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>.</p>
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
                <th scope="col">location_id</th>
                <th scope="col">rating_delta</th>
                <th scope="col">Status</th>
                <th scope="col">reason</th>
              </tr>
            </thead>
            <tbody>
              {output_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">LOC-301 dropped 0.4 stars, which is at or below -0.2; LOC-302 has 2 new reviews in 30 days, below 5; LOC-303 holds 4.8 stars, delta 0.1 and 18 new reviews. Source: recorded 2026-12-23 audit.</p>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Inclusive threshold rules and tested boundaries</h3>
          <span class="ledger-tag">-0.2 delta, 4.2 stars, 5 reviews</span>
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
        <p class="source-line">Source: recorded 2026-12-23 audit of the delivered workflow node with node scripts/run_n8n_code_node.mjs.</p>
      </div>

      <div class="two-col" style="margin-top:26px">
        <div class="panel-sheet">
          <div class="ledger-head">
            <h3>Recorded 500-row sample distribution</h3>
            <span class="ledger-tag">500 rows total</span>
          </div>
          <div class="table-wrap">
            <table class="ledger-table">
              <thead>
                <tr>
                  <th scope="col">Output label</th>
                  <th scope="col">Rows in the 500-row sample</th>
                </tr>
              </thead>
              <tbody>
                {distribution_rows}
              </tbody>
            </table>
          </div>
          <p class="source-line">Running the same node over sample_500.csv yields 500 labeled rows with rating_delta from -0.4 to 0.1 stars. Counts are offline fixture output, not a benchmark or performance result.</p>
        </div>
        <div class="panel-sheet">
          <h3>Package manifest named on the live listing</h3>
          <ul class="check-list">
            {deliverable_items}
          </ul>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}. The listing reports a 4.69 KB ZIP, 4,805 bytes.</p>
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
          <p>The live listing presents the pack as an offline workflow kit for Agency SEO Ops teams, not a hosted review-management portal or scraping service. It says the workflow audits multi-location Google Business Profile exports for rating drops and stalled 30-day review velocity, that all location review rows are synthetic, and that no live Google Business Profile API credentials or review-request SMS sender is included and no live data or vendor integration is included. It states that Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout, that the listing has no recurring billing fields, and that the pack was designed with the help of AI tools and verified in code.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
        <div class="panel-sheet">
          <h3>What this preview does not reproduce</h3>
          <p>This page lists the file names and restates the tested fixture results as a preview. It does not reproduce the paid workflow JSON, the 500-row CSV, the Notion blueprint, the ROI calculator CSV or PLAYBOOK.md. Confirm current price and contents on the live listing before checkout.</p>
          <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="compare" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Related local SEO and review tools checked on 2026-12-23</h2>
      <p class="sample-note">Six other Gumroad listings in local SEO, review response and automation were checked on 2026-12-23 to answer the "best" part of the prompt with sourced facts rather than a ranking. None is a substitute for this offline multi-location rating drift and 30-day review velocity audit; each covers a different job. Prices and descriptions are as shown on each listing on 2026-12-23, and no claim is made that one option is better.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table compare-table">
            <thead>
              <tr>
                <th scope="col">Listing</th>
                <th scope="col">Price on 2026-12-23</th>
                <th scope="col">What it covers</th>
                <th scope="col">Difference from this $79 pack</th>
              </tr>
            </thead>
            <tbody>
              {competitor_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: each linked Gumroad listing, read on 2026-12-23, and the recorded competitor research in the 2026-12-23 audit.</p>
      </div>
      <div class="two-col" style="margin-top:22px">
        <div class="panel-sheet">
          <h3>Pick this pack when</h3>
          <p>You want an offline 3-node n8n workflow that audits multi-location Google Business Profile export rows for rating drops (rating_delta at or below -0.2 or avg_rating below 4.2) and stalled 30-day review velocity (new_reviews_30d below 5), with 500 synthetic sample rows, 3 expected output items and a Notion blueprint. No live feed or vendor integration is included.</p>
        </div>
        <div class="panel-sheet">
          <h3>Pick a listed alternative when</h3>
          <p>You need review response automation, a WhatsApp review-request setup, an Obsidian knowledge base, a static GBP audit checklist, a French-language review analyst or a broader SEO n8n library. Check each linked listing for current price and contents.</p>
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
          <p class="source-line">Source: the first-use steps on the <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> and the recorded 2026-12-23 audit.</p>
        </div>
        <div class="panel-sheet">
          <h3>Path to payment</h3>
          <p>Direct checkout on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> at $79 one-time with instant digital ZIP download (4.69 KB, 4,805 bytes). Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout. The live listing has no recurring billing fields (is_recurring_billing false, recurrences null).</p>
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
            <li><strong>Offline and synthetic only.</strong> All location review rows are synthetic. No live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration is included.</li>
            <li><strong>Not a live monitoring or alert service.</strong> The workflow audits export rows offline. The listing says it is an offline n8n workflow and no live data or vendor integration is included.</li>
            <li><strong>Units and windows.</strong> avg_rating and prior_rating are star ratings on a 5-star Google Business Profile scale, rating_delta is stars rounded to 2 decimals, and new_reviews_30d is a whole review count in the trailing 30-day window. Thresholds are inclusive where the code uses &lt;= and &lt;.</li>
            <li><strong>Empty numeric strings and bad ranges.</strong> Empty numeric strings coerce to 0 in JavaScript and can produce rating_delta 0 and rating_drop_alert when avg_rating becomes 0. Only finiteness is checked, so out-of-range avg_rating 6 is accepted. Missing location_id or business_name, non-numeric values or negative new_reviews_30d throw "Require location_id, business_name, numeric avg_rating, prior_rating, and non-negative new_reviews_30d".</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Gaps in the listing and this page</h3>
          <ul class="check-list limits-list">
            <li><strong>No live data source.</strong> The listing does not include a live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration. Buyers supply their own authorized export through a CSV reader.</li>
            <li><strong>No reviews or invented numbers.</strong> This page states no reviews, ratings, sales counts, benchmark numbers or performance results. The 3 expected items and the 500-row label counts are recorded offline fixture output.</li>
            <li><strong>No ranking claim.</strong> The six related Gumroad listings compared above are sourced descriptions checked on 2026-12-23. This page does not rank them or claim a "best" pick.</li>
            <li><strong>No Gumroad copy edit.</strong> The Gumroad listing title, description and tags were not edited for this page. Confirm current price and contents on the live listing before checkout.</li>
          </ul>
        </div>
      </div>
      <p class="spec-note">If you need live Google Business Profile review monitoring or SMS requests, this $79 listing does not claim to provide them. The listing is a 3-node offline n8n audit with synthetic sample data. Check the live Gumroad listing before checkout.</p>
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
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Local GBP Review Velocity &amp; Rating Drift Ops Pack on Gumroad</a>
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
        CANONICAL,
        PRODUCT_NAME,
        "HTTP 200",
        "Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot are allowed on /l/*",
        "$79",
        "4.69 KB",
        "4,805 bytes",
        "3-node offline n8n",
        "500 synthetic rows",
        "location_id",
        "business_name",
        "avg_rating",
        "prior_rating",
        "new_reviews_30d",
        "rating_delta = avg_rating - prior_rating",
        "rating_delta <= -0.2",
        "avg_rating < 4.2",
        "new_reviews_30d < 5",
        "rating_drop_alert",
        "low_review_velocity",
        "healthy_growth",
        "LOC-301",
        "LOC-302",
        "LOC-303",
        "-0.4",
        "0.1",
        "250",
        "125",
        "-0.20",
        "4.2 exactly",
        "4.19",
        "Empty numeric strings coerce to 0",
        "avg_rating 6",
        "Require location_id, business_name, numeric avg_rating, prior_rating, and non-negative new_reviews_30d",
        "local-gbp-review-velocity-ops-pack_workflow.json",
        "local-gbp-review-velocity-ops-pack_sample_500.csv",
        "local-gbp-review-velocity-ops-pack_expected_output.json",
        "local-gbp-review-velocity-ops-pack_calculator.csv",
        "NOTION_TEMPLATE.md",
        "Rating Drop Alerts",
        "Low Velocity Locations",
        "Client GBP Scorecards",
        "PLAYBOOK.md",
        "Run example",
        "Sample local business review snapshots",
        "Flag rating drops & low-velocity locations",
        "run_n8n_code_node.mjs",
        "no live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration is included.",
        "no live data or vendor integration is included",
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
        'id="explain-gbp"',
        'id="tested-example"',
        'id="sample-preview"',
        'id="compare"',
        'id="first-use"',
        'id="limits"',
        'id="related"',
        LOCAL_SEO_GUIDE_URL,
        *[url for _name, _fact, url, _label in WORKFLOW_FACTS],
        *[fact for _name, fact, _url, _label in WORKFLOW_FACTS],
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


def render_legacy_redirect() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(PRODUCT_NAME)} moved</title>
  <link rel="canonical" href="{CANONICAL}">
  <meta name="robots" content="noindex,follow">
  <meta http-equiv="refresh" content="0; url=../{SLUG}/">
  <script>location.replace('../{SLUG}/' + location.search + location.hash);</script>
</head>
<body>
  <p>This page moved to <a href="../{SLUG}/">{esc(PRODUCT_NAME)}</a>.</p>
</body>
</html>
"""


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
    legacy = LEGACY_OUT_DIR / "index.html"
    if args.dry_run:
        print(f"[DRY-RUN] {out.relative_to(ROOT)} ({len(page)} bytes) would be written")
        print(f"[DRY-RUN] {legacy.relative_to(ROOT)} (redirect alias) would be written")
        print("[DRY-RUN] Checks passed: JSON-LD valid, required facts and links present, no em/en dash")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    LEGACY_OUT_DIR.mkdir(parents=True, exist_ok=True)
    legacy.write_text(render_legacy_redirect(), encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({len(page)} bytes)")
    print(f"Wrote {legacy.relative_to(ROOT)} (redirect alias)")


if __name__ == "__main__":
    main()
