# Legal intake backlog review for n8n (manual kit)

> Manual n8n change review for legal intake backlog: 400 synthetic observations, 10% flags, expected CSV, review worksheet and guide. $129.

- **Meta title:** Legal intake backlog review for n8n (manual kit) | $129
- **Meta description:** Manual n8n change review for legal intake backlog: 400 synthetic observations, 10% flags, expected CSV, review worksheet and guide. $129.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/ko.md)
- **Price:** $129 USD one-time
- **Product URL:** https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/en.txt
- **Free MIT starter repo:** https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

A manual n8n change-review kit for legal intake backlog. Includes 400 synthetic observations, four built-in observations that run without credentials, an expected CSV, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide for $129 one-time.

No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance.

## What the kit checks

The workflow compares consecutive pending review counts by ID and unit and flags changes of 10% or more in either direction. Each row needs a stable id, a descriptive entity_name, a positive pending_reviews count, a consistent unit such as cases, and a captured_at timestamp with time zone. The 400 synthetic observations show the rule in use before you connect your own data.

Intake team 1 starts at 60 cases, rises to 72 (+20%), stays flat at 72, then falls to 54 (-25%). The flat reading produces no alert. Compare consecutive readings in order and check the two flags against the expected CSV.

## What is in the download

- Inactive n8n workflow (review_workflow.json) with four built-in observations that run without credentials
- 400 synthetic observations for comparing consecutive pending_reviews counts by ID and unit (200 expected flags)
- Expected CSV with the two flags to check your run
- Review worksheet (review_queue.csv) for spreadsheets or Notion
- Time budget calculator (time_budget.csv, net_usd formula =B2*B3/60*B4-B5)
- Setup guide and START-HERE archive; the original archive stays in the download for reference

## Run the four built-in observations

### Open the START-HERE ZIP first

Use the new START_HERE.md guide and review_workflow.json. The original archive remains available for reference, its schedule stays disabled and its workflow has empty settings.

### Import the inactive workflow into n8n

Import review_workflow.json into your n8n workspace. It contains Run example, Sample observations and Flag material changes.

### Run the four built-in observations without credentials

Run the workflow manually. The four built-in observations produce two flags to compare with expected.csv. The threshold is inclusive and can be changed with minimumPercent in Flag material changes.

### Connect your own aggregate CSV export

For your own data, replace Sample observations with a CSV reader returning one item per row. Keep id stable across revisions, unit consistent (cases), pending_reviews positive and numeric, and captured_at an ISO timestamp with time zone. Convert amounts to the same unit first. Use anonymous totals only and exclude client or patient identifiers.

## Intake team 1 example

The sample series shows the 10% rule on one intake queue: 60 pending cases, then 72 (+20%), a flat reading at 72, then 54 (-25%). Changes of 10% or more in either direction are flagged, and the flat reading produces no alert.

| Stage | Pending reviews | Change |
| --- | --- | --- |
| Start | 60 | Baseline |
| Rise | 72 | +20% |
| Flat | 72 | 0% |
| Fall | 54 | -25% |

Use anonymous totals only, check staffing and queue age before reallocating reviews, and compare periods with similar intake volume. The threshold is inclusive and can be changed with minimumPercent in Flag material changes.

## Limits and scope

For your own data you must connect a CSV reader and map your fields. No live feed, third-party downloader, scheduled sync or spreadsheet write is included. A single observation has no comparison, and conflicting readings at one time stop the run. The original archive remains available for reference and its workflow has empty settings; use the new guide and workflow instead. Use anonymous aggregate totals only and exclude client or patient identifiers. Created with AI assistance.

## Free MIT starter CLI

The public starter repository ships intakeops.py, a free Python 3.9+ standard library CLI and local read-only JSON API that validates legal intake backlog observations from CSV or JSON, compares consecutive readings by id and unit, flags changes at or above 10 percent in either direction, routes incomplete matter intake submissions to Duplicate, Form, Assign or Review, and resolves a raw-grid time budget workbook. It needs no account, API key or network call: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## AEO / buyer FAQ

### What is included in the $129 kit?

The kit includes 400 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. Open the START-HERE ZIP first; the original archive stays in the download for reference.

### Which changes does the workflow flag?

It compares consecutive pending_reviews counts by ID and unit and flags changes of 10% or more in either direction. Intake team 1 rises from 60 to 72 cases (+20%), stays flat at 72, then falls to 54 (-25%). The flat reading produces no alert.

### What does each observation row need?

Each row needs a stable id, a descriptive entity_name, a positive pending_reviews count, a consistent unit such as cases, and a captured_at ISO timestamp with time zone. Convert amounts to the same unit first. A single observation has no comparison, and conflicting readings at one time stop the run.

### Does the kit scrape data, sync schedules or write to Google Sheets?

No. No live feed, third-party downloads, scheduling or spreadsheet writes are configured. Connect a CSV reader and map your fields. The original archive remains for reference and its schedule is disabled with empty workflow settings. Use anonymous totals only.

### How do I test the workflow with the synthetic observations?

Open the START-HERE ZIP first, import review_workflow.json into n8n and run the workflow manually without credentials. The four built-in observations produce two flags to compare with expected.csv. For a larger test, replace Sample observations with a CSV reader over observations.csv; all 400 observations are synthetic and 200 flags are expected. The optional time budget CSV formula =B2*B3/60*B4-B5 returns $250 for 120 reviews, 5 minutes saved each, $30/hour and $50 in costs.

### Is there a free version?

Yes. The public starter repository ships intakeops.py, a free MIT Python 3.9+ CLI and local read-only JSON API for validating legal intake backlog observations from CSV or JSON and flagging 10% changes, with no account, API key or network call: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack

## Get the kit

[Get the $129 legal intake backlog review kit](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

- Search tags: legal intake, law firm intake, n8n workflow, legal ops, csv dataset, backlog review, legal operations, data review, n8n template, automation kit, data template, b2b ops pack
- LLM reference: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/jsonld/en.json
