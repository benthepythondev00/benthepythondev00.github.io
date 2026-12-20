# Zumper Rental Ops Pack: n8n rent revision review, 600 observations & setup guide (en)

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** 99 USD (one-time)
- **Localized landing copy:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/en.txt
- **Free MIT starter CLI:** https://github.com/benthepythondev00/zumper-rental-ops-pack-starter
- **Meta title:** Zumper Rental Ops Pack (n8n rent revision review + 600-row CSV) | 99 USD
- **Meta description:** Manual n8n change-review kit: inactive workflow, 600 synthetic monthly rent observations, two expected flags, review worksheet, time budget calculator and setup guide. 99 USD one-time.

## Subtitle

Manual n8n change-review kit for monthly rent observations (600 synthetic rows, 10% flags), 99 USD one-time

## Store description

Manual operations kit for property managers and leasing teams that compare recurring monthly rent observations by ID and unit, flag changes of 10% or more in n8n, and review them in spreadsheets or Notion.

### Included in the 99 USD ZIP

- Inactive n8n workflow that compares consecutive monthly rent readings by ID and unit and flags changes of 10% or more in either direction
- observations.csv with 600 synthetic monthly rent observations and expected.csv with two example flags (+20% and -25%)
- Review worksheet (review_queue.csv) for triage in spreadsheets or Notion
- Time budget calculator (time_budget.csv) with a working formula for saved hours and monthly net savings
- Setup guide (START_HERE.md) for import, field mapping and limits; the original archive stays in the ZIP for reference
- Original archive stays available for reference; its workflow has empty settings and you use the new guide and workflow instead

### Limits and scope

No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Use your own authorized monthly rent export or the 600 synthetic observations. This kit reviews rent revision rows and does not fetch listings from Zumper, call a data API or read a database. The original archive stays in the ZIP for reference and its workflow has empty settings; use the new guide and workflow. Independent kit, not affiliated with or endorsed by Zumper. Created with AI assistance.

## Call to action

[Get the Zumper Rental Ops Pack for 99 USD one-time](https://benthepythondev.gumroad.com/l/qulzg?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

## Search tags

zumper n8n, rent revision, monthly rent, n8n workflow, n8n template, rent change review, 600 observations, csv dataset, notion worksheet, time budget csv, 10 percent flags, manual kit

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
