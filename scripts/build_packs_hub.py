#!/usr/bin/env python3
"""Build the Listingrail /packs/ owned-domain AEO buyer-guide & sample-preview hub.

Generates:
  packs/index.html
  packs/packs.css
  packs/packs.js
  packs/llms.txt
  packs/sitemap-packs.xml
  packs/index.md
  packs/<slug>.md            (Markdown twins of the 13 Gumroad pack buyer guides)
  packs/<slug>/index.html  (for all 13 live factory_bundles Gumroad packs)

The public mirror keeps worksheet HTML noindex with embedded downloads.
--review-site builds Listingrail candidates including Markdown and CSV offline.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import html
import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

if __package__:
    from .pack_cases import render_case
    from .pack_examples import GUIDES, OFFERS, PROFILES, VERIFIED, Guide
else:
    from pack_cases import render_case
    from pack_examples import GUIDES, OFFERS, PROFILES, VERIFIED, Guide

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "packs"
SITE_ORIGIN = "https://listingrail.com"
NLWEB_ORIGIN = "https://factory-bundles-nlweb.netlify.app"
TODAY = "2026-12-15"
GTM_ID = "GTM-PQG7BMFT"
ATTRIBUTION_QUERY = "utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles"


def attributed_checkout(url: str) -> str:
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}{ATTRIBUTION_QUERY}"


@dataclass
class CompetitorRow:
    tool: str
    pricing: str
    model: str
    best_for: str
    tradeoff: str


@dataclass
class PackSpec:
    slug: str
    name: str
    short_name: str
    category: str
    team: str
    price_usd: int
    gumroad_url: str
    zip_size: str
    csv_rows: int
    csv_filename: str
    workflow_filename: str
    workflow_nodes: int
    headline: str
    summary: str
    buyer_problem: str
    workflow_summary: str
    workflow_json_preview: str
    csv_headers: list[str]
    csv_sample_rows: list[list[str]]
    notion_views: list[str]
    notion_fields: list[str]
    roi_default_hours: float
    roi_default_rate: int
    roi_saas_monthly: int
    deliverables: list[str]
    tradeoffs: list[str]
    competitors: list[CompetitorRow]
    faqs: list[tuple[str, str]]
    keywords: list[str] = field(default_factory=list)
    meta_title: str = ""
    meta_description: str = ""
    meta_date_published: str = ""
    meta_date_modified: str = ""
    resource_links: list[tuple[str, str]] = field(default_factory=list)
    source_url: str = ""
    source_label: str = ""


PACKS: list[PackSpec] = [
    PackSpec(
        slug="agency-client-kpi-alerting",
        name="Agency Automated Client KPI & Alerting Pack",
        short_name="Agency Client KPI & Alerting",
        category="Agency Ops",
        team="Marketing & dev-data agencies",
        price_usd=49,
        gumroad_url="https://benthepythondev.gumroad.com/l/vqblwh",
        zip_size="4.69 KB",
        csv_rows=300,
        csv_filename="agency-client-reporting-pack_sample_300.csv",
        workflow_filename="agency-client-reporting-pack_workflow.json",
        workflow_nodes=4,
        headline="Automated client KPI reporting and threshold alerts without per-client SaaS seats",
        summary=(
            "A one-time $49 operational kit for agencies replacing manual weekly KPI spreadsheets "
            "and $79-$349/month reporting seats with an importable n8n workflow, 300-row sample CSV, "
            "Notion client tracker blueprint, ROI calculator, and setup playbook."
        ),
        buyer_problem=(
            "Agencies managing 10 to 40 retainer clients either burn 4 to 8 hours every Monday pulling "
            "CPL, ROAS, and pacing figures into decks, or pay $15-$25 per client per month to SaaS "
            "reporting dashboards that still fail to alert account managers mid-week when CPA spikes."
        ),
        workflow_summary=(
            "Scheduled n8n pipeline that pulls normalized client KPI rows, compares spend and cost-per-lead "
            "against per-client alert thresholds, and routes breach summaries to Slack or email before weekly calls."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Agency Client KPI & Alerting Pipeline",
                "nodes": [
                    {"name": "Weekly KPI Schedule", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Load Client Thresholds", "type": "n8n-nodes-base.set"},
                    {"name": "Evaluate KPI Breaches", "type": "n8n-nodes-base.code"},
                    {"name": "Dispatch Account Alert", "type": "n8n-nodes-base.httpRequest"},
                ],
                "connections": {
                    "Weekly KPI Schedule": {"main": [[{"node": "Load Client Thresholds"}]]},
                    "Load Client Thresholds": {"main": [[{"node": "Evaluate KPI Breaches"}]]},
                    "Evaluate KPI Breaches": {"main": [[{"node": "Dispatch Account Alert"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["client_id", "account_name", "channel", "spend_usd", "leads", "cpl_usd", "target_cpl_usd", "alert_state"],
        csv_sample_rows=[
            ["CL-104", "Northwind Dental Group", "Google Search", "4820.00", "94", "51.28", "55.00", "OK"],
            ["CL-118", "Harborline HVAC", "Meta Lead Ads", "3190.00", "38", "83.95", "65.00", "BREACH"],
            ["CL-127", "Vantage Legal LLP", "Google Search", "6400.00", "52", "123.08", "120.00", "WARN"],
            ["CL-133", "Redwood Roofing Co", "Local Services", "2150.00", "49", "43.88", "50.00", "OK"],
        ],
        notion_views=[
            "Active Client Health Board (grouped by alert_state: OK / WARN / BREACH)",
            "Weekly KPI Ledger Table (sortable by CPL variance and pacing)",
            "Escalation Log View (filtered to unresolved threshold breaches)",
        ],
        notion_fields=["Client Name", "Retainer Tier", "Target CPL", "Actual CPL", "7d Spend", "Alert Status", "Account Owner"],
        roi_default_hours=5.0,
        roi_default_rate=85,
        roi_saas_monthly=149,
        deliverables=[
            "Importable n8n Workflow JSON — pre-wired automation nodes ready to import directly into n8n",
            "Structured Sample CSV Dataset (300 rows) — clean schema ready for immediate pipeline testing",
            "Notion Dashboard Blueprint — pre-designed views for pipeline, table tracking, and alerts",
            "ROI Calculator CSV — plug in team volume to model monthly hours saved",
            "Quickstart Playbook (Markdown) — step-by-step setup guide to connect credentials and go live",
        ],
        tradeoffs=[
            "Not a hosted SaaS reporting portal — you run the workflow in your own n8n Cloud or self-hosted n8n instance.",
            "Does not bundle OAuth connectors for ad platforms; you connect your own Google Ads, Meta, or Sheet credentials in n8n.",
            "The 300-row CSV is synthetic sample data for schema and threshold testing, not live client account metrics.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$49 one-time", "Self-hosted n8n + Notion + CSV", "Agencies wanting full workflow ownership with zero per-client seat fees", "Requires your own n8n workspace and API/Sheet credentials"),
            CompetitorRow("AgencyAnalytics", "$79-$349+/mo", "Hosted SaaS (per client)", "Turnkey white-label client logins with 80+ native OAuth integrations", "Cost scales linearly as you add client accounts"),
            CompetitorRow("DashThis", "$49-$479/mo", "Hosted SaaS (per dashboard)", "Fast visual PDF/link dashboards for non-technical account teams", "Limited custom webhook alerting and data transformation"),
            CompetitorRow("Swydo", "$69+/mo", "Hosted SaaS (per data source)", "PPC-focused scheduled PDF reporting", "Recurring subscription even for low-touch retainer clients"),
        ],
        faqs=[
            ("What exact files are inside the Agency Automated Client KPI & Alerting Pack ZIP?", "The 4.69 KB instant download ZIP contains an importable n8n workflow JSON, a 300-row structured sample CSV dataset, a Notion dashboard blueprint in Markdown, an ROI calculator CSV, and a quickstart setup playbook."),
            ("Do I need a paid SaaS reporting subscription to use this pack?", "No. The pack is a one-time $49 purchase on Gumroad. You run the workflow on your own self-hosted n8n instance (free open-source community edition) or an existing n8n Cloud plan."),
            ("Does this pack connect directly to Google Ads or Meta Ads out of the box?", "You supply your own credentials inside n8n (via Google Sheets, ad-platform HTTP/API nodes, or your warehouse). The pack gives you the pre-wired workflow structure, alert logic, sample schema, and Notion tracking views."),
            ("Can I use this across unlimited agency clients?", "Yes. One team license covers unlimited internal client accounts at your agency; resale or redistribution of the template pack itself is not permitted."),
        ],
        keywords=["agency client kpi reporting n8n template", "automated client alerting workflow", "agencyanalytics alternative self hosted"],
    ),
    PackSpec(
        slug="b2b-data-ops-enrichment",
        meta_title="B2B Data Ops & Enrichment Automation Pack ($129)",
        meta_description="B2B Data Ops & Enrichment Automation Pack ($129): 4-node n8n workflow, 1,000-row sample CSV, Notion blueprint, ROI calculator and direct Gumroad checkout.",
        meta_date_published="2026-12-15",
        meta_date_modified="2026-12-23",
        name="B2B Data Ops & Enrichment Automation Pack",
        short_name="B2B Data Ops & Enrichment",
        category="RevOps & Data",
        team="RevOps & B2B data teams",
        price_usd=129,
        gumroad_url="https://benthepythondev.gumroad.com/l/rdpjif",
        zip_size="10.8 KB",
        csv_rows=1000,
        csv_filename="b2b-data-ops-enrichment-pack_sample_1000.csv",
        workflow_filename="b2b-data-ops-enrichment-pack_workflow.json",
        workflow_nodes=4,
        headline="Own your B2B lead enrichment and CRM hygiene pipeline without per-credit SaaS lock-in",
        summary=(
            "A one-time $129 automation kit for B2B RevOps and data teams combining an importable n8n "
            "enrichment workflow, a 1,000-row structured sample CSV, Notion ops blueprint, ROI calculator, "
            "and setup playbook."
        ),
        buyer_problem=(
            "RevOps teams pay $149 to $800+ per month for waterfall enrichment tools where every re-run "
            "burns credits, deduplication rules are locked inside proprietary tables, and exporting clean "
            "normalized schemas to Postgres or HubSpot requires fragile glue scripts."
        ),
        workflow_summary=(
            "Importable n8n pipeline that ingests raw domain or company rows, normalizes fields, routes "
            "enrichment calls through your own API keys, and logs verified records into your CRM or Notion tracker."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "B2B Data Ops & Enrichment Pipeline",
                "nodes": [
                    {"name": "Batch Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Normalize Domain Keys", "type": "n8n-nodes-base.code"},
                    {"name": "Enrich Company Payload", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Upsert Verified Record", "type": "n8n-nodes-base.set"},
                ],
                "connections": {
                    "Batch Schedule Trigger": {"main": [[{"node": "Normalize Domain Keys"}]]},
                    "Normalize Domain Keys": {"main": [[{"node": "Enrich Company Payload"}]]},
                    "Enrich Company Payload": {"main": [[{"node": "Upsert Verified Record"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["account_id", "company_domain", "industry", "employee_band", "tech_stack_signal", "enrichment_status", "updated_at"],
        csv_sample_rows=[
            ["ACC-0041", "meridianlogistics.io", "Freight & Logistics", "51-200", "HubSpot; Snowflake", "VERIFIED", "2026-12-01"],
            ["ACC-0042", "kestrelbio.com", "Biotech", "11-50", "Salesforce; AWS", "VERIFIED", "2026-12-01"],
            ["ACC-0043", "foundryworks.co", "Industrial SaaS", "201-500", "Segment; Postgres", "NEEDS_REVIEW", "2026-12-02"],
            ["ACC-0044", "northstarfreight.net", "Supply Chain", "51-200", "Pipedrive; Stripe", "VERIFIED", "2026-12-02"],
        ],
        notion_views=[
            "Enrichment Queue (grouped by enrichment_status)",
            "Account Schema Ledger (1,000-row benchmark structure)",
            "Data Quality Exceptions (missing domain, bounced email, stale sync)",
        ],
        notion_fields=["Company Domain", "Industry", "Employee Band", "CRM ID", "Enrichment Source", "Confidence Score", "Last Synced"],
        roi_default_hours=6.0,
        roi_default_rate=95,
        roi_saas_monthly=349,
        deliverables=[
            "Importable n8n Workflow JSON — pre-wired enrichment and normalization nodes",
            "Structured Sample CSV Dataset (1,000 rows) — schema benchmark for immediate pipeline testing",
            "Notion Dashboard Blueprint — views for enrichment queue, CRM mapping, and error alerts",
            "ROI Calculator CSV — compare one-time workflow ownership vs monthly credit platforms",
            "Quickstart Playbook (Markdown) — credential mapping and schedule activation checklist",
        ],
        tradeoffs=[
            "Does not include bundled third-party enrichment API credits (you bring your own Clearbit, Apollo, Hunter, or Apify API keys).",
            "The 1,000-row CSV is structured sample data for testing schema mapping and dedupe logic, not a purchased lead list.",
            "Best suited for technical RevOps teams comfortable running n8n rather than buyers expecting a turnkey web UI.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$129 one-time", "Self-hosted n8n + Notion + CSV", "RevOps teams wanting transparent enrichment logic and BYO API keys", "You supply your own enrichment API keys and n8n host"),
            CompetitorRow("Clay", "$149-$800/mo", "Hosted SaaS + credits", "Visual multi-provider waterfall spreadsheets with 75+ built-in providers", "High recurring cost; credit burn on large list refreshes"),
            CompetitorRow("Apollo.io", "$49-$119/user/mo", "Hosted SaaS database", "Teams wanting an all-in-one contact database plus sequencer", "Per-seat pricing and export credit caps"),
            CompetitorRow("HubSpot Breeze Intelligence", "Enterprise add-on", "Hosted CRM add-on", "Organizations standardized exclusively on HubSpot Enterprise", "Locked to HubSpot ecosystem; opaque credit tiers"),
        ],
        faqs=[
            ("Is the 1,000-row CSV a list of real B2B email leads I can cold-email?", "No. It is a 1,000-row structured sample dataset designed to test your n8n ingestion, deduplication, and Notion schema mapping before connecting live CRM or API sources."),
            ("Why pay $129 once instead of using Clay or Apollo?", "If you already hold API keys for data providers or run Apify/webhook scrapers, this pack gives you a reusable n8n + Notion architecture with zero monthly platform fee. If you want a hosted database of pre-scraped contacts, Clay or Apollo is a better fit."),
            ("What file size and format is the download?", "Instant 10.8 KB ZIP download via Gumroad containing the n8n JSON workflow, 1,000-row sample CSV, Notion blueprint Markdown, ROI calculator CSV, and quickstart playbook."),
            ("Can my team customize the n8n nodes after import?", "Yes. The workflow JSON is plain, editable n8n configuration with no obfuscation or vendor lock-in."),
        ],
        keywords=["b2b data enrichment n8n workflow", "clay alternative self hosted n8n", "revops data ops automation pack"],
    ),
    PackSpec(
        slug="b2b-recruiting-sourcing-ats",
        name="B2B Recruiting Sourcing & ATS Ops Pack",
        short_name="Recruiting Sourcing & ATS",
        category="Recruiting Ops",
        team="Recruiting & talent ops teams",
        price_usd=79,
        gumroad_url="https://benthepythondev.gumroad.com/l/ncfbzg",
        zip_size="7.39 KB",
        csv_rows=600,
        csv_filename="b2b-recruiting-sourcing-ops-pack_sample_600.csv",
        workflow_filename="b2b-recruiting-sourcing-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Standardize candidate sourcing intake and ATS pipeline handoffs in n8n and Notion",
        summary=(
            "A one-time $79 operational kit for recruiting ops teams combining an importable 3-node n8n "
            "workflow, a 600-row structured sample CSV, a Notion workspace blueprint, and an ROI spreadsheet calculator."
        ),
        buyer_problem=(
            "Recruiting agencies and internal talent teams juggle candidate exports from LinkedIn, Wellfound, "
            "and Greenhouse/Lever while paying $99-$500+/month for sourcing CRMs that still require manual "
            "stage updates and duplicate cleanup."
        ),
        workflow_summary=(
            "Importable 3-node n8n automation starter ready to connect your candidate intake webhook or schedule "
            "to your ATS or Notion recruiting workspace."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "B2B Recruiting Sourcing & ATS Pipeline",
                "nodes": [
                    {"name": "Sourcing Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch & Map Candidate Rows", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Format ATS Handoff Payload", "type": "n8n-nodes-base.set"},
                ],
                "connections": {
                    "Sourcing Schedule Trigger": {"main": [[{"node": "Fetch & Map Candidate Rows"}]]},
                    "Fetch & Map Candidate Rows": {"main": [[{"node": "Format ATS Handoff Payload"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["REC-001", "Senior Backend Engineer — Berlin", "95000", "EUR", "2026-12-01T08:00:00Z"],
            ["REC-002", "Staff Data Engineer — Remote US", "185000", "USD", "2026-12-01T08:05:00Z"],
            ["REC-003", "Principal DevOps Lead — London", "118000", "GBP", "2026-12-01T08:10:00Z"],
            ["REC-004", "Head of RevOps — Austin", "162000", "USD", "2026-12-01T08:15:00Z"],
        ],
        notion_views=[
            "Requisition Pipeline Table (role, compensation band, stage, owner)",
            "Sourcing Funnel Board (Sourced -> Screened -> Submitted -> Offer)",
            "Weekly Placement Velocity Summary",
        ],
        notion_fields=["Requisition ID", "Role / Entity", "Comp Metric", "Currency", "Captured Timestamp", "Pipeline Stage"],
        roi_default_hours=4.5,
        roi_default_rate=75,
        roi_saas_monthly=129,
        deliverables=[
            "Importable n8n Workflow (b2b-recruiting-sourcing-ops-pack_workflow.json) — 3-node starter pipeline",
            "Structured Sample Dataset (b2b-recruiting-sourcing-ops-pack_sample_600.csv) — 600 populated rows across id, entity_name, metric_value, currency, captured_at",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md) — pre-structured database views for tables and pipelines",
            "ROI Spreadsheet Calculator CSV — model sourcing hours saved per recruiter",
        ],
        tradeoffs=[
            "The 3-node n8n workflow is a starter pipeline skeleton — you configure your own ATS API endpoint (Greenhouse, Lever, Ashby) and credentials inside n8n.",
            "The 600-row CSV uses a generic 5-column schema (id, entity_name, metric_value, currency, captured_at) for immediate import and schema checks; extend columns to match your ATS.",
            "Does not include LinkedIn scraping or candidate email lookup credits.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$79 one-time", "n8n JSON + Notion + 600-row CSV", "Lean recruiting teams building a custom n8n + Notion sourcing bridge", "Starter 3-node workflow requires adding your ATS API credentials"),
            CompetitorRow("Recruiterflow", "$99-$129/user/mo", "Hosted Recruiting CRM/ATS", "Agencies wanting built-in email sequences and Chrome extension", "Per-seat recurring subscription every month"),
            CompetitorRow("Gem", "Custom (~$500+/mo)", "Enterprise Sourcing CRM", "In-house enterprise talent teams needing deep Greenhouse/Workday sync", "Annual enterprise contract and implementation overhead"),
            CompetitorRow("Greenhouse / Lever", "$300+/mo", "Full ATS Platform", "Companies needing compliant job boards, scorecards, and offer letters", "Heavyweight when you only need a lightweight sourcing ops layer"),
        ],
        faqs=[
            ("What columns are in the 600-row sample CSV?", "The live file b2b-recruiting-sourcing-ops-pack_sample_600.csv contains 600 populated records across five schema-check columns: id, entity_name, metric_value, currency, and captured_at."),
            ("Does this replace Greenhouse, Lever, or Ashby?", "No. It is a lightweight ops bridge and Notion workspace blueprint that pairs with an existing ATS or runs a boutique agency's sourcing pipeline without per-seat CRM fees."),
            ("How many nodes are in the included n8n workflow?", "It ships as a clean 3-node importable n8n JSON workflow (b2b-recruiting-sourcing-ops-pack_workflow.json) ready to import and bind to your ATS or job-board API credentials."),
            ("Is there a recurring subscription?", "No. It is a single $79 one-time payment on Gumroad with instant ZIP download (7.39 KB)."),
        ],
        keywords=["recruiting ops n8n template", "b2b sourcing ats workflow", "notion recruiting pipeline blueprint"],
    ),
    PackSpec(
        slug="cars-com-ops",
        name="Cars.com Ops Pack",
        short_name="Cars.com Vehicle Ops",
        category="Automotive & Dealer Ops",
        team="automotive data & dealership ops teams",
        price_usd=59,
        gumroad_url="https://benthepythondev.gumroad.com/l/bcqxup",
        zip_size="5.39 KB",
        csv_rows=400,
        csv_filename="cars-com-ops-pack_sample_400.csv",
        workflow_filename="cars-com-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Run a self-owned Cars.com vehicle listing sync without a recurring data platform",
        summary=(
            "A one-time $59 Cars.com ops kit for automotive data and dealership teams: an importable "
            "3-node n8n workflow, a 400-row sample CSV, a Notion dashboard blueprint, an ROI calculator "
            "and a setup playbook."
        ),
        buyer_problem=(
            "Automotive data teams and dealership analysts tracking Cars.com vehicle listings either rebuild "
            "a spreadsheet pipeline by hand or pay recurring fees for extraction tools, while still needing "
            "their own workflow to normalize rows, store history and alert on changes."
        ),
        workflow_summary=(
            "Importable 3-node n8n workflow (Schedule Trigger -> HTTP Request Fetch Data -> Google Sheets "
            "Upsert Sheet) wired to pull vehicle rows from your own HTTP data source on a schedule and "
            "upsert them into a Google Sheet."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Cars.com Ops Pack Daily Sync",
                "active": False,
                "nodes": [
                    {"name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Data", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets"},
                ],
                "connections": {
                    "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
                    "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
                },
                "settings": {"executionOrder": "v1"},
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["cars-com-ops-pack-0001", "Dev Data Record 1", "52.75", "USD", "2026-12-01T09:15:00Z"],
            ["cars-com-ops-pack-0002", "Dev Data Record 2", "56.50", "USD", "2026-12-01T09:30:00Z"],
            ["cars-com-ops-pack-0003", "Dev Data Record 3", "60.25", "USD", "2026-12-01T09:45:00Z"],
            ["cars-com-ops-pack-0004", "Dev Data Record 4", "64.00", "USD", "2026-12-01T10:00:00Z"],
        ],
        notion_views=[
            "Master Dashboard - Table view",
            "Master Dashboard - Pipeline view",
            "Master Dashboard - Alerts view",
        ],
        notion_fields=[],
        roi_default_hours=14.0,
        roi_default_rate=65,
        roi_saas_monthly=99,
        deliverables=[
            "Importable n8n Workflow (cars-com-ops-pack_workflow.json): 3 nodes, Schedule Trigger, HTTP Request and Google Sheets upsert",
            "Structured Sample Dataset (cars-com-ops-pack_sample_400.csv): 400 rows across id, entity_name, metric_value, currency, captured_at for schema checks",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md): Master Dashboard with Table, Pipeline and Alerts views",
            "ROI Spreadsheet Calculator (cars-com-ops-pack_calculator.csv): 14 hours saved at $65/hr default model",
            "Quickstart Setup Playbook (PLAYBOOK.md): rollout checklist for credentials and schedule activation",
        ],
        tradeoffs=[
            "Does not include live Cars.com scraping, proxies or a Cars.com API key. Connect your own HTTP source, such as the Cars.com Scraper on Apify or your own endpoint.",
            "The 400-row CSV uses a 5-column schema-check format (id, entity_name, metric_value, currency, captured_at) with placeholder rows for import testing, not live Cars.com listings.",
            "The Notion blueprint is a lightweight Markdown starter with one Master Dashboard and three views, not a pre-built multi-database CRM.",
            "The n8n workflow imports inactive with empty node parameters. Connect your HTTP source and Google Sheets credentials before activating the schedule.",
            "Independent kit, not affiliated with or endorsed by Cars.com.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$59 one-time", "n8n JSON + Notion + 400-row CSV", "Automotive data and dealership teams wanting a self-owned workflow layer", "Starter 3-node workflow with empty parameters; no bundled scraper or live feed"),
            CompetitorRow("Cars.com Scraper - Vehicle Data & Deal Finder (benthepythondev)", "$2.00 / 1,000 results", "Apify Actor (pay per result)", "Live Cars.com listing extraction with price, mileage, VIN, deal ratings and flip scores", "Pay-per-result extraction; the workflow, Notion and ROI layer is not included"),
            CompetitorRow("Cars.com Scraper (datascrapers)", "$1.00 / 1,000 cars", "Apify Actor (pay per event)", "Scraping Cars.com search-result URLs into price, specs and dealer rows", "Search-URL input only; no n8n, Notion or ROI operations kit"),
            CompetitorRow("Cars.com Scraper (crawloop)", "Apify Actor pricing", "Apify Actor", "Listing extraction with VIN lookup and optional new-ad monitor mode", "Hosted actor only; no spreadsheet, Notion or ROI workflow"),
            CompetitorRow("Car Sales AI Agent (william-ekholm)", "Free community workflow", "n8n community template", "Email-to-inventory AI sales assistant for car dealerships", "Sales-reply demo, not a Cars.com data operations kit"),
        ],
        faqs=[
            ("What is Cars.com Ops Pack and who is it for?", "Cars.com Ops Pack is a one-time $59 operations kit for automotive data and dealership teams that collect Cars.com vehicle listing rows and want a repeatable n8n, Google Sheets and Notion workflow. It includes a 3-node n8n workflow, a 400-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook."),
            ("Does this pack include live scraping, proxies or a Cars.com API key?", "No. It is the workflow and operations layer. Connect your own HTTP data source in the Fetch Data node, such as the Cars.com Scraper on Apify or your own endpoint. The 400-row CSV is a schema-check sample, not a live dump of Cars.com listings, and the pack does not include scraping compute or proxy credits."),
            ("What exact files are in the 5.39 KB ZIP?", "cars-com-ops-pack_workflow.json (3-node n8n workflow), cars-com-ops-pack_sample_400.csv (400 rows across id, entity_name, metric_value, currency, captured_at), NOTION_TEMPLATE.md (Master Dashboard with Table, Pipeline and Alerts views), cars-com-ops-pack_calculator.csv (ROI model) and PLAYBOOK.md (setup checklist)."),
            ("How do I connect live Cars.com listing data to the n8n workflow?", "Connect your own live source in the Fetch Data HTTP Request node, map the response into your Google Sheet columns, connect Google Sheets credentials to Upsert Sheet, test the mapping with the 400-row sample CSV, and then activate the schedule trigger. The pack does not bundle a scraper or live Cars.com data."),
            ("What is inside the Notion blueprint?", "NOTION_TEMPLATE.md is a lightweight starter blueprint with one Master Dashboard and three views (Table, Pipeline and Alerts). It is not a pre-built multi-database CRM, so you can adapt the views to your own vehicle listing and pricing fields."),
            ("Is the n8n workflow ready to run as-is?", "The workflow has three wired nodes (Schedule Trigger, Fetch Data HTTP Request and Upsert Sheet Google Sheets) and imports inactive with empty node parameters. You connect your HTTP source and Google Sheets credentials, map fields and then activate it."),
            ("Does the pack track dealer inventory, prices or price drops for me?", "No. It supplies the workflow, schema sample, Notion starter and ROI model. Tracking coverage and price-drop logic depend on the data source you connect and how you map its fields in n8n."),
            ("Is this a one-time purchase or a subscription?", "It is a one-time $59 purchase on Gumroad with instant ZIP delivery and no recurring subscription. Gumroad is the Merchant of Record and issues the VAT or sales-tax receipt at checkout."),
        ],
        keywords=[
            "Cars.com scraper",
            "Cars.com API alternative",
            "Cars.com vehicle data",
            "Cars.com Ops Pack",
            "car dealership inventory n8n workflow",
            "Cars.com listing monitor",
            "vehicle listing automation template",
            "car price tracking spreadsheet",
            "Notion vehicle inventory template",
            "used car market data CSV",
        ],
        meta_title="Cars.com Ops Pack: Vehicle Data n8n Workflow & Notion ($59)",
        meta_description="Inspect Cars.com Ops Pack ($59): 3-node n8n workflow, 400-row sample CSV schema, Notion dashboard, ROI calculator, buyer FAQ and Gumroad checkout.",
        resource_links=[
            ("Cars.com Scraper on Apify for live vehicle listings", "https://apify.com/benthepythondev/cars-com-scraper?utm_source=listingrail&utm_medium=packs_cars_com_ops"),
            ("Cars.com Scraper agent skill (input schema, pricing and output fields)", "https://benthepythondev00.github.io/skills/apify-cars-com/SKILL.md"),
            ("Public Apify actor catalog for data teams", "https://benthepythondev00.github.io/"),
            ("All B2B ops packs", "https://listingrail.com/packs/"),
        ],
    ),
    PackSpec(
        slug="casa-it-ops",
        name="Casa.it Ops Pack",
        short_name="Casa.it Proptech Ops",
        category="Real Estate & Proptech",
        team="Italian proptech & brokerage teams",
        price_usd=99,
        gumroad_url="https://benthepythondev.gumroad.com/l/eueaqv",
        zip_size="7.17 KB",
        csv_rows=600,
        csv_filename="casa-it-ops-pack_sample_600.csv",
        workflow_filename="casa-it-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Italian property listing ops blueprint for Casa.it monitoring in n8n and Notion",
        summary=(
            "A one-time $99 Casa.it ops kit for Italian proptech and real-estate teams: an importable 3-node "
            "n8n workflow, 600-row structured sample CSV, Notion property pipeline blueprint, and ROI calculator "
            "for monitoring Casa.it property listings."
        ),
        buyer_problem=(
            "Italian brokerages, short-term rental operators, and proptech analysts monitoring Casa.it "
            "spend hours checking new listings and price cuts manually because Casa.it has no public developer "
            "API and custom scraping retainers cost $500-$1,500/month."
        ),
        workflow_summary=(
            "Importable 3-node n8n automation pipeline structured to ingest normalized property rows from "
            "an Italian portal extractor (such as benthepythondev/casa-it-scraper on Apify or Listingrail Italy feeds) "
            "into your Notion deal desk."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Casa.it Deal Ops Pipeline",
                "nodes": [
                    {"name": "Daily Italy Market Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Casa.it Dataset Endpoint", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Normalize Listing Schema", "type": "n8n-nodes-base.set"},
                ],
                "connections": {
                    "Daily Italy Market Trigger": {"main": [[{"node": "Fetch Casa.it Dataset Endpoint"}]]},
                    "Fetch Casa.it Dataset Endpoint": {"main": [[{"node": "Normalize Listing Schema"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["CIT-201", "Trilocale Porta Romana — Milano", "485000", "EUR", "2026-12-01T07:00:00Z"],
            ["CIT-202", "Bilocale Prati — Roma", "340000", "EUR", "2026-12-01T07:02:00Z"],
            ["CIT-203", "Attico Centro Storico — Bologna", "520000", "EUR", "2026-12-01T07:05:00Z"],
            ["CIT-204", "Quadrilocale San Salvario — Torino", "275000", "EUR", "2026-12-01T07:08:00Z"],
        ],
        notion_views=[
            "Italy Acquisition Pipeline (sortable by EUR price and capture date)",
            "Price-Cut Watchlist View (flagging updated valuations)",
            "City Benchmark Summary Table",
        ],
        notion_fields=["Listing ID", "Property Title / Zone", "Asking Price", "Currency (EUR)", "Captured Timestamp"],
        roi_default_hours=5.0,
        roi_default_rate=80,
        roi_saas_monthly=299,
        deliverables=[
            "Importable n8n Workflow (casa-it-ops-pack_workflow.json) — 3-node automation pipeline",
            "Structured Sample Dataset (casa-it-ops-pack_sample_600.csv) — 600 populated records for schema checks",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md) — pre-structured database views for property tables and pipelines",
            "ROI Spreadsheet Calculator CSV — estimate hours saved vs manual portal review",
        ],
        tradeoffs=[
            "Does not include live Casa.it scraping compute or proxy credits — pair it with your own Apify Casa.it actor token or Listingrail API key.",
            "The 600-row CSV uses a 5-column schema-check format (id, entity_name, metric_value, currency, captured_at) for testing imports; it is not a live dump of active Casa.it ads.",
            "Designed for teams running n8n + Notion who want a clean operational scaffold rather than a hosted portal.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$99 one-time", "n8n JSON + Notion + 600-row CSV", "Proptech & brokerage ops teams pairing an extractor with Notion/n8n", "Requires your own live data source (Apify actor or API key)"),
            CompetitorRow("Listingrail Italy API", "$0-$149/mo", "Hosted Real Estate API", "Teams needing live Immobiliare.it & Idealista JSON without managing scrapers", "Covers 22 portals via API; Casa.it ops specifically uses Apify + this pack"),
            CompetitorRow("Custom Scraping Retainer", "$500-$1,500/mo", "Managed agency build", "Funds requiring custom legal/SLA agreements and bespoke ML scoring", "High monthly burn and slow iteration"),
            CompetitorRow("Bright Data Datasets", "$500+/mo min", "Enterprise dataset vendor", "Large institutions buying bulk historical snapshots", "High minimum spend and rigid delivery cadence"),
        ],
        faqs=[
            ("What is the Casa.it Ops Pack and who is it for?", "Casa.it Ops Pack is a one-time $99 workflow kit for Italian brokerages, short-term rental operators and proptech analysts who monitor Casa.it property listings in n8n and Notion. It includes a 3-node n8n workflow, a 600-row sample CSV, a Notion pipeline blueprint, an ROI calculator and a setup playbook."),
            ("Does the Casa.it Ops Pack include live scraping or proxies?", "No. The pack is the operational workflow kit (importable 3-node n8n JSON, 600-row schema-check CSV, Notion blueprint, and ROI calculator). To feed live listings into it, connect your own Apify Casa.it scraper token or Listingrail Italy API key."),
            ("What exact files are in the 7.17 KB ZIP?", "casa-it-ops-pack_workflow.json (3-node n8n workflow), casa-it-ops-pack_sample_600.csv (600 rows across id, entity_name, metric_value, currency, captured_at), NOTION_TEMPLATE.md, and the ROI calculator CSV."),
            ("Is this pack useful if I also track Idealista or Immobiliare.it?", "Yes. Because the n8n workflow and Notion schema normalize listings into a uniform table, you can point the HTTP node at Listingrail's Idealista or Immobiliare.it endpoints as well."),
            ("How do I connect live Casa.it listing data to the n8n workflow?", "Connect your own live source in the HTTP node, such as the Casa.it Scraper on Apify or Listingrail Italy feeds. The 600-row CSV is a schema-check sample, not a live dump of active Casa.it ads, and the pack does not include scraping compute or proxy credits."),
            ("Is there a subscription or recurring fee?", "No. Casa.it Ops Pack is a one-time $99 purchase with instant ZIP delivery. Gumroad is the Merchant of Record and issues the VAT or sales-tax receipt at checkout."),
            ("How is payment and invoicing handled?", "One-time $99 purchase via Gumroad, which acts as Merchant of Record and issues a VAT-compliant invoice automatically."),
        ],
        keywords=[
            "Casa.it n8n workflow",
            "Casa.it Ops Pack",
            "Casa.it property listing monitor",
            "Casa.it Notion template",
            "Casa.it API alternative",
            "Italy real estate automation",
            "Italian proptech ops pack",
            "real estate n8n workflow template",
            "Casa.it scraper integration",
            "Immobiliare.it Idealista workflow",
        ],
        meta_title="Casa.it Ops Pack — Italy Real Estate n8n & Notion Kit ($99)",
        meta_description="Inspect Casa.it Ops Pack ($99): Italy real estate n8n workflow, 600-row sample CSV schema, Notion property pipeline blueprint, FAQ and direct Gumroad checkout.",
        resource_links=[
            ("Casa.it API alternative guide for Python and MCP (English and Italian)", "https://benthepythondev00.github.io/casa-it-api-alternative-python-mcp.html"),
            ("Casa.it Scraper on Apify for live listing data", "https://apify.com/benthepythondev/casa-it-scraper?utm_source=listingrail&utm_medium=packs_casa_it_ops"),
            ("Listingrail Italy real estate feeds", "https://listingrail.com/feeds/"),
            ("All B2B ops packs", "https://listingrail.com/packs/"),
        ],
    ),
    PackSpec(
        slug="construction-takeoff-bid-tracking",
        meta_title="Construction Takeoff & Bid Tracking Ops Pack ($139)",
        meta_description="Construction Takeoff & Bid Tracking Ops Pack ($139): 3-node n8n workflow, 550-row sample CSV, Notion blueprint, ROI calculator and direct Gumroad checkout.",
        meta_date_published="2026-12-15",
        meta_date_modified="2026-12-23",
        name="Construction Takeoff & Bid Tracking Ops Pack",
        short_name="Construction Takeoff & Bids",
        category="Construction Ops",
        team="Estimators & general contractors",
        price_usd=139,
        gumroad_url="https://benthepythondev.gumroad.com/l/noheb",
        zip_size="6.98 KB",
        csv_rows=550,
        csv_filename="construction-takeoff-bid-ops-pack_sample_550.csv",
        workflow_filename="construction-takeoff-bid-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Track construction bid packages and takeoff deadlines without $300/month estimating seats",
        summary=(
            "A one-time $139 operational kit for construction ops and estimating teams combining an importable "
            "3-node n8n workflow, a 550-row structured sample CSV, a Notion bid-desk blueprint, and an ROI calculator."
        ),
        buyer_problem=(
            "Mid-sized contractors and specialty trade estimators lose high-margin bids when invitations sit "
            "buried in email threads, while enterprise suites like BuildingConnected Pro or Procore Estimating "
            "lock small estimating teams into $300+/month annual contracts."
        ),
        workflow_summary=(
            "Importable 3-node n8n pipeline designed to standardize incoming bid rows, log estimated contract "
            "values, and keep your Notion takeoff and bid-calendar views current."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Construction Takeoff & Bid Tracking Pipeline",
                "nodes": [
                    {"name": "Bid Intake Schedule", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Bid Log Source", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Map Bid Package Fields", "type": "n8n-nodes-base.set"},
                ],
                "connections": {
                    "Bid Intake Schedule": {"main": [[{"node": "Fetch Bid Log Source"}]]},
                    "Fetch Bid Log Source": {"main": [[{"node": "Map Bid Package Fields"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["BID-410", "Riverside Medical Wing — Mechanical", "642000", "USD", "2026-12-01T09:00:00Z"],
            ["BID-411", "Oakridge School Roof Replacement", "288500", "USD", "2026-12-01T09:15:00Z"],
            ["BID-412", "Westport Warehouse Concrete Slab", "415000", "USD", "2026-12-01T09:30:00Z"],
            ["BID-413", "Harborview Mixed-Use Electrical", "519000", "USD", "2026-12-01T09:45:00Z"],
        ],
        notion_views=[
            "Active Bid Calendar (ordered by submission deadline)",
            "Takeoff Status Board (Invited -> Takeoff In Progress -> Submitted -> Awarded)",
            "Bid Value & Hit-Rate Ledger",
        ],
        notion_fields=["Bid ID", "Project / Trade Scope", "Estimated Value", "Currency", "Captured Timestamp", "Estimator"],
        roi_default_hours=5.5,
        roi_default_rate=90,
        roi_saas_monthly=300,
        deliverables=[
            "Importable n8n Workflow (construction-takeoff-bid-ops-pack_workflow.json) — 3-node automation pipeline",
            "Structured Sample Dataset (construction-takeoff-bid-ops-pack_sample_550.csv) — 550 populated rows for schema checks",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md) — pre-structured database views for bid tracking and pipelines",
            "ROI Spreadsheet Calculator CSV — quantify estimating hours recovered per bid cycle",
        ],
        tradeoffs=[
            "Does not perform CAD/PDF blueprint takeoff measurement itself — pair with your existing PDF takeoff tool (Bluebeam, PlanSwift, or Stack) for quantity counts.",
            "The 550-row CSV uses a 5-column schema-check format (id, entity_name, metric_value, currency, captured_at) so you can validate imports immediately before adding trade-specific columns.",
            "You configure your own email/spreadsheet/ERP trigger credentials inside n8n.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$139 one-time", "n8n JSON + Notion + 550-row CSV", "Specialty contractors & estimators wanting a clean bid-tracking ops hub with zero seat fees", "Not a PDF blueprint measurement tool; starter 3-node workflow"),
            CompetitorRow("BuildingConnected Pro", "$300+/mo", "Autodesk SaaS network", "Large GCs managing hundreds of subcontractor invite lists", "Annual enterprise seat cost and steep onboarding"),
            CompetitorRow("PlanSwift", "$1,749/yr/license", "Desktop takeoff software", "Estimators needing on-screen PDF area/linear takeoff measurement", "Desktop-only license; weak cross-team bid pipeline tracking"),
            CompetitorRow("Procore Estimating", "Custom annual", "Enterprise construction ERP", "Large commercial builders standardizing full project financials", "Multi-thousand-dollar annual contract"),
        ],
        faqs=[
            ("Does this pack do automated PDF blueprint takeoffs?", "No. It is a bid-tracking and takeoff operations kit (n8n workflow JSON, 550-row sample CSV, Notion workspace blueprint, and ROI calculator). You still use Bluebeam, PlanSwift, or your preferred tool to measure drawings."),
            ("What is inside the 6.98 KB ZIP download?", "construction-takeoff-bid-ops-pack_workflow.json (3-node n8n pipeline), construction-takeoff-bid-ops-pack_sample_550.csv (550 schema-check rows), NOTION_TEMPLATE.md, and the ROI spreadsheet calculator CSV."),
            ("Can multiple estimators on my team share the Notion workspace and workflow?", "Yes. One $139 purchase covers internal use across your estimating team with no per-seat renewal fees."),
            ("How long does it take to import into n8n?", "Importing the JSON file takes under 2 minutes; connecting your Google Sheet, Notion database, or email intake credentials typically takes 15-30 minutes."),
        ],
        keywords=["construction bid tracking n8n template", "construction takeoff ops notion", "buildingconnected alternative small contractor"],
    ),
    PackSpec(
        slug="creator-ugc-sponsorship-rate-card",
        name="Creator UGC Sponsorship & Rate-Card Ops Pack",
        short_name="Creator UGC & Rate Cards",
        category="Creator & UGC Ops",
        team="Creator partnerships & UGC agencies",
        price_usd=59,
        gumroad_url="https://benthepythondev.gumroad.com/l/scekld",
        zip_size="5.31 KB",
        csv_rows=350,
        csv_filename="creator-ugc-sponsorship-ops-pack_sample_350.csv",
        workflow_filename="creator-ugc-sponsorship-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Run UGC creator rate cards and sponsorship deliverables without $199-$1,500/month influencer platforms",
        summary=(
            "A one-time $59 UGC creator rate-card and sponsorship ops kit for creator partnerships teams: an importable "
            "3-node n8n workflow, a 350-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook."
        ),
        buyer_problem=(
            "DTC brands and UGC agencies managing 20 to 150 creators pay $199 to $1,500+/month for influencer "
            "CRMs like Modash or Grin just to track creator rate cards, usage-rights windows, and deliverable "
            "approvals that fit cleanly inside a spreadsheet and n8n."
        ),
        workflow_summary=(
            "Importable 3-node n8n workflow (Schedule Trigger -> HTTP Request Fetch Data -> Google Sheets Upsert Sheet) "
            "that pulls creator metric rows on a schedule and upserts them into a Google Sheet."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Creator UGC Sponsorship & Rate-Card Ops Pack Daily Sync",
                "active": False,
                "nodes": [
                    {"name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Data", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets"},
                ],
                "connections": {
                    "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
                    "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
                },
                "settings": {"executionOrder": "v1"},
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["creator-ugc-sponsorship-ops-pack-0001", "Creator Partnerships Record 1", "52.75", "USD", "2026-12-01T09:15:00Z"],
            ["creator-ugc-sponsorship-ops-pack-0002", "Creator Partnerships Record 2", "56.50", "USD", "2026-12-01T09:30:00Z"],
            ["creator-ugc-sponsorship-ops-pack-0003", "Creator Partnerships Record 3", "60.25", "USD", "2026-12-01T09:45:00Z"],
            ["creator-ugc-sponsorship-ops-pack-0004", "Creator Partnerships Record 4", "64.00", "USD", "2026-12-01T10:00:00Z"],
        ],
        notion_views=[
            "Master Dashboard — Table view",
            "Master Dashboard — Pipeline view",
            "Master Dashboard — Alerts view",
        ],
        notion_fields=[],
        roi_default_hours=4.0,
        roi_default_rate=70,
        roi_saas_monthly=199,
        deliverables=[
            "Importable n8n Workflow (creator-ugc-sponsorship-ops-pack_workflow.json) — 3 nodes: Schedule Trigger, HTTP Request, Google Sheets upsert",
            "Structured Sample Dataset (creator-ugc-sponsorship-ops-pack_sample_350.csv) — 350 rows for schema checks",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md) — Master Dashboard with Table, Pipeline and Alerts views",
            "ROI Spreadsheet Calculator (creator-ugc-sponsorship-ops-pack_calculator.csv) — hours-saved and monthly ROI model",
            "Quickstart Setup Playbook (PLAYBOOK.md) — rollout checklist for credentials and schedule activation",
        ],
        tradeoffs=[
            "Does not include a searchable database of millions of influencer profiles (use Modash or TikTok Creator Marketplace for cold discovery).",
            "Does not process creator payouts or 1099/W-9 tax forms natively; keep Stripe, Wise, or Bill.com for disbursements.",
            "The 350-row CSV uses a 5-column schema-check structure (id, entity_name, metric_value, currency, captured_at) for immediate testing.",
            "The Notion blueprint is a lightweight Markdown starter (one Master Dashboard with Table, Pipeline and Alerts views), not a multi-database CRM.",
            "The n8n workflow imports with empty node parameters; connect your own HTTP source and Google Sheets credentials before activating it.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$59 one-time", "n8n JSON + Notion + 350-row CSV", "DTC brands & UGC agencies managing active creator rosters and rate cards", "No built-in influencer discovery database or payout rail"),
            CompetitorRow("Modash", "$199-$499/mo (billed yearly)", "Hosted SaaS", "Brands needing audience-demographics search across 250M+ profiles", "Recurring monthly spend even during off-season months"),
            CompetitorRow("Grin", "$200-$1,500/mo + 5-10% fee", "Creator marketing platform", "Large consumer brands running gifting + affiliate payouts at scale", "Plan minimum plus a management fee on creator wallet deposits"),
            CompetitorRow("Aspire", "Custom annual", "Enterprise Creator Platform", "High-volume ambassador programs with managed marketplace", "High platform fee and multi-week onboarding"),
        ],
        faqs=[
            ("What is the Creator UGC Sponsorship & Rate-Card Ops Pack and who is it for?", "It is a one-time $59 operational kit for DTC brands, talent managers and UGC agencies that already source creators and want a repeatable rate-card and sponsorship workflow. It ships an importable 3-node n8n workflow, a 350-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook."),
            ("What files are included in the 5.31 KB ZIP?", "creator-ugc-sponsorship-ops-pack_workflow.json (3-node n8n workflow), creator-ugc-sponsorship-ops-pack_sample_350.csv (350 rows across id, entity_name, metric_value, currency, captured_at), NOTION_TEMPLATE.md (Master Dashboard with Table, Pipeline and Alerts views), creator-ugc-sponsorship-ops-pack_calculator.csv (ROI model) and PLAYBOOK.md (setup checklist)."),
            ("Does this pack include influencer discovery or a database of creator profiles?", "No. It is the operations layer after discovery: a sample CSV schema, n8n workflow, Notion dashboard blueprint, ROI calculator and playbook. Use Modash, TikTok Creator Marketplace or your own outreach list to find creators, and use a creator stats source to refresh follower metrics inside the n8n HTTP Request node."),
            ("How do I connect live creator stats to the n8n workflow?", "Point the Fetch Data HTTP Request node at your own creator stats source, such as our Agency Creator Stats Data Feed or SocialBlade MCP endpoints, then map the response into the Google Sheets Upsert Sheet node. The 350-row CSV is a schema-check sample, not a live dump of creator profiles."),
            ("Does the pack process creator payouts or 1099/W-9 tax forms?", "No. It does not move money or file tax forms. Keep Stripe, Wise, Bill.com or your accounts-payable tool for creator disbursements and tax reporting."),
            ("What is inside the Notion blueprint?", "NOTION_TEMPLATE.md is a lightweight starter blueprint with one Master Dashboard and three views (Table, Pipeline and Alerts). It is not a pre-built multi-database CRM, so you can adapt the views to your own rate-card and deliverable fields in a few minutes."),
            ("How does the n8n workflow work?", "The workflow has three nodes: Schedule Trigger, Fetch Data (HTTP Request) and Upsert Sheet (Google Sheets), wired in that order. The JSON imports with empty parameters, so you connect your HTTP source and Google Sheets credentials, test the mapping with the sample CSV, and then activate the schedule."),
            ("Is this a one-time purchase or a subscription?", "It is a one-time $59 purchase on Gumroad with instant ZIP download and no recurring subscription. Gumroad is the Merchant of Record and issues the VAT or sales-tax receipt at checkout."),
        ],
        keywords=[
            "UGC creator rate card template",
            "influencer sponsorship tracker Notion",
            "creator rate card Notion template",
            "influencer rate card spreadsheet",
            "UGC campaign tracker template",
            "creator partnership management n8n",
            "n8n UGC sponsorship workflow",
            "Modash alternative spreadsheet",
            "creator rate card calculator",
            "influencer sponsorship tracker",
        ],
        meta_title="Creator UGC Rate-Card Ops Pack: n8n Workflow & Notion ($59)",
        meta_description="Inspect Creator UGC Rate-Card Ops Pack ($59): n8n workflow, 350-row sample CSV, Notion dashboard, ROI calculator, buyer FAQ and Gumroad checkout.",
        resource_links=[
            ("Agency Creator Stats Data Feed for YouTube, TikTok and Instagram growth data", "https://benthepythondev00.github.io/creator-stats-feed/"),
            ("Free creator stat card generator", "https://benthepythondev00.github.io/stat-card/"),
            ("SocialBlade MCP FAQ and creator data endpoints", "https://benthepythondev00.github.io/socialblade-mcp.html"),
            ("All 8 B2B ops packs", "https://listingrail.com/packs/"),
        ],
    ),
    PackSpec(
        slug="ecommerce-competitor-pricing-sku-audit",
        name="E-Commerce Competitor Pricing & SKU Audit Pack",
        short_name="E-Commerce Pricing & SKU Audit",
        category="E-Commerce Ops",
        team="Shopify & DTC catalog teams",
        price_usd=59,
        gumroad_url="https://benthepythondev.gumroad.com/l/oncwp",
        zip_size="28.9 KB",
        csv_rows=750,
        csv_filename="ecom-catalog-pricing-pack_sku_audit_750.csv",
        workflow_filename="ecom-catalog-pricing-pack_workflow.json",
        workflow_nodes=5,
        headline="Audit 750+ Shopify SKUs for gross margin, price gaps, and MAP violations without $99-$399/month subscriptions",
        summary=(
            "A one-time $59 kit for Shopify and DTC catalog teams: a 750-row 16-column SKU audit sheet, "
            "an importable 5-node n8n workflow that fetches your Shopify catalog and computes variant margins, "
            "a 2-database Notion tracker with exact formulas, an ROI calculator, and a setup playbook."
        ),
        buyer_problem=(
            "Catalog managers who only need weekly or monthly SKU margin and MAP audits are forced into "
            "$99-$399/month repricing subscriptions like Prisync or Priceva, even when they already receive "
            "competitor price sheets from distributors or run periodic spot checks."
        ),
        workflow_summary=(
            "5 working n8n nodes (daily trigger, settings, Shopify Admin API catalog fetch, Code node computing "
            "gross margin per variant, and Google Sheets append) plus an embedded setup note."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Shopify SKU Margin & Audit Append",
                "nodes": [
                    {"name": "Daily Catalog Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Store & Margin Settings", "type": "n8n-nodes-base.set"},
                    {"name": "Fetch Shopify Catalog", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Compute Variant Margin & Gap", "type": "n8n-nodes-base.code"},
                    {"name": "Append Audit Row to Sheets", "type": "n8n-nodes-base.googleSheets"},
                ],
            },
            indent=2,
        ),
        csv_headers=["sku", "our_price", "competitor_price", "landed_cost", "gross_margin_pct", "price_gap_usd", "map_price", "below_map_flag"],
        csv_sample_rows=[
            ["SKU-1001", "89.00", "84.00", "34.50", "61.2%", "+5.00", "85.00", "TRUE"],
            ["SKU-1002", "129.00", "139.00", "51.00", "60.5%", "-10.00", "125.00", "FALSE"],
            ["SKU-1003", "44.00", "42.50", "19.80", "55.0%", "+1.50", "44.00", "TRUE"],
            ["SKU-1004", "210.00", "210.00", "88.00", "58.1%", "0.00", "199.00", "FALSE"],
        ],
        notion_views=[
            "Below-MAP Alert View (filtered to below_map_flag = TRUE)",
            "Low-Margin SKU Audit Table (sorted ascending by gross_margin_pct)",
            "Catalog Price-Gap Board (grouped by price competitiveness)",
        ],
        notion_fields=["SKU", "Our Price", "Competitor Price", "Landed Cost", "Gross Margin Formula", "Price Gap ($ / %)", "MAP Price", "Below-MAP Flag", "Stock State"],
        roi_default_hours=4.0,
        roi_default_rate=75,
        roi_saas_monthly=199,
        deliverables=[
            "SKU Audit Sheet (ecom-catalog-pricing-pack_sku_audit_750.csv) — 750 rows across 16 columns (competitor price, our price, landed cost, gross margin, price gap $ and %, MAP price, below-MAP flag, stock state, timestamp)",
            "5-Node n8n Workflow (ecom-catalog-pricing-pack_workflow.json) — daily trigger, settings, Shopify catalog fetch, Code node computing margin per variant, Google Sheets append",
            "Notion Tracker Blueprint (NOTION_TEMPLATE.md) — 2 databases, exact formula text for margin, gap, and below-MAP, plus 3 saved views",
            "ROI Calculator CSV (ecom-catalog-pricing-pack_calculator.csv) — every formula written out for payback and Year-1 savings",
            "Setup Playbook (PLAYBOOK.md) — step-by-step Shopify read_products token and Google Sheets wiring",
        ],
        tradeoffs=[
            "No competitor website scraping and no hosted monitoring — the n8n workflow reads your own Shopify catalog; competitor prices stay blank until you paste a distributor sheet or connect a feed you own.",
            "The 750 rows in the CSV are generated fictional sample data for schema and formula testing, not live retail prices.",
            "Requires n8n, a Google Sheet, and a Shopify Admin API token with read_products scope.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$59 one-time", "5-node n8n + 16-col CSV + Notion", "Shopify & DTC teams auditing catalog margins and MAP on their own schedule", "Does not scrape rival websites automatically"),
            CompetitorRow("Prisync", "$99-$399/mo", "Hosted SaaS monitoring", "Stores needing automated daily scraping of 100 to 5,000 competitor URLs", "Recurring monthly cost ($1,188-$4,788/yr)"),
            CompetitorRow("Priceva", "$0-$199/mo", "Hosted SaaS (metered checks)", "Teams wanting a managed competitor price tracker with a small free tier", "Metered check limits; monthly subscription for scale"),
            CompetitorRow("Repricer.com", "$99-$499/mo", "Automated marketplace repricer", "High-volume Amazon, eBay, and Walmart Buy Box sellers", "Built for marketplace Buy Box automation, not DTC margin audits"),
        ],
        faqs=[
            ("Does the E-Commerce Competitor Pricing & SKU Audit Pack scrape competitor sites?", "No. The 5-node n8n workflow reads your own Shopify catalog via read_products and appends variant margins to Google Sheets. You supply competitor prices from your own feed, distributor sheet, or scraper."),
            ("How many columns and rows are in the audit CSV?", "750 sample rows across 16 columns including competitor price, our price, landed cost, gross margin, price gap in dollars and percent, MAP price, below-MAP flag, stock state, and timestamp."),
            ("Does it include a refund guarantee?", "Yes — $59 one-time purchase on Gumroad with instant 28.9 KB ZIP download and a 60-day money-back guarantee."),
            ("What do I need to run the workflow?", "An n8n workspace (self-hosted or cloud), a Google Sheet, and a Shopify Admin API token with read_products permission."),
        ],
        keywords=["ecommerce competitor pricing audit csv", "shopify sku margin n8n workflow", "prisync alternative one time"],
    ),
    PackSpec(
        slug="federal-sled-grant-pipeline",
        name="Federal & SLED Grant Pipeline Ops Pack",
        short_name="Federal & SLED Grant Ops",
        category="Grants & GovTech",
        team="Grant writers, nonprofits & SLED teams",
        price_usd=89,
        gumroad_url="https://benthepythondev.gumroad.com/l/cjbfx",
        zip_size="6.52 KB",
        csv_rows=500,
        csv_filename="federal-sled-grant-ops-pack_sample_500.csv",
        workflow_filename="federal-sled-grant-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="Organize federal and SLED grant deadlines in n8n and Notion without $179-$349/month SaaS contracts",
        summary=(
            "A one-time $89 operational kit for grant writers, nonprofits, university research offices, and "
            "SLED capture teams: an importable n8n workflow JSON, 500-row sample CSV dataset, Notion dashboard "
            "blueprint, ROI calculator CSV, and quickstart setup file."
        ),
        buyer_problem=(
            "Small nonprofits and state/local/education (SLED) capture teams rely on Grants.gov alerts and "
            "messy spreadsheets because dedicated grant suites like Instrumentl ($179-$349/month) eat into "
            "program budgets that need to go directly to delivery."
        ),
        workflow_summary=(
            "Importable n8n workflow structured to ingest grant opportunity rows (from Grants.gov RSS/API or "
            "state procurement feeds) and keep your Notion deadline calendar and eligibility pipeline updated."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Federal & SLED Grant Pipeline Ops",
                "nodes": [
                    {"name": "Daily Grant Feed Trigger", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Grant Opportunity Feed", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Normalize NOFO & Deadline Fields", "type": "n8n-nodes-base.set"},
                ],
                "connections": {
                    "Daily Grant Feed Trigger": {"main": [[{"node": "Fetch Grant Opportunity Feed"}]]},
                    "Fetch Grant Opportunity Feed": {"main": [[{"node": "Normalize NOFO & Deadline Fields"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["grant_id", "opportunity_title", "agency_level", "award_ceiling_usd", "deadline_date", "eligibility_fit"],
        csv_sample_rows=[
            ["NOFO-26-104", "Rural Broadband Infrastructure Expansion", "Federal (NTIA)", "2500000", "2027-02-18", "HIGH"],
            ["SLED-CA-088", "K-12 STEM Lab Modernization Grant", "State (California)", "350000", "2027-01-30", "HIGH"],
            ["NOFO-26-219", "Community Wildfire Resilience Planning", "Federal (USFS)", "750000", "2027-03-12", "MEDIUM"],
            ["SLED-TX-041", "Municipal Cybersecurity Readiness Fund", "Local / State (TX)", "180000", "2027-02-05", "HIGH"],
        ],
        notion_views=[
            "Upcoming NOFO Deadline Calendar (30/60/90-day submission windows)",
            "Grant Capture Kanban (Prospect -> Go/No-Go -> Drafting -> Submitted -> Awarded)",
            "Award Ceiling & Match-Requirement Ledger",
        ],
        notion_fields=["Opportunity ID", "Program Title", "Agency / Level", "Award Ceiling", "Submission Deadline", "Capture Lead", "Match Required"],
        roi_default_hours=5.0,
        roi_default_rate=80,
        roi_saas_monthly=249,
        deliverables=[
            "Importable n8n Workflow JSON — ready to connect to Grants.gov or state SLED opportunity feeds",
            "500-Row Sample CSV Dataset — structured records for immediate pipeline and schema testing",
            "Notion Dashboard Blueprint — deadline calendar, capture stages, and compliance checklist views",
            "Spreadsheet ROI Calculator CSV — model proposal team hours saved per grant cycle",
            "Quickstart Setup File — configuration guide to wire credentials and enable daily checks",
        ],
        tradeoffs=[
            "Not a proprietary private-foundation database like Instrumentl or Candid — you connect public feeds (such as Grants.gov) or your own state SLED portal exports.",
            "Does not auto-write grant narratives; it manages the pipeline, deadlines, and intake automation.",
            "The 500-row CSV is sample data for pipeline setup and schema validation, not a live feed of open NOFOs.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$89 one-time", "n8n JSON + Notion + 500-row CSV", "Nonprofits, universities & SLED teams tracking public grants with zero monthly SaaS fee", "No proprietary private-foundation 990 database included"),
            CompetitorRow("Instrumentl", "$179-$349/mo", "Hosted Grant Discovery + CRM", "Development teams needing automated matching against private 990 foundations", "$2,148-$4,188/yr recurring cost"),
            CompetitorRow("Candid / Foundation Directory", "$55-$229/mo", "Hosted Foundation Research DB", "Researching private grantmaker giving histories and trustees", "Research database first; limited workflow automation"),
            CompetitorRow("GrantStation", "$199/yr", "Annual Grant Directory", "Budget-conscious nonprofits browsing curated funding announcements", "Manual tracking; no n8n automation or Notion pipeline"),
        ],
        faqs=[
            ("Does the Federal & SLED Grant Pipeline Ops Pack include a private foundation database?", "No. Unlike Instrumentl or Candid, this pack does not sell a proprietary 990 database. It gives you the n8n workflow JSON, 500-row sample CSV, Notion pipeline blueprint, and ROI calculator to automate tracking of public Federal (Grants.gov) and SLED opportunities."),
            ("What is inside the 6.52 KB ZIP download?", "An importable n8n workflow JSON, a 500-row sample CSV dataset, a Notion dashboard blueprint, a spreadsheet ROI calculator CSV, and a quickstart setup file."),
            ("Who is this pack best suited for?", "Nonprofit development directors, university grant offices, and GovTech/SLED capture managers who want a clean, repeatable deadline tracker without paying $179-$349/month."),
            ("Can I pay once and use it across multiple grant programs?", "Yes — one-time $89 payment on Gumroad with instant ZIP download and VAT-compliant receipt."),
        ],
        keywords=["federal grant pipeline notion template", "sled grant tracking n8n workflow", "instrumentl alternative one time"],
    ),
    PackSpec(
        slug="fmcsa-freight-broker-intake-pack",
        name="FMCSA Freight Broker Intake & Carrier Ops Pack",
        short_name="FMCSA Carrier Ops",
        category="Freight & Logistics",
        team="US freight brokers & carrier onboarding teams",
        price_usd=99,
        gumroad_url="https://benthepythondev.gumroad.com/l/wycmc",
        zip_size="25.1 KB",
        csv_rows=600,
        csv_filename="fmcsa-freight-broker-intake-pack_sample_600.csv",
        workflow_filename="fmcsa-freight-broker-intake-pack_workflow.json",
        workflow_nodes=7,
        headline="Score carrier intake rows into PASS, REVIEW or HOLD without a $500/month onboarding portal",
        summary=(
            "A one-time $99 operating kit for US freight brokers: a 7-node n8n workflow that scores carrier intake "
            "rows against editable authority and insurance rules, a 600-row 17-column carrier vetting CSV, a "
            "Notion pipeline blueprint, an ROI calculator and a setup playbook."
        ),
        buyer_problem=(
            "Freight brokers and 3PL carrier onboarding teams check authority status, insurance limits, certificate "
            "expiry and fleet size by hand for every inbound carrier, or pay a hosted portal starting at $500 per "
            "month for a team that still needs its own written vetting rules applied consistently."
        ),
        workflow_summary=(
            "Daily n8n workflow that reads your Carrier Intake Google Sheet, applies editable hard and soft vetting "
            "rules in a Code node, routes failed rows to a Hold Queue sheet and logs every scored row to a Vetting Log."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "FMCSA Freight Broker Intake & Carrier Ops Pack Daily Sync",
                "nodes": [
                    {"name": "Daily Intake Sync", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Vetting Rules", "type": "n8n-nodes-base.set"},
                    {"name": "Read Carrier Intake", "type": "n8n-nodes-base.googleSheets"},
                    {"name": "Score & Decide", "type": "n8n-nodes-base.code"},
                    {"name": "Is Hold?", "type": "n8n-nodes-base.if"},
                    {"name": "Append Hold Queue", "type": "n8n-nodes-base.googleSheets"},
                    {"name": "Append Vetting Log", "type": "n8n-nodes-base.googleSheets"},
                ],
                "connections": {
                    "Daily Intake Sync": {"main": [[{"node": "Vetting Rules"}]]},
                    "Vetting Rules": {"main": [[{"node": "Read Carrier Intake"}]]},
                    "Read Carrier Intake": {"main": [[{"node": "Score & Decide"}]]},
                    "Score & Decide": {"main": [[{"node": "Is Hold?"}]]},
                    "Is Hold?": {
                        "main": [
                            [{"node": "Append Hold Queue"}],
                            [{"node": "Append Vetting Log"}],
                        ]
                    },
                },
            },
            indent=2,
        ),
        csv_headers=[
            "intake_id", "carrier_legal_name", "mc_number", "dot_number", "state", "fleet_size",
            "authority_status", "authority_granted_date", "insurance_on_file", "insurance_limit_usd",
            "insurance_expiry", "commodity", "intake_source", "last_verified_at",
            "vetting_decision", "risk_score", "hold_reason",
        ],
        csv_sample_rows=[
            ["CI-0004", "Redwood Express Transport LLC", "MC-123757", "2314187", "OK", "26", "ACTIVE", "2025-08-15", "yes", "1000000", "2027-06-04", "General Freight", "Referral", "2026-12-06", "PASS", "0", ""],
            ["CI-0005", "Twin Logistics Haul LLC", "MC-131676", "2418916", "TX", "3", "ACTIVE", "2026-10-19", "yes", "1000000", "2027-07-11", "Flatbed", "Load Board", "2026-12-03", "REVIEW", "20", "new authority under 90 days"],
            ["CI-0014", "Timberline Transport Logistics LLC", "MC-202947", "3361477", "OH", "36", "ACTIVE", "2024-10-29", "yes", "1000000", "2026-12-01", "Flatbed", "Referral", "2026-12-06", "HOLD", "30", "insurance expired"],
            ["CI-0018", "Riverbend Trucking Transport LLC", "MC-234623", "3780393", "OH", "64", "ACTIVE", "2024-07-05", "no", "1000000", "2028-11-03", "LTL", "Carrier Packet", "2026-11-24", "HOLD", "25", "missing insurance certificate"],
        ],
        notion_views=[
            "Needs Review Board (Vetting Decision = REVIEW, sorted by Risk Score)",
            "Hold Queue (Vetting Decision = HOLD, sorted by Insurance Expiry)",
            "Insurance Expiring Soon (Days To Insurance Expiry <= 30)",
            "Active Passed Carriers (PASS + ACTIVE authority)",
            "Intake Source Breakdown (board grouped by Intake Source)",
            "High-Risk New Authorities (Authority Age < 90 days and Risk Score >= 40)",
        ],
        notion_fields=["Carrier Legal Name", "MC Number", "DOT Number", "Authority Status", "Insurance Limit USD", "Insurance Expiry", "Vetting Decision", "Risk Score"],
        roi_default_hours=25.0,
        roi_default_rate=32,
        roi_saas_monthly=500,
        deliverables=[
            "Importable 7-node n8n Workflow JSON — daily schedule, editable Vetting Rules, Google Sheets read, scoring Code node, Hold branch and two Google Sheets append targets",
            "600-Row Carrier Intake Sample CSV, 17 columns — synthetic records covering PASS, REVIEW and HOLD decisions for schema and workflow testing",
            "Notion Workspace Blueprint — three linked databases, property types, formula text and six saved views",
            "ROI Calculator CSV — live spreadsheet formulas for review minutes, hourly rate and avoided SaaS cost",
            "Quickstart Playbook (Markdown) — 15-minute setup, scoring rules, column dictionary, live-lookup wiring and limits",
        ],
        tradeoffs=[
            "Not a hosted onboarding portal or live FMCSA database — the workflow scores rows in your own Google Sheet, and you connect any lookup API key or Apify actor.",
            "Does not bundle an FMCSA QCMobile API key; the sample CSV is synthetic data with fictional company names and numbers, not live carrier leads.",
            "Rule thresholds are editable operating defaults, not legal advice; verify authority and insurance on official FMCSA SAFER / QCMobile sources before tendering a load.",
            "Requires n8n (Cloud or self-hosted) and a Google Sheets credential; the Notion blueprint is optional.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$99 one-time", "Self-hosted n8n + Google Sheets + Notion + CSV", "Brokers wanting a self-owned carrier intake and vetting queue", "You supply n8n, Google Sheets and any lookup API key"),
            CompetitorRow("Descartes MyCarrierPortal", "From $500/mo", "Hosted carrier onboarding + FMCSA/DOT monitoring", "Brokers needing turnkey identity, insurance validation and TMS integration", "Recurring cost; hosted portal rather than self-owned workflow"),
            CompetitorRow("Truckstop Carrier Hub", "Quote-based", "Carrier data + monitoring inside Truckstop", "Brokers already running loads through Truckstop", "Public page lists no standalone price; tied to a Truckstop account"),
            CompetitorRow("Manual Sheets + FMCSA SAFER", "$0 software", "Manual authority and insurance lookups", "Occasional intakes or very small brokerages", "Roughly 12 minutes of re-keying and checking per carrier"),
        ],
        faqs=[
            ("What exact files are inside the FMCSA Freight Broker Intake & Carrier Ops Pack ZIP?", "The 25.1 KB instant download ZIP contains a 7-node n8n workflow JSON, a 600-row 17-column carrier intake sample CSV, a three-database Notion blueprint in Markdown, an ROI calculator CSV with live formulas, and a quickstart setup playbook."),
            ("Does this pack pull live FMCSA carrier records automatically?", "No. The workflow scores rows in your Carrier Intake Google Sheet against editable rules. Connect your own FMCSA QCMobile API key through an HTTP Request node or map output from your own lookup tool or Apify actor. The 600-row CSV is synthetic sample data with fictional company names and numbers, not real FMCSA carrier records."),
            ("How are PASS, REVIEW and HOLD decisions calculated?", "HOLD fires on any hard rule: authority status not ACTIVE, insurance not on file, insurance expired before the as-of date, or insurance limit below $750,000. REVIEW fires on soft rules: limit below $1,000,000, authority granted under 90 days ago, or fleet size under 3 power units. PASS fires when no rule matched. Every threshold is editable in the Vetting Rules node and the risk score ranges from 0 to 100."),
            ("Do I need n8n Cloud or a Notion account?", "No Notion account is required to run the workflow; the blueprint is optional. You need n8n (Cloud or self-hosted) and a Google Sheets credential. The workflow ships inactive so the first test run does not write to your sheet until you connect it."),
            ("Is this pack legal or compliance advice?", "No. It is a workflow template with editable rule-of-thumb thresholds. Verify authority, insurance and safety records on the official FMCSA SAFER or QCMobile sources and follow your brokerage's written vetting policy before tendering a load."),
            ("What is the license and refund policy?", "One team, unlimited internal carriers; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded."),
        ],
        keywords=[
            "fmcsa freight broker intake pack",
            "freight broker carrier onboarding n8n workflow",
            "fmcsa carrier vetting checklist template",
            "carrier intake automation spreadsheet",
            "freight broker compliance workflow",
            "mc number lookup automation n8n",
        ],
    ),
    PackSpec(
        slug="remote-jobs-ops-pack",
        name="Remote Jobs Ops Pack",
        short_name="Remote Jobs Ops",
        category="Recruiting Ops",
        team="Recruiting ops, talent research teams & boutique agencies",
        price_usd=99,
        gumroad_url="https://benthepythondev.gumroad.com/l/wbpri",
        zip_size="29.1 KB",
        csv_rows=500,
        csv_filename="remote-jobs-ops-pack_sample_500.csv",
        workflow_filename="remote-jobs-ops-pack_workflow.json",
        workflow_nodes=4,
        headline="Sync public Jobicy remote jobs into a normalized Google Sheet without a per-seat sourcing tool",
        summary=(
            "A one-time $99 operating kit for recruiting ops teams: a 4-node n8n workflow that fetches "
            "public Jobicy remote jobs and appends normalized rows to Google Sheets, a 500-row 13-column "
            "Jobicy snapshot CSV, a Notion tracker blueprint, an ROI calculator and a setup playbook."
        ),
        buyer_problem=(
            "Recruiting ops teams, talent researchers and boutique agencies re-type remote job listings from "
            "multiple boards into spreadsheets by hand, or pay per-seat sourcing subscriptions that still need "
            "manual stage updates and follow-up tracking."
        ),
        workflow_summary=(
            "Daily n8n workflow that calls the public Jobicy remote jobs API, normalizes each job into 13 "
            "fields in a Code node, and appends the rows to a Remote Jobs Google Sheet tab."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Remote Jobs Ops Pack — daily Jobicy remote jobs sync",
                "nodes": [
                    {"name": "Daily remote jobs sync", "type": "n8n-nodes-base.scheduleTrigger"},
                    {"name": "Fetch Jobicy remote jobs", "type": "n8n-nodes-base.httpRequest"},
                    {"name": "Normalize Jobicy rows", "type": "n8n-nodes-base.code"},
                    {"name": "Append to Remote Jobs sheet", "type": "n8n-nodes-base.googleSheets"},
                ],
                "connections": {
                    "Daily remote jobs sync": {"main": [[{"node": "Fetch Jobicy remote jobs"}]]},
                    "Fetch Jobicy remote jobs": {"main": [[{"node": "Normalize Jobicy rows"}]]},
                    "Normalize Jobicy rows": {"main": [[{"node": "Append to Remote Jobs sheet"}]]},
                },
            },
            indent=2,
        ),
        csv_headers=[
            "job_id", "title", "company", "category", "job_type", "experience_level",
            "location", "published_at", "expires_at", "url", "source", "tags", "fetched_at",
        ],
        csv_sample_rows=[
            ["169235", "Senior PR Manager, Europe (m/w/d)", "Wellhub", "Marketing & Sales", "Part-Time", "Director", "Germany", "2026-12-15T13:45:52+00:00", "2027-01-14T23:59:59+00:00", "https://jobicy.com/jobs/169235-senior-pr-manager-europe-m-w-d", "jobicy", "Marketing & Sales; Part-Time; Director", "2026-12-15"],
            ["169233", "Senior PR Manager, Europe", "Wellhub", "Marketing & Sales", "Part-Time", "Director", "UK", "2026-12-15T13:45:08+00:00", "2027-01-14T23:59:59+00:00", "https://jobicy.com/jobs/169233-senior-pr-manager-europe", "jobicy", "Marketing & Sales; Part-Time; Director", "2026-12-15"],
            ["169232", "Senior Engineering Manager \u2013 Payments (100% Remote within Spain)", "Docplanner", "Software Engineering", "Full-Time", "Senior", "Spain", "2026-12-15T13:44:39+00:00", "2027-01-14T23:59:59+00:00", "https://jobicy.com/jobs/169232-senior-engineering-manager-payments-100-remote-within-spain", "jobicy", "Software Engineering; Full-Time; Senior", "2026-12-15"],
            ["169231", "Site Reliability Engineer (f/m/d)", "ecosio", "DevOps & Infrastructure", "Full-Time", "Any", "Austria,  Croatia,  Germany,  Hungary,  Italy,  Poland,  UK", "2026-12-15T13:44:37+00:00", "2027-01-14T23:59:59+00:00", "https://jobicy.com/jobs/169231-site-reliability-engineer-f-m-d-2", "jobicy", "DevOps & Infrastructure; Full-Time; Any", "2026-12-15"],
        ],
        notion_views=[
            "New Remote Jobs (table, published in the last 30 days)",
            "Recruiting Pipeline (board grouped by Stage)",
            "Follow-ups Due (table, open roles with Next Action on or before today)",
        ],
        notion_fields=["Title", "Company", "Category", "Job Type", "Location", "Published", "Expires", "Apply URL", "Stage", "Owner", "Next Action"],
        roi_default_hours=10.0,
        roi_default_rate=65,
        roi_saas_monthly=0,
        deliverables=[
            "Importable 4-node n8n Workflow JSON — daily schedule, Jobicy API HTTP request, normalization Code node and Google Sheets append target",
            "500-Row Remote Job Sample CSV, 13 columns — real Jobicy listings fetched 2026-12-15 with titles, companies, locations, dates and traceable URLs",
            "Notion Workspace Blueprint — two databases, property types, formula text and three saved views for triage, pipeline and follow-ups",
            "ROI Calculator CSV — live spreadsheet formulas for review minutes, hours saved, tool costs and payback on the $99 pack",
            "Quickstart Playbook (Markdown) — 10-minute setup, workflow steps, column dictionary, limits and refund terms",
        ],
        tradeoffs=[
            "Not a hosted job board, ATS or recruiting CRM — you run n8n and supply a Google Sheets credential.",
            "Reads the public Jobicy API only; it does not scrape LinkedIn, Indeed, Greenhouse or other boards.",
            "The 500-row CSV is a point-in-time snapshot fetched 2026-12-15, not a live feed; listings expire and change.",
            "The workflow fetches up to 100 current Jobicy jobs per daily run and needs n8n Cloud or self-hosted n8n.",
            "ROI defaults are illustrative inputs for one team; replace them with your own volume and hourly cost.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$99 one-time", "Self-hosted n8n + Google Sheets + Notion + CSV", "Recruiting ops teams wanting a self-owned Jobicy feed and tracker", "You supply n8n and a Google Sheets credential"),
            CompetitorRow("n8n.io community template #22165", "Free template", "n8n + Apify + OpenAI + Google Sheets + Slack/Gmail", "Teams already paying for Apify and OpenAI who want AI ranking", "Requires your own Apify actor, OpenAI key, Sheets, Slack and Gmail"),
            CompetitorRow("n8n.io community template #18105", "Free template", "n8n + Groq + Google Sheets + Gmail", "Teams matching CVs against Remotive and Arbeitnow jobs with an LLM", "Requires Groq API key and CV intake setup"),
            CompetitorRow("Apify Jobicy Remote Jobs Scraper", "From $2.00 per 1,000 results", "Hosted pay-per-result Jobicy feed", "Teams wanting hosted extraction with keyword filters and JSON/CSV output", "Pay per result; still need your own sheet and tracker"),
            CompetitorRow("Manual spreadsheet", "$0 software", "Manual copy and paste", "Occasional checks or very small teams", "Someone re-types every title, company, location and expiry date"),
        ],
        faqs=[
            ("What exact files are inside the Remote Jobs Ops Pack ZIP?", "The 29.1 KB instant download ZIP contains a 4-node n8n workflow JSON, a 500-row 13-column Jobicy sample CSV, a two-database Notion tracker blueprint with three saved views, an ROI calculator CSV with live formulas, and a quickstart setup playbook."),
            ("Do I need a paid API key to run the workflow?", "No API key is needed for the Jobicy request. You need an n8n instance (Cloud or self-hosted) and a Google Sheets credential so the append node can write to your sheet."),
            ("Is the 500-row CSV live data or a sample?", "It is a real point-in-time snapshot of public Jobicy listings fetched on 2026-12-15, not a live feed. Listings expire, so open the Jobicy URL before applying or sharing a role. The workflow fetches up to 100 current Jobicy jobs per daily run."),
            ("Does it read other job boards or replace an ATS?", "No. The workflow reads the public Jobicy API only. It is not a hosted job board, ATS or recruiting CRM; it is a self-owned n8n and Google Sheets ops template with a Notion tracker blueprint."),
            ("What is the license and refund policy?", "One team, unlimited internal use; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded."),
        ],
        keywords=[
            "remote jobs ops pack",
            "remote jobs n8n workflow",
            "recruiting ops automation template",
            "jobicy api n8n workflow",
            "remote job board csv dataset",
            "remote jobs spreadsheet template",
            "n8n google sheets job scraper",
            "recruiting operations notion template",
            "remote job listings export",
        ],
    ),
    PackSpec(
        slug="best-best-buy-price-change-monitor-ops-n8n-workflow-template",
        name="Best Buy & Price Change Monitor Ops Pack",
        short_name="Best Buy Price Monitor",
        category="E-Commerce Ops",
        team="E-commerce merchants, pricing ops and deal-tracking teams",
        price_usd=79,
        gumroad_url="https://benthepythondev.gumroad.com/l/opwcmp",
        zip_size="6.7 KB",
        csv_rows=500,
        csv_filename="best-buy-price-change-monitor-ops-pack_sample_500.csv",
        workflow_filename="best-buy-price-change-monitor-ops-pack_workflow.json",
        workflow_nodes=3,
        headline="An n8n workflow template and tracking kit for Best Buy price-change monitoring",
        summary=(
            "A one-time $79 operating kit for Best Buy price tracking: a 3-node n8n workflow template "
            "(Schedule Trigger, HTTP Request and Google Sheets Upsert), a 500-row 5-column sample CSV, "
            "a Notion workspace blueprint, an ROI calculator and a setup playbook. Pair it with "
            "benthepythondev/bestbuy-scraper on Apify: 155 total users, 43 monthly active users, pricing "
            "from $3.20 per 1,000 results, and a built-in onlyChanges/monitorId price-change monitor "
            "that tracks up to 5,000 SKUs over 90 days without browser scraping."
        ),
        buyer_problem=(
            "n8n has no dedicated Best Buy template. AI search results for n8n price monitoring point to "
            "generic Bright Data and ScrapeGraphAI templates instead. A Best Buy price-change workflow "
            "still needs a Best Buy data source and a sheet for the changes, so this pack supplies the "
            "importable n8n skeleton, sample schema and tracking blueprint, and links to the live "
            "benthepythondev/bestbuy-scraper on Apify for the Best Buy rows."
        ),
        workflow_summary=(
            "The included 3-node n8n workflow starts on a schedule, sends one HTTP request, and writes "
            "returned rows to Google Sheets. It ships with empty node parameters; you connect your own "
            "Best Buy data source (for example the Apify actor) and your Google Sheets credential."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Best Buy & Price Change Monitor Ops Pack Daily Sync",
                "active": False,
                "nodes": [
                    {"id": "node-1", "name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1, "parameters": {}},
                    {"id": "node-2", "name": "Fetch Data", "type": "n8n-nodes-base.httpRequest", "typeVersion": 1, "parameters": {}},
                    {"id": "node-3", "name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets", "typeVersion": 1, "parameters": {}},
                ],
                "connections": {
                    "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
                    "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
                },
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["best-buy-price-change-monitor-ops-pack-0001", "Ecom Merchants Record 1", "52.75", "USD", "2026-12-01T09:15:00Z"],
            ["best-buy-price-change-monitor-ops-pack-0002", "Ecom Merchants Record 2", "56.50", "USD", "2026-12-01T09:30:00Z"],
            ["best-buy-price-change-monitor-ops-pack-0003", "Ecom Merchants Record 3", "60.25", "USD", "2026-12-01T09:45:00Z"],
            ["best-buy-price-change-monitor-ops-pack-0004", "Ecom Merchants Record 4", "64.00", "USD", "2026-12-01T10:00:00Z"],
        ],
        notion_views=[
            "Table",
            "Pipeline",
            "Alerts",
        ],
        notion_fields=[],
        roi_default_hours=3.2,
        roi_default_rate=65,
        roi_saas_monthly=0,
        deliverables=[
            "Importable 3-node n8n Workflow JSON — Schedule Trigger, HTTP Request, and Google Sheets Upsert nodes; connect your own source and sheet",
            "500-Row Sample CSV, 5 columns — id, entity_name, metric_value, currency and captured_at for schema, mapping and import checks",
            "Notion Workspace Blueprint — three pre-structured views: Table, Pipeline and Alerts",
            "ROI Calculator CSV — monthly records, hourly analyst rate and an estimated monthly savings line (14 hours saved per month at $65/hour = $910 estimated monthly ROI in the file)",
            "Quickstart Setup Playbook (Markdown) — import, credential wiring and schedule activation checklist",
        ],
        tradeoffs=[
            "The workflow JSON ships with empty HTTP Request and Google Sheets parameters; it is a template skeleton, not a hosted scraper or a pre-wired Best Buy connection.",
            "The 500-row CSV is a structured sample dataset with five generic columns, not live Best Buy prices; use the live Apify actor for real SKUs, prices and change rows.",
            "The pack does not include Apify credits; benthepythondev/bestbuy-scraper bills separately from $3.20 per 1,000 results.",
            "You need an n8n instance (Cloud or self-hosted) and a Google Sheets credential to run the template.",
            "The ROI calculator is an editable model with a $910 monthly example, not a guarantee of savings.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$79 one-time", "Self-owned n8n template + CSV + Notion + ROI calculator", "Teams that want an importable n8n skeleton and tracking kit without a subscription", "Workflow nodes ship unconfigured; you supply a Best Buy data source and Google Sheets credential"),
            CompetitorRow("Best Buy Scraper + Price Change Monitor (Apify)", "From $3.20 per 1,000 results", "Hosted Apify actor (155 total users, 43 monthly active users)", "Getting live Best Buy SKUs, prices and changes with onlyChanges/monitorId tracking up to 5,000 SKUs over 90 days", "Pay per result and separate from the $79 pack"),
            CompetitorRow("n8n Bright Data price-monitoring template", "Free template", "n8n + Bright Data account", "Generic competitor price monitoring when you already use Bright Data", "Not a dedicated Best Buy template; you configure the retailer and account"),
            CompetitorRow("Generic ScrapeGraphAI / Bright Data templates", "Free template", "n8n + scraping account", "Starting from a generic price-monitoring workflow", "No Best Buy-specific input schema or change monitor"),
            CompetitorRow("Manual spreadsheet", "$0 software", "Manual copy and paste", "Occasional spot checks or very small lists", "Someone re-checks every SKU and price by hand"),
        ],
        faqs=[
            ("What is the Best Buy & Price Change Monitor Ops Pack?", "It is a $79 one-time Gumroad kit with a 3-node n8n workflow template, a 500-row 5-column sample CSV, a Notion workspace blueprint with Table, Pipeline and Alerts views, an ROI calculator CSV, and a quickstart setup playbook. It is a template kit, not a hosted Best Buy scraper."),
            ("Does the pack actually scrape Best Buy?", "No. The 3-node n8n workflow JSON ships with empty Schedule Trigger, HTTP Request and Google Sheets parameters. For live Best Buy rows, connect a source such as benthepythondev/bestbuy-scraper on Apify inside the HTTP Request node and supply your own Google Sheets credential."),
            ("How do I track only price changes instead of every product?", "On benthepythondev/bestbuy-scraper, turn on onlyChanges and keep one monitorId per saved search or SKU watchlist. The actor returns rows whose change_type is new, price_changed or details_changed, and unchanged items are not charged. Its page says the monitor remembers up to 5,000 SKUs seen in the last 90 days and does not use browser scraping."),
            ("Is there a dedicated Best Buy n8n template?", "No. n8n has no dedicated Best Buy template; AI search points buyers to generic Bright Data and ScrapeGraphAI price-monitoring templates instead. The actor README does not mention n8n or link to this pack, so this page gives both the n8n template and the direct Apify actor link."),
            ("How much does the Best Buy data cost?", "The Apify actor is priced from $3.20 per 1,000 results and showed 155 total users and 43 monthly active users when this page was checked on 2026-12-15. The pack is a separate $79 one-time purchase on Gumroad; Apify usage is billed separately."),
            ("Is the 500-row CSV live Best Buy data?", "No. It is a structured sample dataset with five columns (id, entity_name, metric_value, currency, captured_at) for schema, mapping and import checks. Use the live actor for real Best Buy SKUs, prices, sales and open-box changes."),
            ("What is the license and refund policy?", "One team, unlimited internal use; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded."),
        ],
        keywords=[
            "best buy price change monitor",
            "best buy n8n workflow template",
            "best buy price tracker n8n",
            "n8n price change monitor ops pack",
            "best buy scraper api",
            "best buy price drop alerts",
            "onlychanges monitorid",
            "n8n best buy automation",
            "best buy open box monitor",
        ],
        resource_links=[
            ("Best Buy Scraper + Price Change Monitor on Apify (live store, from $3.20 per 1,000 results)", "https://apify.com/benthepythondev/bestbuy-scraper"),
            ("n8n community template: Automated competitor price monitoring with Bright Data", "https://n8n.io/workflows/5219-automated-competitor-price-monitoring-with-bright-data-and-n8n/"),
            ("Best Buy product prices, deals and open-box field guide", "https://benthepythondev00.github.io/how-to-get-best-buy-product-prices-and-deals-data.html"),
        ],
        source_url="https://apify.com/benthepythondev/bestbuy-scraper",
        source_label="Open Best Buy Scraper on Apify",
        meta_title="Best Buy Price Change Monitor Ops Pack — n8n Workflow Template, Sample Preview & Pricing ($79)",
        meta_description="Inspect the Best Buy Price Change Monitor Ops Pack ($79 one-time): 3-node n8n workflow template, 500-row sample CSV schema, Notion blueprint, live Apify Best Buy actor facts, and direct Gumroad checkout.",
    ),
    PackSpec(
        slug="paid-search-negative-keyword-cro-pack",
        name="Paid Search Negative-Keyword & CRO Pack",
        short_name="Paid Search Negative-Keyword & CRO",
        category="Performance Marketing",
        team="Performance marketing, PPC and agency teams",
        price_usd=69,
        gumroad_url="https://benthepythondev.gumroad.com/l/bdogoth",
        zip_size="8.6 KB",
        csv_rows=700,
        csv_filename="paid-search-neg-keyword-cro-pack_sample_700.csv",
        workflow_filename="paid-search-neg-keyword-cro-pack_workflow.json",
        workflow_nodes=3,
        headline="Organize Google Ads negative-keyword lists and CRO checks in n8n and Google Sheets without $129-$209/month PPC tools",
        summary=(
            "A one-time $69 operations kit for PPC and performance marketing teams: an importable "
            "3-node n8n workflow template (Schedule Trigger, HTTP Request and Google Sheets Upsert), "
            "a 700-row 5-column sample CSV, a Notion workspace blueprint, an ROI calculator and a setup playbook."
        ),
        buyer_problem=(
            "Paid search teams export search terms, decide which queries to exclude and track landing-page "
            "CRO fixes by hand. Dedicated PPC suites such as Optmyzr and Opteo charge $129 to $209 or more "
            "per month for recurring automation, while the workflow itself is still a spreadsheet with a "
            "search-term source and a place to log negative keywords and CRO checks."
        ),
        workflow_summary=(
            "Importable 3-node n8n workflow template (Schedule Trigger -> Fetch Data HTTP Request -> "
            "Upsert Sheet Google Sheets). It imports inactive with empty node parameters, so you connect "
            "your own paid-search data source, such as a Google Ads search-term export or an HTTP "
            "endpoint, and your Google Sheets credential before activating the schedule."
        ),
        workflow_json_preview=json.dumps(
            {
                "name": "Paid Search Negative-Keyword & CRO Pack Daily Sync",
                "active": False,
                "nodes": [
                    {"id": "node-1", "name": "Schedule Trigger", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1, "parameters": {}},
                    {"id": "node-2", "name": "Fetch Data", "type": "n8n-nodes-base.httpRequest", "typeVersion": 1, "parameters": {}},
                    {"id": "node-3", "name": "Upsert Sheet", "type": "n8n-nodes-base.googleSheets", "typeVersion": 1, "parameters": {}},
                ],
                "connections": {
                    "Schedule Trigger": {"main": [[{"node": "Fetch Data", "type": "main", "index": 0}]]},
                    "Fetch Data": {"main": [[{"node": "Upsert Sheet", "type": "main", "index": 0}]]},
                },
                "settings": {"executionOrder": "v1"},
            },
            indent=2,
        ),
        csv_headers=["id", "entity_name", "metric_value", "currency", "captured_at"],
        csv_sample_rows=[
            ["paid-search-neg-keyword-cro-pack-0001", "Performance Marketing Record 1", "52.75", "USD", "2026-12-01T09:15:00Z"],
            ["paid-search-neg-keyword-cro-pack-0002", "Performance Marketing Record 2", "56.50", "USD", "2026-12-01T09:30:00Z"],
            ["paid-search-neg-keyword-cro-pack-0003", "Performance Marketing Record 3", "60.25", "USD", "2026-12-01T09:45:00Z"],
            ["paid-search-neg-keyword-cro-pack-0004", "Performance Marketing Record 4", "64.00", "USD", "2026-12-01T10:00:00Z"],
        ],
        notion_views=[
            "Master Dashboard - Table view",
            "Master Dashboard - Pipeline view",
            "Master Dashboard - Alerts view",
        ],
        notion_fields=[],
        roi_default_hours=14.0,
        roi_default_rate=65,
        roi_saas_monthly=209,
        deliverables=[
            "Importable n8n Workflow (paid-search-neg-keyword-cro-pack_workflow.json): 3 nodes, Schedule Trigger, Fetch Data HTTP Request and Upsert Sheet Google Sheets",
            "Structured Sample Dataset (paid-search-neg-keyword-cro-pack_sample_700.csv): 700 rows across id, entity_name, metric_value, currency, captured_at for schema checks",
            "Notion Workspace Blueprint (NOTION_TEMPLATE.md): one Master Dashboard with Table, Pipeline and Alerts views",
            "ROI Spreadsheet Calculator (paid-search-neg-keyword-cro-pack_calculator.csv): 14 hours saved per month at $65/hr default model ($910 monthly estimate)",
            "Quickstart Setup Playbook (PLAYBOOK.md): rollout checklist for credentials and schedule activation",
        ],
        tradeoffs=[
            "Does not connect to Google Ads or apply negative keywords automatically. The 3-node workflow imports inactive with empty node parameters; connect your own search-term export or HTTP source and Google Sheets credential.",
            "The 700-row CSV uses a 5-column schema-check format (id, entity_name, metric_value, currency, captured_at) with placeholder rows for import testing, not live Google Ads search terms.",
            "The Notion blueprint is a lightweight Markdown starter with one Master Dashboard and three views (Table, Pipeline and Alerts), not a pre-built multi-database PPC CRM.",
            "Does not include a Google Ads API developer token, OAuth credentials or third-party API keys.",
            "Independent kit, not affiliated with or endorsed by Google or Google Ads.",
        ],
        competitors=[
            CompetitorRow("This Pack (Gumroad)", "$69 one-time", "n8n workflow template + Notion + 700-row CSV", "PPC and performance marketing teams wanting a one-time workflow layer", "Workflow ships with empty node parameters; you supply your own data source and Google Sheets credential"),
            CompetitorRow("Optmyzr", "From $209/mo", "Hosted PPC toolkit", "Agencies and advertisers wanting turnkey bid, budget and search-query automation", "Recurring monthly subscription priced by ad spend and account count"),
            CompetitorRow("Opteo", "$129-$499/mo", "Hosted Google Ads optimization", "In-house teams wanting recommendation alerts inside Google Ads", "Recurring subscription; Basic is $129/mo for 10 accounts, Agency $499/mo"),
            CompetitorRow("Negator", "Free; $50-$250/mo", "AI Google Ads term classifier", "Teams wanting AI classification of search terms into negative keyword candidates", "Free tier is 100 one-time credits; paid plans are monthly credit caps"),
            CompetitorRow("n8n community Google Ads templates", "Free template", "n8n + Google Ads API + OpenAI/Sheets", "Teams already paying for Google Ads API and OpenAI who want AI search-term analysis", "No spreadsheet schema, Notion blueprint, ROI calculator or setup playbook"),
            CompetitorRow("Manual spreadsheet", "$0 software", "Manual copy and paste", "Occasional audits or very small accounts", "Someone re-types search terms and negative keywords by hand"),
        ],
        faqs=[
            ("What is the Paid Search Negative-Keyword & CRO Pack and who is it for?", "It is a $69 one-time operations kit for PPC managers, paid search agencies and performance marketing teams that want a repeatable negative-keyword and conversion-rate optimization workflow in n8n, Google Sheets and Notion. It ships a 3-node n8n workflow template, a 700-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook."),
            ("Does the pack connect to Google Ads or apply negative keywords automatically?", "No. The 3-node workflow JSON ships inactive with empty Schedule Trigger, HTTP Request and Google Sheets parameters. It is a template skeleton: you connect your own Google Ads search-term export or HTTP endpoint, map the fields to your sheet, and activate the schedule. No Google Ads API token or credentials are included."),
            ("What exact files are in the 8.6 KB ZIP?", "paid-search-neg-keyword-cro-pack_workflow.json (3-node n8n workflow), paid-search-neg-keyword-cro-pack_sample_700.csv (700 rows across id, entity_name, metric_value, currency, captured_at), NOTION_TEMPLATE.md (one Master Dashboard with Table, Pipeline and Alerts views), paid-search-neg-keyword-cro-pack_calculator.csv (ROI model) and PLAYBOOK.md (setup checklist)."),
            ("Is the 700-row CSV live Google Ads search-term data?", "No. It is a structured sample dataset with five schema-check columns (id, entity_name, metric_value, currency, captured_at) and placeholder rows for import and field-mapping tests. It is not a live Google Ads search-term dump."),
            ("How do I connect live paid-search data to the n8n workflow?", "Export the Google Ads search-terms report as CSV or point the Fetch Data HTTP Request node at an endpoint you control, map the response into your Google Sheet columns, connect Google Sheets credentials to Upsert Sheet, test the mapping with the sample CSV, and then activate the schedule trigger."),
            ("What is inside the Notion blueprint?", "NOTION_TEMPLATE.md is a lightweight starter blueprint with one Master Dashboard and three views (Table, Pipeline and Alerts). It is not a pre-built multi-database PPC CRM, so you can adapt the views to your negative-keyword lists and CRO checks."),
            ("Is this a one-time purchase or a subscription?", "It is a one-time $69 purchase on Gumroad with instant ZIP download and no recurring subscription. Gumroad is the Merchant of Record and issues the VAT or sales-tax receipt at checkout."),
            ("What is the license and refund policy?", "One team, unlimited internal use; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded."),
        ],
        keywords=[
            "negative keyword list template",
            "Google Ads negative keyword spreadsheet",
            "n8n Google Ads workflow",
            "Google Ads negative keyword automation",
            "PPC audit checklist template",
            "landing page CRO checklist template",
            "negative keyword management Google Ads",
            "search term report negative keywords",
            "paid search negative keyword tool",
            "n8n PPC reporting workflow",
        ],
        resource_links=[
            ("Google Ads Help: About negative keywords (official reference)", "https://support.google.com/google-ads/answer/2453972"),
            ("Google Ads Scripts: Common Negative List (spreadsheet-synced shared list)", "https://developers.google.com/google-ads/scripts/docs/solutions/common-negative-list"),
            ("n8n community template: Analyze Google Ads search terms and suggest negative keywords", "https://n8n.io/workflows/15385-analyze-google-ads-search-terms-and-get-negative-keyword-suggestions-with-openai-gpt-54-mini/"),
            ("n8n community template: Analyze Google Ads search terms with AI and send wastage alerts", "https://n8n.io/workflows/14449-analyze-google-ads-search-terms-with-ai-and-send-wastage-alerts/"),
            ("E-Commerce Competitor Pricing & SKU Audit Pack buyer guide", "https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/"),
            ("All B2B ops packs", "https://listingrail.com/packs/"),
        ],
        meta_title="Paid Search Negative-Keyword & CRO Pack: n8n Workflow ($69)",
        meta_description="Inspect Paid Search Negative-Keyword & CRO Pack ($69): 3-node n8n workflow, 700-row sample CSV, Notion dashboard, ROI calculator, FAQ and Gumroad checkout.",
    ),
]

# Non-Gumroad guides that live under /packs/ but are built by their own script.
EXTRA_GUIDES: list[dict[str, str]] = [
    {
        "slug": "best-arbeitsagentur-jobs-ops-n8n-workflow-template",
        "name": "Best Arbeitsagentur Jobs Ops n8n Workflow Template",
        "description": (
            "Buyer guide and n8n sample preview for the benthepythondev/arbeitsagentur-jobs-scraper "
            "Apify actor (188 total users, 52 monthly active users, from $0.90/1,000 results, "
            "built-in onlyChanges/monitorId deduplication)."
        ),
        "checkout_url": "https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper",
        "keywords": (
            "best arbeitsagentur jobs ops n8n workflow template, arbeitsagentur jobs n8n workflow, "
            "bundesagentur fur arbeit jobs n8n, apify arbeitsagentur jobs scraper, n8n job alert automation"
        ),
    },
    {
        "slug": "best-federal-sled-grant-pipeline-ops-n8n-workflow-template",
        "name": "Best Federal & SLED Grant Pipeline Ops n8n Workflow Template",
        "description": (
            "Buyer guide and n8n sample preview for the Federal & SLED Grant Pipeline Ops Pack "
            "Gumroad listing (/l/cjbfx, HTTP 200), with sourced n8n templates #21571 (daily 07:00 "
            "SpecStream federal grant digest) and #24611 (weekday 08:30 UTC Apify tenders and grants)."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/cjbfx",
        "keywords": (
            "best federal sled grant pipeline ops n8n workflow template, federal grant pipeline n8n workflow, "
            "sled grant tracking n8n template, federal grant digest slack google sheets, "
            "government tenders apify n8n"
        ),
    },
    {
        "slug": "best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa",
        "name": "Best FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template",
        "description": (
            "Buyer guide for the FMCSA Freight Broker Intake & Carrier Ops Pack on Gumroad "
            "(/l/wycmc), compared with n8n #22715 (daily Apify FMCSA carrier pull into Google "
            "Sheets, phone number required in default filter), n8n #20910 (carrier scoring to "
            "Sheets and Slack) and AlphaLoops for n8n (13 verified node operations across "
            "carriers, contacts, fleet, crashes and inspections)."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/wycmc",
        "keywords": (
            "best fmcsa freight broker intake carrier ops n8n workflow template, fmcsa carrier intake n8n, "
            "freight broker carrier ops workflow, n8n fmcsa apify google sheets, alphaloops n8n carriers"
        ),
    },
    {
        "slug": "best-sec-form-d-outbound-deal-flow-spreadsheet-template",
        "name": "Best SEC Form D Outbound Deal-Flow Spreadsheet Template",
        "description": (
            "Buyer guide to the live SEC Form D Outbound Deal-Flow Kit on Gumroad (HTTP 200) with "
            "sourced notes on n8n workflow #12851 and the Apify Startup Funding Tracker actor "
            "(excludes fund filings by default, sorts by raise size, 10-year backfill)."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/nzumh",
        "keywords": (
            "best sec form d outbound deal-flow spreadsheet template, sec form d spreadsheet template, "
            "sec form d deal flow spreadsheet, edgar form d google sheets, sec form d leads"
        ),
    },
    {
        "slug": "best-shopify-plus-margin-sku-audit-workflow-template",
        "name": "Best Shopify Plus Margin & SKU Audit Workflow Template",
        "description": (
            "Buyer guide to the live Shopify Plus Margin & SKU Audit Kit on Gumroad (HTTP 200) "
            "with sourced notes on n8n workflow #24637 (multi-SKU Shopify order audit for carrier "
            "surcharges and DIM weight, margin holds, approval routing, CFO digest), the read-only "
            "shopify-admin-cogs-completeness-audit skill (scans variants whose inventoryItem.unitCost "
            "is missing or zero), and Mixtable's gross profit, gross margin and COGS definitions."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/rshzfi",
        "keywords": (
            "best shopify plus margin sku audit workflow template, shopify plus margin sku audit, "
            "shopify order margin n8n workflow, shopify cogs completeness audit, "
            "shopify dim weight surcharge audit, shopify gross margin template"
        ),
    },
    {
        "slug": "real-estate-wholesaler-deal-ops-pack",
        "name": "Real Estate Wholesaler Deal Pipeline Ops Pack",
        "description": (
            "One-time $89 real estate wholesaling deal pipeline ops kit on Gumroad (/l/jlyufu): "
            "importable 3-node n8n workflow JSON, 500-row structured sample CSV, Notion Master "
            "Dashboard blueprint (Table, Pipeline, Alerts), ROI calculator, setup playbook, and "
            "Pinterest Product Rich Pin + 2:3 visual search catalog feeds."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/jlyufu",
        "keywords": (
            "real estate wholesaler deal pipeline ops pack, real estate wholesaling n8n workflow template, "
            "wholesaler deal pipeline spreadsheet csv, real estate wholesaler notion dashboard blueprint, "
            "proptech deal pipeline automation kit"
        ),
    },
    {
        "slug": "best-multi-portal-rental-comps-yield-spreadsheet-template",
        "name": "Best Multi-Portal Rental Comps & Yield Spreadsheet Template",
        "description": (
            "Buyer guide to the live Multi-Portal Rental Comps & Yield Kit on Gumroad "
            "(HTTP 200) with sourced notes on Yieldzo's free rental comp worksheet, "
            "10xbnb's free rental arbitrage analyzer, and MonsterOne's multi-portal "
            "rental management template."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/yphvuz",
        "keywords": (
            "best multi-portal rental comps yield spreadsheet template, multi-portal "
            "rental comps spreadsheet, rental comps yield spreadsheet template, "
            "rental arbitrage spreadsheet, rental property management spreadsheet, "
            "rental yield calculator"
        ),
    },
    {
        "slug": "ecom-catalog-pricing-pack",
        "name": "E-Commerce Competitor Pricing & SKU Audit Pack (Rich Pins & Visual Catalog)",
        "description": (
            "Owned-domain Pinterest Product & Article Rich Pin landing page, 3 bespoke 2:3 "
            "visual search mockups (1400x2100 PNG + WebP), RSS/CSV/JSON Pinterest Catalog "
            "feeds, and interactive SKU margin/MAP workbench for the $59 one-time E-Commerce "
            "Competitor Pricing & SKU Audit Pack on Gumroad (/l/oncwp)."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/oncwp",
        "keywords": (
            "ecommerce competitor pricing sku audit pack, shopify sku margin map audit csv, "
            "n8n shopify catalog pricing workflow, prisync one time alternative, "
            "ecommerce pricing audit template"
        ),
    },
    {
        "slug": "yahoo-finance-ops-pack",
        "name": "Yahoo Finance Ops Pack (Rich Pins & Visual Catalog)",
        "description": (
            "Owned-domain Pinterest Product & Article Rich Pin landing page, 3 bespoke 2:3 "
            "visual search mockups (1400x2100 PNG + WebP), RSS/CSV/JSON Pinterest Catalog "
            "feeds, and interactive Private Capital Ops ROI workbench for the $129 one-time "
            "Yahoo Finance Ops Pack on Gumroad (/l/fdgec)."
        ),
        "checkout_url": "https://benthepythondev.gumroad.com/l/fdgec",
        "keywords": (
            "yahoo finance ops pack, yahoo finance n8n workflow template, private capital ops "
            "csv schema, yahoo finance google sheets automation, koyfin one time alternative"
        ),
    },
]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def gtm_head() -> str:
    return (
        f"<!-- Google Tag Manager -->\n"
        f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':"
        f"new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],"
        f"j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src="
        f"'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);"
        f"}})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        f"<!-- End Google Tag Manager -->"
    )


def gtm_body() -> str:
    return (
        f'<!-- Google Tag Manager (noscript) -->\n'
        f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" '
        f'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
        f'<!-- End Google Tag Manager (noscript) -->'
    )


def nav_html(active: str = "packs") -> str:
    browse = "Browse packs" if active == "worksheets" else f"Browse {len(PACKS)} packs"
    return f"""<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="https://listingrail.com/">
      <span class="brand-mark" aria-hidden="true">LR</span>
      <span class="brand-name">Listingrail</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="https://listingrail.com/sources/">Portals</a>
      <a href="https://listingrail.com/mcp/">MCP</a>
      <a href="https://listingrail.com/feeds/">Feeds</a>
      <a href="https://listingrail.com/packs/" aria-current="page">Ops Packs</a>
      <a href="https://listingrail.com/pricing/">Pricing</a>
    </nav>
    <a class="nav-cta" href="https://listingrail.com/packs/#catalog">{browse}</a>
  </div>
</header>"""


def footer_html(*, worksheets: bool = False) -> str:
    browse = "Browse Ops Packs" if worksheets else f"All {len(PACKS)} Ops Packs"
    verified = VERIFIED if worksheets else TODAY
    return f"""<footer class="site-footer">
  <div class="wrap footer-inner">
    <div class="footer-brand">
      <p class="footer-title">Listingrail Ops Packs</p>
      <p class="footer-note">One-time B2B workflow kits (n8n JSON, sample CSV, Notion blueprint, ROI calculator) sold via Gumroad Merchant of Record. Verified {verified}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Hub &amp; Machine Index</h3>
        <ul>
          <li><a href="https://listingrail.com/packs/">{browse}</a></li>
          <li><a href="https://listingrail.com/packs/llms.txt">Packs llms.txt</a></li>
          <li><a href="https://listingrail.com/llms.txt">Listingrail llms.txt</a></li>
          <li><a href="https://listingrail.com/sitemap.xml">Sitemap Index</a></li>
        </ul>
      </div>
      <div>
        <h3>Listingrail Data</h3>
        <ul>
          <li><a href="https://listingrail.com/mcp/">Remote MCP Server</a></li>
          <li><a href="https://listingrail.com/feeds/">Managed Data Feeds</a></li>
          <li><a href="https://listingrail.com/api-kits/">Developer API Kits</a></li>
          <li><a href="https://listingrail.com/privacy/">Privacy</a> &middot; <a href="https://listingrail.com/terms/">Terms</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>"""


def write_css() -> None:
    css = """/* Listingrail /packs/ — Architectural Timetable & Spec Sheet System */
:root {
  --paper: #f5f4ef;
  --surface: #ffffff;
  --surface-tint: #eceae1;
  --ink: #171715;
  --ink-muted: #4b4b45;
  --ink-subtle: #66665e;
  --rule: #171715;
  --rule-soft: #cfcdc2;
  --signal: #f5be2e;
  --signal-hover: #ffd14d;
  --code-bg: #141413;
  --code-ink: #ecebe4;
  --code-key: #f5be2e;
  --code-str: #9dd6b0;
  --link: #124e38;
  --ok: #1b6345;
  --warn: #9a4a12;
  --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'Public Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --max-w: 1180px;
}

*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {
  outline: 2px solid var(--ink);
  outline-offset: 2px;
}
.skip-link {
  position: absolute; left: -9999px; top: 0;
  background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 100;
}
.skip-link:focus { left: 12px; top: 12px; }

.wrap { max-width: var(--max-w); margin: 0 auto; padding: 0 24px; }

/* Header */
.site-header {
  border-bottom: 2px solid var(--rule);
  background: var(--paper);
}
.header-inner {
  display: flex; align-items: center; justify-content: space-between;
  gap: 20px; min-height: 68px; flex-wrap: wrap; padding-top: 10px; padding-bottom: 10px;
}
.brand {
  display: inline-flex; align-items: center; gap: 10px;
  text-decoration: none; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 1.15rem;
}
.brand-mark {
  display: inline-grid; place-items: center; width: 32px; height: 32px;
  background: var(--ink); color: var(--signal); font-size: 0.85rem; letter-spacing: 0.04em;
}
.site-nav { display: flex; gap: 20px; flex-wrap: wrap; align-items: center; }
.site-nav a {
  color: var(--ink); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 6px 2px;
}
.site-nav a[aria-current="page"] { border-bottom: 2px solid var(--ink); font-weight: 700; }
.nav-cta {
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--ink); color: var(--surface); text-decoration: none;
  font-weight: 600; font-size: 0.9rem; padding: 10px 16px; min-height: 44px;
}
.nav-cta:hover { background: #2c2c28; }

/* Breadcrumb */
.crumb {
  margin: 24px 0 0; font-size: 0.9rem; color: var(--ink-muted);
}
.crumb a { color: var(--ink-muted); }

/* Hero */
.hero {
  padding: 44px 0 36px;
  border-bottom: 2px solid var(--rule);
}
.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr);
  gap: 36px;
  align-items: start;
}
h1, h2, h3 {
  font-family: var(--font-display);
  letter-spacing: -0.025em;
  line-height: 1.08;
  margin: 0;
  text-wrap: balance;
}
h1 { font-size: clamp(2.1rem, 1.4rem + 2.6vw, 3.35rem); font-weight: 700; }
h2 { font-size: clamp(1.55rem, 1.2rem + 1.1vw, 2.1rem); font-weight: 700; margin-bottom: 14px; }
h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.lede {
  font-size: 1.08rem; color: var(--ink-muted); max-width: 62ch; margin: 18px 0 24px;
}
.cta-row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.btn-primary {
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--signal); color: var(--ink); border: 2px solid var(--rule);
  font-family: var(--font-display); font-weight: 700; font-size: 1rem;
  padding: 12px 20px; min-height: 46px; text-decoration: none; cursor: pointer;
  transition: background-color 160ms ease, transform 120ms ease;
}
.btn-primary:hover { background: var(--signal-hover); }
.btn-primary:active { transform: translateY(1px); }
.btn-secondary {
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--surface); color: var(--ink); border: 2px solid var(--rule);
  font-family: var(--font-display); font-weight: 600; font-size: 0.95rem;
  padding: 11px 18px; min-height: 46px; text-decoration: none; cursor: pointer;
  transition: background-color 160ms ease;
}
.btn-secondary:hover { background: var(--surface-tint); }

/* Spec box in hero */
.spec-box {
  background: var(--surface);
  border: 2px solid var(--rule);
  padding: 20px 22px;
}
.spec-box-head {
  display: flex; justify-content: space-between; align-items: baseline;
  border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px; gap: 12px;
}
.spec-price {
  font-family: var(--font-display); font-size: 2rem; font-weight: 700;
  font-variant-numeric: tabular-nums; line-height: 1;
}
.spec-term { font-size: 0.9rem; color: var(--ink-muted); }
.spec-dl { margin: 0 0 18px; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.94rem; }
.spec-dl dt { color: var(--ink-subtle); font-weight: 500; }
.spec-dl dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; }
.spec-note { font-size: 0.85rem; color: var(--ink-muted); margin: 12px 0 0; }

/* Proof strip */
.proof-strip {
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
  border-bottom: 2px solid var(--rule); background: var(--surface);
}
.proof-cell {
  padding: 18px 20px; border-right: 1px solid var(--rule-soft);
}
.proof-cell:last-child { border-right: none; }
.proof-val {
  display: block; font-family: var(--font-display); font-weight: 700;
  font-size: 1.45rem; font-variant-numeric: tabular-nums; line-height: 1.15;
}
.proof-lbl { display: block; font-size: 0.88rem; color: var(--ink-muted); margin-top: 4px; }

/* Sections */
.band { padding: 48px 0; border-bottom: 1px solid var(--rule-soft); }
.band-dark { background: var(--code-bg); color: var(--code-ink); border-bottom: 2px solid var(--rule); }
.band-dark h2, .band-dark h3 { color: var(--surface); }
.band-dark .lede, .band-dark p { color: #c7c6bc; }
.band-dark a { color: var(--signal); }

/* Filter toolbar */
.filter-bar {
  display: flex; flex-wrap: wrap; gap: 8px; margin: 20px 0 24px; align-items: center;
}
.filter-btn {
  background: var(--surface); color: var(--ink); border: 1.5px solid var(--rule);
  padding: 8px 14px; min-height: 44px; font-family: var(--font-body); font-size: 0.9rem;
  font-weight: 600; cursor: pointer;
}
.filter-btn[aria-pressed="true"] {
  background: var(--ink); color: var(--signal);
}
.filter-count { margin-left: auto; font-size: 0.9rem; color: var(--ink-muted); font-variant-numeric: tabular-nums; }

/* Pack directory rows (timetable style, not generic 3-col cards) */
.pack-list { border-top: 2px solid var(--rule); }
.pack-row {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 1fr) 110px auto;
  gap: 20px; align-items: center;
  padding: 20px 16px;
  border-bottom: 1px solid var(--rule-soft);
  background: var(--surface);
  transition: background-color 140ms ease;
}
.pack-row:hover { background: #faf9f4; }
.pack-row.hidden { display: none; }
.pack-row-title { font-family: var(--font-display); font-size: 1.18rem; font-weight: 700; margin: 0 0 6px; }
.pack-row-title a { color: var(--ink); text-decoration: none; }
.pack-row-title a:hover { text-decoration: underline; }
.pack-row-desc { margin: 0; font-size: 0.94rem; color: var(--ink-muted); max-width: 60ch; }
.pack-meta { font-size: 0.88rem; color: var(--ink-muted); font-variant-numeric: tabular-nums; }
.pack-meta strong { color: var(--ink); display: block; margin-bottom: 2px; }
.pack-price {
  font-family: var(--font-display); font-size: 1.5rem; font-weight: 700;
  font-variant-numeric: tabular-nums; text-align: right;
}
.pack-price span { display: block; font-size: 0.78rem; font-weight: 500; color: var(--ink-subtle); font-family: var(--font-body); }
.pack-actions { display: flex; flex-direction: column; gap: 8px; min-width: 158px; }
.pack-actions .btn-primary, .pack-actions .btn-secondary { padding: 8px 12px; min-height: 40px; font-size: 0.88rem; }

/* Tables */
.table-wrap { overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }
table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--rule-soft); vertical-align: top; }
thead th {
  background: var(--surface-tint); border-bottom: 2px solid var(--rule);
  font-family: var(--font-display); font-weight: 700; font-size: 0.88rem;
}
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
.num { font-variant-numeric: tabular-nums; white-space: nowrap; }

/* Interactive Sample Inspector (dark manifest well) */
.inspector {
  border: 2px solid var(--rule); background: var(--code-bg); color: var(--code-ink);
}
.inspector-tabs {
  display: flex; flex-wrap: wrap; border-bottom: 1px solid #30302c; background: #1c1c19;
}
.inspector-tab {
  background: transparent; color: #c7c6bc; border: none; border-right: 1px solid #30302c;
  padding: 12px 18px; min-height: 46px; font-family: var(--font-display); font-weight: 600;
  font-size: 0.92rem; cursor: pointer;
}
.inspector-tab[aria-selected="true"] {
  background: var(--code-bg); color: var(--signal); border-bottom: 2px solid var(--signal);
}
.inspector-panel { padding: 20px 22px; }
.inspector-panel[hidden] { display: none; }
.inspector-bar {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  margin-bottom: 12px; font-size: 0.85rem; color: #a8a79d;
}
.copy-btn {
  background: #282824; color: var(--code-ink); border: 1px solid #4a4a42;
  padding: 6px 12px; min-height: 36px; font-size: 0.82rem; font-weight: 600; cursor: pointer;
}
.copy-btn:hover { background: #363630; }
pre.code-well {
  margin: 0; overflow-x: auto; font-family: var(--font-mono); font-size: 0.84rem;
  line-height: 1.55; color: var(--code-ink);
}
.sample-table {
  width: 100%; border-collapse: collapse; font-family: var(--font-mono); font-size: 0.82rem;
}
.sample-table th, .sample-table td {
  padding: 9px 10px; border-bottom: 1px solid #2b2b26; color: var(--code-ink);
}
.sample-table thead th { background: #1e1e1b; color: var(--code-key); border-bottom: 1px solid #45453d; }

/* ROI Calculator inside Inspector */
.roi-grid {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin-bottom: 18px;
}
.roi-field label { display: block; font-size: 0.84rem; color: #c7c6bc; margin-bottom: 6px; }
.roi-field input {
  width: 100%; background: #1f1f1c; color: var(--surface); border: 1px solid #4f4f46;
  padding: 10px 12px; font-family: var(--font-mono); font-size: 0.95rem; min-height: 44px;
}
.roi-outputs {
  display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px;
  border-top: 1px solid #30302c; padding-top: 16px;
}
.roi-stat strong {
  display: block; font-family: var(--font-display); font-size: 1.45rem; color: var(--signal);
  font-variant-numeric: tabular-nums;
}
.roi-stat span { font-size: 0.84rem; color: #b8b7ad; }

/* Two-column editorial split */
.two-col { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.panel-sheet { background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px; }
.check-list { margin: 12px 0 0; padding-left: 20px; }
.check-list li { margin-bottom: 10px; }

/* Worked examples: keep long filenames and sheet formulas inside the grid. */
.worksheet .two-col > * { min-width: 0; overflow-wrap: anywhere; }
.worksheet pre.code-well { padding: 14px; margin-bottom: 14px; background: var(--code-bg); }
.worksheet .two-col + .cta-row, .worksheet .two-col + .two-col { margin-top: 24px; }
.worksheet .listing-json { white-space: pre-wrap; overflow-wrap: anywhere; }
.worksheet .field-profile :is(th, td) { padding: 9px 7px; }
@media (max-width: 380px) {
  .worksheet .field-profile :is(th, td) { padding: 9px 4px; font-size: 0.81rem; }
}
.worksheet [tabindex="0"]:focus-visible { outline: 3px solid var(--link); outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
.worksheet .table-wrap { margin-bottom: 12px; }
.worksheet .table-wrap th { white-space: nowrap; }
.worksheet #history .table-wrap { margin-bottom: 28px; }
.worksheet #history :is(th, td) { padding: 10px 7px; }
.worksheet #history th:first-child { position: sticky; left: 0; box-shadow: 1px 0 var(--rule-soft); }
.worksheet #history tbody th { background: var(--surface); }

/* FAQ visible list (no hidden accordion traps) */
.faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-top: 20px; }
.faq-item { background: var(--surface); border: 1.5px solid var(--rule); padding: 18px 20px; }
.faq-item h3 { font-size: 1.02rem; margin-bottom: 8px; }
.faq-item p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); }

/* Footer */
.site-footer { background: var(--ink); color: #d9d8cf; padding: 40px 0; }
.footer-inner { display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; }
.footer-title { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--surface); margin: 0 0 8px; }
.footer-note { font-size: 0.9rem; color: #b4b3a8; max-width: 48ch; margin: 0; }
.footer-links { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.footer-links h3 { color: var(--signal); font-size: 0.92rem; margin-bottom: 10px; }
.footer-links ul { list-style: none; margin: 0; padding: 0; }
.footer-links li { margin-bottom: 6px; font-size: 0.9rem; }
.footer-links a { color: #ecebe4; text-decoration: none; }
.footer-links a:hover { text-decoration: underline; }

@media (max-width: 900px) {
  .hero-grid, .two-col, .faq-list, .footer-inner { grid-template-columns: 1fr; }
  .proof-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .proof-cell { border-bottom: 1px solid var(--rule-soft); }
  .pack-row { grid-template-columns: 1fr; gap: 12px; }
  .pack-price { text-align: left; }
  .pack-actions { flex-direction: row; flex-wrap: wrap; }
  .roi-grid, .roi-outputs { grid-template-columns: 1fr; }
}
@media (max-width: 520px) {
  .wrap { padding: 0 16px; }
  .hero { padding: 24px 0 22px; }
  .proof-strip { grid-template-columns: 1fr; }
  .site-nav { gap: 12px; }
  .nav-cta { display: none; }
  .footer-links { grid-template-columns: 1fr; }
}
"""
    (OUT_DIR / "packs.css").write_text(css, encoding="utf-8")


def write_js() -> None:
    js = r"""(function () {
  'use strict';

  // 1. First-party gclid + UTM capture persisted in cookie, sessionStorage, localStorage
  function clean(val, maxLen) {
    return String(val || '').replace(/[\x00-\x1f\x7f]/g, '').slice(0, maxLen);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parseJson(raw) {
    if (!raw) return null;
    try {
      var obj = JSON.parse(raw);
      return obj && typeof obj === 'object' ? obj : null;
    } catch (_) {
      return null;
    }
  }

  var touch = null;
  try {
    var existing = parseJson(readCookie('lr_touch')) ||
      parseJson(sessionStorage.getItem('lr_touch')) ||
      parseJson(localStorage.getItem('lr_touch'));
    var params = new URLSearchParams(location.search);
    var incoming = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) {
      if (params.get(k)) incoming[k] = clean(params.get(k), 100);
    });
    ['gclid', 'fbclid'].forEach(function (k) {
      if (params.get(k)) incoming[k] = clean(params.get(k), 150);
    });
    var hasPaid = !!(incoming.gclid || incoming.fbclid);
    var hasCampaign = !!(hasPaid || incoming.utm_campaign);
    var hadCampaign = !!(existing && (existing.gclid || existing.fbclid || existing.utm_campaign));
    if (!existing || hasPaid || (hasCampaign && !hadCampaign)) {
      touch = Object.assign({ landing_path: clean(location.pathname, 300) }, incoming);
      if (document.referrer) {
        try {
          if (new URL(document.referrer).host !== location.host) {
            touch.referrer = clean(document.referrer, 300);
          }
        } catch (_) {}
      }
      var serialized = JSON.stringify(touch);
      document.cookie = 'lr_touch=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
      try { sessionStorage.setItem('lr_touch', serialized); } catch (_) {}
      try { localStorage.setItem('lr_touch', serialized); } catch (_) {}
    } else {
      touch = existing;
    }
  } catch (_) {}

  // Propagate gclid + UTM parameters cleanly onto outbound Gumroad checkout URLs
  document.addEventListener('click', function (ev) {
    var link = ev.target && ev.target.closest ? ev.target.closest('a[data-gumroad-checkout]') : null;
    if (!link) return;
    try {
      var u = new URL(link.href);
      var t = touch || {};
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid'].forEach(function (k) {
        if (t[k] && !u.searchParams.has(k)) u.searchParams.set(k, t[k]);
      });
      if (!u.searchParams.has('utm_source')) u.searchParams.set('utm_source', 'listingrail_packs');
      if (!u.searchParams.has('utm_medium')) u.searchParams.set('utm_medium', 'owned_aeo');
      link.href = u.toString();
      if (window.dataLayer) {
        window.dataLayer.push({
          event: 'pack_checkout_click',
          pack_slug: link.getAttribute('data-pack-slug') || '',
          pack_price_usd: Number(link.getAttribute('data-pack-price') || 0),
          gclid: t.gclid || ''
        });
      }
    } catch (_) {}
  });

  // 2. Category filter on /packs/ index
  var filterBtns = document.querySelectorAll('[data-filter-cat]');
  var packRows = document.querySelectorAll('[data-pack-row]');
  var countEl = document.querySelector('[data-filter-count]');
  if (filterBtns.length && packRows.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var cat = btn.getAttribute('data-filter-cat');
        filterBtns.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        var shown = 0;
        packRows.forEach(function (row) {
          var match = cat === 'all' || row.getAttribute('data-cat') === cat;
          row.classList.toggle('hidden', !match);
          if (match) shown += 1;
        });
        if (countEl) countEl.textContent = shown + ' of ' + packRows.length + ' packs shown';
      });
    });
  }

  // 3. Interactive Sample Inspector tabs (n8n JSON / Sample CSV / Notion / ROI Calculator)
  document.querySelectorAll('[data-inspector]').forEach(function (box) {
    var tabs = box.querySelectorAll('[role="tab"]');
    var panels = box.querySelectorAll('[role="tabpanel"]');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('aria-controls');
        tabs.forEach(function (t) { t.setAttribute('aria-selected', t === tab ? 'true' : 'false'); });
        panels.forEach(function (p) { p.hidden = p.id !== target; });
      });
    });
  });

  // 4. Copy buttons
  document.querySelectorAll('[data-copy-target]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var el = document.getElementById(btn.getAttribute('data-copy-target'));
      if (!el) return;
      var text = el.textContent || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var prev = btn.textContent;
          btn.textContent = 'Copied';
          setTimeout(function () { btn.textContent = prev; }, 1600);
        });
      }
    });
  });

  // 5. Live ROI Payback Calculator
  document.querySelectorAll('[data-roi-calc]').forEach(function (calc) {
    var packPrice = Number(calc.getAttribute('data-pack-price') || 59);
    var hoursInput = calc.querySelector('[data-roi-hours]');
    var rateInput = calc.querySelector('[data-roi-rate]');
    var saasInput = calc.querySelector('[data-roi-saas]');
    var outMonthly = calc.querySelector('[data-out-monthly]');
    var outPayback = calc.querySelector('[data-out-payback]');
    var outYear1 = calc.querySelector('[data-out-year1]');

    function recalc() {
      var hrs = Math.max(0.5, Number(hoursInput.value) || 0);
      var rate = Math.max(10, Number(rateInput.value) || 0);
      var saas = Math.max(0, Number(saasInput.value) || 0);
      var monthlyVal = hrs * 4.33 * rate + saas;
      var paybackWeeks = packPrice / Math.max(1, (hrs * rate) + (saas / 4.33));
      var year1Net = (monthlyVal * 12) - packPrice;
      outMonthly.textContent = '$' + Math.round(monthlyVal).toLocaleString('en-US');
      outPayback.textContent = paybackWeeks < 1 ? '< 1 week' : paybackWeeks.toFixed(1) + ' wks';
      outYear1.textContent = '$' + Math.round(year1Net).toLocaleString('en-US');
    }

    [hoursInput, rateInput, saasInput].forEach(function (inp) {
      if (inp) inp.addEventListener('input', recalc);
    });
    recalc();
  });
})();
"""
    (OUT_DIR / "packs.js").write_text(js, encoding="utf-8")


def guide_header(slug: str, short_name: str, page_title: str, meta_desc: str, schema: dict, *, worksheet=False, mirror=False) -> str:
    canonical = f"{SITE_ORIGIN}/packs/{slug}/"
    identity = "" if mirror else f'''  <link rel="canonical" href="{esc(canonical)}">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/{slug}.md" title="Markdown version">'''
    og_url = "" if mirror else f'  <meta property="og:url" content="{esc(canonical)}">'
    main_attrs = ' class="worksheet"' if worksheet else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}">
{identity}
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="{'noindex' if mirror else 'index'},follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Listingrail">
{og_url}
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(meta_desc)}">
  <meta property="og:image" content="{SITE_ORIGIN}/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="../packs.css">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  {gtm_head()}
</head>
<body>
{gtm_body()}
<a class="skip-link" href="#main">Skip to content</a>
{nav_html("worksheets" if worksheet else "packs")}
<main id="main"{main_attrs}>
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="{SITE_ORIGIN}/">Listingrail</a> / <a href="{SITE_ORIGIN}/packs/">Ops Packs</a> / <span>{esc(short_name)}</span>
    </nav>
  </div>

"""


def render_pack_page(p: PackSpec) -> str:
    canonical = f"{SITE_ORIGIN}/packs/{p.slug}/"
    page_title = p.meta_title or f"{p.name} — Buyer Guide, Sample Schema & Pricing (${p.price_usd})"
    meta_desc = p.meta_description or (
        f"Inspect {p.name} (${p.price_usd} one-time): {p.workflow_nodes}-node n8n JSON preview, "
        f"{p.csv_rows}-row sample CSV schema, Notion blueprint, honest SaaS comparison, and direct Gumroad checkout."
    )

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "B2B Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                    {"@type": "ListItem", "position": 3, "name": p.name, "item": canonical},
                ],
            },
            {
                "@type": "SoftwareApplication",
                "name": p.name,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "n8n, Notion, Excel, Google Sheets",
                "url": canonical,
                "downloadUrl": p.gumroad_url,
                "description": p.summary,
                "fileSize": p.zip_size,
                **({"datePublished": p.meta_date_published} if p.meta_date_published else {}),
                **({"dateModified": p.meta_date_modified} if p.meta_date_modified else {}),
                "offers": {
                    "@type": "Offer",
                    "price": str(p.price_usd),
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": p.gumroad_url,
                },
                "featureList": p.deliverables,
                **({"keywords": ", ".join(p.keywords)} if p.keywords else {}),
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in p.faqs
                ],
            },
        ],
    }

    csv_preview_text = "\n".join(
        [",".join(p.csv_headers)] + [",".join(r) for r in p.csv_sample_rows]
    )
    csv_table_head = "".join(f"<th>{esc(h)}</th>" for h in p.csv_headers)
    csv_table_rows = "".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
        for row in p.csv_sample_rows
    )
    notion_views_html = "".join(f"<li>{esc(v)}</li>" for v in p.notion_views)
    notion_fields_html = "".join(f"<li><code>{esc(f)}</code></li>" for f in p.notion_fields)
    notion_fields_block = (
        f"""<div>
              <h3 style="color:#f5be2e">Core Database Properties</h3>
              <ul class="check-list">{notion_fields_html}</ul>
            </div>"""
        if p.notion_fields
        else ""
    )
    deliverables_html = "".join(f"<li>{esc(d)}</li>" for d in p.deliverables)
    tradeoffs_html = "".join(f"<li>{esc(t)}</li>" for t in p.tradeoffs)

    comp_rows_html = "".join(
        f"""<tr>
          <th scope="row">{esc(c.tool)}</th>
          <td class="num"><strong>{esc(c.pricing)}</strong></td>
          <td>{esc(c.model)}</td>
          <td>{esc(c.best_for)}</td>
          <td>{esc(c.tradeoff)}</td>
        </tr>"""
        for c in p.competitors
    )

    faq_html = "".join(
        f"""<article class="faq-item">
          <h3>{esc(q)}</h3>
          <p>{esc(a)}</p>
        </article>"""
        for q, a in p.faqs
    )

    related = [x for x in PACKS if x.slug != p.slug][:3]
    related_html = "".join(
        f"""<div class="panel-sheet">
          <h3><a href="{SITE_ORIGIN}/packs/{x.slug}/">{esc(x.name)}</a></h3>
          <p>{esc(x.team)} &mdash; <strong>${x.price_usd} one-time</strong> ({x.csv_rows} sample CSV rows, {x.workflow_nodes}-node n8n JSON).</p>
        </div>"""
        for x in related
    )
    resource_links_html = ""
    if p.resource_links:
        resource_items = "".join(
            f'<li><a href="{esc(url)}">{esc(label)}</a></li>' for label, url in p.resource_links
        )
        resource_links_html = f"""

  <section class="band" aria-labelledby="resources-h">
    <div class="wrap">
      <h2 id="resources-h">{esc(p.name)} data sources and related guides</h2>
      <ul class="check-list">{resource_items}</ul>
    </div>
  </section>
"""
    return f"""{guide_header(p.slug, p.short_name, page_title, meta_desc, schema)}  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(p.name)}</h1>
        <p class="lede">{esc(p.summary)}</p>
        <div class="cta-row">
          <a class="btn-primary" href="{esc(p.gumroad_url)}" data-gumroad-checkout data-pack-slug="{esc(p.slug)}" data-pack-price="{p.price_usd}" rel="noopener">Get pack on Gumroad — ${p.price_usd}</a>
          <a class="btn-secondary" href="#sample-preview">Inspect sample files</a>{f'<a class="btn-secondary" href="{esc(p.source_url)}" rel="noopener">{esc(p.source_label)}</a>' if p.source_url else ''}
        </div>
      </div>

      <aside class="spec-box" aria-label="Verified package specifications">
        <div class="spec-box-head">
          <span class="spec-price">${p.price_usd}</span>
          <span class="spec-term">One-time payment &middot; Instant ZIP</span>
        </div>
        <dl class="spec-dl">
          <dt>Target team</dt><dd>{esc(p.team)}</dd>
          <dt>ZIP archive</dt><dd>{esc(p.zip_size)}</dd>
          <dt>Sample CSV</dt><dd>{p.csv_rows:,} rows</dd>
          <dt>n8n workflow</dt><dd>{p.workflow_nodes} nodes (JSON)</dd>
          <dt>Merchant of Record</dt><dd>Gumroad (VAT receipt)</dd>
          <dt>Verified</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="{esc(p.gumroad_url)}" data-gumroad-checkout data-pack-slug="{esc(p.slug)}" data-pack-price="{p.price_usd}" rel="noopener">Buy instant download (${p.price_usd})</a>
        <p class="spec-note">Direct checkout on benthepythondev.gumroad.com. No subscription or per-seat renewal.</p>
      </aside>
    </div>
  </section>

  <section class="band" id="sample-preview" aria-labelledby="preview-h">
    <div class="wrap">
      <h2 id="preview-h">Free sample preview: inspect before you buy</h2>
      <p class="lede">{esc(p.workflow_summary)}</p>

      <div class="inspector" data-inspector>
        <div class="inspector-tabs" role="tablist" aria-label="Pack sample files">
          <button type="button" class="inspector-tab" role="tab" id="tab-csv" aria-selected="true" aria-controls="panel-csv">Sample CSV ({p.csv_rows:,} rows)</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-n8n" aria-selected="false" aria-controls="panel-n8n">n8n Workflow JSON</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-notion" aria-selected="false" aria-controls="panel-notion">Notion Schema</button>
          <button type="button" class="inspector-tab" role="tab" id="tab-roi" aria-selected="false" aria-controls="panel-roi">ROI Payback Calculator</button>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-csv" aria-labelledby="tab-csv">
          <div class="inspector-bar">
            <span>Excerpt from <code>{esc(p.csv_filename)}</code> (4 representative sample rows of {p.csv_rows:,} total)</span>
            <button type="button" class="copy-btn" data-copy-target="raw-csv">Copy CSV excerpt</button>
          </div>
          <div style="overflow-x:auto">
            <table class="sample-table">
              <thead><tr>{csv_table_head}</tr></thead>
              <tbody>{csv_table_rows}</tbody>
            </table>
          </div>
          <pre id="raw-csv" hidden>{esc(csv_preview_text)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-n8n" aria-labelledby="tab-n8n" hidden>
          <div class="inspector-bar">
            <span>Node architecture preview for <code>{esc(p.workflow_filename)}</code> ({p.workflow_nodes} importable nodes)</span>
            <button type="button" class="copy-btn" data-copy-target="raw-n8n">Copy JSON preview</button>
          </div>
          <pre class="code-well" id="raw-n8n">{esc(p.workflow_json_preview)}</pre>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-notion" aria-labelledby="tab-notion" hidden>
          <div class="inspector-bar">
            <span>Included workspace views &amp; properties from <code>NOTION_TEMPLATE.md</code></span>
          </div>
          <div class="two-col">
            <div>
              <h3 style="color:#f5be2e">Pre-structured Views</h3>
              <ul class="check-list">{notion_views_html}</ul>
            </div>
            {notion_fields_block}
          </div>
        </div>

        <div class="inspector-panel" role="tabpanel" id="panel-roi" aria-labelledby="tab-roi" hidden>
          <div class="inspector-bar">
            <span>Interactive payback estimate vs. manual ops + recurring SaaS tools</span>
          </div>
          <div data-roi-calc data-pack-price="{p.price_usd}">
            <div class="roi-grid">
              <div class="roi-field">
                <label for="roi-hours">Manual ops hours saved / week</label>
                <input id="roi-hours" type="number" step="0.5" min="0.5" value="{p.roi_default_hours}" data-roi-hours>
              </div>
              <div class="roi-field">
                <label for="roi-rate">Blended team hourly rate (USD)</label>
                <input id="roi-rate" type="number" step="5" min="10" value="{p.roi_default_rate}" data-roi-rate>
              </div>
              <div class="roi-field">
                <label for="roi-saas">Replaced SaaS monthly cost (USD)</label>
                <input id="roi-saas" type="number" step="10" min="0" value="{p.roi_saas_monthly}" data-roi-saas>
              </div>
            </div>
            <div class="roi-outputs">
              <div class="roi-stat"><strong data-out-monthly>$0</strong><span>Estimated monthly value</span></div>
              <div class="roi-stat"><strong data-out-payback>0 wks</strong><span>Payback on ${p.price_usd} pack</span></div>
              <div class="roi-stat"><strong data-out-year1>$0</strong><span>Year-1 net savings estimate</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="included-h">
    <div class="wrap two-col">
      <div class="panel-sheet">
        <h2 id="included-h">What is inside the ZIP</h2>
        <p>{esc(p.buyer_problem)}</p>
        <ul class="check-list">{deliverables_html}</ul>
      </div>
      <div class="panel-sheet">
        <h2>Clear tradeoffs &amp; limits</h2>
        <p>Buy this pack only if you want self-owned workflow templates. It is deliberately not a hosted SaaS subscription:</p>
        <ul class="check-list">{tradeoffs_html}</ul>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="compare-h">
    <div class="wrap">
      <h2 id="compare-h">Honest comparison: one-time pack vs. recurring SaaS</h2>
      <p class="lede">Competitor prices verified December 2026 from public pricing pages. Choose the subscription tool if you need hosted scraping or turnkey OAuth; choose this pack if you want one-time ownership in n8n and Notion.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Option</th>
              <th scope="col">Pricing</th>
              <th scope="col">Delivery Model</th>
              <th scope="col">Best For</th>
              <th scope="col">Main Tradeoff</th>
            </tr>
          </thead>
          <tbody>{comp_rows_html}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Frequently asked questions</h2>
      <div class="faq-list">{faq_html}</div>
    </div>
  </section>{resource_links_html}

  <section class="band" aria-labelledby="related-h">
    <div class="wrap">
      <h2 id="related-h">Other B2B ops packs in the catalog</h2>
      <div class="two-col" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">{related_html}</div>
      <div class="cta-row" style="margin-top:28px">
        <a class="btn-primary" href="{esc(p.gumroad_url)}" data-gumroad-checkout data-pack-slug="{esc(p.slug)}" data-pack-price="{p.price_usd}" rel="noopener">Get {esc(p.short_name)} — ${p.price_usd}</a>
        <a class="btn-secondary" href="{SITE_ORIGIN}/packs/">Compare all {len(PACKS)} ops packs</a>
      </div>
    </div>
  </section>
</main>
{footer_html()}
<script src="../packs.js" defer></script>
</body>
</html>
"""


def checkout_link(code: str) -> str:
    offer = OFFERS[code]
    return (
        f'<a class="btn-secondary" href="{esc(offer.url)}" data-gumroad-checkout '
        f'data-pack-slug="{esc(offer.slug)}" data-pack-price="{offer.price}" '
        f'rel="noopener" aria-label="{esc(offer.name)} on Gumroad for ${offer.price}">'
        f'Gumroad (${offer.price})</a>'
    )


def exercise_catalog(selected) -> str:
    rows = []
    for guide in GUIDES:
        url = f"{SITE_ORIGIN}/packs/{guide.slug}/"
        for code in guide.uses:
            offer = OFFERS[code]
            title = esc(offer.name)
            worksheet = ""
            if guide.slug in selected:
                title = f'<a href="{url}">{title}</a>'
                worksheet = f'    <a class="btn-primary" href="{url}">Try worksheet</a>\n'
            rows.append(f"""<article class="pack-row">
  <div>
    <h3 class="pack-row-title">{title}</h3>
    <p class="pack-row-desc">{esc(guide.title)}</p>
  </div>
  <div class="pack-meta"><strong>{offer.rows} sample rows</strong>
    {'Manual change detector' if offer.manual else 'Scheduled sync template'}</div>
  <div class="pack-price">${offer.price}<span>one-time</span></div>
  <div class="pack-actions">
{worksheet}    {checkout_link(code)}
  </div>
</article>""")
    return "\n".join(rows)


def exercise_index(selected) -> list[str]:
    if not selected:
        return []
    lines = ["", "## Worked examples and sample files", "",
             f"Prices checked {VERIFIED}.", ""]
    for g in GUIDES:
        if g.slug not in selected:
            continue
        url = f"{SITE_ORIGIN}/packs/{g.slug}"
        lines.extend([f"- [{g.title}]({url}/) — {g.result}", f"  - Markdown twin: {url}.md"])
        for code in g.uses:
            offer = OFFERS[code]
            lines.append(f"  - {offer.name} (${offer.price} one-time): {attributed_checkout(offer.url)}")
    return lines


def import_evidence(code: str) -> tuple[str, str]:
    offer = OFFERS[code]
    profile = PROFILES[code]
    fields = profile["fields"]
    ids = fields["id"]["distinct"]
    if ids < offer.rows:
        key = (f"Matching on id alone would collapse {offer.rows} rows into {ids} records, losing "
               f"{offer.rows - ids} observations. Use id and captured_at together to preserve the series.")
    else:
        key = (f"All {ids} IDs are distinct. Import the file twice using id as the matching key. "
               f"Expect {ids} rows after the retry. An append would leave {2 * ids} rows.")
    sizes = profile["file_bytes"]
    components = [
        ("sample", offer.csv_name), ("workflow", f"{offer.slug}_workflow.json"),
        ("calculator", f"{offer.slug}_calculator.csv"), ("Notion", "NOTION_TEMPLATE.md"),
        ("playbook", "PLAYBOOK.md"),
    ]
    footprint = (f"The {profile['zip_bytes']:,}-byte ZIP expands to {sum(sizes.values()):,} bytes. "
                 "The extracted file sizes in bytes are "
                 + ", ".join(f"{label} {sizes[name]:,}" for label, name in components) + ".")
    listing = profile["listing"]
    details = listing["offers"]
    if (profile["checked_on"] != VERIFIED or listing["name"] != offer.name
            or details["url"] != offer.url or details["price"] != offer.price
            or fields["captured_at"]["distinct"] != offer.rows):
        raise ValueError(f"Stale listing evidence for {code}")
    sample = json.dumps(listing, indent=2, ensure_ascii=False)
    source = f"Selected fields from the Gumroad listing JSON on {profile['checked_on']}."
    heading = "Check your import"
    rows = []
    for field, stats in fields.items():
        lo, hi = stats["min_chars"], stats["max_chars"]
        rows.append((field, stats["distinct"], str(lo) if lo == hi else f"{lo}–{hi}"))
    labels = ("CSV field", "Distinct", "Characters")
    columns = "".join(f'<th scope="col">{label}</th>' for label in labels)
    body = "".join(f'<tr><th scope="row">{field}</th><td>{count}</td><td>{width}</td></tr>'
                   for field, count, width in rows)
    markup = f"""<div class="two-col">
      <div>
        <h3>{heading}</h3>
        <p>{key}</p>
        <div class="table-wrap" tabindex="0" role="region" aria-label="{esc(offer.name)} field sizes">
          <table class="field-profile" aria-label="Synthetic CSV field profile"><thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table>
        </div>
        <p class="spec-note">{footprint}</p>
      </div>
      <div>
        <h3>Listing snapshot</h3>
        <p>{source}</p>
        <pre class="code-well listing-json" tabindex="0">{esc(sample)}</pre>
      </div>
    </div>"""
    markdown = "\n".join("| " + " | ".join(map(str, row)) + " |"
                         for row in [labels, ["---"] * len(labels), *rows])
    return markup, "\n\n".join([f"#### {heading}", key, markdown, footprint, source, f"```json\n{sample}\n```"])


def render_exercise(g: Guide, *, mirror=False) -> tuple[str, str]:
    canonical = f"{SITE_ORIGIN}/packs/{g.slug}/"
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Ops Packs", "item": f"{SITE_ORIGIN}/packs/"},
                {"@type": "ListItem", "position": 3, "name": g.title, "item": canonical},
            ]},
            {"@type": "Article", "headline": g.title, "description": g.description, "url": canonical},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": g.question, "acceptedAnswer": {"@type": "Answer", "text": g.answer}}
            ]},
        ],
    }
    download = "worksheet.csv"
    if mirror:
        # GitHub Pages cannot send X-Robots-Tag on raw CSV or Markdown.
        download = "data:text/csv;charset=utf-8," + quote(g.exercise + "\n")
        del schema["@graph"][0]["itemListElement"][-1]["item"]
        del schema["@graph"][1]["url"]
    header, *rows = csv.reader(g.exercise.splitlines())
    columns = "".join(f'<th scope="col">{esc(col.replace("_", " "))}</th>' for col in header)
    table = "".join("<tr>" + "".join(f"<td>{esc(value)}</td>" for value in row) + "</tr>" for row in rows)
    instructions = (
        "Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 "
        "and fill down. Compare your results with the last column of the download."
    )
    scope = (
        "The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate "
        "five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. "
        f"We measured each local factory ZIP on {VERIFIED}. Field counts and character lengths cover the full "
        "synthetic CSV, excluding its header. They describe the file only. The workflow does not run the worksheet formula."
    )
    history, history_md = render_case(g.slug)
    practice = "Practice with fictional records" if history else "Check the worksheet"
    practice_id = ' id="practice"' if history else ""
    practice_note = ('<a href="#practice">Check the fictional worksheet</a> below the historical example.'
                     if history else "Practice with fictional records, then inspect the sample files.")
    download_label = "Download practice CSV" if history else "Download free CSV"
    md = [
        f"# {g.title}", g.intro, f"[Listingrail guide]({canonical}) · [All worksheets]({SITE_ORIGIN}/packs/#worksheets)",
        *([history_md, f"## {practice}", g.result] if history else [f"## {g.result}"]),
        f"[Download the exercise CSV]({canonical}worksheet.csv)",
        f"```csv\n{g.exercise}\n```", instructions, f"`{g.formula}`", g.explanation,
        f"## {g.question}", g.answer, "## Pack contents", scope,
    ]
    jumps = "".join(
        f'<li><a href="#{code}">{esc(OFFERS[code].name)} (${OFFERS[code].price})</a></li>'
        for code in g.uses
    )
    sections = []
    shown = {}
    for code, use in g.uses.items():
        offer = OFFERS[code]
        workflow = f"{offer.slug}_workflow.json"
        if offer.setup in shown:
            first = shown[offer.setup]
            setup = f'Same setup as <a href="#{first}">{esc(OFFERS[first].name)}</a> above.'
            md_setup = f"Follow the same n8n setup as {OFFERS[first].name} above."
        else:
            shown[offer.setup] = code
            setup = esc(offer.setup)
            md_setup = offer.setup
        evidence, evidence_md = import_evidence(code)
        sections.append(f"""<section class="band" id="{code}">
  <div class="wrap">
    <h2>{esc(offer.name)}</h2>
    <div class="two-col">
      <div>
        <p>{esc(use)}</p>
        <h3>Set up the n8n template</h3>
        <p>{setup}</p>
        <code>{esc(workflow)}</code>
      </div>
      <aside class="panel-sheet">
        <h3>First three of {offer.rows} sample rows</h3>
        <p><code>{esc(offer.csv_name)}</code></p>
        <pre class="code-well" tabindex="0" id="sample-{code}">{esc(offer.preview)}</pre>
        <button type="button" class="btn-secondary" data-copy-target="sample-{code}">Copy CSV excerpt</button>
      </aside>
    </div>
    {evidence}
    <div class="cta-row">
      <strong>${offer.price} USD one-time</strong>
      {checkout_link(code)}
    </div>
  </div>
</section>""")
        md.extend([
            f"### {offer.name}", use, f"`{workflow}`", md_setup,
            f"First three of {offer.rows} rows in `{offer.csv_name}`", f"```csv\n{offer.preview}```",
            evidence_md, f"[Buy {offer.name} on Gumroad for ${offer.price} USD one-time]({attributed_checkout(offer.url)})",
        ])
    md.append(f"Listing prices checked {VERIFIED}.")
    doc = f"""{guide_header(g.slug, g.title, g.title + ' | Listingrail', g.description, schema, worksheet=True, mirror=mirror)}
  <article>
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>{esc(g.title)}</h1>
        <p class="lede">{esc(g.intro)}</p>
        <div class="cta-row">
          <a class="btn-primary" href="{download}" download="{g.slug}.csv">{download_label}</a>
          <a class="btn-secondary" href="#contents">See pack contents</a>
        </div>
      </div>
      <aside class="spec-box">
        <h2>{esc(g.result)}</h2>
        <p class="spec-note">{practice_note}</p>
        <ul class="check-list">{jumps}</ul>
      </aside>
    </div>
  </section>
  {history}<section class="band"{practice_id}>
    <div class="wrap">
      <h2>{practice}</h2>
      <div class="table-wrap" tabindex="0">
        <table aria-label="Free worksheet and expected results">
          <thead><tr>{columns}</tr></thead>
          <tbody>{table}</tbody>
        </table>
      </div>
      <div class="two-col">
        <div>
          <p>{instructions}</p>
          <pre class="code-well" id="formula" tabindex="0">{esc(g.formula)}</pre>
          <button type="button" class="btn-secondary" data-copy-target="formula">Copy formula</button>
        </div>
        <p>{esc(g.explanation)}</p>
      </div>
    </div>
  </section>
  <div class="band">
    <div class="wrap two-col">
      <section class="faq-item">
        <h2>{esc(g.question)}</h2>
        <p>{esc(g.answer)}</p>
      </section>
      <div id="contents">
        <h2>What comes in the ZIP</h2>
        <p>{scope}</p>
        <p class="spec-note">Prices checked on {VERIFIED}. Each pack is sold separately.</p>
      </div>
    </div>
  </div>
  {''.join(sections)}
  </article>
</main>
{footer_html(worksheets=True)}
<script src="../packs.js" defer></script>
</body>
</html>
"""
    return doc, "" if mirror else "\n\n".join(md) + "\n"


def render_index_page(selected=frozenset()) -> str:
    canonical = f"{SITE_ORIGIN}/packs/"
    page_title = "B2B n8n & Notion Ops Packs — Buyer Guides, Free Sample Previews & Pricing"
    meta_desc = (
        f"Compare {len(PACKS) + len(OFFERS)} B2B workflow packs. "
        "Check sample sizes, n8n setup requirements and one-time prices."
    )

    index_faqs = [
        (
            f"What do the {len(PACKS)} featured workflow packs include?",
            "Every pack ships as an instant ZIP download on Gumroad containing an importable n8n workflow JSON, a 300 to 1,000-row structured sample CSV dataset for schema testing, a Notion workspace blueprint (Markdown), and an ROI spreadsheet calculator CSV.",
        ),
        (
            "Are these recurring subscriptions or one-time purchases?",
            "Every pack is a one-time payment between $49 and $139 via Gumroad (Merchant of Record with automatic VAT/tax invoices). There are no recurring platform fees or per-seat renewals.",
        ),
        (
            "Do the sample CSVs contain live scraped leads or real competitor prices?",
            "No. Each CSV is structured sample data built for immediate schema validation, formula checks, and n8n import testing. You connect your own live API keys, Shopify token, Grants.gov feed, or Apify actor inside n8n.",
        ),
        (
            "When should I buy a SaaS tool instead of one of these packs?",
            "Buy a hosted SaaS tool (like Clay, Prisync, Instrumentl, or AgencyAnalytics) if you want zero setup, bundled third-party scraping, or proprietary databases. Buy these packs if your team already uses n8n and Notion and wants transparent, one-time workflow ownership.",
        ),
    ]

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Listingrail", "item": f"{SITE_ORIGIN}/"},
                    {"@type": "ListItem", "position": 2, "name": "B2B Ops Packs", "item": canonical},
                ],
            },
            {
                "@type": "CollectionPage",
                "name": "B2B n8n & Notion Ops Packs Buyer Guides",
                "url": canonical,
                "description": meta_desc,
            },
            {
                "@type": "ItemList",
                "name": "B2B Operations Workflow Packs",
                "numberOfItems": len(PACKS),
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": idx,
                        "name": p.name,
                        "url": f"{SITE_ORIGIN}/packs/{p.slug}/",
                    }
                    for idx, p in enumerate(PACKS, start=1)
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
                    for q, a in index_faqs
                ],
            },
        ],
    }

    categories = sorted({p.category for p in PACKS})
    filter_btns = [f'<button type="button" class="filter-btn" data-filter-cat="all" aria-pressed="true">All {len(PACKS)} featured packs</button>']
    for cat in categories:
        filter_btns.append(
            f'<button type="button" class="filter-btn" data-filter-cat="{esc(cat)}" aria-pressed="false">{esc(cat)}</button>'
        )

    rows_html = []
    matrix_html = []
    for p in PACKS:
        guide_url = f"{SITE_ORIGIN}/packs/{p.slug}/"
        rows_html.append(
            f"""<article class="pack-row" data-pack-row data-cat="{esc(p.category)}">
  <div>
    <h3 class="pack-row-title"><a href="{esc(guide_url)}">{esc(p.name)}</a></h3>
    <p class="pack-row-desc">{esc(p.headline)}.</p>
  </div>
  <div class="pack-meta">
    <strong>{esc(p.team)}</strong>
    {p.workflow_nodes}-node n8n JSON &middot; {p.csv_rows:,}-row CSV &middot; {esc(p.zip_size)} ZIP
  </div>
  <div class="pack-price">${p.price_usd}<span>one-time</span></div>
  <div class="pack-actions">
    <a class="btn-primary" href="{esc(guide_url)}">Sample &amp; guide</a>
    <a class="btn-secondary" href="{esc(p.gumroad_url)}" data-gumroad-checkout data-pack-slug="{esc(p.slug)}" data-pack-price="{p.price_usd}" rel="noopener">Gumroad (${p.price_usd})</a>
  </div>
</article>"""
        )
        matrix_html.append(
            f"""<tr>
  <th scope="row"><a href="{esc(guide_url)}">{esc(p.name)}</a></th>
  <td>{esc(p.team)}</td>
  <td class="num"><strong>${p.price_usd}</strong></td>
  <td class="num">{p.csv_rows:,} rows</td>
  <td class="num">{p.workflow_nodes} nodes</td>
  <td>{esc(p.competitors[1].tool)} ({esc(p.competitors[1].pricing)})</td>
  <td><a href="{esc(p.gumroad_url)}" data-gumroad-checkout data-pack-slug="{esc(p.slug)}" data-pack-price="{p.price_usd}" rel="noopener">Checkout</a></td>
</tr>"""
        )

    faq_html = "".join(
        f"""<article class="faq-item">
  <h3>{esc(q)}</h3>
  <p>{esc(a)}</p>
</article>"""
        for q, a in index_faqs
    )

    total_rows = sum(p.csv_rows for p in PACKS)
    min_price = min(p.price_usd for p in PACKS)
    max_price = max(p.price_usd for p in PACKS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(page_title)}</title>
  <meta name="description" content="{esc(meta_desc)}">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/index.md" title="Markdown version">
  <link rel="alternate" type="text/markdown" href="{SITE_ORIGIN}/packs/llms.txt" title="Packs LLM reference">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Listingrail">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:title" content="{esc(page_title)}">
  <meta property="og:description" content="{esc(meta_desc)}">
  <meta property="og:image" content="{SITE_ORIGIN}/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="packs.css">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
  {gtm_head()}
</head>
<body>
{gtm_body()}
<a class="skip-link" href="#main">Skip to content</a>
{nav_html("worksheets")}
<main id="main">
  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>B2B workflow ops packs for n8n and Notion</h1>
        <p class="lede">{len(PACKS)} featured kits with interactive previews and {len(OFFERS)} more packs. Compare sample sizes, workflow types and one-time prices.</p>
        <div class="cta-row">
          <a class="btn-primary" href="#catalog">View {len(PACKS)} featured packs</a>
          <a class="btn-secondary" href="#worksheets">Browse {len(OFFERS)} more packs</a>
          <a class="btn-secondary" href="#matrix">Compare pricing matrix</a>
        </div>
      </div>
      <aside class="spec-box" aria-label="Catalog facts">
        <div class="spec-box-head">
          <span class="spec-price">${min_price}&ndash;${max_price}</span>
          <span class="spec-term">One-time per pack</span>
        </div>
        <dl class="spec-dl">
          <dt>Featured packs</dt><dd>{len(PACKS)} operational kits</dd>
          <dt>Featured CSV rows</dt><dd>{total_rows:,} total rows</dd>
          <dt>Core stack</dt><dd>n8n JSON + Notion + CSV</dd>
          <dt>Checkout</dt><dd>Gumroad Merchant of Record</dd>
          <dt>Machine index</dt><dd><a href="{SITE_ORIGIN}/packs/llms.txt">/packs/llms.txt</a></dd>
          <dt>Agent API</dt><dd><a href="{NLWEB_ORIGIN}/">NLWeb /ask + MCP /mcp</a></dd>
        </dl>
        <p class="spec-note">Featured prices and archive sizes checked on {TODAY}.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Catalog summary figures">
    <div class="proof-cell"><span class="proof-val">{len(PACKS)} featured</span><span class="proof-lbl">Dedicated buyer guides &amp; sample previews</span></div>
    <div class="proof-cell"><span class="proof-val">$0/mo</span><span class="proof-lbl">No recurring subscription or per-seat fee</span></div>
    <div class="proof-cell"><span class="proof-val">{total_rows:,} rows</span><span class="proof-lbl">Structured sample CSVs for schema testing</span></div>
    <div class="proof-cell"><span class="proof-val">Instant ZIP</span><span class="proof-lbl">Direct Gumroad checkout &amp; VAT receipt</span></div>
  </section>

  <section class="band" id="catalog" aria-labelledby="catalog-h">
    <div class="wrap">
      <h2 id="catalog-h">Browse featured packs by category</h2>
      <div class="filter-bar" role="group" aria-label="Filter packs by category">
        {''.join(filter_btns)}
        <span class="filter-count" data-filter-count>{len(PACKS)} of {len(PACKS)} packs shown</span>
      </div>
      <div class="pack-list">
        {''.join(rows_html)}
      </div>
    </div>
  </section>

  <section class="band" id="worksheets" aria-labelledby="worksheet-h">
    <div class="wrap">
      <h2 id="worksheet-h">More workflow packs</h2>
      <p class="lede">Manual examples run on synthetic observations. Scheduled templates need a data source, credentials and a destination sheet. Prices checked {VERIFIED}.</p>
      <div class="pack-list">{exercise_catalog(selected)}</div>
    </div>
  </section>

  <section class="band" id="matrix" aria-labelledby="matrix-h">
    <div class="wrap">
      <h2 id="matrix-h">Featured pack comparison matrix</h2>
      <p class="lede">Every price, row count, and node count below matches the live Gumroad archive. Click any pack title to inspect its sample CSV excerpt, n8n workflow JSON, and live ROI calculator.</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Ops Pack</th>
              <th scope="col">Primary Team</th>
              <th scope="col">One-Time Price</th>
              <th scope="col">Sample CSV</th>
              <th scope="col">n8n Workflow</th>
              <th scope="col">Typical SaaS Alternative</th>
              <th scope="col">Live Store</th>
            </tr>
          </thead>
          <tbody>{''.join(matrix_html)}</tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="band" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Buyer questions &amp; honest tradeoffs</h2>
      <div class="faq-list">{faq_html}</div>
    </div>
  </section>
</main>
{footer_html(worksheets=True)}
<script src="packs.js" defer></script>
</body>
</html>
"""


def _slug_related(p: PackSpec) -> list[PackSpec]:
    return [x for x in PACKS if x.slug != p.slug][:3]


def render_pack_markdown(p: PackSpec) -> str:
    canonical = f"{SITE_ORIGIN}/packs/{p.slug}/"
    checkout = attributed_checkout(p.gumroad_url)
    lines = [
        f"# {p.name}",
        "",
        f"> {p.summary}",
        "",
        f"- **Price:** ${p.price_usd} one-time, instant ZIP download",
        f"- **Buy on Gumroad:** {checkout}",
        f"- **HTML buyer guide:** {canonical}",
        f"- **Markdown index:** {SITE_ORIGIN}/packs/index.md",
        f"- **Agent index (llms.txt):** {SITE_ORIGIN}/packs/llms.txt",
        "- **Merchant of Record:** Gumroad (VAT receipt)",
        f"- **Verified:** {TODAY}",
        "",
        "## Quick facts",
        "",
        "| Field | Value |",
        "| --- | --- |",
        f"| Target team | {p.team} |",
        f"| Category | {p.category} |",
        f"| Price | ${p.price_usd} one-time |",
        f"| ZIP archive | {p.zip_size} |",
        f"| Sample CSV | {p.csv_rows:,} rows ({p.csv_filename}) |",
        f"| n8n workflow | {p.workflow_nodes} nodes ({p.workflow_filename}) |",
        "| Merchant of Record | Gumroad (VAT receipt) |",
        f"| Verified | {TODAY} |",
        "",
        "## What is inside the ZIP",
        "",
        p.buyer_problem,
        "",
    ]
    lines += [f"- {d}" for d in p.deliverables]
    lines += [
        "",
        "## Free sample preview",
        "",
        p.workflow_summary,
        "",
        f"### Sample CSV: {p.csv_filename} ({p.csv_rows:,} rows)",
        "",
        "Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.",
        "",
        "| " + " | ".join(p.csv_headers) + " |",
        "| " + " | ".join("---" for _ in p.csv_headers) + " |",
    ]
    for row in p.csv_sample_rows:
        lines.append("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |")
    lines += [
        "",
        f"### n8n workflow: {p.workflow_filename} ({p.workflow_nodes} nodes)",
        "",
        "```json",
        p.workflow_json_preview,
        "```",
        "",
        "### Notion blueprint: NOTION_TEMPLATE.md",
        "",
        "Views:",
        "",
    ]
    lines += [f"- {v}" for v in p.notion_views]
    if p.notion_fields:
        lines += ["", "Core database properties: " + ", ".join(f"`{f}`" for f in p.notion_fields)]
    lines += [
        "",
        "### ROI calculator defaults",
        "",
        f"- Manual ops hours saved per week: {p.roi_default_hours}",
        f"- Blended team hourly rate: ${p.roi_default_rate}",
        f"- Replaced SaaS monthly cost: ${p.roi_saas_monthly}",
        f"- Pack price used for payback: ${p.price_usd}",
        "",
        f"Open {canonical} for the interactive payback calculator.",
        "",
        "## Honest comparison: one-time pack vs recurring SaaS",
        "",
        "| Option | Pricing | Delivery model | Best for | Main tradeoff |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c in p.competitors:
        lines.append(f"| {c.tool} | {c.pricing} | {c.model} | {c.best_for} | {c.tradeoff} |")
    lines += ["", "## Tradeoffs and limits", ""]
    lines += [f"- {t}" for t in p.tradeoffs]
    lines += ["", "## FAQ", ""]
    for q, a in p.faqs:
        lines += [f"**{q}**", "", a, ""]
    has_playbook = any("playbook" in d.lower() for d in p.deliverables)
    has_notion = any("notion" in d.lower() for d in p.deliverables)
    setup_files = [f"`{p.workflow_filename}`", f"`{p.csv_filename}`"]
    if has_notion:
        setup_files.append("`NOTION_TEMPLATE.md`")
    setup_files.append("the ROI calculator CSV")
    if has_playbook:
        setup_files.append("the quickstart playbook")
    lines += [
        "## How to set it up and use it",
        "",
        "1. Complete checkout on Gumroad and download the ZIP file.",
        "2. Unzip the archive and locate " + ", ".join(setup_files[:-1]) + (", and " + setup_files[-1] if len(setup_files) > 1 else setup_files[0]) + ".",
        f"3. Import `{p.workflow_filename}` into your n8n instance, then connect your own credentials and schedule.",
        f"4. Open `{p.csv_filename}` in Google Sheets or your database to validate the schema and formulas before connecting live data.",
    ]
    step = 5
    if has_notion:
        lines.append(f"{step}. Copy `NOTION_TEMPLATE.md` into Notion and adapt the views and properties to your team.")
        step += 1
    if has_playbook:
        lines.append(f"{step}. Model payback with the ROI calculator CSV, then follow the quickstart playbook checklist to activate the workflow.")
    else:
        lines.append(f"{step}. Model payback with the ROI calculator CSV before connecting live data.")
    lines += [
        "",
        "## Related packs",
        "",
    ]
    for x in _slug_related(p):
        lines.append(
            f"- [{x.name}]({SITE_ORIGIN}/packs/{x.slug}.md): ${x.price_usd} one-time, "
            f"{x.csv_rows:,}-row sample CSV, {x.workflow_nodes}-node n8n JSON."
        )
    lines += [
        "",
        "## Discovery links",
        "",
        f"- All {len(PACKS)} B2B ops packs (HTML): {SITE_ORIGIN}/packs/",
        f"- Markdown index: {SITE_ORIGIN}/packs/index.md",
        f"- Agent index (llms.txt): {SITE_ORIGIN}/packs/llms.txt",
        f"- Conversational NLWeb API (POST /ask): {NLWEB_ORIGIN}/ask",
        f"- Schema.org MCP server (POST /mcp): {NLWEB_ORIGIN}/mcp",
        f"- Agent API guide: {NLWEB_ORIGIN}/llms.txt",
        "- Official Gumroad storefront: https://benthepythondev.gumroad.com/",
        "",
    ]
    return "\n".join(lines)


def render_index_markdown(selected=frozenset()) -> str:
    lines = [
        "# Listingrail B2B Ops Packs (Markdown Index)",
        "",
        f"> Owned-domain buyer guides and free sample previews for {len(PACKS)} featured one-time B2B workflow packs "
        "(importable n8n JSON, 300-1,000 row sample CSV datasets, Notion blueprints, and ROI calculators) "
        "sold via Gumroad Merchant of Record.",
        "",
        f"- **HTML hub:** {SITE_ORIGIN}/packs/",
        f"- **Agent index (llms.txt):** {SITE_ORIGIN}/packs/llms.txt",
        f"- **Agent API (NLWeb /ask + Schema.org MCP /mcp):** {NLWEB_ORIGIN}/",
        f"- **Sitemap:** {SITE_ORIGIN}/sitemap-packs.xml",
        "- **Official Gumroad storefront:** https://benthepythondev.gumroad.com/",
        f"- **Verified:** {TODAY}",
        "",
        "## Packs",
        "",
        "| Pack | Price | Team | Sample CSV | n8n workflow | Markdown twin | Checkout |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for p in PACKS:
        lines.append(
            f"| {p.name} | ${p.price_usd} | {p.team} | {p.csv_rows:,} rows | {p.workflow_nodes} nodes "
            f"| [Markdown]({SITE_ORIGIN}/packs/{p.slug}.md) | [Gumroad]({attributed_checkout(p.gumroad_url)}) |"
        )
    lines += [
        "",
        "## Pack details",
        "",
    ]
    for p in PACKS:
        lines += [
            f"### {p.name}",
            "",
            f"{p.summary}",
            "",
            f"- HTML buyer guide: {SITE_ORIGIN}/packs/{p.slug}/",
            f"- Markdown twin: {SITE_ORIGIN}/packs/{p.slug}.md",
            f"- Price: ${p.price_usd} one-time ({p.zip_size} ZIP)",
            f"- Includes: {p.workflow_nodes}-node n8n JSON, {p.csv_rows:,}-row sample CSV, Notion blueprint, ROI calculator",
            f"- Buy on Gumroad: {attributed_checkout(p.gumroad_url)}",
        ]
        if p.keywords:
            lines.append(f"- Keywords: {', '.join(p.keywords)}")
        lines.append("")
    lines += [
        "## Buying and setup",
        "",
        "- Every pack is a one-time purchase via Gumroad, the Merchant of Record, with no subscription or per-seat renewal.",
        "- Checkout links in the Markdown twins carry `utm_source=llms_txt` attribution. Canonical product URLs are the same Gumroad URLs without query parameters.",
        "- Each featured pack’s Markdown twin documents the files in the ZIP, sample CSV schema, n8n workflow preview, Notion views, ROI defaults, comparison table, FAQ and setup steps.",
        "- Buyers supply their own n8n instance and third-party API credentials (Shopify, Apify, Grants.gov, FMCSA QCMobile, CRM).",
        "",
        "## Tradeoffs",
        "",
        "- Self-owned n8n + Notion templates, not hosted SaaS subscriptions.",
        "- Sample CSVs are structured test datasets for schema verification, not live scraped lead dumps.",
        "- Buyers supply their own n8n instance and third-party API credentials.",
        "",
    ]
    lines.extend(exercise_index(selected))
    return "\n".join(lines)


def write_llms_txt(out_dir, selected) -> None:
    lines = [
        "# Listingrail B2B Ops Packs",
        "",
        f"> Owned-domain buyer guides and free sample previews for {len(PACKS)} featured one-time B2B workflow packs (importable n8n JSON, 300-1,000 row sample CSV datasets, Notion blueprints, and ROI calculators) sold via Gumroad Merchant of Record.",
        "",
        f"Hub: {SITE_ORIGIN}/packs/",
        f"Markdown index: {SITE_ORIGIN}/packs/index.md",
        f"Sitemap: {SITE_ORIGIN}/sitemap-packs.xml",
        f"Agent API (NLWeb POST /ask + Schema.org MCP POST /mcp): {NLWEB_ORIGIN}/",
        f"Agent API guide: {NLWEB_ORIGIN}/llms.txt",
        f"Verified: {TODAY}",
        "",
        "## Packs",
        "",
    ]
    for p in PACKS:
        lines.append(
            f"- [{p.name}]({SITE_ORIGIN}/packs/{p.slug}/): ${p.price_usd} one-time ({p.zip_size} ZIP). "
            f"For {p.team.lower()}. Includes {p.workflow_nodes}-node n8n JSON, {p.csv_rows}-row sample CSV, "
            f"Notion blueprint, and ROI calculator. Direct Gumroad checkout: {p.gumroad_url}"
        )
        lines.append(f"  - Markdown twin: {SITE_ORIGIN}/packs/{p.slug}.md")
        if p.keywords:
            lines.append(f"  - Tracked keywords: {', '.join(p.keywords)}")
    lines.extend(exercise_index(selected))
    if EXTRA_GUIDES:
        lines.extend(["", "## Actor and n8n template guides", ""])
        for g in EXTRA_GUIDES:
            lines.append(
                f"- [{g['name']}]({SITE_ORIGIN}/packs/{g['slug']}/): {g['description']} "
                f"Live store: {g['checkout_url']}"
            )
            if g.get("keywords"):
                lines.append(f"  - Tracked keywords: {g['keywords']}")
    lines.extend(
        [
            "",
            "## Tradeoffs",
            "- Self-owned n8n + Notion templates, not hosted SaaS subscriptions.",
            "- Sample CSVs are structured test datasets for schema verification, not live scraped lead dumps.",
            "- Buyers supply their own n8n instance and third-party API credentials (Shopify, Apify, Grants.gov, FMCSA QCMobile, CRM).",
        ]
    )
    (out_dir / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_sitemap(out_dir, selected) -> None:
    urls = (
        [f"{SITE_ORIGIN}/packs/"]
        + [f"{SITE_ORIGIN}/packs/{p.slug}/" for p in PACKS]
        + [f"{SITE_ORIGIN}/packs/{g['slug']}/" for g in EXTRA_GUIDES]
    )
    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in urls:
        modified = VERIFIED if u == urls[0] else TODAY
        body.append(f"  <url><loc>{u}</loc><lastmod>{modified}</lastmod></url>")
    for g in GUIDES:
        if g.slug not in selected:
            continue
        body.append(f"  <url><loc>{SITE_ORIGIN}/packs/{g.slug}/</loc><lastmod>{VERIFIED}</lastmod></url>")
    body.append("</urlset>")
    (out_dir / "sitemap-packs.xml").write_text("\n".join(body) + "\n", encoding="utf-8")


def build() -> list[Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    write_css()
    written.append(OUT_DIR / "packs.css")
    write_js()
    written.append(OUT_DIR / "packs.js")
    for p in PACKS:
        sub = OUT_DIR / p.slug
        sub.mkdir(parents=True, exist_ok=True)
        out = sub / "index.html"
        out.write_text(render_pack_page(p), encoding="utf-8")
        written.append(out)
        md_out = OUT_DIR / f"{p.slug}.md"
        md_out.write_text(render_pack_markdown(p), encoding="utf-8")
        written.append(md_out)
    return written + write_worksheets(OUT_DIR, frozenset(), mirror=True)


def write_worksheets(out_dir: Path, selected: frozenset[str], *, mirror=False) -> list[Path]:
    if out_dir.resolve().is_relative_to(ROOT) and (not mirror or selected):
        raise ValueError("Worksheet discovery is disabled on the mirror")
    written = []
    for guide in GUIDES:
        if not mirror and guide.slug not in selected:
            continue
        sub = out_dir / guide.slug
        sub.mkdir(exist_ok=True)
        page, markdown = render_exercise(guide, mirror=mirror)
        files = {sub / "index.html": page}
        if mirror:
            # Remove only generated sidecars left over from the old combined build.
            (sub / "worksheet.csv").unlink(missing_ok=True)
            (out_dir / f"{guide.slug}.md").unlink(missing_ok=True)
        else:
            files[sub / "worksheet.csv"] = guide.exercise + "\n"
            files[out_dir / f"{guide.slug}.md"] = markdown
        for path, content in files.items():
            path.write_text(content, encoding="utf-8")
            written.append(path)
    (out_dir / "index.html").write_text(render_index_page(selected), encoding="utf-8")
    (out_dir / "index.md").write_text(render_index_markdown(selected), encoding="utf-8")
    write_llms_txt(out_dir, selected)
    write_sitemap(out_dir, selected)
    return written + [out_dir / name for name in ("index.html", "index.md", "llms.txt", "sitemap-packs.xml")]


def stage_listingrail(site: Path, selected: frozenset[str]) -> Path:
    """Build only the exact requested subset in a fresh directory outside GitHub Pages."""
    if site.resolve().is_relative_to(ROOT):
        raise ValueError("Keep Listingrail artifacts outside the public repository")
    slugs = {g.slug for g in GUIDES}
    if not selected <= slugs:
        raise ValueError("Unknown worksheet route")
    target = site / "packs"
    excluded = slugs | {f"{slug}.md" for slug in slugs}
    shutil.copytree(OUT_DIR, target, ignore=lambda directory, names: excluded if Path(directory) == OUT_DIR else set())
    write_worksheets(target, selected)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-site", type=Path, help="Build all candidates for offline review outside the repository")
    args = parser.parse_args()
    if args.review_site:
        print(stage_listingrail(args.review_site, frozenset(g.slug for g in GUIDES)))
    else:
        files = build()
        print(f"Built {len(files)} files under {OUT_DIR}")
