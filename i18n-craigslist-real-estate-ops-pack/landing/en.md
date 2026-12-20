# Craigslist Real Estate Ops Pack: n8n rental listing review, 600 observations & setup guide | 99 USD

> Manual n8n change-review kit: inactive workflow, 600 synthetic Craigslist rental listing rent observations, two expected flags, review worksheet, time budget calculator and setup guide. 99 USD one-time.

- **Meta title:** Craigslist Real Estate Ops Pack (n8n rent review + 600-row CSV) | 99 USD
- **Meta description:** Manual n8n change-review kit: inactive workflow, 600 synthetic Craigslist rental listing rent observations, two expected flags, review worksheet, time budget calculator and setup guide. 99 USD one-time.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/ko.md)
- **Price:** 99 USD (one-time)
- **Product URL:** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing draft:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/en.txt

A manual kit for rental operators, property managers and real estate analysts: import the inactive n8n workflow, compare consecutive monthly rent readings by listing ID and unit, flag changes of 10% or more, and triage them in spreadsheets or Notion. The 600-row sample is synthetic. Bring your own authorized export for real reviews.

**99 USD one-time on Gumroad. The built-in four observations run without credentials or a live Craigslist connection. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.**

## What the kit does

This manual kit reviews exported Craigslist rental listing monthly rent figures. The inactive n8n workflow compares consecutive readings by listing ID and unit and flags changes of 10% or more in either direction. The ZIP includes a 600-row synthetic sample, two expected flags, a review worksheet, a time budget calculator and a setup guide. You connect your own CSV reader and map your fields for real exports.

### Files in the START-HERE ZIP

- Inactive n8n workflow that compares consecutive Craigslist rental listing monthly rent readings by listing ID and unit and flags changes of 10% or more in either direction
- CSV with 600 synthetic rental listing rent observations and an expected CSV with two example flags (+20% and -25%)
- Review worksheet for triage in spreadsheets or Notion
- Time budget calculator with a working formula for saved hours and monthly net savings
- Setup guide for import, field mapping and limits; the original archive stays in the ZIP for reference
- Original archive stays available for reference; its workflow has empty settings and you use the new guide and workflow instead

## Worked example: Maple duplex 1

Maple duplex 1 starts at 1,600 USD, rises to 1,920 (+20%), stays flat, then falls to 1,440 (-25%). The four built-in observations produce those two flags, and the expected CSV lists the same two flags for comparison.

Use the included CSV files with the 600-row synthetic sample to confirm the import and field mapping. For real work, use your own listing exports, match the same unit and lease term, separate utilities and introductory concessions, and compare equal time windows.

## Set up the workflow

### Open the START-HERE ZIP and import the workflow

Open the START-HERE ZIP and read the setup guide first. Import the inactive workflow into n8n and run it manually. The four built-in observations run without credentials, a live Craigslist connection or a network call.

### Compare the two built-in flags

Run the workflow and compare the two output items with the expected CSV: +20% and -25% for Maple duplex 1. The flat reading produces no alert, and the threshold is inclusive at 10% in either direction.

### Test all 600 synthetic observations

Replace the built-in sample with a CSV reader that returns one item per row from the 600 synthetic observations. All 600 observations are synthetic; use them to confirm the import and field mapping before your own data.

### Map your own rent export

Connect a CSV reader and map your own exported fields: keep each listing ID stable across revisions, use one unit per listing, positive numeric rent values and an ISO timestamp with time zone. Match the same unit and lease term, separate utilities and introductory concessions, and compare equal time windows. A single observation has no comparison, and conflicting readings at one time stop the run.

### Triage with the worksheet and time budget

Use the review worksheet in spreadsheets or Notion, group by status and filter for unreviewed changes. Record the source revision, reviewer and decision before acting. Import the time budget calculator with formulas enabled and replace its inputs with measured numbers for saved hours and monthly net savings. The workflow writes no spreadsheets.

## Limits and scope

- No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- The kit reviews exported Craigslist rental listing monthly rent figures. It does not scrape Craigslist, bypass access controls or contact landlords or tenants.
- The built-in four observations run without credentials. For your own data, connect a CSV reader and map your fields.
- The original archive stays in the ZIP for reference and its workflow has empty settings. Use the new guide and workflow instead.
- Independent kit, not affiliated with or endorsed by Craigslist. Created with AI assistance.

## Buyer questions and answers (en)

### Does the pack scrape live Craigslist data or fetch listings?

No. It is a manual n8n change-review kit for your own exported Craigslist rental listing monthly rent figures. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. The built-in four observations run without credentials, and the 600-row sample is synthetic.

### What is inside the 99 USD kit?

The START-HERE ZIP contains an inactive n8n workflow, 600 synthetic rental listing rent observations, an expected CSV with two example flags (+20% and -25%), a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. The original archive stays available for reference with empty workflow settings.

### How does the workflow flag rent changes?

It compares consecutive readings by listing ID and unit and flags changes of 10% or more in either direction. In the built-in example, Maple duplex 1 starts at 1,600 USD, rises to 1,920 (+20%), stays flat, then falls to 1,440 (-25%). The flat reading produces no alert, and a single observation has no comparison. Conflicting readings at one time stop the run. The 10% limit is inclusive in either direction; adjust the threshold for your own series.

### Can I use my own Craigslist rental listing export?

Yes. Connect a CSV reader and map your own exported fields. Keep each listing ID stable across revisions, use one unit per listing, positive numeric rent values and ISO timestamps with a time zone. Match the same unit and lease term, separate utilities and introductory concessions, and compare equal time windows. Use the 600 synthetic observations to confirm the import and field mapping before your own data.

### How much does the pack cost and where do I buy it?

The pack costs 99 USD one-time in USD on Gumroad. Gumroad handles checkout and digital delivery as merchant of record. After purchase, open the START-HERE ZIP first, then import the inactive workflow into n8n and run it manually without credentials.

## Get the kit

One-time 99 USD on Gumroad for the START-HERE ZIP: inactive n8n workflow, 600 synthetic observations, expected flags, review worksheet, time budget calculator and setup guide. Gumroad handles checkout and digital delivery as merchant of record.

- **Buy on Gumroad (99 USD one-time):** https://benthepythondev.gumroad.com/l/vsdwj?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Search tags:** craigslist rental, monthly rent review, n8n workflow, n8n template, real estate ops, change review, 600 observations, csv dataset, notion worksheet, time budget csv, rent change alerts, manual kit
- **LLM reference:** https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/en.json

Prices and pack facts checked on 2026-12-20 against the live Gumroad listing https://benthepythondev.gumroad.com/l/vsdwj. Localized copy for de, es, fr, pt-BR, ja and ko is generated from i18n-craigslist-real-estate-ops-pack/locales.json and i18n-craigslist-real-estate-ops-pack/store-listings.json by scripts/build_craigslist_real_estate_ops_i18n.py.
