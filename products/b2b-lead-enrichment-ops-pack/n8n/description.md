# Review B2B account enrichment coverage changes in CSV snapshots

## Who it is for

B2B RevOps, sales-ops and data operations teams that track recurring complete-account counts across CRM or enrichment exports (where a complete row has both a domain and an industry) and want a repeatable review list of material coverage shifts without fragile spreadsheet macros or paid enrichment API keys.

## How it works

Paste exported snapshots into **Coverage settings** and run the workflow. A Code node parses and validates each CSV row: required columns, positive `complete_accounts` counts, consistent `unit` values and ISO 8601 timestamps with time zone. A second Code node groups rows by `id` and `unit`, sorts each cohort chronologically and compares consecutive readings. Shifts meeting or exceeding `minimumPercent` (default 10) are emitted with `previous`, `current`, `change_percent` and `direction`. Optional controls: `cohortKeyword` filters `entity_name` or `id`; `changeFilter` keeps only `increase` or `decrease`; `minCompleteAccounts` enforces a current-count floor; and `maxAbsChangePercent` drops outlier spikes. Conflicting readings at the same timestamp stop the run instead of guessing. The built-in synthetic sample returns three flags (+20%, -25% and +150%) and ignores flat or sub-threshold moves.

## Setup

No credentials or external services are required. Open **Coverage settings**, paste your CSV into `csvText` with the header `id,entity_name,complete_accounts,unit,captured_at` (`entity_name` is optional), and adjust `minimumPercent` (default 10), `maxAbsChangePercent` (default 0, off), `minCompleteAccounts` (default 0, off), `changeFilter` (default any) and `cohortKeyword` (default empty). Click **Test workflow** and inspect the flagged items.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). Counts must be positive and measured in the same unit for the same account cohort; a single reading has no comparison. This workflow does not call enrichment APIs, scrape websites or write to Google Sheets; it reviews exported CSV snapshots only. To connect live storage or alerts, replace **Coverage settings** with a file or spreadsheet node and attach your destination after **Flag coverage changes**.
