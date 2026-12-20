# Clinic intake volume review for n8n (manual kit)

> Manual n8n change review for clinic intake volume: 400 synthetic observations, 10% change flags, expected CSV, review sheet and guide. $119.

- **Meta title:** Clinic intake volume review for n8n (manual kit) | $119
- **Meta description:** Manual n8n change review for clinic intake volume: 400 synthetic observations, 10% change flags, expected CSV, review sheet and guide. $119.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/ko.md)
- **Price:** $119 USD one-time
- **Product URL:** https://benthepythondev.gumroad.com/l/tmwpgw?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Starter repo:** https://github.com/benthepythondev00/healthcare-clinic-intake-ops-pack-starter
- **Store listing:** https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/llms/en.txt

A manual n8n change-review kit for clinic intake volume. Includes 400 synthetic observations, four built-in observations that run without credentials, an expected CSV, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide for $119 one-time.

No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance.

## What the kit checks

The workflow compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. A row needs a stable id, a descriptive entity_name, a positive completed_forms count, a consistent unit such as forms, and a captured_at timestamp with time zone. The 400 synthetic observations show the rule in use before you connect your own data.

Front desk queue 1 starts at 150 forms, rises to 180 (+20%), stays flat, then falls to 135 (-25%). The flat reading produces no alert. Compare consecutive readings in order and keep the two flags against the expected CSV.

## What is in the download

- Inactive n8n workflow with four built-in observations that run without credentials
- 400 synthetic observations for comparing consecutive readings by ID and unit (200 expected flags)
- Expected CSV with the two flags to check your run
- Review worksheet for spreadsheets or Notion
- Time budget calculator
- Setup guide and START-HERE archive; the original archive stays in the download for reference

## Run the four built-in observations

### Open the START-HERE ZIP first

Use the new setup guide and the new workflow. The original archive remains available for reference and its workflow has empty settings.

### Import the inactive workflow into n8n

Import review_workflow.json into your n8n workspace.

### Run the four built-in observations without credentials

The four built-in observations run without credentials. Compare the two flags with the expected CSV.

### Connect your own aggregate CSV export

For your own data, connect a CSV reader and map your fields. Keep id stable across revisions, unit consistent and captured_at as an ISO timestamp with time zone. Use aggregate counts only and exclude patient identifiers.

## Front desk queue 1 example

The sample series shows the 10% rule on one intake queue: 150 completed forms, then 180 (+20%), a flat reading at 180, then 135 (-25%). Changes of 10% or more in either direction are flagged, and the flat reading produces no alert.

| Stage | Completed forms | Change |
| --- | --- | --- |
| Start | 150 | Baseline |
| Rise | 180 | +20% |
| Flat | 180 | 0% |
| Fall | 135 | -25% |

Use aggregate counts only, exclude patient identifiers and compare days with similar staffing. The threshold is inclusive and can be changed with minimumPercent in Flag material changes.

## Limits and scope

For your own data you must connect a CSV reader and map your fields. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. A single observation has no comparison, and conflicting readings at one time stop the run. The original archive remains available for reference and its workflow has empty settings; use the new guide and workflow instead. Use aggregate counts only and exclude patient identifiers. Created with AI assistance.

## AEO / Buyer FAQ

### What is included in the $119 kit?

The kit includes 400 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. Open the START-HERE ZIP first; the original archive remains in the download for reference.

### Which changes does the workflow flag?

The workflow compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. In Front desk queue 1, completed forms rise from 150 to 180 (+20%), stay flat at 180 and then fall to 135 (-25%). The flat reading produces no alert.

### What does each observation row need?

Each row needs a stable id, a descriptive entity_name, a positive completed_forms count, a consistent unit such as forms, and a captured_at timestamp in ISO format with time zone. A single observation has no comparison, and conflicting readings at one time stop the run.

### Does the kit scrape data, sync schedules or write to Google Sheets?

No. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. For your own data you must connect a CSV reader and map your fields. The original archive remains for reference and its workflow has empty settings.

### How do I test the workflow with the synthetic observations?

Open the START-HERE ZIP first, import review_workflow.json into n8n and run manually without credentials. The four built-in observations produce two flags to compare with expected.csv. For the larger test, replace Sample observations with a CSV reader over observations.csv; all 400 observations are synthetic and 200 flags are expected.

## Get the kit

[Get the $119 clinic intake volume review kit](https://benthepythondev.gumroad.com/l/tmwpgw?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

- Search tags: clinic intake, patient intake, n8n workflow, healthcare ops, csv dataset, intake review, clinic operations, data review, n8n template, automation kit, data template, b2b ops pack
- LLM reference: https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/jsonld/en.json
