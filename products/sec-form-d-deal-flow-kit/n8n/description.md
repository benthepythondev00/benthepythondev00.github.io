# Flag material amount-sold changes in SEC Form D CSV snapshots

## Who it is for

Venture capital analysts, private-market researchers and B2B outbound teams that export recurring SEC Form D and Form D/A amendment observations and want a repeatable queue of material `amount_sold` movements without paid data-enrichment keys or fragile spreadsheet formulas.

## How it works

Paste offering observations into **Amendment settings** and run the workflow. A Code node parses the CSV, validates required columns, positive `amount_sold` numbers, three-letter currency units and ISO 8601 timestamps, and outputs one item per row. A second Code node groups rows by `id` and `unit`, sorts each offering chronologically by `captured_at`, and compares consecutive readings. Rows whose relative percentage move meets or exceeds `minimumPercent` (default 10) are emitted with `previous`, `amount_sold`, `change_percent` and `direction`. Set `directionFilter` to `increases` or `decreases` to focus on follow-on closes or downward revisions, and set `minAmountSold` above zero to filter out small offerings. Flat readings and single observations emit no alert; conflicting values at the same timestamp stop the run. The built-in synthetic sample returns two flags: +20% (750,000 to 900,000 USD) and -25% (900,000 to 675,000 USD).

## Setup

No credentials or external services are required. Open **Amendment settings**, paste your CSV into `csvText` using the header `id,entity_name,amount_sold,unit,captured_at` (`entity_name` is optional), and configure `minimumPercent` (default 10), `directionFilter` (default `both`) and `minAmountSold` (default 0, floor off). Click **Test workflow** and inspect the flagged items. Match amendments to the original offering ID and track `amount_sold` separately from total offering amount.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). All `amount_sold` values must be positive and in consistent units; a single observation has no prior baseline; the workflow does not poll SEC EDGAR, scrape filings or write to a spreadsheet. To automate ingestion or alerts, replace **Amendment settings** with a file, Google Sheets or HTTP Request node emitting the same fields and connect Slack, email or a CRM after **Flag material changes**.
