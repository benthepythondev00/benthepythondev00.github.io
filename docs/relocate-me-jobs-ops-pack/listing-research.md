# Listing research: Flag material changes in recurring CSV metric snapshots (n8n.io workflow library)

Date: 2026-12-16
Store: n8n.io workflow library
Source product: Relocate.me Jobs Ops Pack ($79 one-time on Gumroad, `factory_bundles:relocate-me-jobs-ops-pack`)

## Search terms

Counts read from `GET https://api.n8n.io/api/templates/search?search=<term>&limit=1` on 2026-12-16; our staged template is not listed yet, so every rank before is not found.

- job postings: rank before: not found of 17
- job changes: rank before: not found of 7
- remote jobs: rank before: not found of 6
- salary changes: rank before: not found of 1
- recruiting: rank before: not found of 3
- metric changes: rank before: not found of 9

## Rivals

- [Webpage change detection & alerts with Google Suite and hash tracking](https://n8n.io/workflows/3366-webpage-change-detection-and-alerts-with-google-suite-and-hash-tracking/): free ($0), 5,150 n8n.io views; leads with scheduled page hashing and Google Drive/Sheets/Gmail alerts; requires "Google Sheets, Drive and Gmail for storing and notifying about changes." and only detects changed page content, not numeric CSV movements.
- [AI recruiting pipeline: Job to candidate shortlist with Apollo & Airtable](https://n8n.io/workflows/8292-ai-recruiting-pipeline-job-to-candidate-shortlist-with-apollo-and-airtable/): free ($0), 1,882 views; leads with job description to Apollo candidate search, AI scoring and Airtable; requires "Airtable account + API access", Apollo, an LLM and LinkedIn enrichment.
- [Real-time extract of job, company, salary details via Bright Data MCP & OpenAI](https://n8n.io/workflows/4829-real-time-extract-of-job-company-salary-details-via-bright-data-mcp-and-openai/): free ($0), 935 views; leads with Bright Data MCP extraction and OpenAI salary parsing; notes "Community nodes can only be installed on self-hosted instances of n8n."
- [Scrape RSS job posts, deduplicate with Google Sheets, and send Telegram alerts](https://n8n.io/workflows/13464-scrape-rss-job-posts-deduplicate-with-google-sheets-and-send-telegram-alerts/): free ($0), 553 views; leads with RSS fetch, keyword filter, Google Sheet dedupe and Telegram alerts; requires "Google Sheets account with OAuth credentials" and a Telegram bot.
- [Compare planned and actual CSV ledgers and flag record variances](https://n8n.io/workflows/24937-compare-planned-and-actual-csv-ledgers-and-flag-record-variances/): free ($0), 0 views, updated 2026-12-16; closest direct CSV variance rival; compares planned against actual ledgers by month through a form and ZIP/CSV downloads, not repeated timestamped observations of one metric with a percentage threshold.

## Applied

- Title: `Flag material changes in recurring CSV metric snapshots` (55 characters).
- Headline: `Recruiting ops, finance and operations teams that review recurring CSV exports such as open roles, headcount, salary bands or prices and want a consistent list of material movements without a spreadsheet macro.`
- Description: 254-word structured markdown with Who it is for, How it works, Setup and Requirements and limits. Setup states zero credentials, the five-column CSV header and `minimumPercent` default 10. How it works names the exact default outputs +10% and -25.45% and duplicate-timestamp conflict handling. No external links or checkout promotion appear in the workflow, sticky notes or description (n8n Self-Serve Terms forbid advertising or promotion for another company or site in published templates).
- Why: the top rivals by views each depend on three to four external services or API keys, or only detect page/listing changes. Our free template runs on built-in nodes with no credentials, validates every row, separates series by `id` + `currency`, orders by timestamp and stops on conflicting observations. It is a free entry point for the $79 Relocate.me Jobs Ops Pack, whose tested workflow, 500-row synthetic CSV and calculator it mirrors.

## Feature baseline

- Importable n8n workflow JSON: baseline (5 of 5 rivals); ours: yes, staged `products/relocate-me-jobs-ops-pack/n8n/workflow.json`, validated by `tests/test_relocate_me_n8n_crosslist.py`.
- Runs on built-in nodes without credentials or external API keys: differentiator (0 of 5 rivals; all require Google, Airtable/Apollo, Bright Data/OpenAI, Google Sheets/Telegram or a form/download path); ours: yes, tested with no credential fields and no URLs.
- CSV row validation (required columns, positive values, currency format, ISO timestamps): differentiator (0 of 5 rivals); ours: yes, tested for missing columns, bad values, bad currency, bad timestamps and unclosed quotes.
- Percentage change per series by `id` + `currency` across repeated timestamps: differentiator (closest rival 24937 compares planned versus actual ledger rows, not time-series deltas); ours: yes, tested on the default sample and the exact pack's 500-row fixture (333 flags).
- Conflict stop for differing values at the same timestamp: differentiator (0 of 5 rivals); ours: yes, tested error path.
- Scheduled or form-driven recurring trigger: baseline (3366 scheduled, 13464 scheduled, 24937 form, 8292 form/6-hour schedule); ours: missing (Manual Trigger only so the imported JSON runs with no setup).
- External storage or notification step (Sheets, Drive, Airtable, Telegram, webhook, ZIP/CSV file): baseline (5 of 5 rivals ship an external destination or download); ours: missing (returns output items; Setup explains how to attach a destination or replace **Change settings**).
- Live job-board or webpage matching/AI scoring: 4 of 5 rivals (13464 RSS, 8292 Apollo matching, 4829 live extraction, 3366 page monitoring); ours: missing deliberately (CSV snapshots only, no scraping or AI key).
- Paid-pack extras (500-row dataset, ROI calculator, Notion outline, playbook): differentiator (0 of 5 n8n rivals ship these); ours: yes in the source $79 pack, not in the free n8n template.

## AI search (GEO/AEO)

- What does this n8n workflow do?: answered by the title and the first paragraph of `description.md`: parses CSV metric snapshots, validates rows and flags changes at or above a percentage threshold.
- Does the template need API keys or a Google account?: answered by Setup and the overview sticky note: no credentials or external services are needed.
- What CSV columns and threshold setting does it expect?: answered by Setup: header `id,entity_name,metric_value,currency,captured_at` with optional `entity_name`, and `minimumPercent` default 10.
- How is the percentage change calculated?: answered by How it works: groups by `id` and `currency`, sorts by `captured_at` and compares each observation with the previous one.
- What happens with duplicate timestamps or invalid rows?: answered by How it works and Requirements and limits: conflicting values at the same timestamp stop the run; a single observation has no comparison.
- How much does it cost?: answered by the n8n offering (free template at $0, listing.json `priceUsd: 0`); the optional $79 Relocate.me Jobs Ops Pack on Gumroad is separate and is not promoted inside the n8n template.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
