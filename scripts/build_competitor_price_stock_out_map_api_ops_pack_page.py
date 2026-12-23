#!/usr/bin/env python3
"""Build the owned buyer-answer and tested-sample page for the
Competitor Price, Stock-Out & MAP & API Ops Pack Gumroad listing (/l/yxynnh),
targeting the buyer prompt "best competitor price, stock-out map api ops n8n workflow template".

Generates:
  packs/best-competitor-price-stock-out-map-api-ops-n8n-workflow-template/index.html

Usage:
  python3 scripts/build_competitor_price_stock_out_map_api_ops_pack_page.py --dry-run
  python3 scripts/build_competitor_price_stock_out_map_api_ops_pack_page.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "best-competitor-price-stock-out-map-api-ops-n8n-workflow-template"
OUT_DIR = ROOT / "packs" / SLUG
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-23"
GTM_ID = "GTM-PQG7BMFT"

CANONICAL = f"{SITE_ORIGIN}/packs/{SLUG}/"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/yxynnh"
GUMROAD_ROBOTS_URL = "https://benthepythondev.gumroad.com/robots.txt"
ECOM_GUIDE_URL = f"{SITE_ORIGIN}/packs/ecommerce-competitor-pricing-sku-audit/"
BEST_BUY_GUIDE_URL = (
    f"{SITE_ORIGIN}/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/"
)
ECOM_CATALOG_URL = f"{SITE_ORIGIN}/packs/ecom-catalog-pricing-pack/"
PACK_HUB_URL = f"{SITE_ORIGIN}/packs/"
N8N_21691_URL = (
    "https://n8n.io/workflows/21691-track-competitor-prices-promos-and-stock-"
    "with-mrscraper-gemini-and-slack"
)
N8N_21414_URL = (
    "https://n8n.io/workflows/21414-monitor-competitor-prices-and-stock-with-"
    "gemini-google-sheets-and-slack-alerts"
)
N8N_23646_URL = (
    "https://n8n.io/workflows/23646-send-weekly-competitor-price-and-stock-"
    "reports-with-apify-openai-and-gmail"
)
N8N_TEMPLATES = [
    (
        "n8n 21691",
        "The n8n 21691 template tracks competitor prices, promos and stock with "
        "MrScraper, Gemini and Slack, logging to Google Sheets.",
        N8N_21691_URL,
    ),
    (
        "n8n 21414",
        "The n8n 21414 template monitors competitor prices and stock with Gemini "
        "and Google Sheets and sends Slack alerts on price moves or stock changes.",
        N8N_21414_URL,
    ),
    (
        "n8n 23646",
        "The n8n 23646 template sends weekly competitor price and stock reports "
        "with Apify, OpenAI and Gmail and can compare against an own-SKU price map.",
        N8N_23646_URL,
    ),
]
PACK_SLUG = SLUG
PACK_PRICE_USD = 119
PRODUCT_NAME = "Competitor Price, Stock-Out & MAP & API Ops Pack"

TITLE = "Competitor Price, Stock-Out & MAP & API Ops Pack ($119)"
META_DESC = (
    "Competitor Price, Stock-Out & MAP & API Ops Pack ($119): offline 3-node n8n MAP and stockout detector, 600-row sample CSV and direct Gumroad checkout."
)

KEYWORDS = [
    "best competitor price, stock-out map api ops n8n workflow template",
    "Competitor Price, Stock-Out & MAP & API Ops Pack",
    "competitor price stock-out MAP API ops pack",
    "competitor price monitoring n8n workflow",
    "MAP violation monitoring n8n",
    "MAP floor breach detector",
    "competitor stock out alert n8n",
    "rival stockout opportunity tracker",
    "competitor price monitoring template",
    "MAP compliance monitoring spreadsheet",
    "n8n competitor price monitor",
    "b2b saas competitor pricing ops",
    "price violation tracker csv",
    "stockout and price monitoring workflow",
    "n8n workflow template competitor pricing",
]

DIRECT_ANSWER = (
    "The live Gumroad listing at https://benthepythondev.gumroad.com/l/yxynnh is a "
    "$119 one-time ZIP for B2B SaaS Ops teams. It contains an offline 3-node n8n "
    "workflow that compares each synthetic row rival_price_usd against map_floor_usd "
    "in the row currency and emits map_gap_usd = rival_price_usd - map_floor_usd, "
    "rounded to 2 decimals. Rows with rival_in_stock false become "
    "rival_out_of_stock_opportunity; in-stock rows with a negative gap become "
    "map_violation; all other rows are compliant_in_stock. The 5.06 KB archive "
    "includes 600 synthetic rows (sku, competitor, map_floor_usd, rival_price_usd, "
    "rival_in_stock, currency), 3 expected output items, a Notion workspace blueprint "
    "(MAP Violations Queue, Rival Stockout Openings, Compliant SKU Matrix), an ROI "
    "calculator CSV and PLAYBOOK.md. map_floor_usd, rival_price_usd and map_gap_usd are "
    "per-unit amounts in the row currency, and currency is trimmed, uppercased and "
    "passed through with no conversion. All pricing rows are synthetic; no live web "
    "scraping, automated repricer integration, live data feed, credentials or vendor "
    "integration is included. No reviews, ratings or performance numbers are claimed."
)

VISIBILITY = [
    (
        "<strong>Live URL:</strong> <a href=\"{url}\" rel=\"noopener\">"
        "benthepythondev.gumroad.com/l/yxynnh</a> returned HTTP 200 on 2026-12-23."
    ).format(url=GUMROAD_URL),
    (
        "<strong>Listing metadata:</strong> the live page title is "
        "&quot;Competitor Price, Stock-Out &amp; MAP &amp; API Ops Pack&quot; (48 chars), "
        "with a 151-char meta description, 2,197 server-rendered text chars, 263 visible "
        "words, one link from the Gumroad seller profile, and Product JSON-LD with "
        "price 119.0 USD, InStock and sku yxynnh. Source: the 2026-12-23 listing audit."
    ),
    (
        "<strong>Indexability:</strong> meta robots is empty, X-Robots-Tag is null, "
        "the page is self-canonical at /l/yxynnh, and Gumroad robots.txt only disallows "
        "/purchases/. Source: <a href=\"{url}\" rel=\"noopener\">Gumroad robots.txt</a>."
    ).format(url=GUMROAD_ROBOTS_URL),
    (
        "<strong>AI and search crawlers:</strong> the 2026-12-23 audit recorded HTTP "
        "200 for Googlebot, Googlebot-Mobile, OAI-SearchBot, PerplexityBot, "
        "Claude-SearchBot and Applebot on /l/yxynnh."
    ),
    (
        "<strong>Gumroad Discover and sitemap:</strong> Discover queries for the 15 "
        "tracked buyer terms returned 0 to 12 products on 2026-12-23 and none returned "
        "yxynnh. The listing was absent from all 14 December 2026 Gumroad sitemap "
        "shards read on 2026-12-23; it was created at 04:08:26Z, after the shard build "
        "window, so absence is recorded as pending the next Gumroad sitemap build, not "
        "as an indexability defect. No rank is claimed."
    ),
    (
        "<strong>Owned buyer-answer page:</strong> before this publish, both the "
        "Listingrail candidate URL and the owned GitHub Pages mirror returned 404 on "
        "2026-12-23. This server-rendered page now restates the live listing facts, "
        "rules, tested sample output and limits."
    ),
]

FACTS = [
    (
        "Price and delivery",
        "$119 one-time with instant digital ZIP download (5.06 KB, 5,186 bytes). "
        "Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices "
        "at checkout. The live listing has no recurring billing fields "
        "(is_recurring_billing false, recurrences null).",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Included files",
        "The archive contains competitor-price-stock-out-map-api-ops-pack_workflow.json, "
        "competitor-price-stock-out-map-api-ops-pack_sample_600.csv, "
        "competitor-price-stock-out-map-api-ops-pack_expected_output.json, "
        "NOTION_TEMPLATE.md, competitor-price-stock-out-map-api-ops-pack_calculator.csv "
        "and PLAYBOOK.md.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Verified workflow rules",
        "An inactive 3-node n8n workflow (Run example, Sample SKU rival pricing rows, "
        "Detect MAP breaches & stockout openings) computes "
        "map_gap_usd = Number((rival_price_usd - map_floor_usd).toFixed(2)). Rows with "
        "rival_in_stock false become rival_out_of_stock_opportunity; in-stock rows with "
        "a negative gap become map_violation; all other rows are compliant_in_stock.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-23 workflow audit",
    ),
    (
        "Recorded test results",
        "The 2026-12-23 audit ran the delivered Code node Detect MAP breaches & "
        "stockout openings offline with node scripts/run_n8n_code_node.mjs. The 3 "
        "built-in rows match expected_output.json exactly, and the 600-row sample CSV "
        "yields 300 map_violation, 150 rival_out_of_stock_opportunity and 150 "
        "compliant_in_stock rows.",
        GUMROAD_URL,
        "Gumroad listing and recorded 2026-12-23 workflow audit",
    ),
    (
        "Offline scope and limits",
        "All pricing rows are synthetic. No live web scraping, automated repricer "
        "integration, live data feed, credentials or vendor integration is included. "
        "The listing says no live data or vendor integration is included.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
    (
        "Tags and process disclosure",
        "Gumroad tags are n8n workflow, csv dataset, automation kit, data template, "
        "b2b ops pack and b2b saas ops. The listing states it was designed with the "
        "help of AI tools and verified in code.",
        GUMROAD_URL,
        "Gumroad listing",
    ),
]

FIXTURE_ROWS = [
    ("SKU-8841", "RivalMart", "89.00", "79.50", "true", "USD"),
    ("SKU-8842", "DirectGear", "68.00", "68.00", "false", "USD"),
    ("SKU-8843", "ShopCraft", "52.00", "54.00", "true", "USD"),
]

OUTPUT_ITEMS = [
    ("SKU-8841", "-9.5", "map_violation"),
    ("SKU-8842", "0", "rival_out_of_stock_opportunity"),
    ("SKU-8843", "2", "compliant_in_stock"),
]

SAMPLE_DISTRIBUTION = [
    ("map_violation", "300"),
    ("rival_out_of_stock_opportunity", "150"),
    ("compliant_in_stock", "150"),
]

EDGE_ROWS = [
    (
        "Gap formula",
        "map_gap_usd = Number((rival_price_usd - map_floor_usd).toFixed(2)).",
        "SKU-8841 gives -9.5; SKU-8842 gives 0; SKU-8843 gives 2. Trailing zeros drop.",
    ),
    (
        "Out-of-stock precedence",
        "rival_in_stock false, including the string false, emits "
        "rival_out_of_stock_opportunity regardless of price gap.",
        "68.00 == 68.00 with rival_in_stock false gives map_gap_usd 0 and "
        "rival_out_of_stock_opportunity; 50.00 against a 42.50 floor with false gives "
        "map_gap_usd -7.5 and rival_out_of_stock_opportunity.",
    ),
    (
        "In-stock boundaries",
        "In-stock rows are map_violation only when map_gap_usd is negative.",
        "Price exactly at the floor gives map_gap_usd 0 and compliant_in_stock; in-stock "
        "below the floor gives map_violation with a negative map_gap_usd.",
    ),
    (
        "Rounding edge",
        "map_gap_usd is rounded to 2 decimals before classification.",
        "A sub-half-cent below-floor difference (49.999 against 50.00) rounds to "
        "map_gap_usd 0 and is classified compliant_in_stock.",
    ),
    (
        "Currency handling",
        "currency is trimmed and uppercased, then passed through per row with no "
        "conversion or cross-currency validation.",
        "Mixed USD, EUR and GBP rows pass. map_floor_usd, rival_price_usd and "
        "map_gap_usd are per-unit amounts in the row currency.",
    ),
    (
        "Required fields",
        "sku, competitor, currency, positive map_floor_usd and positive rival_price_usd.",
        "Missing or blank sku, competitor or currency, non-finite values, or zero or "
        "negative prices throw: Require sku, competitor, currency, positive "
        "map_floor_usd, and positive rival_price_usd",
    ),
]

DELIVERABLES = [
    (
        "3-node offline n8n workflow",
        "competitor-price-stock-out-map-api-ops-pack_workflow.json: inactive workflow "
        "with Run example, Sample SKU rival pricing rows and Detect MAP breaches & "
        "stockout openings. Runs offline without credentials.",
    ),
    (
        "600-row synthetic CSV sample",
        "competitor-price-stock-out-map-api-ops-pack_sample_600.csv: 600 synthetic rows "
        "across sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock and "
        "currency.",
    ),
    (
        "3 verified expected outputs",
        "competitor-price-stock-out-map-api-ops-pack_expected_output.json: 3 items "
        "matching the built-in sample rows (SKU-8841, SKU-8842 and SKU-8843).",
    ),
    (
        "Notion workspace blueprint",
        "NOTION_TEMPLATE.md: views for MAP Violations Queue, Rival Stockout Openings and "
        "Compliant SKU Matrix.",
    ),
    (
        "ROI calculator CSV",
        "competitor-price-stock-out-map-api-ops-pack_calculator.csv: inputs "
        "records/month (600), USD/hour (65.00), minutes saved per record and USD/month, "
        "with hours_saved_per_month = records * minutes / 60 and "
        "net_monthly_savings_usd = hours * rate - monthly_cost.",
    ),
    (
        "Quickstart playbook",
        "PLAYBOOK.md: domain rules, exception handling and instructions for your own "
        "authorized export.",
    ),
]

COMPETITORS = [
    (
        "E-Commerce Competitor Pricing & SKU Audit Pack",
        "https://benthepythondev.gumroad.com/l/oncwp",
        "$59 one-time USD",
        "750-row 16-column SKU audit sheet and 5-node n8n Shopify workflow for margin, "
        "price gap and MAP floor flags.",
        "Different scope: a SKU margin and cost audit, not the offline 3-node "
        "MAP-floor and rival stockout detector.",
    ),
    (
        "Competitor Price Scraper - AI-Powered Price Monitoring Workflow (n8n)",
        "https://automatewithbishal.gumroad.com/l/CompetitorPriceScraper",
        "$4.99 one-time USD",
        "n8n workflow that scrapes competitor price data with OpenAI embeddings, "
        "Supabase vector storage, Anthropic insights and Slack alerts.",
        "Requires a live scraping stack, not an offline synthetic CSV pack.",
    ),
    (
        "Enterprise Competitive Intelligence System (Klue + Crayon Alternative)",
        "https://connorverse736.gumroad.com/l/Klue-Alternative",
        "$50 one-time USD",
        "n8n competitive-intelligence battlecard workflow.",
        "No MAP-floor breach or rival stockout detector.",
    ),
    (
        "E-Commerce AI Automation Workflows for n8n - Shopify Orders, Pricing & Support",
        "https://aiagenttools.gumroad.com/l/e-commerce-ai-agent-pack-inventory-pricing-customer-service",
        "$29 one-time USD",
        "E-commerce AI agent workflow pack for orders, dynamic pricing and support.",
        "Broader live automation, not an offline synthetic CSV pack.",
    ),
    (
        "Warehouse & Inventory Control Bundle (Excel Systems, AI Prompts & Dashboards)",
        "https://logisticssystemshub.gumroad.com/l/Warehouse-Inventory-Control-Bundle",
        "$99 one-time USD",
        "Excel warehouse and inventory control bundle covering stockouts, excess stock "
        "and fulfillment errors.",
        "No n8n workflow or competitor MAP-floor detector.",
    ),
    (
        "The Ultimate N8N Workflow Vault (5670 Workflows)",
        "https://mnwai.gumroad.com/l/zjawei",
        "$27.99 one-time USD",
        "Broad 5,670+ n8n workflow bundle.",
        "Not a specific offline MAP-floor and rival stockout pack.",
    ),
]

FIRST_USE = [
    "Open the delivered competitor-price-stock-out-map-api-ops-pack.zip archive.",
    "Import competitor-price-stock-out-map-api-ops-pack_workflow.json into n8n and "
    "leave it inactive.",
    "Run Sample SKU rival pricing rows, then Detect MAP breaches & stockout openings, "
    "manually without credentials.",
    "Compare the 3 rows with "
    "competitor-price-stock-out-map-api-ops-pack_expected_output.json.",
    "Replace Sample SKU rival pricing rows with a CSV reader mapped to sku, competitor, "
    "map_floor_usd, rival_price_usd, rival_in_stock and currency, using the sample CSV "
    "or your own authorized export.",
    "Import competitor-price-stock-out-map-api-ops-pack_calculator.csv with formula "
    "evaluation enabled and replace C2 to C5 with your own measured numbers.",
]

FAQS = [
    (
        "What is the Competitor Price, Stock-Out & MAP & API Ops Pack?",
        "It is a live Gumroad listing priced at $119 one-time and delivered as a 5.06 KB "
        "ZIP (5,186 bytes). The listing says it contains an offline 3-node n8n workflow, "
        "a 600-row synthetic CSV sample, 3 expected output items, a Notion workspace "
        "blueprint, an ROI calculator CSV and PLAYBOOK.md. Source: "
        "https://benthepythondev.gumroad.com/l/yxynnh.",
    ),
    (
        "What does the n8n workflow compute?",
        "For each row it compares rival_price_usd against map_floor_usd in the row "
        "currency and emits map_gap_usd = rival_price_usd - map_floor_usd rounded to 2 "
        "decimals with Number((rival_price_usd - map_floor_usd).toFixed(2)). Rows with "
        "rival_in_stock false become rival_out_of_stock_opportunity; in-stock rows with "
        "a negative gap become map_violation; all other rows are compliant_in_stock. "
        "Source: recorded 2026-12-23 workflow audit.",
    ),
    (
        "Which rows become rival_out_of_stock_opportunity?",
        "Rows with rival_in_stock false, including the string false. Out-of-stock "
        "precedence applies regardless of the price gap: SKU-8842 at 68.00 against a "
        "68.00 floor gives map_gap_usd 0 and rival_out_of_stock_opportunity, and a 42.50 "
        "rival price against a 50.00 floor with false gives map_gap_usd -7.5 and "
        "rival_out_of_stock_opportunity. Source: recorded 2026-12-23 workflow audit.",
    ),
    (
        "Does the pack scrape live competitor prices or connect to a repricer?",
        "No. All pricing rows are synthetic. The listing states that no live web "
        "scraping, automated repricer integration, live data feed, credentials or vendor "
        "integration is included. Supply your own authorized export through a CSV "
        "reader. Source: https://benthepythondev.gumroad.com/l/yxynnh.",
    ),
    (
        "What is in the 600-row synthetic CSV?",
        "The 600 rows use columns sku, competitor, map_floor_usd, rival_price_usd, "
        "rival_in_stock and currency. Running the delivered Code node over the sample "
        "yields 300 map_violation, 150 rival_out_of_stock_opportunity and 150 "
        "compliant_in_stock rows, with map_gap_usd ranging from -9.5 to 2. All rows are "
        "synthetic.",
    ),
    (
        "What did the recorded 2026-12-23 test show?",
        "The built-in 3 rows match expected_output.json: SKU-8841 has map_gap_usd -9.5 "
        "and signal map_violation, SKU-8842 has map_gap_usd 0 and signal "
        "rival_out_of_stock_opportunity, and SKU-8843 has map_gap_usd 2 and signal "
        "compliant_in_stock. Verified with node scripts/run_n8n_code_node.mjs.",
    ),
    (
        "How are currency and rounding handled at the boundaries?",
        "map_floor_usd, rival_price_usd and map_gap_usd are per-unit amounts in the "
        "row currency. currency is trimmed and uppercased and passed through per row "
        "with no conversion or cross-currency validation, so mixed USD, EUR and GBP rows "
        "pass. A sub-half-cent below-floor difference (49.999 against 50.00) rounds to "
        "map_gap_usd 0 and is classified compliant_in_stock, while an in-stock price "
        "exactly at the floor is compliant_in_stock.",
    ),
    (
        "How does a buyer make the first run and pay for the pack?",
        "Open the delivered ZIP, import "
        "competitor-price-stock-out-map-api-ops-pack_workflow.json into n8n, leave it "
        "inactive, run Sample SKU rival pricing rows and Detect MAP breaches & stockout "
        "openings manually without credentials, then compare the 3 rows with "
        "expected_output.json. Pay the $119 one-time price at "
        "https://benthepythondev.gumroad.com/l/yxynnh. Gumroad acts as Merchant of "
        "Record and handles EU VAT and sales tax invoices.",
    ),
    (
        "What happens when required fields are missing or invalid?",
        "Missing or blank sku, competitor or currency, non-finite values, and zero or "
        "negative map_floor_usd or rival_price_usd throw: Require sku, competitor, "
        "currency, positive map_floor_usd, and positive rival_price_usd. Source: "
        "recorded 2026-12-23 workflow audit.",
    ),
    (
        "Are reviews, ratings or performance numbers shown on this page?",
        "No. This page states no reviews, ratings, sales counts, benchmark numbers or "
        "performance results. The 3 expected items and the 600-row label counts are "
        "recorded offline fixture output from the 2026-12-23 workflow audit, not a "
        "performance claim.",
    ),
    (
        "Which n8n.io templates track competitor prices, promos and stock?",
        "The n8n 21691 template tracks competitor prices, promos and stock with "
        "MrScraper, Gemini and Slack, logging to Google Sheets. The n8n 21414 template "
        "monitors competitor prices and stock with Gemini and Google Sheets and sends "
        "Slack alerts on price moves or stock changes. The n8n 23646 template sends "
        "weekly competitor price and stock reports with Apify, OpenAI and Gmail and can "
        "compare against an own-SKU price map. Sources: "
        + N8N_21691_URL + ", " + N8N_21414_URL + " and " + N8N_23646_URL + ". These are "
        "separate n8n.io workflow templates and are not files in this $119 pack.",
    ),
]

RELATED = [
    (
        "All Listingrail Ops Packs",
        PACK_HUB_URL,
        "Buyer guides and sample previews for one-time n8n, Notion and CSV workflow kits.",
    ),
    (
        "E-Commerce Competitor Pricing & SKU Audit Pack buyer guide",
        ECOM_GUIDE_URL,
        "Related $59 buyer guide for a 750-row SKU margin, price gap and MAP audit with a "
        "5-node Shopify n8n workflow. Separate product; it does not include the "
        "MAP-floor breach or rival stockout rule set.",
    ),
    (
        "Best Buy & Price Change Monitor Ops Pack buyer guide",
        BEST_BUY_GUIDE_URL,
        "Related $79 buyer guide for a Best Buy price-change monitor pack that pairs "
        "with benthepythondev/bestbuy-scraper on Apify. Separate product.",
    ),
    (
        "E-Commerce Competitor Pricing & SKU Audit Pack (visual catalog)",
        ECOM_CATALOG_URL,
        "Related $59 e-commerce pricing pack page with a 16-column schema, 5-node n8n "
        "workflow, MAP floor audit and payback calculator. Separate product.",
    ),
    (
        "Gumroad seller profile",
        "https://benthepythondev.gumroad.com/",
        "Official Gumroad storefront where the live yxynnh listing is published at "
        "$119 one-time.",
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
                    "Buyer-answer guide and tested-sample preview for the Competitor "
                    "Price, Stock-Out & MAP & API Ops Pack Gumroad listing (/l/yxynnh): "
                    "$119 one-time 5.06 KB ZIP (5,186 bytes) with an offline 3-node n8n "
                    "workflow that compares rival_price_usd against map_floor_usd and "
                    "labels rows map_violation, rival_out_of_stock_opportunity or "
                    "compliant_in_stock. Includes 600 synthetic rows, 3 expected output "
                    "items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md. All "
                    "pricing rows are synthetic; no live web scraping, automated "
                    "repricer integration, live data feed, credentials or vendor "
                    "integration is included."
                ),
                "featureList": [
                    "Price shown on the live listing: $119 one-time digital ZIP (5.06 KB, 5,186 bytes).",
                    *[f"{head}: {body}" for head, body in DELIVERABLES],
                    "Verified workflow rules (2026-12-23 audit): map_gap_usd = Number((rival_price_usd - map_floor_usd).toFixed(2)); out-of-stock rows become rival_out_of_stock_opportunity regardless of price gap; in-stock negative gaps become map_violation; all other rows are compliant_in_stock.",
                    "Recorded tested example (2026-12-23 audit): built-in 3 rows match expected_output.json (SKU-8841 map_gap_usd -9.5 map_violation, SKU-8842 0 rival_out_of_stock_opportunity, SKU-8843 2 compliant_in_stock); 600-row sample yields 300 map_violation, 150 rival_out_of_stock_opportunity and 150 compliant_in_stock.",
                ],
                "keywords": ", ".join(KEYWORDS),
                "offers": {
                    "@type": "Offer",
                    "price": "119.00",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "ItemList",
                "name": "Sourced n8n.io templates for competitor price and stock tracking",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": index,
                        "name": f"{label} template",
                        "url": url,
                        "description": fact,
                    }
                    for index, (label, fact, url) in enumerate(N8N_TEMPLATES, start=1)
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in FAQS
                ],
            },
        ],
    }
    return json.dumps(data).replace("</", "<\\/")


def render() -> str:
    visibility_items = "".join(f"<li>{item}</li>" for item in VISIBILITY)
    fact_cards = "".join(
        f'<div class="panel-sheet"><h3>{esc(head)}</h3><p>{esc(body)}</p>'
        f'<p class="source-line">Source: <a href="{esc(url)}" rel="noopener">{esc(label)}</a></p></div>'
        for head, body, url, label in FACTS
    )
    fixture_rows = "".join(
        f"<tr><td>{esc(sku)}</td><td>{esc(competitor)}</td><td>{esc(floor)}</td>"
        f"<td>{esc(rival)}</td><td>{esc(stock)}</td><td>{esc(currency)}</td></tr>"
        for sku, competitor, floor, rival, stock, currency in FIXTURE_ROWS
    )
    output_rows = "".join(
        f'<tr><th scope="row">{esc(sku)}</th><td class="num">{esc(gap)}</td>'
        f'<td><span class="status-tag status-{esc(signal)}">{esc(signal)}</span></td></tr>'
        for sku, gap, signal in OUTPUT_ITEMS
    )
    edge_rows = "".join(
        f'<tr><th scope="row">{esc(rule)}</th><td data-label="Rule">{esc(threshold)}</td>'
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
        f'<td data-label="Price on 2026-12-23">{esc(price)}</td>'
        f'<td data-label="What it covers">{esc(covers)}</td>'
        f'<td data-label="Difference from this $119 pack">{esc(diff)}</td></tr>'
        for name, url, price, covers, diff in COMPETITORS
    )
    n8n_rows = "".join(
        f'<tr><th scope="row"><a href="{esc(url)}" rel="noopener">{esc(label)} template</a></th>'
        f'<td data-label="What the template covers">{esc(fact)}</td>'
        f'<td data-label="Source"><a href="{esc(url)}" rel="noopener">{esc(url)}</a></td></tr>'
        for label, fact, url in N8N_TEMPLATES
    )
    first_use_items = "".join(f"<li>{esc(step)}</li>" for step in FIRST_USE)
    related_cards = "".join(
        f'<div class="panel-sheet"><h3><a href="{esc(url)}">{esc(name)}</a></h3>'
        f"<p>{esc(desc)}</p></div>"
        for name, url, desc in RELATED
    )
    faq_html = "".join(
        f"<details class='faq-item'><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
        for q, a in FAQS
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
    .status-map_violation {{ color: var(--warn); }}
    .status-rival_out_of_stock_opportunity {{ color: var(--ok); }}
    .status-compliant_in_stock {{ color: var(--ink-muted); }}
    .ledger-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }}
    .ledger-head h3 {{ margin: 0; }}
    .ledger-tag {{ font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }}
    .num {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}
    .n8n-table th[scope="row"] {{ white-space: nowrap; }}
    .source-line {{ margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }}
    .compare-table th:first-child {{ width: 22%; min-width: 180px; overflow-wrap: normal; word-break: normal; }}
    .compare-table td {{ width: 26%; }}
    .map-check {{ background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }}
    .map-check h3 {{ margin: 0 0 8px; }}
    .map-check .hint {{ margin: 0 0 16px; font-size: 0.9rem; color: var(--ink-muted); }}
    .map-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 16px; }}
    .map-field label {{ display: block; font-size: 0.82rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }}
    .map-field input, .map-field select {{ width: 100%; min-height: 44px; padding: 8px 10px; border: 2px solid var(--rule); background: var(--paper); color: var(--ink); font-family: var(--font-mono); font-size: 0.92rem; }}
    .map-output {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; border-top: 2px solid var(--rule); padding-top: 14px; }}
    .map-output strong {{ display: block; font-family: var(--font-mono); font-size: 1.15rem; font-variant-numeric: tabular-nums; }}
    .map-output span {{ display: block; font-size: 0.82rem; color: var(--ink-muted); }}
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
          <p class="answer-src">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a> (checked {TODAY}) and the recorded 2026-12-23 delivered-workflow audit.</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Competitor Price, Stock-Out &amp; MAP &amp; API Ops Pack on Gumroad</a>
          <a class="btn-secondary" href="#tested-example">See the tested 3-row sample</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified listing facts">
        <div class="spec-box-head">
          <span class="spec-price">${PACK_PRICE_USD}</span>
          <span class="spec-term">One-time payment &middot; 5.06 KB ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Pack</dt><dd>Competitor Price, Stock-Out &amp; MAP &amp; API Ops Pack</dd>
          <dt>Live store</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/yxynnh</a></dd>
          <dt>Workflow</dt><dd>3-node offline n8n detector</dd>
          <dt>Gap rule</dt><dd>rival price minus MAP floor</dd>
          <dt>Stockout rule</dt><dd>out-of-stock takes precedence</dd>
          <dt>Sample dataset</dt><dd>600 synthetic rows, 6 columns</dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Gumroad listing</a>
        <p class="spec-note">Facts restated from the live Gumroad listing and recorded 2026-12-23 workflow audit. No reviews, ratings or sales numbers are claimed here.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">$119</span><span class="proof-lbl">One-time Gumroad price</span></div>
    <div class="proof-cell"><span class="proof-val">5.06 KB</span><span class="proof-lbl">ZIP archive (5,186 bytes)</span></div>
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
          <p>Someone searching for the best competitor price, stock-out map api ops n8n workflow template needs a plain answer grounded in the live $119 listing and a tested sample, not unsupported rankings. This server-rendered Listingrail page restates what the listing claims, shows the 3 verified expected output items and the 600-row sample labels, states the limits, lists first-use steps and links directly to Gumroad checkout.</p>
          <p>The listing says it flags competitor prices below the MAP floor and highlights rival out-of-stock SKUs. It does not scrape live competitor sites or connect to a repricer, and it includes no live data or vendor integration. All 600 sample rows are synthetic.</p>
          <p class="source-line">Sources: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, <a href="{GUMROAD_ROBOTS_URL}" rel="noopener">Gumroad robots.txt</a> and the recorded 2026-12-23 workflow audit.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="facts" aria-labelledby="facts-h">
    <div class="wrap">
      <h2 id="facts-h">Sourced facts behind this guide</h2>
      <p class="lede">Every factual claim on this page comes from the live Gumroad listing checked on {TODAY} or the recorded 2026-12-23 delivered-workflow audit. Each card pairs the fact with its source URL.</p>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(320px,1fr))">
        {fact_cards}
      </div>
    </div>
  </section>

  <section class="band" id="tested-example" aria-labelledby="tested-h">
    <div class="wrap">
      <h2 id="tested-h">Sample preview: how the workflow labels 3 built-in rows and 600 synthetic rows</h2>
      <p class="sample-note">The recorded 2026-12-23 audit ran the delivered Code node Detect MAP breaches &amp; stockout openings offline with node scripts/run_n8n_code_node.mjs against the built-in 3-row fixture, sample_600.csv, and boundary and invalid fixtures. This section restates those results; it does not reproduce the paid workflow JSON or CSV.</p>

      <div class="panel-sheet">
        <div class="ledger-head">
          <h3>Built-in fixture rows (Sample SKU rival pricing rows)</h3>
          <span class="ledger-tag">3 rows</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">sku</th>
                <th scope="col">competitor</th>
                <th scope="col">map_floor_usd</th>
                <th scope="col">rival_price_usd</th>
                <th scope="col">rival_in_stock</th>
                <th scope="col">currency</th>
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
                <th scope="col">sku</th>
                <th scope="col">map_gap_usd</th>
                <th scope="col">signal</th>
              </tr>
            </thead>
            <tbody>
              {output_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">SKU-8841 is in stock at 79.50 against an 89.00 floor, giving map_gap_usd -9.5 and map_violation. SKU-8842 is out of stock and becomes rival_out_of_stock_opportunity with map_gap_usd 0. SKU-8843 is in stock above the floor, giving map_gap_usd 2 and compliant_in_stock. Source: recorded 2026-12-23 audit.</p>
      </div>

      <div class="two-col" style="margin-top:26px">
        <div class="map-check" id="map-gap-check">
          <h3>Test the exact MAP gap and stockout rule</h3>
          <p class="hint">Pre-filled with built-in row SKU-8841. This reproduces the delivered Code node arithmetic in your browser without sending data anywhere.</p>
          <form id="map-check-form" novalidate>
            <div class="map-grid">
              <div class="map-field"><label for="mc-floor">MAP floor (USD)</label><input id="mc-floor" name="map_floor_usd" type="number" step="0.01" min="0.01" value="89.00"></div>
              <div class="map-field"><label for="mc-rival">Rival price (USD)</label><input id="mc-rival" name="rival_price_usd" type="number" step="0.01" min="0.01" value="79.50"></div>
              <div class="map-field"><label for="mc-stock">Rival in stock</label><select id="mc-stock" name="rival_in_stock"><option value="true" selected>true (in stock)</option><option value="false">false (out of stock)</option></select></div>
            </div>
            <div class="map-output" aria-live="polite">
              <div><strong id="mc-gap">-9.5</strong><span>map_gap_usd</span></div>
              <div><strong id="mc-signal">map_violation</strong><span>signal</span></div>
              <div><strong id="mc-note">In stock and below the MAP floor.</strong><span>rule result</span></div>
            </div>
          </form>
        </div>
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
          <p class="source-line">Running the same Code node over sample_600.csv yields 600 labeled rows with map_gap_usd from -9.5 to 2. Counts are offline fixture output, not a benchmark or performance result.</p>
        </div>
      </div>

      <div class="panel-sheet" style="margin-top:26px">
        <div class="ledger-head">
          <h3>Workflow rules and tested boundaries</h3>
          <span class="ledger-tag">MAP gap, stockout precedence, rounding</span>
        </div>
        <div class="table-wrap">
          <table class="ledger-table">
            <thead>
              <tr>
                <th scope="col">Rule</th>
                <th scope="col">Rule detail</th>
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

      <div class="panel-sheet" style="margin-top:26px">
        <h3>Package manifest named on the live listing</h3>
        <ul class="check-list">
          {deliverable_items}
        </ul>
        <p class="source-line">Source: <a href="{GUMROAD_URL}" rel="noopener">Gumroad listing</a>, checked {TODAY}. The listing reports a 5.06 KB ZIP, 5,186 bytes.</p>
      </div>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Sample preview scope and disclosure</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What the live listing says</h3>
          <p>The live listing presents the pack as an offline workflow kit for B2B SaaS Ops teams, not a hosted competitor price scraper or repricer. It says the workflow flags competitor prices below your MAP floor and highlights rival out-of-stock SKUs for margin recovery, and that no live web scraping, automated repricer integration, live data feed, credentials or vendor integration is included. It states that Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout, that the listing has no recurring billing fields, and that the pack was designed with the help of AI tools and verified in code.</p>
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
      <h2 id="compare-h">Related pricing and automation listings checked on 2026-12-23</h2>
      <p class="sample-note">Six other Gumroad listings in competitor pricing, inventory and n8n automation were checked on 2026-12-23 to answer the "best" part of the prompt with sourced facts rather than a ranking. None is a substitute for this offline MAP-floor and rival stockout detector; each covers a different job. Prices and descriptions are as shown on each listing on 2026-12-23, and no claim is made that one option is better.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table compare-table">
            <thead>
              <tr>
                <th scope="col">Listing</th>
                <th scope="col">Price on 2026-12-23</th>
                <th scope="col">What it covers</th>
                <th scope="col">Difference from this $119 pack</th>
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
          <p>You want an offline 3-node n8n workflow that compares rival_price_usd against map_floor_usd and separates MAP-floor breaches, rival stockout openings and compliant SKUs, with 600 synthetic sample rows, 3 expected output items and a Notion blueprint. No live feed, scraper or vendor integration is included.</p>
        </div>
        <div class="panel-sheet">
          <h3>Pick a listed alternative when</h3>
          <p>You need live competitor scraping with AI alerts, a broader n8n automation bundle, an Excel warehouse inventory system or a separate SKU margin audit. Check each linked listing for current price and contents.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="n8n-templates" aria-labelledby="n8n-h">
    <div class="wrap">
      <h2 id="n8n-h">Store, API and stock-out coverage in n8n.io workflow templates</h2>
      <p class="sample-note">Three separate n8n.io workflow templates cover competitor prices, promos and stock. Each fact below is restated from its source page, checked on {TODAY}; these templates are not included in this $119 pack and no ranking, review, rating or usage number is claimed for them.</p>
      <div class="panel-sheet">
        <div class="table-wrap">
          <table class="ledger-table n8n-table">
            <thead>
              <tr>
                <th scope="col">n8n.io template</th>
                <th scope="col">What the template covers</th>
                <th scope="col">Source</th>
              </tr>
            </thead>
            <tbody>
              {n8n_rows}
            </tbody>
          </table>
        </div>
        <p class="source-line">Sources: each linked n8n.io workflow page, read on {TODAY}.</p>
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
          <p>Direct checkout on <a href="{GUMROAD_URL}" rel="noopener">{GUMROAD_URL}</a> at $119 one-time with instant digital ZIP download (5.06 KB, 5,186 bytes). Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices at checkout. The live listing has no recurring billing fields (is_recurring_billing false, recurrences null).</p>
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
            <li><strong>Offline and synthetic only.</strong> All pricing rows are synthetic. No live web scraping, automated repricer integration, live data feed, credentials or vendor integration is included.</li>
            <li><strong>Not a live scraper or repricer.</strong> The workflow runs offline in n8n on synthetic rows or your own authorized CSV export. Supply your own data through a CSV reader.</li>
            <li><strong>Raw currency comparison.</strong> map_floor_usd, rival_price_usd and map_gap_usd are compared and emitted per row in the row currency with no FX conversion or cross-currency validation.</li>
            <li><strong>Rounding behavior.</strong> map_gap_usd is rounded to 2 decimals before classification, so a sub-half-cent below-floor difference (49.999 against 50.00) becomes compliant_in_stock.</li>
            <li><strong>Required fields.</strong> Missing or blank sku, competitor or currency, non-finite values, and zero or negative map_floor_usd or rival_price_usd throw: Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd.</li>
          </ul>
        </div>
        <div class="panel-sheet">
          <h3>Gaps in the listing and this page</h3>
          <ul class="check-list limits-list">
            <li><strong>No live data source.</strong> The listing does not include a live competitor price scraper, repricer, API feed, credentials or vendor integration. Buyers supply their own authorized export through a CSV reader.</li>
            <li><strong>No reviews or invented numbers.</strong> This page states no reviews, ratings, sales counts, benchmark numbers or performance results. The 3 expected items and the 600-row label counts are recorded offline fixture output.</li>
            <li><strong>No ranking claim.</strong> The six related Gumroad listings compared above are sourced descriptions checked on 2026-12-23. This page does not rank them or claim a "best" pick.</li>
            <li><strong>No Gumroad copy edit.</strong> The Gumroad listing title, description and tags were not edited for this page. Confirm current price and contents on the live listing before checkout.</li>
          </ul>
        </div>
      </div>
      <p class="spec-note">If you need live competitor scraping or automated repricing, this $119 listing does not claim to provide them. The listing is a 3-node offline n8n workflow with synthetic sample data. Check the live Gumroad listing before checkout.</p>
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
        <a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-pack-slug="{PACK_SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Open Competitor Price, Stock-Out &amp; MAP &amp; API Ops Pack on Gumroad</a>
        <a class="btn-secondary" href="{PACK_HUB_URL}">Compare ops packs</a>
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
<script>
  (function () {{
    'use strict';
    var form = document.getElementById('map-check-form');
    if (!form) return;
    var floorInput = document.getElementById('mc-floor');
    var rivalInput = document.getElementById('mc-rival');
    var stockInput = document.getElementById('mc-stock');
    var gapOut = document.getElementById('mc-gap');
    var signalOut = document.getElementById('mc-signal');
    var noteOut = document.getElementById('mc-note');
    function update() {{
      var floor = parseFloat(floorInput.value);
      var rival = parseFloat(rivalInput.value);
      if (!(floor > 0) || !(rival > 0)) {{
        gapOut.textContent = 'n/a';
        signalOut.textContent = 'input error';
        noteOut.textContent = 'Require positive map_floor_usd and rival_price_usd.';
        return;
      }}
      var gap = Number((rival - floor).toFixed(2));
      var inStock = stockInput.value === 'true';
      var signal;
      var note;
      if (!inStock) {{
        signal = 'rival_out_of_stock_opportunity';
        note = 'Out of stock takes precedence regardless of price gap.';
      }} else if (gap < 0) {{
        signal = 'map_violation';
        note = 'In stock and below the MAP floor.';
      }} else {{
        signal = 'compliant_in_stock';
        note = 'In stock at or above the MAP floor.';
      }}
      gapOut.textContent = String(gap);
      signalOut.textContent = signal;
      noteOut.textContent = note;
    }}
    form.addEventListener('input', update);
    update();
  }})();
</script>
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
        "best competitor price, stock-out map api ops n8n workflow template",
        "HTTP 200",
        "Googlebot, Googlebot-Mobile, OAI-SearchBot, PerplexityBot, Claude-SearchBot and Applebot",
        "$119",
        "5.06 KB",
        "5,186 bytes",
        "3-node offline n8n workflow",
        "600 synthetic rows",
        "rival_in_stock",
        "map_floor_usd",
        "rival_price_usd",
        "map_gap_usd",
        "currency",
        "map_violation",
        "rival_out_of_stock_opportunity",
        "compliant_in_stock",
        "SKU-8841",
        "SKU-8842",
        "SKU-8843",
        "-9.5",
        "300",
        "150",
        "expected_output.json",
        "NOTION_TEMPLATE.md",
        "MAP Violations Queue",
        "Rival Stockout Openings",
        "Compliant SKU Matrix",
        "competitor-price-stock-out-map-api-ops-pack_workflow.json",
        "PLAYBOOK.md",
        "no live web scraping, automated repricer integration, live data feed, credentials or vendor integration is included.",
        "no live data or vendor integration",
        "First successful use and path to payment",
        "Limits: what the listing does not include or claim",
        "Direct buyer answer",
        "FAQPage",
        "BreadcrumbList",
        "SoftwareApplication",
        "ItemList",
        "Store, API and stock-out coverage in n8n.io workflow templates",
        N8N_21691_URL,
        N8N_21414_URL,
        N8N_23646_URL,
        "n8n 21691 template tracks competitor prices, promos and stock with MrScraper, Gemini and Slack, logging to Google Sheets.",
        "n8n 21414 template monitors competitor prices and stock with Gemini and Google Sheets and sends Slack alerts on price moves or stock changes.",
        "n8n 23646 template sends weekly competitor price and stock reports with Apify, OpenAI and Gmail and can compare against an own-SKU price map.",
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
        'id="n8n-templates"',
        'id="first-use"',
        'id="limits"',
        'id="related"',
        'id="map-gap-check"',
        ECOM_GUIDE_URL,
        BEST_BUY_GUIDE_URL,
        ECOM_CATALOG_URL,
        PACK_HUB_URL,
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
