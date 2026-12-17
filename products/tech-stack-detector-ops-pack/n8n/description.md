# Flag material tech-stack metric changes in CSV snapshots

## Who it is for

B2B SaaS ops, sales-ops and competitive-intelligence teams that export recurring technology-stack observations (usage counts, installed-site counts, adoption totals or scores) from a detector or internal tracker, and want a repeatable list of material changes without a spreadsheet macro or paid API account.

## How it works

Paste observations into **Change settings** and run the workflow. A Code node parses and validates each row: required columns, positive numeric values, three-letter currencies and ISO 8601 timestamps. A second Code node groups rows by `id` and `currency`, sorts each series by `captured_at` and compares each observation with the previous one. Rows whose percentage change meets or exceeds `minimumPercent` (default 10) are returned with `previous`, `current`, `change_percent` and `direction`. Optional filters: `technologyKeyword` keeps rows matching a word such as Shopify in `entity_name` or `id`; `changeFilter` keeps only `increase` or `decrease`; `maxAbsChangePercent` drops outlier spikes; and `minMetricValue` keeps only current values at or above a floor. Conflicting values at the same timestamp stop the run instead of being guessed. The default sample returns three changes: +10%, -25.45% and +200%.

## Setup

No credentials or external services are required. Open **Change settings**, paste your CSV into `csvText` with the header `id,entity_name,metric_value,currency,captured_at` (`entity_name` is optional), and adjust `minimumPercent` (default 10), `maxAbsChangePercent` (default 0, off), `minMetricValue` (default 0, off), `changeFilter` (default any) and `technologyKeyword` (default empty). Click **Test workflow** and inspect the output items.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). Values must be positive and comparable per series; one observation has no comparison. It does not scan websites, read DNS or call a detector API; it reviews exported CSV observations only. To add storage or alerts, replace **Change settings** with a Sheets, HTTP Request or file node emitting the same fields and connect a destination after **Flag material changes**.
