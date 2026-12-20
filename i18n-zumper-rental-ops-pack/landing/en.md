# Zumper Rental Ops Pack: n8n rent revision review, 600 observations & setup guide | 99 USD

> Manual n8n change-review kit: inactive workflow, 600 synthetic monthly rent observations, two expected flags, review worksheet, time budget calculator and setup guide. 99 USD one-time.

- **Meta title:** Zumper Rental Ops Pack (n8n rent revision review + 600-row CSV) | 99 USD
- **Meta description:** Manual n8n change-review kit: inactive workflow, 600 synthetic monthly rent observations, two expected flags, review worksheet, time budget calculator and setup guide. 99 USD one-time.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/ko.md)
- **Price:** 99 USD (one-time)
- **Product URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing draft:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/en.txt

A manual kit for property managers and leasing teams: import the inactive n8n workflow, compare consecutive monthly rent readings by ID and unit, flag changes of 10% or more, and triage them in spreadsheets or Notion. The 600-row sample is synthetic. Bring your own authorized export for real reviews.

**99 USD one-time on Gumroad. The built-in four observations run without credentials or a Zumper login. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.**

## What the kit does

This manual kit reviews exported monthly rent revisions. The inactive n8n workflow compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. The START-HERE ZIP includes a 600-row synthetic sample, two expected flags, a review worksheet, a time budget calculator and a setup guide. You connect your own CSV reader and map your fields for real exports.

### Files in the START-HERE ZIP

- Inactive n8n workflow that compares consecutive monthly rent readings by ID and unit and flags changes of 10% or more in either direction
- observations.csv with 600 synthetic monthly rent observations and expected.csv with two example flags (+20% and -25%)
- Review worksheet (review_queue.csv) for triage in spreadsheets or Notion
- Time budget calculator (time_budget.csv) with a working formula for saved hours and monthly net savings
- Setup guide (START_HERE.md) for import, field mapping and limits; the original archive stays in the ZIP for reference
- Original archive stays available for reference; its workflow has empty settings and you use the new guide and workflow instead

## Worked example: Harbor studio 1

Harbor studio 1 starts at 1,800 USD, rises to 2,160 (+20%), stays flat, then falls to 1,620 (-25%). The four built-in observations produce those two flags, and the expected CSV lists the same two flags for comparison.

Use the included CSV files with the 600-row synthetic sample to confirm the import and field mapping. For real work, use your own authorized export, compare the same unit and lease duration, and separate advertised rent from move-in concessions.

## Set up the workflow

### Open the START-HERE ZIP and import the workflow

Open the START-HERE ZIP and read START_HERE.md first. Import the inactive review_workflow.json into n8n and run it manually. The four built-in observations run without credentials, a Zumper login or a network call.

### Compare the two built-in flags

Run the workflow and compare the two output items with expected.csv: +20% and -25% for Harbor studio 1. The flat reading produces no alert, and the threshold is inclusive at 10% in either direction.

### Test all 600 synthetic observations

Replace the built-in sample with a CSV reader that returns one item per row from observations.csv. All 600 observations are synthetic, and the 10% rule flags 300 of them; use the file to confirm the import and field mapping before your own data.

### Map your own export

Connect a CSV reader and map your own authorized export to the same headers: keep id stable across revisions, entity_name descriptive, monthly_rent positive and numeric, unit consistent (USD) and captured_at an ISO timestamp with a time zone. Convert amounts to the same unit first. A single observation has no comparison, and conflicting readings at one time stop the run. Compare the same unit and lease duration, and separate advertised rent from move-in concessions.

### Triage with the worksheet and time budget

Use review_queue.csv in spreadsheets or Notion, group by status and filter for unreviewed changes. Record the source revision, reviewer and decision before acting. Import time_budget.csv with formulas enabled and replace B2 to B5 with measured numbers; for 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD in costs, the net is 250 USD. The workflow writes no spreadsheets.

## Limits and scope

- No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- The kit reviews your own authorized monthly rent exports. It does not fetch listings from Zumper or other portals, call a data API or read a database.
- The built-in four observations run without credentials. For your own data, connect a CSV reader and map your fields.
- The original archive stays in the ZIP for reference and its workflow has empty settings. Use the new guide and workflow instead.
- Independent kit, not affiliated with or endorsed by Zumper. Created with AI assistance.

## Buyer questions and answers (en)

### Does the pack scrape live Zumper listings or fetch rent data?

No. It is a manual n8n change-review kit for your own authorized monthly rent exports. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. The built-in four observations run without credentials, and the 600-row sample is synthetic.

### What is inside the 99 USD kit?

The START-HERE ZIP contains an inactive n8n workflow (review_workflow.json), 600 synthetic monthly rent observations (observations.csv), an expected CSV with two example flags (+20% and -25%), a review worksheet (review_queue.csv) for spreadsheets or Notion, a time budget calculator (time_budget.csv) and a setup guide (START_HERE.md). The original archive stays available for reference with empty workflow settings.

### How does the workflow flag rent changes?

It compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. In the built-in example, Harbor studio 1 starts at 1,800 USD, rises to 2,160 (+20%), stays flat, then falls to 1,620 (-25%). The flat reading produces no alert, and a single observation has no comparison. Conflicting readings at one time stop the run. Across the full observations.csv, 300 of the 600 synthetic readings produce flags. The 10% limit is inclusive in either direction; edit minimumPercent in Flag material changes to change it.

### Can I use my own monthly rent export?

Yes. Connect a CSV reader and map your own authorized export to the same headers: keep id stable across revisions, entity_name descriptive, monthly_rent positive and numeric, unit consistent (USD) and captured_at an ISO timestamp with a time zone. Convert amounts to the same unit first. Compare the same unit and lease duration, and separate advertised rent from move-in concessions. Use the 600 synthetic observations to confirm the import and field mapping before your own data.

### How much does the pack cost and where do I buy it?

The pack costs 99 USD one-time in USD on Gumroad. Gumroad handles checkout and digital delivery as merchant of record. After purchase, open the START-HERE ZIP first, then import review_workflow.json into n8n and run it manually without credentials.

## Get the kit

One-time 99 USD on Gumroad for the START-HERE ZIP: inactive n8n workflow, 600 synthetic observations, expected flags, review worksheet, time budget calculator and setup guide. Gumroad handles checkout and digital delivery as merchant of record.

- **Buy on Gumroad (99 USD one-time):** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Search tags:** zumper n8n, rent revision, monthly rent, n8n workflow, n8n template, rent change review, 600 observations, csv dataset, notion worksheet, time budget csv, 10 percent flags, manual kit
- **LLM reference:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/en.txt
- **Free MIT starter CLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- JSON-LD: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/en.json

Prices and pack facts checked on 2026-12-20 against the live Gumroad listing https://benthepythondev.gumroad.com/l/qulzg and the delivered START-HERE ZIP. Localized copy for de, es, fr, pt-BR, ja and ko is generated from i18n-zumper-rental-ops-pack/locales.json and i18n-zumper-rental-ops-pack/store-listings.json by scripts/build_zumper_rental_ops_i18n.py.
