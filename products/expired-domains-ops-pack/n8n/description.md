# Flag material price changes in expired-domain CSV snapshots

## Who it is for

Expired-domain buyers, SEO agencies and domain portfolio teams that export recurring observations from expired-domain auctions, drop lists or watchlists and want a repeatable list of material price movements without a spreadsheet macro or a paid scraping account.

## How it works

Paste observations into the **Change settings** node and run the workflow. A Code node parses the CSV, validates required columns, positive numeric values, three-letter currency codes and ISO 8601 timestamps, and turns each row into one item. A second Code node groups rows by `id` and `currency`, sorts each series by `captured_at` and compares each observation with the previous one. Rows whose percentage change meets or exceeds `minimumPercent` (default 10) are returned with `previous`, `current`, `change_percent` and `direction`. Set `onlyPriceDrops` to true to keep only decreases and set `maxMetricValue` above zero to keep only new values within your budget cap. Conflicting values at the same timestamp stop the run instead of being guessed. The default sample returns two changes: +10% and -25.45%.

## Setup

No credentials or external services are required. Open **Change settings**, paste your CSV into `csvText` with the header `id,entity_name,metric_value,currency,captured_at` (`entity_name` is optional) and set `minimumPercent` (default 10), `onlyPriceDrops` (default false) and `maxMetricValue` (default 0, cap off). Click **Test workflow** and inspect the output items.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). Values must be positive; a single observation has no comparison; the workflow does not scrape expired-domain sites, fetch live prices or write to a database. To add storage or alerts, replace **Change settings** with a Sheets, HTTP Request or file node that emits the same fields and connect a destination after **Flag material changes**.
