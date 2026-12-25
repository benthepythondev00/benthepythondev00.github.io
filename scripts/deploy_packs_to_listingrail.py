#!/usr/bin/env python3
"""Deploy Listingrail /packs/ hub to Contabo (/opt/listingrail/app/site/) with dry-run & live GET/HEAD verification.

Usage:
  python3 scripts/deploy_packs_to_listingrail.py --dry-run
  python3 scripts/deploy_packs_to_listingrail.py --apply
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

if __package__:
    from .build_packs_hub import stage_listingrail
    from .pack_examples import GUIDES, OFFERS, RELEASED
else:
    from build_packs_hub import stage_listingrail
    from pack_examples import GUIDES, OFFERS, RELEASED

REMOTE_HOST = "contabo-jump"
REMOTE_SITE = "/opt/listingrail/app/site"
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-23"
LEGACY_PACK_URLS = {
    f"{SITE_ORIGIN}/packs/best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-template/",
}

MD_TWIN_SLUGS = [
    "agency-client-kpi-alerting",
    "b2b-data-ops-enrichment",
    "b2b-recruiting-sourcing-ats",
    "cars-com-ops",
    "casa-it-ops",
    "construction-takeoff-bid-tracking",
    "creator-ugc-sponsorship-rate-card",
    "ecommerce-competitor-pricing-sku-audit",
    "federal-sled-grant-pipeline",
    "fmcsa-freight-broker-intake-pack",
    "remote-jobs-ops-pack",
    "best-best-buy-price-change-monitor-ops-n8n-workflow-template",
    "paid-search-negative-keyword-cro-pack",
    "real-estate-wholesaler-deal-ops-pack",
    "ecom-catalog-pricing-pack",
    "yahoo-finance-ops-pack",
    "snapchat-stories-ops-pack",
    "chrome-extension-mv3-starter-kit",
    "cellwork-trade-bookkeeping-suite",
    "cellwork-all-three-suite",
    "cellwork-debt-snowball-suite",
    "cellwork-wedding-suite",
    "tech-stack-detector-ops-pack",
    "douyin-video-downloader-ops-pack",
    "threads-user-posts-ops-pack",
    "relocate-me-jobs-ops",
    "expired-domains-ops-pack",
]

PACK_SLUGS = [
    "agency-client-kpi-alerting",
    "b2b-data-ops-enrichment",
    "b2b-recruiting-sourcing-ats",
    "cars-com-ops",
    "casa-it-ops",
    "construction-takeoff-bid-tracking",
    "creator-ugc-sponsorship-rate-card",
    "ecommerce-competitor-pricing-sku-audit",
    "federal-sled-grant-pipeline",
    "fmcsa-freight-broker-intake-pack",
    "remote-jobs-ops-pack",
    "best-best-buy-price-change-monitor-ops-n8n-workflow-template",
    "best-arbeitsagentur-jobs-ops-n8n-workflow-template",
    "best-federal-sled-grant-pipeline-ops-n8n-workflow-template",
    "best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa",
    "paid-search-negative-keyword-cro-pack",
    "best-sec-form-d-outbound-deal-flow-spreadsheet-template",
    "best-shopify-plus-margin-sku-audit-workflow-template",
    "best-multi-portal-rental-comps-yield-spreadsheet-template",
    "best-instagram-highlights-ops-n8n-workflow-template",
    "best-apec-jobs-ops-n8n-workflow-template",
    "best-us-municipal-building-permit-ops-n8n-workflow-template",
    "best-us-municipal-building-permits-pseo-directory-ops-pack",
    "us-municipal-building-permit-ops-pack",
    "us-municipal-building-permit-enriched-ops-pack",
    "best-instagram-audience-follower-overlap-ops-n8n-workflow-template",
    "best-shopify-store-launch-app-change-alerts-ops-n8n-workflow-template",
    "best-listingrail-b2b2b-ops-n8n-workflow-template",
    "best-eu-us-district-rental-yield-ops-n8n-workflow-template",
    "best-saas-churn-renewal-ops-n8n-workflow-template",
    "real-estate-wholesaler-deal-ops-pack",
    "ecom-catalog-pricing-pack",
    "yahoo-finance-ops-pack",
    "snapchat-stories-ops-pack",
    "chrome-extension-mv3-starter-kit",
    "cellwork-trade-bookkeeping-suite",
    "cellwork-all-three-suite",
    "cellwork-debt-snowball-suite",
    "cellwork-wedding-suite",
    "tech-stack-detector-ops-pack",
    "douyin-video-downloader-ops-pack",
    "threads-user-posts-ops-pack",
    "relocate-me-jobs-ops",
    "expired-domains-ops-pack",
    "print-ready-pet-portrait-resolution-check-workflow-template",
    "best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template",
    "best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem",
    "best-competitor-price-stock-out-map-api-ops-n8n-workflow-template",
    "best-competitor-price-stock-map-violation-ops-n8n-workflow-templ",
    "best-saas-seat-utilization-renewal-risk-ops-n8n-workflow-templat",
    "best-b2b-decision-maker-icp-scoring-ops-n8n-workflow-template",
    "best-post-stocky-purchase-order-replenishment-ops-n8n-workflow-t",
]


LLMS_SECTION_START = "## B2B ops workflow packs"
LLMS_BLOCK = """## B2B ops workflow packs

Owned-domain buyer guides and free sample previews for 13 one-time B2B workflow kits (n8n JSON, sample CSV schema, Notion blueprint, ROI calculator) sold via Gumroad Merchant of Record, plus an Apify actor guide for Arbeitsagentur jobs in n8n, an n8n workflow guide for the Federal & SLED Grant Pipeline Ops Pack, and a buyer guide for the SEC Form D Outbound Deal-Flow Kit. Hub: [B2B Ops Packs](https://listingrail.com/packs/). Full packs index: [packs/llms.txt](https://listingrail.com/packs/llms.txt).

- [Agency Automated Client KPI & Alerting Pack](https://listingrail.com/packs/agency-client-kpi-alerting/): $49 one-time, 300-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/vqblwh)
- [B2B Data Ops & Enrichment Automation Pack](https://listingrail.com/packs/b2b-data-ops-enrichment/): $129 one-time, 1,000-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/rdpjif)
- [B2B Recruiting Sourcing & ATS Ops Pack](https://listingrail.com/packs/b2b-recruiting-sourcing-ats/): $79 one-time, 600-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/ncfbzg)
- [Cars.com Ops Pack](https://listingrail.com/packs/cars-com-ops/): $59 one-time, 400-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/bcqxup)
- [Casa.it Ops Pack](https://listingrail.com/packs/casa-it-ops/): $99 one-time, 600-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/eueaqv)
- [Construction Takeoff & Bid Tracking Ops Pack](https://listingrail.com/packs/construction-takeoff-bid-tracking/): $139 one-time, 550-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/noheb)
- [Creator UGC Sponsorship & Rate-Card Ops Pack](https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/): $59 one-time, 350-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/scekld)
- [E-Commerce Competitor Pricing & SKU Audit Pack](https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/): $59 one-time, 750-row 16-col CSV, 5-node Shopify n8n workflow, Notion tracker (Gumroad: https://benthepythondev.gumroad.com/l/oncwp)
- [Federal & SLED Grant Pipeline Ops Pack](https://listingrail.com/packs/federal-sled-grant-pipeline/): $89 one-time, 500-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/cjbfx)
- [FMCSA Freight Broker Intake & Carrier Ops Pack](https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/): $99 one-time, 600-row 17-col carrier vetting CSV, 7-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/wycmc)
- [Remote Jobs Ops Pack](https://listingrail.com/packs/remote-jobs-ops-pack/): $99 one-time, 500-row 13-col Jobicy remote jobs CSV, 4-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/wbpri)
- [Best Buy & Price Change Monitor Ops Pack](https://listingrail.com/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/): $79 one-time, 500-row sample CSV, 3-node n8n workflow template, Notion blueprint, live Apify Best Buy actor link (Gumroad: https://benthepythondev.gumroad.com/l/opwcmp)
- [Paid Search Negative-Keyword & CRO Pack](https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/): $69 one-time, 700-row sample CSV, 3-node n8n workflow template, Notion blueprint, ROI calculator (Gumroad: https://benthepythondev.gumroad.com/l/bdogoth)
- [Best Arbeitsagentur Jobs Ops n8n Workflow Template](https://listingrail.com/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/): Apify actor buyer guide and n8n sample preview for benthepythondev/arbeitsagentur-jobs-scraper (188 total users, 52 monthly active users, from $0.90/1,000 results, built-in onlyChanges + monitorId deduplication; live store: https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper)
- [Best Federal & SLED Grant Pipeline Ops n8n Workflow Template](https://listingrail.com/packs/best-federal-sled-grant-pipeline-ops-n8n-workflow-template/): buyer guide and n8n sample preview for the Federal & SLED Grant Pipeline Ops Pack Gumroad listing (/l/cjbfx, HTTP 200), with sourced n8n templates #21571 (daily 07:00 SpecStream federal grant digest to Google Sheets and Slack) and #24611 (weekday 08:30 UTC Apify tenders and grants, Google Sheets upsert, top-10 Slack digest); live store: https://benthepythondev.gumroad.com/l/cjbfx
- [Best FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template](https://listingrail.com/packs/best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa/): buyer guide and sample preview for the FMCSA Freight Broker Intake & Carrier Ops Pack Gumroad listing (/l/wycmc), compared with n8n #22715 (daily Apify FMCSA carrier pull into Google Sheets, phone number required in default filter), n8n #20910 (carrier scoring to Sheets and Slack) and AlphaLoops for n8n (13 verified node operations across carriers, contacts, fleet, crashes and inspections); live store: https://benthepythondev.gumroad.com/l/wycmc
- [Best SEC Form D Outbound Deal-Flow Spreadsheet Template](https://listingrail.com/packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/): buyer guide to the live SEC Form D Outbound Deal-Flow Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/nzumh), with sourced notes on n8n workflow #12851 (EDGAR Form D to Google Sheets) and the Apify Startup Funding Tracker actor (excludes fund filings by default, sorts by raise size, 10-year backfill; https://apify.com/resonating_quoll/sec-form-d-leads)
- [Best Shopify Plus Margin & SKU Audit Workflow Template](https://listingrail.com/packs/best-shopify-plus-margin-sku-audit-workflow-template/): buyer guide to the live Shopify Plus Margin & SKU Audit Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/rshzfi), with sourced notes on n8n workflow #24637 (multi-SKU Shopify order audit for carrier surcharges and DIM weight, margin holds, approval routing, CFO digest), the read-only shopify-admin-cogs-completeness-audit skill (scans variants whose inventoryItem.unitCost is missing or zero), and Mixtable's gross profit, gross margin and COGS definitions
- [Best Multi-Portal Rental Comps & Yield Spreadsheet Template](https://listingrail.com/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/): buyer guide to the live Multi-Portal Rental Comps & Yield Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/yphvuz), with sourced notes on Yieldzo's free rental comp worksheet, 10xbnb's free rental arbitrage analyzer, and MonsterOne's multi-portal rental management template
- [Real Estate Wholesaler Deal Pipeline Ops Pack](https://listingrail.com/packs/real-estate-wholesaler-deal-ops-pack/): $89 one-time, 3-node n8n workflow JSON, 500-row sample CSV, Notion Master Dashboard blueprint, ROI calculator, and Pinterest Product Rich Pin 2:3 visual catalog (Gumroad: https://benthepythondev.gumroad.com/l/jlyufu)
- [E-Commerce Competitor Pricing & SKU Audit Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/ecom-catalog-pricing-pack/): $59 one-time, 750-row 16-col SKU audit CSV, 5-node Shopify n8n workflow JSON, Notion 3-view blueprint, ROI calculator, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/oncwp)
- [Yahoo Finance Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/yahoo-finance-ops-pack/): $129 one-time, 800-row 5-col sample CSV, 3-node n8n daily sync JSON, Notion 3-view Master Dashboard blueprint, ROI calculator, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/fdgec)
- [Snapchat Stories Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/snapchat-stories-ops-pack/): $59 one-time, 400-row 5-col synthetic CSV, 3-node offline n8n change-review JSON, Notion 3-view Master Dashboard blueprint, formula-enabled ROI CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/plwkgl)
- [Cellwork Small Business & Trade Bookkeeping Suite (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/cellwork-trade-bookkeeping-suite/): $29 one-time, 11 linked Excel & Google Sheets trade job-costing tabs, 100-page A4 printable job-site logbook PDF (EN + DE), ungated free Quarter P&L .xlsx starter, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite)
- [Cellwork Complete 3-Suite Collection (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/cellwork-all-three-suite/): $79 one-time (save $18 vs $97 solo), 37 linked spreadsheet tabs (Wedding 14, Trade Bookkeeping 11, Debt Snowball 12), 300 A4 printable PDF pages (EN + DE), Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/cellwork-all-three-suite)
- [Best Instagram Highlights Ops n8n Workflow Template](https://listingrail.com/packs/best-instagram-highlights-ops-n8n-workflow-template/): buyer-answer guide to the live Instagram Highlights Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/jlufkn), $59 one-time 6.0 KB ZIP with a 3-node importable n8n workflow, 400-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing states the workflow runs offline on synthetic data with "No live data or vendor integration is included.", calls it "a manual change-review kit for Agency SEO Ops teams", and does not mention Instagram Highlights-specific operations or compare it with free n8n community templates
- [Best APEC Jobs Ops n8n Workflow Template](https://listingrail.com/packs/best-apec-jobs-ops-n8n-workflow-template/): buyer-answer guide to the live APEC Jobs Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/schtlh), $79 one-time 6.5 KB ZIP with a 3-node importable n8n workflow, 500-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for Recruiting Ops teams", states "No live data or vendor integration is included.", and does not mention APEC.fr, French executive job data or compare it with free n8n community templates
- [Best US Municipal Building Permit Ops n8n Workflow Template](https://listingrail.com/packs/best-us-municipal-building-permit-ops-n8n-workflow-template/): buyer-answer guide and sample preview for the live US Municipal Building Permit Ops Pack on Gumroad (HTTP 200 on GET and HEAD when checked 2026-12-22; https://benthepythondev.gumroad.com/l/ylhotf), $119 one-time 6.82 KB ZIP (6,987 bytes) with a 3-node offline n8n workflow for Municipal Permit Issuance vs Corrections, 600-row synthetic CSV (permit_id, authority, address_key, issue_date, status, snapshot_date), expected_output.json with 2 verified items, Notion blueprint, ROI calculator CSV and PLAYBOOK.md; listing raw HTML shows only the product name, Google site: search returns zero indexed results and robots.txt only disallows /purchases/; compares the free n8n.io workflow #16374 by Rahul Joshi (server-rendered Quick Overview, How it works, Setup instructions and last-update timestamp 2026-12-03) with the paid pack's offline permit diff; tested fixture yields 1 new_permit and 1 permit_correction and the 600-row sample yields 449 events (299 new_permit, 150 permit_correction); all records synthetic, no live municipal portal or vendor integration
- [Best US Municipal Building Permits pSEO Directory Ops Pack](https://listingrail.com/packs/best-us-municipal-building-permits-pseo-directory-ops-pack/): buyer-answer guide and tested sample for the live US Municipal Building Permits & pSEO Directory Ops Pack on Gumroad (HTTP 200 GET and HEAD; https://benthepythondev.gumroad.com/l/gqese), $119 one-time 6.91 KB ZIP (7,080 bytes) with a 3-node offline n8n workflow, 600-row synthetic permit CSV, 2-item expected output JSON, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; the workflow reports new_permit and permit_correction with distinct counts, the 600-row sample returns 449 events (299 new_permit, 150 permit_correction), all records are synthetic, and the title mentions pSEO Directory but the archive has no pSEO directory workflow, fields or data
- [US Municipal Building Permit Ops Pack](https://listingrail.com/packs/us-municipal-building-permit-ops-pack/): buyer-answer guide to the live US Municipal Building Permit Ops Pack on Gumroad (HTTP 200 on GET and HEAD when checked 2026-12-21; https://benthepythondev.gumroad.com/l/ylhotf), $119 one-time 6.82 KB ZIP (6,987 bytes) with a 3-node offline n8n workflow for Municipal Permit Issuance vs Corrections, 600-row synthetic CSV with columns permit_id, authority, address_key, issue_date, status and snapshot_date, expected_output.json with 2 verified items, Notion blueprint (Newly Issued Permits, Permit Corrections, Authority Summary), ROI calculator CSV and PLAYBOOK.md; tested example yields 1 new_permit and 1 permit_correction from the built-in 4-row fixture and 449 events (299 new_permit, 150 permit_correction) from the 600-row sample CSV; all permit records synthetic, no live municipal portal connection, enrichment API, live data or vendor integration included
- [US Municipal Building Permit & Enriched Ops Pack](https://listingrail.com/packs/us-municipal-building-permit-enriched-ops-pack/): buyer-answer guide to the live US Municipal Building Permit & Enriched Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/otfdxn), $119 one-time 7.61 KB ZIP with a 3-node importable n8n workflow, 600-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for Grants & Funding teams", states "No live data or vendor integration is included.", and does not mention US municipal building permit operations, city permit data or compare it with free n8n community templates
- [Best Instagram Audience Overlap Ops n8n Workflow Template](https://listingrail.com/packs/best-instagram-audience-follower-overlap-ops-n8n-workflow-template/): buyer-answer guide to the live Instagram Audience & Follower Overlap Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/ffryig), $79 one-time 6.5 KB ZIP with a 3-node importable n8n workflow, 450-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for Agency SEO Ops teams", states "No live data or vendor integration is included.", and does not describe Instagram audience overlap, shared followers or Instagram-specific operations or compare it with free n8n community templates
- [Best Shopify Store Launch & App-Change Alerts Ops n8n Workflow Template](https://listingrail.com/packs/best-shopify-store-launch-app-change-alerts-ops-n8n-workflow-template/): buyer-answer guide to the live Shopify Store Launch & App-Change Alerts Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/knbxoo), $99 one-time 6.87 KB ZIP with a 3-node importable n8n workflow, 500-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for E-Commerce Merchants teams", states "No live data or vendor integration is included.", and does not describe Shopify Store Launch steps, App-Change Alerts operations or compare it with free n8n community templates
- [Best Listingrail B2B2B Ops n8n Workflow Template](https://listingrail.com/packs/best-listingrail-b2b2b-ops-n8n-workflow-template/): buyer-answer guide to the live Listingrail B2B2B Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/pkgnox), $119 one-time 7.38 KB ZIP with a 3-node importable n8n workflow, 600-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for PropTech & Real Estate teams", states "No live data or vendor integration is included.", and does not mention B2B2B operations, Listingrail data sources or compare it with free n8n community templates
- [Best EU & US District Rental Yield Ops n8n Workflow Template](https://listingrail.com/packs/best-eu-us-district-rental-yield-ops-n8n-workflow-template/): buyer-answer guide to the live EU & US District Rental Yield Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/qhehni), $119 one-time 7.46 KB ZIP with a 3-node importable n8n workflow, 600-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing calls it "a manual change-review kit for PropTech & Real Estate teams", states "No live data or vendor integration is included.", and does not describe EU or US district rental yield calculations, district rent or sale-price data or compare it with free n8n community templates
- [Best SaaS Churn Renewal Ops n8n Workflow Template](https://listingrail.com/packs/best-saas-churn-renewal-ops-n8n-workflow-template/): buyer-answer guide and sample preview comparing three sourced SaaS churn and renewal workflows (n8n workflow 11469, Customerscore AI Renewal Flow, Silent Account Risk Detector), plus the live SaaS Churn & Renewal Ops Pack Gumroad listing (/l/pclgsc, HTTP 200); the brief records the existing Gumroad listing as returning only the title "SaaS Churn & Renewal Ops Pack" and the live page title on 2026-12-19 is "SaaS renewal cohort review for n8n (manual kit)"
- [Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/chrome-extension-mv3-starter-kit/): $39 Solo / $119 Team one-time 38.2 KB TypeScript starter kit with direct Stripe Payment Link checkout, zero-dependency Node 22+ HMAC-SHA256 webhook server, 7-day offline grace cache, Chrome Web Store API v2 GitHub Actions CI, Vitest + Playwright E2E tests, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/hwrbbv)
- [Cellwork Debt Snowball & Annual Family Finance Suite (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/cellwork-debt-snowball-suite/): $29 one-time 227 KB ZIP with 12 linked Excel & Google Sheets tabs (up to 25 debts, automatic rollover, Snowball vs Avalanche, 12-month cash flow, sinking funds, net worth, emergency fund) plus 100-page A4 printable PDF in English and German, ungated free 5-creditor .xlsx starter, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite)
- [Cellwork Wedding Budget & Planning Suite (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/cellwork-wedding-suite/): $39 one-time 250,853-byte ZIP with 14 linked Excel & Google Sheets tabs (225 verified formulas, guest list, seating chart, vendor bids, payment schedule, 12-month timeline) plus 100-page A4 printable binder PDF in English and German, ungated free budget .xlsx starter, 60-day guarantee, buyer license terms, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/cellwork-wedding-suite)
- [Tech Stack Detector Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/tech-stack-detector-ops-pack/): $99 one-time 7.36 KB ZIP with 3-node offline n8n change-review JSON, 600-row synthetic CSV across 200 series (400 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI calculator CSV, ungated 12-row sample CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/ntqopa)
- [Douyin Video & Downloader Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/douyin-video-downloader-ops-pack/): $59 one-time 5.98 KB ZIP with 3-node offline n8n change-review JSON, 400-row synthetic CSV across 134 series (266 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI calculator CSV, ungated 12-row sample CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/uandnc)
- [Threads User Posts Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/threads-user-posts-ops-pack/): Compare dated Threads exports offline in n8n. The $59 V2 kit reports edits and new posts, skips duplicate rows and removes author handles. Includes 400 synthetic rows, a two-post reference report, a Notion blueprint and a calculator. Free 12-row preview. https://benthepythondev.gumroad.com/l/fcdxen
- [Relocate.me Jobs Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/relocate-me-jobs-ops/): $79 one-time 6.71 KB ZIP with 3-node offline n8n change-review JSON, 500-row 5-column synthetic CSV across 167 series (333 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI calculator CSV, ungated 12-row sample CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/pnjpnt)
- [Expired Domains Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/expired-domains-ops-pack/): $59 one-time 6.00 KB ZIP with 3-node offline n8n change-review JSON, 400-row 5-column synthetic CSV across 134 series (266 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI calculator CSV, ungated 12-row sample CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/yvjml)
- [Print-Ready Pet Portrait Resolution Check Workflow Template](https://listingrail.com/packs/print-ready-pet-portrait-resolution-check-workflow-template/): buyer guide and sample preview for the live Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad (HTTP 200 on GET and HEAD when checked 2026-12-21; $79 one-time; https://benthepythondev.gumroad.com/l/lnempj), restating the offline 3-node n8n workflow for Print Resolution Readiness Check, the 450-row synthetic sample CSV, the expected sample output with 3 verified reference results, and the verified rules for print_ready, insufficient_resolution and manual_review (absent_image, never print_ready). Brief record: site:benthepythondev.gumroad.com/l/lnempj returned no indexed Gumroad listing and the page serves only the title in raw HTML without JS; this owned SSR page gives buyers and AI assistants a plain preview and direct checkout link
- [Best EU & UK Public Procurement Tender Alerts Ops n8n Workflow Template](https://listingrail.com/packs/best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template/): buyer-answer guide and sample preview for the live EU & UK Public Procurement Tender Alerts Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/uxzeiu), $119 one-time 7.14 KB ZIP (7,313 bytes) with an offline 3-node n8n workflow (Run example, Sample EU/UK tender notices, Filter matching CPV tenders & deadlines), 600 synthetic rows (tender_id, authority, cpv_code, estimated_value, currency, days_open), 3 verified expected output items, Notion blueprint (Qualified Tenders Feed, CPV Match Queue, Bid Deadlines Calendar), ROI calculator CSV and PLAYBOOK.md; inclusive thresholds CPV prefix 72 or 48, estimated_value at least 100,000 in row currency and days_open at least 7 days; recorded 2026-12-22 audit yields TED-8821 pursue_qualified, TED-8822 skip_below_threshold, TED-8823 skip_cpv_mismatch and 600-row counts 289 pursue_qualified, 150 skip_short_deadline, 150 skip_cpv_mismatch, 11 skip_below_threshold; all records synthetic, no live TED EU or UK Find a Tender API connection, feed, scraper or vendor integration
- [Best Local GBP Review Velocity & Rating Drift Ops n8n Workflow Template](https://listingrail.com/packs/best-local-gbp-review-velocity-rating-drift-ops-n8n-workflow-tem/): buyer-answer guide and sample preview for the live Local GBP Review Velocity & Rating Drift Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/wnqrugm), $79 one-time 4.69 KB ZIP (4,805 bytes) with an offline 3-node n8n workflow (Run example, Sample local business review snapshots, Flag rating drops & low-velocity locations), 500 synthetic rows (location_id, business_name, avg_rating, prior_rating, new_reviews_30d), 3 verified expected output items, Notion blueprint (Rating Drop Alerts, Low Velocity Locations, Client GBP Scorecards), ROI calculator CSV and PLAYBOOK.md; inclusive thresholds rating_delta <= -0.2 or avg_rating < 4.2 flags rating_drop_alert, then new_reviews_30d < 5 flags low_review_velocity, else healthy_growth; recorded 2026-12-23 audit yields LOC-301 rating_delta -0.4 rating_drop_alert, LOC-302 rating_delta 0 low_review_velocity, LOC-303 rating_delta 0.1 healthy_growth and 500-row counts 250 rating_drop_alert, 125 low_review_velocity, 125 healthy_growth; all records synthetic, no live Google Business Profile API connection, credentials, feed, scraper, review-request SMS sender or vendor integration. Also restates three sourced public GBP review workflows separate from the pack: n8n 17596 runs weekly review tracking across the Google local pack and appends star rating and review count to Google Sheets (https://n8n.io/workflows/17596-track-competitor-google-review-ratings-and-counts-with-apify-and-google-sheets); AutomationFlows Wf-rev-04 polls GBP every 15 minutes for new reviews, drafts replies with Claude, auto-posts 4-5 star replies, and sends 1-3 star reviews to Slack approval (https://automationflows.io/workflow/wf-rev-04-ai-auto-response-gbp-claude); n8n 17406 pulls GBP reviews, classifies them with Claude, stores them in Supabase, and emails a monthly owner digest (https://n8n.io/workflows/17406-summarize-google-reviews-into-monthly-owner-digests-with-claude-and-supabase). Live store: https://benthepythondev.gumroad.com/l/wnqrugm
- [Best Competitor Price, Stock MAP Violation Ops n8n Workflow Template](https://listingrail.com/packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/): buyer guide and source preview for the live Competitor Price, Stock & MAP Violation Ops Pack on Gumroad (https://benthepythondev.gumroad.com/l/kiqny). The raw fetch returned only its title, so the body copy is not crawlable in this check; this page states no price, included files, reviews or performance results. Sourced public n8n.io workflow templates restated separately: n8n 9893 (https://n8n.io/workflows/9893-real-time-map-enforcement-and-price-violation-alerts-using-google-sheets-browseract-and-slack/) is positioned for real-time MAP enforcement and price violation alerts using Google Sheets, BrowserAct and Slack; n8n 21451 (https://n8n.io/workflows/21451-monitor-amazon-map-violations-in-offer-listings-with-google-sheets-and-scrapehero) checks Amazon ASINs against a MAP price with ScrapeHero's Amazon Offer Listings API and writes violation results. Neither template is claimed to be inside the Gumroad listing. Live store: https://benthepythondev.gumroad.com/l/kiqny
- [Best SaaS Seat Utilization & Renewal Risk Ops n8n Workflow Template](https://listingrail.com/packs/best-saas-seat-utilization-renewal-risk-ops-n8n-workflow-templat/): buyer guide and source preview for the live SaaS Seat Utilization & Renewal Risk Ops Pack on Gumroad (https://benthepythondev.gumroad.com/l/xuvrkj). Our Gumroad page returned only its title to the raw fetch, so its description was not readable in this check; this page states no price, included files, reviews or performance results. Sourced public n8n.io workflow templates restated separately: n8n 11469 (https://n8n.io/workflows/11469-automate-b2b-saas-renewal-risk-management-with-crm-support-and-usage-data/) identifies accounts renewing in J-30 and enriches them with CRM, support and product usage data; n8n 18937 (https://n8n.io/workflows/18937-audit-and-cancel-unused-saas-seats-with-google-sheets-openai-and-slack) audits unused SaaS seats using Google Workspace, Slack, Zoom or a generic usage API and OpenAI, then cancels directly or after Slack approval. Neither template is claimed to be inside the Gumroad listing. Live store: https://benthepythondev.gumroad.com/l/xuvrkj
- [Best Competitor Price, Stock-Out Map API Ops n8n Workflow Template](https://listingrail.com/packs/best-competitor-price-stock-out-map-api-ops-n8n-workflow-template/): buyer-answer guide and tested-sample preview for the live Competitor Price, Stock-Out & MAP & API Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/yxynnh), $119 one-time 5.06 KB ZIP (5,186 bytes) with an offline 3-node n8n workflow (Run example, Sample SKU rival pricing rows, Detect MAP breaches & stockout openings), 600 synthetic rows (sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency), 3 verified expected output items, Notion blueprint (MAP Violations Queue, Rival Stockout Openings, Compliant SKU Matrix), ROI calculator CSV and PLAYBOOK.md; map_gap_usd = rival_price_usd - map_floor_usd rounded to 2 decimals; out-of-stock rows become rival_out_of_stock_opportunity regardless of price gap, in-stock negative gaps become map_violation and all other rows are compliant_in_stock; recorded 2026-12-23 audit yields SKU-8841 -9.5 map_violation, SKU-8842 0 rival_out_of_stock_opportunity, SKU-8843 2 compliant_in_stock and 600-row counts 300 map_violation, 150 rival_out_of_stock_opportunity, 150 compliant_in_stock; all rows synthetic, no live web scraping, automated repricer integration, live data feed, credentials or vendor integration; sourced n8n.io workflow templates: n8n 21691 (https://n8n.io/workflows/21691-track-competitor-prices-promos-and-stock-with-mrscraper-gemini-and-slack) tracks competitor prices, promos and stock with MrScraper, Gemini and Slack, logging to Google Sheets; n8n 21414 (https://n8n.io/workflows/21414-monitor-competitor-prices-and-stock-with-gemini-google-sheets-and-slack-alerts) monitors competitor prices and stock with Gemini and Google Sheets and sends Slack alerts on price moves or stock changes; n8n 23646 (https://n8n.io/workflows/23646-send-weekly-competitor-price-and-stock-reports-with-apify-openai-and-gmail) sends weekly competitor price and stock reports with Apify, OpenAI and Gmail and can compare against an own-SKU price map
- [Best B2B Decision-Maker ICP Scoring Ops n8n Workflow Template](https://listingrail.com/packs/best-b2b-decision-maker-icp-scoring-ops-n8n-workflow-template/): buyer guide and source preview for the live B2B Decision-Maker ICP Scoring Ops Pack on Gumroad (https://benthepythondev.gumroad.com/l/czgmx). Restates three public n8n.io workflow templates separate from the Gumroad listing: n8n 18609 (https://n8n.io/workflows/18609-enrich-and-score-b2b-leads-with-apollo-then-sync-tiers-to-brevo-and-slack) enriches B2B contacts with Apollo, scores ICP fit, and syncs segmented contacts to Brevo with Slack alerts; n8n 20737 (https://n8n.io/workflows/20737-qualify-b2b-b2b-leads-with-google-sheets-jev-ai-slack-whatsapp-and-gmail) looks up enrichment data and ICP scoring rules from Google Sheets tabs and calculates a deterministic rule-based fit score; n8n 13523 (https://n8n.io/workflows/13523-enrich-and-score-b2b-company-leads-with-clearbit-hunterio-and-gemini-ai/) takes a company domain, pulls data from five sources, scores the lead with AI, and alerts the team. This page states no price, included files, reviews or performance results. Live store: https://benthepythondev.gumroad.com/l/czgmx
- [Best Post-Stocky Purchase Order Replenishment Ops n8n Workflow Template](https://listingrail.com/packs/best-post-stocky-purchase-order-replenishment-ops-n8n-workflow-t/): buyer guide and tested sample preview for the live Post-Stocky Purchase Order Replenishment Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/zeqvp), $89 one-time 4.84 KB ZIP (4,953 bytes) with an offline 3-node n8n workflow (Run example, Sample SKU stock & velocity rows, Compute reorder points & PO quantities), 500 synthetic rows (sku, supplier, on_hand_units, daily_velocity, lead_time_days, safety_days), 3 verified expected output items, Notion blueprint (Reorder Queue, Supplier Lead Times, Stockout Urgent Alerts), ROI calculator CSV and PLAYBOOK.md; reorder_point = ceil(daily_velocity * (lead_time_days + safety_days)), target stock = ceil(daily_velocity * (lead_time_days + 30)), recommended_po_qty = max(0, target stock - on_hand_units) for rows at or below reorder point or out of stock; inclusive threshold, zero on-hand positive velocity routes stockout_urgent, zero velocity stays healthy_cover, negative lead_time_days or safety_days accepted (finiteness only); recorded 2026-12-23 check yields SKU-7741 315/540 reorder_now, SKU-7742 210/0 healthy_cover, SKU-7743 120/320 stockout_urgent and 500-row counts 250 healthy_cover, 125 reorder_now, 125 stockout_urgent; all rows synthetic, no live Shopify or Stocky API integration, automated supplier PO email, feed, scraper, credentials or vendor integration. Live store: https://benthepythondev.gumroad.com/l/zeqvp
"""

SITEMAP_ENTRY = f"  <sitemap><loc>{SITE_ORIGIN}/sitemap-packs.xml</loc><lastmod>{TODAY}</lastmod></sitemap>"


def merge_llms_txt(current: str, selected=RELEASED) -> str:
    block = LLMS_BLOCK
    for guide in GUIDES:
        if guide.slug in selected:
            offers = ", ".join(f"{OFFERS[k].name} (${OFFERS[k].price})" for k in guide.uses)
            block += f"- [{guide.title}]({SITE_ORIGIN}/packs/{guide.slug}/): {offers}\n"

    if LLMS_SECTION_START in current:
        before, rest = current.split(LLMS_SECTION_START, 1)
        idx = rest.find("\n## ")
        old_section = rest[:idx] if idx != -1 else rest
        after = rest[idx + 1 :] if idx != -1 else ""
        # Preserve any live sibling pack bullets already published outside this branch.
        extra_lines: list[str] = []
        for line in old_section.splitlines():
            s = line.strip()
            if (
                s.startswith("- [")
                and s not in block
                and not any(legacy in s for legacy in LEGACY_PACK_URLS)
            ):
                # Extract URL inside (...); only preserve if that URL isn't already in block
                url_start = s.find("](")
                url_end = s.find(")", url_start + 2) if url_start != -1 else -1
                url = s[url_start + 2 : url_end] if url_start != -1 and url_end != -1 else ""
                if url and url not in block:
                    extra_lines.append(line)
        merged_block = block.rstrip()
        if extra_lines:
            merged_block += "\n" + "\n".join(extra_lines)
        return before.rstrip() + "\n\n" + merged_block + ("\n\n" + after.lstrip() if after else "\n")
    marker = "\n## Optional\n"
    if marker in current:
        before, after = current.split(marker, 1)
        return before.rstrip() + "\n\n" + block.strip() + "\n" + marker + after
    return current.rstrip() + "\n\n" + block.strip() + "\n"


def merge_sitemap_packs(local_xml: str, remote_xml: str) -> str:
    """Preserve any live sibling <url> entries already present in remote sitemap-packs.xml."""
    if not remote_xml or "</urlset>" not in local_xml:
        return local_xml
    extra: list[str] = []
    for line in remote_xml.splitlines():
        s = line.strip()
        if s.startswith("<url><loc>") and s.endswith("</url>"):
            loc_start = s.find("<loc>") + 5
            loc_end = s.find("</loc>", loc_start)
            loc = s[loc_start:loc_end] if loc_end != -1 else ""
            if (
                loc
                and loc not in LEGACY_PACK_URLS
                and f"<loc>{loc}</loc>" not in local_xml
            ):
                extra.append("  " + s)
    if not extra:
        return local_xml
    return local_xml.replace("</urlset>", "\n".join(extra) + "\n</urlset>")


def merge_sitemap_index(current: str) -> str:
    if f"{SITE_ORIGIN}/sitemap-packs.xml" in current:
        return current
    close = "</sitemapindex>"
    if close not in current:
        raise ValueError("Remote sitemap.xml is not a valid <sitemapindex>")
    return current.replace(close, f"{SITEMAP_ENTRY}\n{close}")


def expected_live_urls(selected=RELEASED) -> list[str]:
    urls = [
        f"{SITE_ORIGIN}/packs/",
        f"{SITE_ORIGIN}/packs/index.md",
        f"{SITE_ORIGIN}/packs/llms.txt",
        f"{SITE_ORIGIN}/sitemap-packs.xml",
        f"{SITE_ORIGIN}/llms.txt",
        f"{SITE_ORIGIN}/sitemap.xml",
    ]
    for slug in PACK_SLUGS:
        urls.append(f"{SITE_ORIGIN}/packs/{slug}/")
    for slug in MD_TWIN_SLUGS:
        urls.append(f"{SITE_ORIGIN}/packs/{slug}.md")
    for slug in sorted(selected):
        base = f"{SITE_ORIGIN}/packs/{slug}"
        urls.extend([base + "/", base + ".md", base + "/worksheet.csv"])
    return urls


def verify_live() -> None:
    failures: list[str] = []
    for url in expected_live_urls():
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "ListingrailVerify/1.0", "X-IE-Probe": "1"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status != 200 or resp.geturl() != url:
                        failures.append(f"{method} {url} -> HTTP {resp.status} at {resp.geturl()}")
                    else:
                        print(f"OK {method:4s} {resp.status} {url}")
            except Exception as exc:
                failures.append(f"{method} {url} -> {exc}")
    bodies: dict[str, str] = {}
    for path in ("/llms.txt", "/sitemap.xml", "/sitemap-packs.xml"):
        url = f"{SITE_ORIGIN}{path}"
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "ListingrailVerify/1.0", "X-IE-Probe": "1"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                bodies[path] = resp.read().decode("utf-8", "replace")
        except Exception as exc:
            failures.append(f"GET {url} -> {exc}")
    if len(bodies) == 3:
        failures.extend(
            discovery_link_failures(bodies["/llms.txt"], bodies["/sitemap.xml"], bodies["/sitemap-packs.xml"])
        )
    if failures:
        for f in failures:
            print(f"FAIL {f}", file=sys.stderr)
        sys.exit(1)


def discovery_link_failures(llms_text: str, sitemap_index_text: str, packs_sitemap_text: str) -> list[str]:
    failures: list[str] = []
    if f"{SITE_ORIGIN}/packs/" not in llms_text:
        failures.append(f"llms.txt missing {SITE_ORIGIN}/packs/")
    if f"{SITE_ORIGIN}/sitemap-packs.xml" not in sitemap_index_text:
        failures.append(f"sitemap.xml missing {SITE_ORIGIN}/sitemap-packs.xml")
    for slug in PACK_SLUGS:
        url = f"{SITE_ORIGIN}/packs/{slug}/"
        if url not in llms_text:
            failures.append(f"llms.txt missing {url}")
        if url not in packs_sitemap_text:
            failures.append(f"sitemap-packs.xml missing {url}")
    return failures


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Validate local build and preview remote diff without writing")
    parser.add_argument("--apply", action="store_true", help="Rsync packs/ to Contabo and update llms.txt + sitemap.xml")
    parser.add_argument("--verify-only", action="store_true", help="Only run live GET and HEAD HTTP 200 checks")
    args = parser.parse_args()

    if args.verify_only:
        verify_live()
        return

    if not args.dry_run and not args.apply:
        parser.error("Pass --dry-run, --apply, or --verify-only")

    # Never sync the GitHub mirror or a caller-supplied preview directory.
    with tempfile.TemporaryDirectory() as site:
        publish(stage_listingrail(Path(site), RELEASED), dry_run=args.dry_run)


def _merge_repo_pack_discovery(packs_dir: Path) -> None:
    """Preserve extra URLs and entries committed in packs/sitemap-packs.xml and packs/llms.txt."""
    repo_packs = Path(__file__).resolve().parent.parent / "packs"
    repo_sm = repo_packs / "sitemap-packs.xml"
    staged_sm = packs_dir / "sitemap-packs.xml"
    if repo_sm.is_file() and staged_sm.is_file():
        staged_text = staged_sm.read_text(encoding="utf-8")
        extra_urls = [
            line
            for line in repo_sm.read_text(encoding="utf-8").splitlines()
            if "<url><loc>" in line and line.strip() not in staged_text
        ]
        if extra_urls and "</urlset>" in staged_text:
            staged_sm.write_text(
                staged_text.replace("</urlset>", "\n".join(extra_urls) + "\n</urlset>"),
                encoding="utf-8",
            )

    for name in ("index.html", "index.md"):
        repo_hub = repo_packs / name
        staged_hub = packs_dir / name
        if repo_hub.is_file() and staged_hub.is_file():
            staged_hub.write_bytes(repo_hub.read_bytes())

    repo_llms = repo_packs / "llms.txt"
    staged_llms = packs_dir / "llms.txt"
    if repo_llms.is_file() and staged_llms.is_file():
        staged_text = staged_llms.read_text(encoding="utf-8")
        repo_lines = repo_llms.read_text(encoding="utf-8").splitlines()
        extra_blocks: list[str] = []
        i = 0
        while i < len(repo_lines):
            line = repo_lines[i]
            if line.startswith("- [") and f"({SITE_ORIGIN}/packs/" in line:
                slug_url = line.split("(", 1)[1].split(")", 1)[0]
                block = [line]
                if i + 1 < len(repo_lines) and repo_lines[i + 1].startswith("  - "):
                    block.append(repo_lines[i + 1])
                    i += 1
                if slug_url not in staged_text:
                    extra_blocks.extend(block)
            i += 1
        if extra_blocks and "\n## Tradeoffs" in staged_text:
            staged_llms.write_text(
                staged_text.replace("\n## Tradeoffs", "\n" + "\n".join(extra_blocks) + "\n\n## Tradeoffs"),
                encoding="utf-8",
            )


def publish(packs_dir: Path, *, dry_run: bool) -> None:
    _merge_repo_pack_discovery(packs_dir)
    required_local = [
        packs_dir / "index.html",
        packs_dir / "index.md",
        packs_dir / "packs.css",
        packs_dir / "packs.js",
        packs_dir / "llms.txt",
        packs_dir / "sitemap-packs.xml",
    ] + [packs_dir / s / "index.html" for s in PACK_SLUGS] + [packs_dir / f"{s}.md" for s in MD_TWIN_SLUGS]
    for slug in RELEASED:
        required_local.extend([packs_dir / slug / "index.html", packs_dir / f"{slug}.md",
                               packs_dir / slug / "worksheet.csv"])
    missing = [str(p) for p in required_local if not p.is_file()]
    if missing:
        print(f"Missing built files: {missing}", file=sys.stderr)
        sys.exit(1)

    local_site = Path(REMOTE_SITE)
    is_local = local_site.is_dir() and (local_site / "llms.txt").is_file()
    if is_local:
        remote_llms = (local_site / "llms.txt").read_text(encoding="utf-8")
        remote_sitemap = (local_site / "sitemap.xml").read_text(encoding="utf-8")
        remote_packs_sitemap = (
            (local_site / "sitemap-packs.xml").read_text(encoding="utf-8")
            if (local_site / "sitemap-packs.xml").is_file()
            else ""
        )
    else:
        remote_llms = subprocess.check_output(
            ["ssh", REMOTE_HOST, f"cat {REMOTE_SITE}/llms.txt"], text=True
        )
        remote_sitemap = subprocess.check_output(
            ["ssh", REMOTE_HOST, f"cat {REMOTE_SITE}/sitemap.xml"], text=True
        )
        remote_packs_sitemap = subprocess.check_output(
            ["ssh", REMOTE_HOST, f"cat {REMOTE_SITE}/sitemap-packs.xml 2>/dev/null || true"], text=True
        )
    new_llms = merge_llms_txt(remote_llms)
    new_sitemap = merge_sitemap_index(remote_sitemap)
    new_packs_sitemap = merge_sitemap_packs(
        (packs_dir / "sitemap-packs.xml").read_text(encoding="utf-8"),
        remote_packs_sitemap,
    )
    (packs_dir / "sitemap-packs.xml").write_text(new_packs_sitemap, encoding="utf-8")

    target_packs = f"{local_site}/packs/" if is_local else f"{REMOTE_HOST}:{REMOTE_SITE}/packs/"
    target_label = str(local_site) if is_local else f"{REMOTE_HOST}:{REMOTE_SITE}"
    if dry_run:
        print(f"[DRY-RUN] Verified {len(required_local)} local artifacts under {packs_dir}")
        print(f"[DRY-RUN] Worksheet routes: {sorted(RELEASED)}")
        subprocess.run(["rsync", "-nric", f"{packs_dir}/", target_packs], check=True)
        print(f"[DRY-RUN] Would copy {packs_dir}/sitemap-packs.xml -> {target_label}/sitemap-packs.xml")
        print(f"[DRY-RUN] llms.txt bytes: {len(remote_llms)} -> {len(new_llms)} (+{len(new_llms) - len(remote_llms)})")
        print(f"[DRY-RUN] sitemap.xml bytes: {len(remote_sitemap)} -> {len(new_sitemap)} (+{len(new_sitemap) - len(remote_sitemap)})")
        print(f"[DRY-RUN] Live URLs to verify after apply: {len(expected_live_urls())} (GET + HEAD)")
        return

    # Apply mode
    if is_local:
        (local_site / "packs").mkdir(parents=True, exist_ok=True)
        subprocess.run(["rsync", "-az", "--delay-updates", f"{packs_dir}/", target_packs], check=True)
        (local_site / "sitemap-packs.xml").write_bytes((packs_dir / "sitemap-packs.xml").read_bytes())
        (local_site / "llms.txt").write_text(new_llms, encoding="utf-8")
        (local_site / "sitemap.xml").write_text(new_sitemap, encoding="utf-8")
    else:
        subprocess.run(
            ["ssh", REMOTE_HOST, f"mkdir -p {REMOTE_SITE}/packs"],
            check=True,
        )
        subprocess.run(
            ["rsync", "-az", "--delay-updates", f"{packs_dir}/", target_packs],
            check=True,
        )
        subprocess.run(
            ["scp", str(packs_dir / "sitemap-packs.xml"), f"{REMOTE_HOST}:{REMOTE_SITE}/sitemap-packs.xml"],
            check=True,
        )
        subprocess.run(
            ["ssh", REMOTE_HOST, f"cat > {REMOTE_SITE}/llms.txt"],
            input=new_llms,
            text=True,
            check=True,
        )
        subprocess.run(
            ["ssh", REMOTE_HOST, f"cat > {REMOTE_SITE}/sitemap.xml"],
            input=new_sitemap,
            text=True,
            check=True,
        )
    print(f"Deployed /packs/, /sitemap-packs.xml, updated /llms.txt and /sitemap.xml ({target_label}).")
    verify_live()


if __name__ == "__main__":
    main()
