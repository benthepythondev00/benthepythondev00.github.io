---
name: multi-portal-rental-comps-yield-kit
description: "Review a multi-portal rental comps and readings CSV with a zero-dependency Python CLI and local JSON API. Flags material rent changes, deduplicates syndicated listings, computes rent-per-square-foot ranges and target rents, and underwrites short-term rental yield. Use when asked to review rental comps, compare consecutive rent readings or check break-even occupancy from a CSV. Free MIT starter for the Multi-Portal Rental Comps & Yield Kit."
---

# Multi-Portal Rental Comps & Yield (free starter CLI)

`rental_comps_ops.py` is a Python 3.9+ standard-library CLI and local read-only HTTP API that turns multi-portal rental readings into a reviewed, deduplicated comps set with rent-per-square-foot ranges and short-term rental yield underwrites. No account, API key, portal login or network call.

- Free CLI docs: https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit/blob/main/README.md
- Source: https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit
- Bundled Postman Collection v2.1: `postman_collection.json` (optional workspace link, not yet verified for anonymous access: https://www.postman.com/benthepythondev0/multi-portal-rental-comps-yield-kit-starter/overview)
- Paid manual kit ($99 one-time: 650 synthetic observations, importable n8n change-review workflow, review worksheet, time budget calculator, setup guide): https://benthepythondev.gumroad.com/l/yphvuz?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-multi-portal-rental-comps-yield-kit

## When to use

Use this skill when the user has rental listing readings, comps or short-term rental underwriting inputs in a CSV and wants to validate the rows, compare consecutive rent readings by id and unit, flag changes at or above a percent threshold, deduplicate syndicated listings, compute rent per square foot and target rents, or check profit, break-even occupancy and rent-to-revenue ratio. It accepts the 5-column schema from the paid kit (`id, entity_name, metric_value, currency, captured_at`).

Not for: scraping rental portals, logging in to any portal, calling Zillow, Apartments.com, Craigslist, Zumper or Airbnb APIs, sending messages or making purchase decisions for the user. The tool only computes from rows the user supplies.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit.git
cd oss-multi-portal-rental-comps-yield-kit
python3 rental_comps_ops.py review path/to/readings.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
python3 rental_comps_ops.py comps path/to/comps.csv --subject-sqft 850 --bedrooms 2 --lease-months 12 --md reports/comps.md --json reports/comps.json
python3 rental_comps_ops.py yield path/to/yield.csv --days-per-month 30 --max-rent-to-revenue 30 --json reports/yield.json
```

`validate FILE [--dataset review|comps|yield]` checks a CSV without writing files. `scaffold DIR` copies the example CSVs and a quickstart README. `serve` starts the local JSON API.

## Input schema

Readings and comps required columns: `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. Optional columns: `portal`, `address`, `bedrooms`, `area_sqft`, `lease_months`, `asking_price`, `notes` and any extra columns preserved in outputs. Comps rows need `area_sqft`.

Yield required columns: `id`, `entity_name`, `monthly_rent`, `nightly_rate`, `occupancy_pct`, `currency`, `captured_at`. Optional: `utilities_monthly`, `insurance_monthly`, `notes`.

`captured_at` accepts `YYYY-MM-DD` or an ISO 8601 timestamp with a timezone (`Z` or `+/-HH:MM`). `bedrooms`, `area_sqft` and `lease_months` must stay constant inside one series; unlike units need a separate `id`.

## What it computes

- Series are grouped by `id` and `currency` and sorted by `captured_at`.
- `previous_metric_value` is the prior reading in the series; `change_percent = (metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals. Both are blank on the baseline.
- `material_change` is `yes` when the absolute raw percent change is at or above `--min-percent`, default 10. Flags are `baseline`, `material_change`, `within_threshold`, `duplicate_observation`.
- Comps keep the latest reading per `id`; listings sharing a normalized address, bedrooms, area and lease length are counted once and listed in `duplicates`. `rent_per_sqft = metric_value / area_sqft`. Summary includes average, min, max, spread, spread percent and target rent at the average and extremes for `--subject-sqft`. `gross_yield_pct = metric_value * 12 / asking_price * 100` when asking price is present.
- Yield: `gross_monthly_revenue = nightly_rate * days_per_month * occupancy_pct / 100` (default 30 days); `total_monthly_cost = monthly_rent + utilities_monthly + insurance_monthly`; `monthly_profit = gross_monthly_revenue - total_monthly_cost`; `break_even_occupancy_pct = total_monthly_cost / (nightly_rate * days_per_month) * 100`; `rent_to_revenue_pct = monthly_rent / gross_monthly_revenue * 100`. Flags: `negative_profit`, `below_break_even`, `high_rent_to_revenue` (default 30). Verdicts: `loss`, `thin`, `healthy`.

## Local JSON API

```bash
python3 rental_comps_ops.py serve examples/rental_readings.csv --comps examples/rental_comps.csv --yield examples/yield_inputs.csv --port 8765
```

Routes: `GET /observations`, `GET /observations/{id}`, `GET /changes`, `GET /series`, `GET /summary`, `GET /comps` (query `bedrooms`, `lease_months`, `subject_sqft`), `GET /comps/{id}`, `GET /duplicates`, `GET /yield`, `GET /yield/{id}`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 rental_comps_ops.py validate examples/rental_readings.csv
python3 rental_comps_ops.py validate examples/rental_comps.csv --dataset comps
python3 rental_comps_ops.py validate examples/yield_inputs.csv --dataset yield
```

## Limits

Sample rows are fictional. The CLI does not connect to any rental portal, scrape listings, call external services or verify platform numbers. Rent per square foot and gross yield are point-in-time arithmetic, not an appraisal, tax opinion or financial advice. Not affiliated with Zillow, Apartments.com, Craigslist, Zumper, Airbnb or any other portal; all names are trademarks of their owners.

## Full pack

The paid [Multi-Portal Rental Comps & Yield Kit](https://benthepythondev.gumroad.com/l/yphvuz?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-multi-portal-rental-comps-yield-kit) is $99 one time. It adds 650 synthetic observations, an importable inactive n8n change-review workflow with four built-in observations, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide, with no live feed or scraper included.
