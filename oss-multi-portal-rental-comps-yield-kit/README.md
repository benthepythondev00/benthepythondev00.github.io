# Multi-Portal Rental Comps & Yield Kit: free rental comps CLI and local API

`rental_comps_ops.py` is a free, MIT-licensed Python 3.9+ command line tool that reviews multi-portal rental readings in one pass. It validates every row, compares consecutive rent readings by `id` and `currency`, flags changes at or above 10 percent in either direction, deduplicates syndicated listings, computes rent-per-square-foot comp ranges and underwrites short-term rental yield from nightly rate and occupancy. It uses only the Python standard library, needs no account or API key and makes no network calls.

This is the free open-source starter for the [Multi-Portal Rental Comps & Yield Kit](https://benthepythondev.gumroad.com/l/yphvuz?utm_source=github&utm_medium=oss_starter&utm_campaign=oss-multi-portal-rental-comps-yield-kit) ($99 one-time). The paid manual kit adds the 650-row synthetic observation dataset, the importable n8n change-review workflow with four built-in observations, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. The CLI works on its own.

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys.
- **Change review that holds comps like-for-like.** Series are grouped by `id` and `currency`, readings are sorted by `captured_at`, and rows that change `bedrooms`, `area_sqft` or `lease_months` within one series are rejected so unlike units are never compared.
- **Syndicated listing dedupe.** In `comps`, the latest reading per `id` is kept and listings that share a normalized address, bedroom count, area and lease length across portals are counted once.
- **Rent-per-square-foot comp ranges.** Computes each comp's rent per square foot, the average, minimum and maximum, the spread and target rent at the average and extremes for a subject unit.
- **Yield underwriting.** Computes gross monthly revenue, total monthly cost, profit, break-even occupancy and rent-to-revenue ratio from monthly rent, nightly rate, occupancy, utilities and insurance.
- **Local JSON API.** `rental_comps_ops.py serve` exposes review, comps and yield rows for n8n, Postman or scripts.
- **Runs in CI.** The included GitHub Actions workflow reviews a CSV on a schedule and uploads the enriched CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit.git
cd oss-multi-portal-rental-comps-yield-kit
python3 rental_comps_ops.py review examples/rental_readings.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
python3 rental_comps_ops.py comps examples/rental_comps.csv --subject-sqft 850 --bedrooms 2 --lease-months 12
python3 rental_comps_ops.py yield examples/yield_inputs.csv
```

The included sample files are fictional and small so you can see the output before loading your own data.

On the example readings file the review reports:

```text
- Observations: 12
- Series: 5
- Changes reviewed: 7
- Material changes (abs >= 10%): 3
- Within threshold: 4
- Baselines: 5
- Duplicate observations skipped: 1
- Currencies: EUR, USD
- Date range: 2026-12-01T09:00:00Z to 2026-12-20T09:00:00Z
- Largest increase: r-001 USD +20.00% (2026-12-05T09:00:00Z)
- Largest decrease: r-001 USD -25.00% (2026-12-20T09:00:00Z)
```

On the example comps file with `--subject-sqft 850 --bedrooms 2 --lease-months 12`:

```text
- Comps included: 4
- Syndicated duplicates dropped: 1
- Currency: USD
- Average rent: USD 2272.50
- Average rent per sqft: USD 2.48
- Min / max rent per sqft: 2.40 / 2.57
- Spread: 0.17 (6.80%)
- Target rent at 850 sqft: average 2106.48, low 2040.00, high 2183.16
- Average asking price per sqft: 352.38
- Average gross yield: 8.44%
```

On the example yield file:

```text
- Properties: 5
- Verdicts: healthy 1, thin 3, loss 1
- Total monthly profit: 9067.50
- Average monthly profit: 1813.50
- Below break-even occupancy: 1
- High rent-to-revenue: 4
```

## Input columns

Readings and comps use the same core CSV. Five columns are required; all others are optional and preserved in outputs.

| Column | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Stable comp or property identifier. Readings with the same `id` and `currency` form one series. |
| `entity_name` | yes | Display name for the comp or property. One name per series. |
| `metric_value` | yes | Monthly rent reading in currency. Plain (`2200`), with `$` (`$2,200`) or with thousands commas. Must be greater than 0. |
| `currency` | yes | Currency code such as `USD` or `EUR`. Uppercased on load. |
| `captured_at` | yes | ISO 8601 date (`2026-12-05`) or timestamp with a timezone (`2026-12-05T09:00:00Z`). Naive datetimes are rejected. |
| `portal` | no | Listing portal or source, for example Zillow, Apartments.com, Craigslist or Zumper. |
| `address` | no | Property address used to deduplicate syndicated listings across portals. |
| `bedrooms` | no | Bedroom count, held constant inside a series. |
| `area_sqft` | comps only | Area in square feet. Required for `comps` rent per square foot. |
| `lease_months` | no | Lease length in months, held constant inside a series. |
| `asking_price` | no | Purchase price used for price per square foot and gross yield. |
| anything else | no | Preserved in the enriched CSV and JSON output. |

The 5-column schema from the paid kit (`id, entity_name, metric_value, currency, captured_at`) loads directly; see `examples/pack_schema_sample.csv`.

Yield inputs use their own CSV with required columns `id`, `entity_name`, `monthly_rent`, `nightly_rate`, `occupancy_pct`, `currency` and `captured_at`, plus optional `utilities_monthly`, `insurance_monthly` and `notes`. Blank utilities or insurance count as 0.

## Change review rules

- Series are grouped by `id` and `currency` and sorted by `captured_at`.
- `previous_metric_value` is the previous reading in the series, rounded to 2 decimals; it is blank on a baseline row.
- `change_percent = (metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals; it is blank on a baseline row.
- `material_change` is `yes` when the absolute raw percent change is at or above `--min-percent` (default 10), otherwise `no`. The baseline row is `no`.
- Exact duplicate readings at the same timestamp and value are collapsed into one row, flagged `duplicate_observation` and counted in `duplicate_observations`.
- Two different values at the same timestamp in one series stop the run with the CSV line number and exit code 2 before any output file is written.
- A row whose `bedrooms`, `area_sqft` or `lease_months` differs from the first row of its series stops the run with the CSV line number and exit code 2. Give a separately sized unit its own `id` or a new series.

Flags written in a fixed order as a comma-separated column in CSV and an array in JSON: `baseline`, `material_change`, `within_threshold`, `duplicate_observation`.

## Comps and yield math

| Metric | Formula or rule |
| --- | --- |
| Latest reading per comp | In `comps`, keep the newest row by `captured_at` for each `id` and `currency`. |
| Syndicated duplicate | Same normalized `address` (lowercase, punctuation collapsed to spaces) plus same `bedrooms`, `area_sqft` and `lease_months`. The first row wins; later rows are written to `duplicates` with the kept id. |
| `rent_per_sqft` | `metric_value / area_sqft`, rounded to 2 decimals. |
| Average rent per sqft | Arithmetic mean of the raw per-sqft rates, rounded to 2 decimals. |
| Spread | `max_rent_per_sqft - min_rent_per_sqft`, with `spread_pct = spread / average_rent_per_sqft * 100`. |
| Target rent | `rate * subject_sqft` at the average, minimum and maximum rate when `--subject-sqft` is supplied. |
| `price_per_sqft` | `asking_price / area_sqft` when `asking_price` is present. |
| `gross_yield_pct` | `metric_value * 12 / asking_price * 100` when `asking_price` is present. |
| Comparable filters | `--bedrooms` and `--lease-months` restrict comps before averaging so unlike units stay out. One currency per comps file; mixed currencies stop the run. |
| `gross_monthly_revenue` | `nightly_rate * days_per_month * occupancy_pct / 100`, default `days_per_month` 30. |
| `total_monthly_cost` | `monthly_rent + utilities_monthly + insurance_monthly`. |
| `monthly_profit` | `gross_monthly_revenue - total_monthly_cost`; `annual_profit = monthly_profit * 12`. |
| `break_even_occupancy_pct` | `total_monthly_cost / (nightly_rate * days_per_month) * 100`. |
| `rent_to_revenue_pct` | `monthly_rent / gross_monthly_revenue * 100`. |
| Yield flags | `negative_profit` when monthly profit is below 0, `below_break_even` when occupancy is below break-even occupancy, `high_rent_to_revenue` when rent-to-revenue is above `--max-rent-to-revenue` (default 30). |
| Yield verdict | `loss` when monthly profit is below 0, `thin` when rent-to-revenue is above the threshold, `healthy` otherwise. |

## Options

| Option | Default | What it does |
| --- | --- | --- |
| `--min-percent N` | `10` | Absolute percent change that counts as material on `review` and `serve`. |
| `--subject-sqft N` | not set | Subject unit area for target rent at average and extremes. |
| `--bedrooms N` | not set | Keep only comps with this bedroom count. |
| `--lease-months N` | not set | Keep only comps with this lease length. |
| `--days-per-month N` | `30` | Days used for monthly short-term rental revenue. |
| `--max-rent-to-revenue N` | `30` | Rent-to-revenue percent above which a property is flagged. |
| `--csv PATH`, `--md PATH`, `--json PATH` | not written | Write the table, Markdown summary or JSON result. |
| `--quiet` | off | Skip printing the Markdown summary. |

## Commands

| Command | Purpose |
| --- | --- |
| `rental_comps_ops.py validate FILE [--dataset review\|comps\|yield]` | Validate a CSV without writing files. |
| `rental_comps_ops.py review FILE [--min-percent N] [--csv PATH] [--md PATH] [--json PATH]` | Compare consecutive readings and flag material changes. |
| `rental_comps_ops.py comps FILE [--subject-sqft N] [--bedrooms N] [--lease-months N] [--csv PATH] [--md PATH] [--json PATH]` | Deduplicate comps and compute rent-per-sqft ranges and targets. |
| `rental_comps_ops.py yield FILE [--days-per-month N] [--max-rent-to-revenue N] [--csv PATH] [--md PATH] [--json PATH]` | Underwrite short-term rental yield. |
| `rental_comps_ops.py serve FILE [--comps PATH] [--yield PATH] [--port 8765]` | Start the local read-only JSON API. |
| `rental_comps_ops.py scaffold DIR [--force]` | Create a workspace with the example CSVs and a quickstart README. |

## Local HTTP API

Start the read-only server:

```bash
python3 rental_comps_ops.py serve examples/rental_readings.csv --comps examples/rental_comps.csv --yield examples/yield_inputs.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/comps?bedrooms=2\&lease_months=12\&subject_sqft=850
```

| Route | Returns |
| --- | --- |
| `GET /observations` | All reviewed readings in input order. |
| `GET /observations/{id}` | All reviewed readings for one `id`, or JSON 404 `observation_not_found`. |
| `GET /changes` | Material changes only, sorted by absolute change descending. |
| `GET /series` | Per-series counts, date bounds and latest value. |
| `GET /summary` | Review totals, threshold, currencies, date range, largest increase and decrease. |
| `GET /comps` | Comps rows and summary; optional query `bedrooms`, `lease_months` and `subject_sqft`. Returns 404 `comps_not_loaded` when the server has no `--comps` file. |
| `GET /comps/{id}` | One comp row or 404 `comp_not_found`. |
| `GET /duplicates` | Syndicated duplicates dropped from the comps file. |
| `GET /yield` | Underwriting summary and properties, or 404 `yield_not_loaded`. |
| `GET /yield/{id}` | One underwriting row or 404 `property_not_found`. |
| `GET /schema` | JSON Schema for one reading row. |
| `GET /health` | Server status, counts and whether comps and yield files are loaded. |

The server binds to `127.0.0.1` by default, has no authentication and makes no outbound calls. The OpenAPI 3.1 spec is [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is [postman_collection.json](postman_collection.json). Import the bundled JSON into Postman for local use. The optional [Postman workspace](https://www.postman.com/benthepythondev0/multi-portal-rental-comps-yield-kit-starter/overview) link is not yet verified for anonymous access, so use the bundled collection if the workspace asks for a sign-in.

## Sample files

- `examples/rental_readings.csv`: 13 fictional readings across 5 series, including one duplicate row and both material and small changes.
- `examples/rental_comps.csv`: 8 fictional comp rows across 4 portals, including one syndicated duplicate and a prior reading for one comp.
- `examples/yield_inputs.csv`: 5 fictional short-term rental underwriting rows.
- `examples/pack_schema_sample.csv`: 4 fictional rows in the 5-column schema used by the paid kit.

## What the $99 kit adds

One-time $99 on Gumroad, instant ZIP download after checkout. Gumroad handles VAT and sales tax. The paid manual kit for n8n includes:

- 650 synthetic rental comps observations for schema checks and offline practice.
- An importable inactive n8n change-review workflow with four built-in observations that runs without credentials and compares consecutive readings by id and unit.
- A review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide.
- Change review flags at 10 percent or more in either direction, syndicated listing deduplication guidance and instructions for holding bedrooms, area and lease length constant.

The live Gumroad listing states that no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Check the listing for the current contents and terms.

Get the kit: https://benthepythondev.gumroad.com/l/yphvuz?utm_source=github&utm_medium=oss_starter&utm_campaign=oss-multi-portal-rental-comps-yield-kit

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 rental_comps_ops.py validate examples/rental_readings.csv
python3 rental_comps_ops.py validate examples/rental_comps.csv --dataset comps
python3 rental_comps_ops.py validate examples/yield_inputs.csv --dataset yield
```

## Limits

- The starter computes only from the CSV you supply. It does not connect to Zillow, Apartments.com, Craigslist, Zumper or any portal, log in, scrape listings, download photos or refresh data.
- Sample rows are fictional. Do not include personal data, access tokens or credentials in a CSV; use only public fields you have the right to process.
- Rent per square foot and gross yield are simple point-in-time calculations, not an appraisal, tax opinion or financial advice.
- Deduplication matches normalized address plus bedrooms, area and lease length. It does not match photos, coordinates or fuzzy street names.
- Not affiliated with Zillow, Apartments.com, Craigslist, Zumper, Airbnb or any other portal or marketplace. All names are trademarks of their owners.

## License

MIT. See `LICENSE`.
