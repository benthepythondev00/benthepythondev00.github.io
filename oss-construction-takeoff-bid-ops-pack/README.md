# takeoffops: free construction bid revision review and bid tracking CLI

`takeoffops` is a free, MIT-licensed Python 3.9+ command line tool and local read-only JSON API for construction estimating and bid-desk teams. It validates a bid log CSV and calculates weighted pipeline and win rate, lists overdue and upcoming submission deadlines, audits takeoff quantity x unit cost margin, reviews consecutive bid revision readings and flags changes at or above 10 percent in either direction, routes bid revision worksheet rows to the next check, evaluates a time-budget workbook and serves the reviewed revision rows from a local read-only JSON API. It uses only the Python standard library and needs no account, API key or network call.

This is the free open-source starter for the [Construction Takeoff & Bid Tracking Ops Pack](https://benthepythondev.gumroad.com/l/noheb?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-construction-takeoff-bid-ops-pack) ($139 one-time on Gumroad, sold as "Construction bid revision review for n8n (manual kit)"). The paid manual kit adds 550 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator, a setup guide and the START-HERE archive. The original archive remains available for reference and its workflow has empty settings. For your own data, connect a CSV reader and map your fields. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance. The CLI works on its own.

- Source: https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack
- Repo mirror: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/construction-takeoff-bid-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-construction-takeoff-bid-ops-pack/construction-takeoff-bid-ops
- Install the agent skill: `npx skills add benthepythondev00/oss-construction-takeoff-bid-ops-pack --skill construction-takeoff-bid-ops`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 2.0.0 (verified 2026-12-22)

## Why use takeoffops for construction bid revision review

- **One command, zero dependencies.** Python 3.9+ standard library only. No pip install, no account, no API keys and no data upload.
- **Same change-review rule as the paid kit.** `review` compares consecutive readings by `id` and unit and flags changes of 10 percent or more in either direction. On the committed Level 2 framing 1 example, the bid starts at 15,000 USD, rises to 18,000 (+20.00%), stays flat at 18,000, then falls to 13,500 (-25.00%).
- **Bid revision review worksheet.** `worksheet` routes each revision to `Scope Review`, `Addendum Check` or `Ready` from trade match, scope match and addendum checked flags, reports shared bid packages and checks an optional expected status.
- **Time budget calculator.** `budget` resolves a raw-grid CSV workbook with cell references and arithmetic, then computes monthly hours saved and payback days against the $139 pack price.
- **Bid pipeline and takeoff margin.** `validate`, `pipeline`, `deadlines` and `takeoff` validate a 5-column or extended bid log CSV, calculate active bid value, weighted pipeline, overdue and upcoming deadlines, win rate and takeoff margin, and flag negative-margin or missing-breakdown bids.
- **Safe with dirty exports.** Invalid numbers, non-positive metric values, naive timestamps, missing columns, duplicate revision IDs and conflicting values at one timestamp stop the run with the line number and exit code 2 before any output file is written. Exact duplicate observations are skipped and counted.
- **Local JSON API for n8n and Postman.** `serve` binds `127.0.0.1` and exposes `/health`, `/schema`, `/summary`, `/observations`, `/observations/{id}`, `/series` and `/changes`.
- **Runs in CI.** The included GitHub Actions workflows validate a bid log and run the revision review on a schedule or manual run and upload CSV, Markdown and JSON reports as build artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack.git
cd oss-construction-takeoff-bid-ops-pack
python3 -m takeoffops review examples/bid_revision_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/review.json
python3 -m takeoffops review examples/sample_observations.csv --threshold 10 --quiet
python3 -m takeoffops worksheet examples/revision_worksheet.csv --csv reports/worksheet.csv --md reports/worksheet.md --json reports/worksheet.json
python3 -m takeoffops budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 -m takeoffops pipeline templates/bid-log.csv --as-of 2026-12-15
python3 -m takeoffops serve examples/sample_observations.csv --port 8765
```

If you prefer a console command, install the package from the checkout:

```bash
python3 -m pip install ./oss-construction-takeoff-bid-ops-pack
takeoffops pipeline bid-log.csv --as-of 2026-12-15
```

On the included 4-row Level 2 framing 1 example, `review` prints the two material changes and matches `examples/expected_flags.csv`:

```csv
id,entity_name,metric_value,unit,captured_at,previous,change_percent
level-2-framing-1,Level 2 framing 1,18000,USD,2026-12-02T09:00:00Z,15000,20
level-2-framing-1,Level 2 framing 1,13500,USD,2026-12-04T09:00:00Z,18000,-25
```

The 12-row `examples/sample_observations.csv` uses the paid pack 5-column schema and has 11 unique observations, 3 series, 8 comparisons, 4 material changes (2 increases, 2 decreases), 4 within threshold and 1 duplicate skipped. It includes exact +10.00% and -10.00% boundary cases. The committed files in `examples/` are verified by the tests and fail if any number drifts.

On the 20-bid fictional bid log (`templates/bid-log.csv`, snapshot 2026-12-15), `pipeline` reports:

- Active bids: 16 of 20 (2 awarded, 2 lost)
- Active bid value: $7,957,500.00
- Weighted pipeline: $2,316,025.00
- Due in 7 days: 7 bids / $3,260,000.00
- Overdue submissions: 4 bids / $2,310,000.00
- Win rate: 50.00%
- Takeoff margin: $1,047,890.00 (12.96%) across 18 covered bids
- Negative-margin bids: 1 (BID-417)

## Commands

| Command | What it does |
| --- | --- |
| `review INPUT [--threshold 10] [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Validate bid revision observations, group by `(id, unit)`, compare consecutive readings and flag changes at or above threshold (inclusive). `--strict` exits 1 when at least one material change is flagged. |
| `worksheet INPUT [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Route revision worksheet rows to `Scope Review`, `Addendum Check` or `Ready`, report shared bid packages and check optional expected status. `--strict` exits 1 when any revision needs follow-up or an expected status differs. |
| `budget INPUT [--set LABEL=VALUE ...] [--pack-price 139] [--json PATH] [--md PATH] [--quiet]` | Resolve a raw-grid CSV time-budget workbook safely and compute monthly hours saved, labor savings, payback days and first-year net. |
| `serve INPUT [--port 8765] [--threshold 10] [--host 127.0.0.1]` | Serve reviewed revision observations, series summaries and changes from a local read-only JSON API on `127.0.0.1`. |
| `validate FILE --as-of DATE` | Check bid log headers, dates, amounts, stages, duplicates and paired takeoff fields. |
| `pipeline FILE --as-of DATE [--format markdown\|json]` | Print pipeline summary, stage breakdown and formulas. |
| `deadlines FILE --as-of DATE [--days N] [--format table\|json\|csv]` | List overdue and upcoming deadlines with urgency bands. |
| `takeoff FILE --as-of DATE [--format table\|json\|csv]` | Compare takeoff cost to bid value and flag issues. |
| `scaffold DIR [--force]` | Copy the sample bid log, config and workspace README into a new folder. |
| `--version` | Print the CLI version. |

## Input schema for review

The file needs a header row. Header names are matched case-insensitively, with spaces, hyphens and slashes treated as underscores. Required columns are `id`, `metric_value` and `captured_at`, plus one of `unit` or `currency`. Optional columns are `entity_name` and the other of `unit` or `currency`.

| Column | Accepted headers | Notes |
| --- | --- | --- |
| `id` | `id`, `series_id`, `record_id`, `bid_id`, `entity_id`, `package_id` | Stable across readings. Combined with `unit` to form one series. |
| `metric_value` | `metric_value`, `value`, `metric`, `bid_amount`, `amount`, `quote`, `price` | Positive finite number. Plain, comma grouped or dollar prefixed values accepted. |
| `captured_at` | `captured_at`, `timestamp`, `captured`, `date`, `time`, `snapshot_date`, `recorded_at`, `revision_date` | `YYYY-MM-DD` or an ISO 8601 datetime with a time zone (`Z` or `+/-HH:MM`). Naive datetimes are rejected. |
| `entity_name` | `entity_name`, `name`, `label`, `title`, `entity`, `project_name`, `package_name` | Display name, held constant inside one series. Defaults to `id`. |
| `unit` | `unit`, `metric_unit`, `measure` | Unit for the reading, for example `USD`. Defaults to `currency` when blank or absent. |
| `currency` | `currency`, `curr`, `currency_code` | Uppercased and used as the unit when `unit` is blank or absent. |

The paid kit's 5-column schema (`id, entity_name, metric_value, currency, captured_at`) loads directly with `currency` used as the unit. See `examples/pack_schema_sample.csv`. Extra columns are ignored.

## Review rules

- Readings are grouped by `(id, unit)` and ordered by `captured_at` in UTC.
- Each consecutive pair is one comparison. `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals.
- A change is material when its absolute percent change is at or above `--threshold` (default 10) in either direction. The threshold is inclusive, so +10.00% and -10.00% are flagged.
- `direction` is `increase`, `decrease` or `flat`.
- Duplicate rows with the same `id`, `unit`, `captured_at`, `entity_name` and `metric_value` are skipped and counted. Conflicting values at one timestamp in a series stop the run with the line number and exit code 2.
- An `entity_name` change inside one series stops the run with the line number and exit code 2.

## Bid revision worksheet

`worksheet` reads `revision_id`, `bid_package`, `trade_match`, `scope_match`, `addendum_checked` and optional `expected_status`. Flag fields accept `0` or `1` (also `true`/`false` and `yes`/`no`).

| Condition, checked in order | Status |
| --- | --- |
| `trade_match = 0` or `scope_match = 0` | `Scope Review` |
| otherwise `addendum_checked = 0` | `Addendum Check` |
| otherwise | `Ready` |

On the committed `examples/revision_worksheet.csv`, five revisions across four packages route to 2 `Scope Review`, 1 `Addendum Check` and 2 `Ready`, with 1 shared package and 1 expected status mismatch. The output CSV matches `examples/expected_worksheet.csv`.

- Revision ids are unique keys; a repeated revision id stops the run with the line number and exit code 2.
- Every bid package is grouped and counted. Rows in a package with more than one revision carry the `shared_package` flag.
- Flags are written in a fixed order: `trade_mismatch`, `scope_mismatch`, `addendum_unchecked`, `shared_package`, `expected_mismatch`.

This worksheet routes paperwork only. Match trade, bid package and scope, and check the revised takeoff quantity and unit rate against the addendum before changing a bid.

## Time budget

`budget` reads a raw CSV grid like a spreadsheet, addressing cells by column letter and row number. The committed template is:

```csv
input,value
monthly_bid_changes,120
minutes_saved,0
hourly_cost_usd,30
monthly_expenses_usd,0
net_usd,=B2*B3/60*B4-B5
```

`python3 -m takeoffops budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50` reports 10.00 hours saved per month, $300.00 labor savings, $250.00 net monthly savings, 16.68 payback days against the $139 pack and $2,861.00 first-year net. Only numbers, cell references, parentheses and `+ - * /` are accepted. Circular references and unknown labels stop with exit code 2.

## Local JSON API

Start a read-only server over your revision observations:

```bash
python3 -m takeoffops serve examples/sample_observations.csv --port 8765
```

Then call it:

```bash
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/schema
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/observations
curl -sS http://127.0.0.1:8765/observations/level-2-framing-1
curl -sS http://127.0.0.1:8765/series
curl -sS "http://127.0.0.1:8765/changes?material=true"
```

The server binds to `127.0.0.1` by default. It has no authentication and is meant for local automation, not public hosting. Unknown paths return JSON 404, invalid query values return JSON 400 and non-GET methods return JSON 405 with `allowed: ["GET"]`. The OpenAPI 3.1 spec is [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is [postman_collection.json](postman_collection.json). Import the collection, set `baseUrl` to your local server, and send the requests. A public copy lives in the [Postman workspace](https://www.postman.com/benthepythondev0/construction-takeoff-bid-ops-pack-starter/overview).

## Bid log commands

The original bid log toolkit works on a CSV with required columns `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. Optional columns add `stage`, `due_date`, `probability_pct`, `estimator`, `takeoff_qty`, `unit`, `unit_cost` and `notes`. See `templates/bid-log.csv`, `templates/bid-config.json` and `examples/sample-report.md`. Use `--as-of YYYY-MM-DD` for reproducible output; without it the CLI uses today. The default stage probabilities are `invited` 10, `takeoff` 25, `submitted` 50, `awarded` 100 and `lost` 0; the default due-soon window is 7 days and the critical window is 3 days.

## Sample files

- `examples/bid_revision_sample.csv`: 4 fictional Level 2 framing 1 readings (15000, 18000, 18000, 13500 USD) matching the listing example.
- `examples/expected_flags.csv`: the two material changes for the Level 2 framing 1 sample (+20 and -25), used by tests to verify the CLI.
- `examples/sample_observations.csv`: 12 fictional rows in the paid pack 5-column schema, containing 3 series, one duplicate export row, material and small changes and exact +10% and -10% boundary cases.
- `examples/pack_schema_sample.csv`: 3 fictional rows in the 5-column schema `id, entity_name, metric_value, currency, captured_at`.
- `examples/revision_worksheet.csv`: the 5-row bid revision review worksheet.
- `examples/expected_worksheet.csv`: routed output for the worksheet.
- `examples/time_budget_template.csv`: raw-grid time budget template.
- `examples/sample_flags.csv`, `examples/sample_review.json`, `examples/sample_review_summary.md`: output generated from `examples/sample_observations.csv`.
- `examples/sample_worksheet_report.json`, `examples/sample_worksheet_summary.md`: output generated from `examples/revision_worksheet.csv`.
- `examples/sample_budget.json`: output generated from `examples/time_budget_template.csv` with `minutes_saved=5` and `monthly_expenses_usd=50`.
- `examples/sample-report.md`, `examples/sample-pipeline.json`, `examples/sample-deadlines.json`, `examples/sample-takeoff.json`: output generated from `templates/bid-log.csv` with `--as-of 2026-12-15`.
- `templates/bid-log.csv`, `templates/bid-config.json`, `templates/README.md`: bid log starter workspace copied by `scaffold`.

## Use it in a GitHub Action

Copy [.github/workflows/bid-revision-review.yml](.github/workflows/bid-revision-review.yml) into your repository, point it at your own CSV, and run it manually or on a schedule. It runs the revision review, worksheet routing and time budget, then uploads the reports as build artifacts.

## FAQ

### What is a construction bid revision review?

A construction bid revision review compares consecutive readings of a bid amount by ID and unit before an addendum or revised package is accepted. It flags any change of 10 percent or more in either direction, then checks whether trade, bid package and scope still match and whether the revised takeoff quantity and unit rate were checked against the addendum. `takeoffops` performs the change checks on rows you supply.

### Does `takeoffops` connect to n8n, Gumroad or a live bid feed?

No. It reads only the CSV files you pass in and makes no network calls. The paid kit is a manual n8n change-review kit; both the kit and this starter state that no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.

### How does the 10 percent change rule work?

Readings are grouped by `id` and unit and sorted by `captured_at` in UTC. For each consecutive pair, `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals. A change is flagged when its absolute percent change is at or above `--threshold` (default 10) in either direction, including exactly +10% or -10%.

### What does the bid revision worksheet check?

It applies the published routing rule to `trade_match`, `scope_match` and `addendum_checked`: a trade or scope mismatch goes to `Scope Review`, an unchecked addendum goes to `Addendum Check`, and everything else is `Ready`. It reports shared bid packages and checks an optional `expected_status` column. It routes paperwork only and cannot approve a bid.

### Is the sample data real?

No. Every sample row is fictional and uses invented IDs, projects and timestamps. Do not include client names, bid documents, personal data, access tokens or credentials in a CSV.

## Limits

- The starter computes only from the files you supply. It does not measure PDF drawings, perform a takeoff from plans, approve a bid, send customer communications, connect to a practice-management or estimating system or change live bid settings.
- The free starter reads local CSVs and prints Markdown, JSON, CSV or a table. The local API binds `127.0.0.1` only without authentication.
- A flagged change is a signal to review. Check the revised takeoff quantity and unit rate against the addendum before changing a bid.
- The paid n8n workflow is a separate file and is not bundled here. The time budget resolver accepts only cell references, numbers, parentheses and `+ - * /`; it is not a full spreadsheet engine.
- Not affiliated with n8n, Gumroad, Notion or any construction software vendor. All names are trademarks of their owners.

## Files

`takeoffops/` (`core.py`, `review.py`, `worksheet.py`, `budget.py`, `server.py`, `render.py`, `cli.py`), `README.md`, `SKILL.md`, `skills/construction-takeoff-bid-ops/SKILL.md`, `llms.txt`, `openapi-3.1.json`, `postman_collection.json`, `context7.json`, `apis.json`, `LICENSE`, `.gitignore`, `pyproject.toml`, `examples/`, `templates/`, `tests/`, `.github/workflows/ci.yml` and `.github/workflows/bid-revision-review.yml`.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## Attribution

- Live product and checkout ($139 one-time): https://benthepythondev.gumroad.com/l/noheb?utm_source=oss_starter&utm_medium=readme_footer&utm_campaign=factory_bundles
- Source and docs: https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack
- Postman workspace: https://www.postman.com/benthepythondev0/construction-takeoff-bid-ops-pack-starter/overview
- OpenAPI 3.1: https://raw.githubusercontent.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack/main/openapi-3.1.json
- Agent skill: https://raw.githubusercontent.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack/main/SKILL.md
- Support: benthepythondev0@gmail.com
