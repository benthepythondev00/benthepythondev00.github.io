# Listing research: Flag material tech-stack metric changes in CSV snapshots (n8n.io workflow library)

Date: 2026-12-17
Store: n8n.io workflow library
Source product: Tech Stack Detector Ops Pack ($99 one-time on Gumroad, `factory_bundles:tech-stack-detector-ops-pack`)

## Search terms

Counts read from `GET https://api.n8n.io/api/templates/search?search=<term>&limit=20` on 2026-12-17; our staged template is not listed yet, so every rank before is not found.

- tech stack: rank before: not found of 7
- technology stack: rank before: not found of 3
- tech stack change: rank before: not found of 1
- tech stack detector: rank before: not found of 5
- tech stack monitor: rank before: not found of 1
- website tech stack: rank before: not found of 2

## Rivals

Opened the live pages on 2026-12-17 (all HTTP 200).

- [Detect e-commerce platforms & technology stacks with Google Sheets](https://n8n.io/workflows/7991-detect-e-commerce-platforms-and-technology-stacks-with-google-sheets/): "A production-ready n8n workflow that automatically analyzes websites to detect e-commerce platforms, frameworks, payment gateways, and technology stacks."; free ($0); leads with scraping 50+ platforms from live sites with HTTP Request nodes ("Rate Limiting: Respectful 2-second delays between requests") and writing structured results to Google Sheets; 605 views.
- [Track technology stacks & find decision makers with BuiltWith to Google Sheets](https://n8n.io/workflows/4784-track-technology-stacks-and-find-decision-makers-with-builtwith-to-google-sheets/): "Automated system to track and analyze technology stacks used by target companies, helping identify decision-makers and technology trends."; free ($0); leads with BuiltWith tracking and decision-maker enrichment; "🔧 What You Need BuiltWith API key n8n instance CRM integration (optional) Email/Slack for alerts"; 392 views.
- [Automated weekly tech stack reports with BuiltWith, GPT-4o & Gmail](https://n8n.io/workflows/4788-automated-weekly-tech-stack-reports-with-builtwith-gpt-4o-and-gmail/): "Automated weekly report that summarizes technology stack changes, trends, and insights from your tracked companies."; free ($0); leads with weekly AI-generated digests; "🔧 What You Need BuiltWith API access n8n instance Email service (for delivery) Google Sheets (for data storage)"; 361 views.
- [Export & organize technology stack data from BuiltWith to Google Sheets](https://n8n.io/workflows/4785-export-and-organize-technology-stack-data-from-builtwith-to-google-sheets/): "Automated pipeline that exports technology stack data from BuiltWith to Google Sheets for analysis, reporting, and team collaboration."; free ($0); leads with scheduled BuiltWith export; requires "BuiltWith API access"; 229 views.
- [Monitor weekly website tech stack changes with Apify and data tables](https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/): "Get a weekly Slack or e-mail digest when a watched website adopts, drops or switches a technology (e-commerce platform, analytics, CDN)."; free ($0); leads with scheduled live scans through Apify's Tech Stack Detector; requires "n8n with data tables and the Apify node (@apify/n8n-nodes-apify), plus an Apify account and API token", "not tested on n8n Cloud"; 0 views.
- [Detect website tech stacks with Apify and qualify sales prospects using OpenAI](https://n8n.io/workflows/20909-detect-website-tech-stacks-with-apify-and-qualify-sales-prospects-using-openai/): "Fingerprints the technologies behind each website you list through Apify (CMS, e-commerce platform, analytics, CDN, frameworks) and scores each site for fit with your offer."; free ($0); leads with live detection plus OpenAI lead scoring; requires Apify, OpenAI, Google Sheets and Slack; 0 views.

## Applied

- Title: `Flag material tech-stack metric changes in CSV snapshots` (57 characters).
- Headline: `B2B SaaS ops, sales-ops and competitive-intelligence teams that already export recurring technology-stack observations such as usage counts, installed-site counts, adoption totals or scores from a detector or internal tracker, and want a repeatable list of material changes without a spreadsheet macro or a paid API account.`
- Description: 319-word structured markdown with Who it is for, How it works, Setup and Requirements and limits. Setup states zero credentials, the five-column CSV header, `minimumPercent` default 10, `maxAbsChangePercent` default 0, `minMetricValue` default 0, `changeFilter` default any and `technologyKeyword` default empty. How it works names the exact default outputs +10%, -25.45% and +200%, the `technologyKeyword` (Shopify match), `changeFilter`, `maxAbsChangePercent` and `minMetricValue` filters, and duplicate-timestamp conflict handling. No external links or checkout promotion appear in the workflow, sticky notes or description (n8n Self-Serve Terms forbid advertising or promotion for another company or site in published templates).
- Why: the three highest-viewed rivals all require BuiltWith API access (4784, 4788, 4785), live site scraping and Google Sheets (7991), or a paid LLM/email stack (4788), while the direct change monitor (23357) needs the Apify community node, an Apify token, data tables and Slack/SMTP and scans live websites. Our free template runs on built-in nodes with no credentials, validates every row, separates series by `id` + `currency`, orders by timestamp, flags material movements and adds tech-stack review filters (`technologyKeyword`, `changeFilter`, `maxAbsChangePercent`, `minMetricValue`) none of the rivals offer. It is a free entry point to the $99 Tech Stack Detector Ops Pack, whose tested workflow, 600-row synthetic CSV and calculator it mirrors.

## Feature baseline

Read on the rivals' live pages on 2026-12-17.

- Importable n8n workflow JSON: baseline (6 of 6 rivals); ours: yes, staged `products/tech-stack-detector-ops-pack/n8n/workflow.json`, validated by `tests/test_tech_stack_detector_n8n_crosslist.py`.
- Runs on built-in nodes without credentials or external API keys: differentiator (0 of 6 rivals; 7991 needs Google Sheets and live HTTP runs, 4784/4788/4785 need BuiltWith API keys and Google Sheets, 23357 needs the Apify community node + Apify token + data tables + Slack/SMTP, 20909 needs Apify + OpenAI + Google Sheets + Slack); ours: yes, tested with no credential fields and no URLs.
- Live website tech detection or scraping: baseline (6 of 6 rivals: 7991 scrapes HTML, 4784/4785/4788 query BuiltWith, 23357/20909 run Apify actors); ours: missing deliberately (offline CSV snapshots only, no scraping, no DNS, no paid API keys).
- Scheduled trigger: baseline (4 of 6 rivals ship a schedule: 4785, 4788, 23357, 20909; 4784 and 7991 also describe scheduled/automated operation); ours: missing (Manual Trigger only so the imported JSON runs with no setup).
- CSV row validation (required columns, positive values, currency format, ISO timestamps): differentiator (0 of 6 rivals); ours: yes, tested for missing columns, bad values, bad currency, bad timestamps and unclosed quotes.
- Percentage metric change per tech-stack series by `id` + `currency` across repeated timestamps: differentiator (0 of 6 rivals; 23357 diffs technology name sets from live scans, the others export or summarize vendor data); ours: yes, tested on the default sample and the exact pack's 600-row fixture (400 flags).
- Technology keyword filter (`technologyKeyword` on `entity_name` or `id`): differentiator (0 of 6 rivals); ours: yes, tested by `test_technology_keyword_direction_spike_and_floor_filters` (`shopify` keeps 2 of 3 flags).
- Direction, outlier cap and value floor filters (`changeFilter`, `maxAbsChangePercent`, `minMetricValue`): differentiator (0 of 6 rivals); ours: yes, tested by `test_technology_keyword_direction_spike_and_floor_filters`.
- Conflict stop for differing values at the same timestamp: differentiator (0 of 6 rivals); ours: yes, tested error path.
- External storage or notification step (Sheets, Gmail, Slack, email): baseline (6 of 6 rivals); ours: missing (returns output items; Setup explains how to attach a destination or replace **Change settings**).
- Paid-pack extras (600-row synthetic dataset, ROI calculator, Notion outline, playbook): differentiator (0 of 6 n8n rivals ship these); ours: yes in the source $99 pack, not in the free n8n template.

## AI search (GEO/AEO)

- What does this n8n workflow do?: answered by the title and the first paragraph of `description.md`: parses tech-stack observation CSV snapshots, validates rows and flags material metric changes at or above a percentage threshold.
- Does the template need API keys, a Google account or a scraping service?: answered by Setup and the overview sticky note: no credentials or external services are needed.
- What CSV columns and settings does it expect?: answered by Setup: header `id,entity_name,metric_value,currency,captured_at` with optional `entity_name`, `minimumPercent` default 10, `maxAbsChangePercent` default 0, `minMetricValue` default 0, `changeFilter` default any and `technologyKeyword` default empty.
- How can I show only Shopify-related changes within a percentage range?: answered by How it works: set `technologyKeyword` to `shopify` to match `entity_name` or `id`, and set `maxAbsChangePercent` above zero to drop outlier spikes.
- What happens with duplicate timestamps or invalid rows?: answered by How it works and Requirements and limits: conflicting values at the same timestamp stop the run; a single observation has no comparison.
- How much does it cost?: answered by the n8n offering (free template at $0, listing.json `priceUsd: 0`); the optional $99 Tech Stack Detector Ops Pack on Gumroad is separate and is not promoted inside the n8n template.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
