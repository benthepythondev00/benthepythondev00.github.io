# Flag material changes in recurring CSV metric snapshots

## Who it is for

Recruiting ops, finance and operations teams that review recurring CSV exports such as open roles,
headcount, salary bands or prices and want a consistent list of material movements without a
spreadsheet macro.

## How it works

Paste observations into the **Change settings** node and run the workflow. A Code node parses the
CSV, validates required columns, positive numeric values, three-letter currency codes and ISO 8601
timestamps, and turns each row into one item. A second Code node groups rows by `id` and `currency`,
sorts each series by `captured_at` and compares each observation with the previous one. Rows whose
percentage change meets or exceeds `minimumPercent` are returned with `previous`, `current` and
`change_percent`. Conflicting values at the same timestamp stop the run instead of being guessed.
The default sample returns two changes: +10% and -25.45%.

## Setup

No credentials or external services are required. Open **Change settings**, paste your CSV into
`csvText` with the header `id,entity_name,metric_value,currency,captured_at` (`entity_name` is
optional) and set `minimumPercent` (default 10). Click **Test workflow** and inspect the output
items.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). Values must be positive; a single
observation has no comparison; the workflow does not scrape job boards, fetch live data or write to a
database. To add storage or alerts, replace **Change settings** with a Sheets, HTTP Request or file
node that emits the same fields and connect a destination after **Flag material changes**.
