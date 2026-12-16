# Construction Takeoff & Bid Tracking Ops Pack, open-source starter

`takeoffops` is a local Python CLI for construction estimating and bid-desk teams. Point it at a bid log CSV and it validates the rows, calculates weighted pipeline value, lists overdue and upcoming submission deadlines, compares quantity x unit cost takeoffs against each bid value, and flags negative-margin or missing-breakdown bids. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Source and guide: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-15)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-construction-takeoff-bid-ops-pack
python3 -m takeoffops validate templates/bid-log.csv --as-of 2026-12-15
python3 -m takeoffops pipeline templates/bid-log.csv --as-of 2026-12-15
python3 -m takeoffops deadlines templates/bid-log.csv --as-of 2026-12-15 --days 30
python3 -m takeoffops takeoff templates/bid-log.csv --as-of 2026-12-15
```

Create a fresh workspace from the sample data and config:

```bash
python3 -m takeoffops scaffold ~/takeoffops-workspace
```

Install the `takeoffops` command with pip if you prefer:

```bash
python3 -m pip install ./oss-construction-takeoff-bid-ops-pack
takeoffops pipeline bid-log.csv --as-of 2026-12-15
```

The sample CSV in `templates/bid-log.csv` contains 20 fictional bids dated for a 2026-12-15 snapshot. Replace it with your own bid log, or validate the 5-column CSV that ships inside the paid pack (`id`, `entity_name`, `metric_value`, `currency`, `captured_at`); the optional columns add stages, deadlines, probabilities, estimators and takeoff quantities.

## What it calculates

| Metric | Formula or rule |
| --- | --- |
| Active bids | Rows with stage `invited`, `takeoff` or `submitted` |
| Active bid value | Sum of `metric_value` for active bids |
| Weighted pipeline | Sum of `metric_value * probability / 100` for active bids; probability comes from `probability_pct` when set, otherwise the stage default |
| Due in N days | Active bids with `due_date` between the as-of date and the next 7 days (configurable) |
| Overdue submissions | Active bids with `due_date` before the as-of date |
| Win rate | Awarded bids divided by awarded plus lost bids, blank when nothing is decided |
| Takeoff cost | `takeoff_qty * unit_cost` for rows that carry both values |
| Takeoff margin | `metric_value - takeoff_cost`, plus margin percent against the bid value |
| Missing breakdown | Rows without both `takeoff_qty` and `unit_cost` |
| Negative margin | Rows where `takeoff_cost` is greater than `metric_value` |

### Verified sample result (2026-12-15)

The committed sample report in [examples/sample-report.md](examples/sample-report.md) is generated from the committed CSV. The unit tests recompute it and fail if any number drifts.

| Metric | Sample value |
| --- | --- |
| Bids validated | 20 (16 active, 2 awarded, 2 lost) |
| Active bid value | $7,957,500.00 |
| Weighted pipeline | $2,316,025.00 |
| Due in 7 days | 7 bids / $3,260,000.00 |
| Overdue submissions | 4 bids / $2,310,000.00 |
| Win rate | 50.00% |
| Takeoff-covered bids | 18 of 20 |
| Takeoff margin | $1,047,890.00 (12.96%) |
| Negative-margin bids | 1 (BID-417) |

## CSV schema

Required columns: `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. These are the same five columns used by the paid pack's 550-row sample CSV.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `id` | Yes | text | Unique per row, for example `BID-410` |
| `entity_name` | Yes | text | Project and trade scope |
| `metric_value` | Yes | number | Estimated bid or contract value in one currency, 0 or more |
| `currency` | Yes | 3-letter code | One currency per file, for example `USD` |
| `captured_at` | Yes | ISO 8601 timestamp | Must not be after `--as-of` |
| `stage` | No | `invited` / `takeoff` / `submitted` / `awarded` / `lost` | Defaults to `invited` when blank |
| `due_date` | Active stages | `YYYY-MM-DD` | Bid submission deadline; required for active stages when the `due_date` column is present |
| `probability_pct` | No | 0-100 | Overrides the stage probability for weighted pipeline |
| `estimator` | No | text | Shown in deadline and summary tables |
| `takeoff_qty` | No | number | Quantity for the takeoff breakdown; must be paired with `unit_cost` |
| `unit` | No | text | Short unit label such as `SQFT`, `LF`, `CY` or `LS` |
| `unit_cost` | No | number | Cost per unit; must be paired with `takeoff_qty` |
| `notes` | No | text | Free text, not used in calculations |

Unknown extra columns are ignored, so you can carry trade-specific fields without changing the CLI.

## Stage probabilities and deadline windows

The default stage probabilities are `invited` 10, `takeoff` 25, `submitted` 50, `awarded` 100 and `lost` 0. A row's `probability_pct` overrides its stage default. The default due-soon window is 7 days and the critical window is 3 days.

Edit `templates/bid-config.json` or pass `--config bid-config.json` to change the values. The config parser rejects unknown keys and missing stages so typos fail loudly.

## Commands

| Command | Purpose |
| --- | --- |
| `takeoffops validate FILE --as-of DATE` | Check headers, dates, amounts, stages, duplicates and paired takeoff fields |
| `takeoffops pipeline FILE --as-of DATE [--format markdown\|json]` | Print pipeline summary, stage breakdown and formulas |
| `takeoffops deadlines FILE --as-of DATE [--days N] [--format table\|json\|csv]` | List overdue and upcoming deadlines with urgency bands |
| `takeoffops takeoff FILE --as-of DATE [--format table\|json\|csv]` | Compare takeoff cost to bid value and flag issues |
| `takeoffops scaffold DIR [--force]` | Copy the sample CSV, config and workspace README |

`--as-of` defaults to today. Pass a fixed date when you need reproducible output.

## Sample files

- `templates/bid-log.csv`: 20 fictional bids for the 2026-12-15 snapshot
- `templates/bid-config.json`: stage probabilities and deadline thresholds
- `templates/README.md`: workspace quickstart copied by `scaffold`
- `examples/sample-report.md`: generated Markdown pipeline report
- `examples/sample-pipeline.json`: generated pipeline metrics JSON
- `examples/sample-deadlines.json`: generated 30-day deadline window JSON
- `examples/sample-takeoff.json`: generated takeoff margin audit JSON

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Free starter vs paid ops pack

This repository is the free, local starter. The paid [Construction Takeoff & Bid Tracking Ops Pack](https://benthepythondev.gumroad.com/l/noheb?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles) ($139 one-time on Gumroad) includes the importable 3-node n8n workflow, the 550-row sample dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the setup playbook. The buyer guide with the full comparison table is at https://listingrail.com/packs/construction-takeoff-bid-tracking/.

The starter does not measure PDF drawings. Pair it with your existing takeoff tool for quantity counts, then use `takeoffops` to track bids, deadlines and margin.

## Boundaries

- One currency per CSV file; mixed currencies are rejected.
- `takeoffops` reads local files and prints to stdout. It has no network code, telemetry, login or API key.
- The free starter does not schedule runs, sync a Notion database or call n8n. Those workflows are in the paid pack.
- Sample bids, values, estimators and dates are fictional and exist to verify the schema, formulas and tests.
