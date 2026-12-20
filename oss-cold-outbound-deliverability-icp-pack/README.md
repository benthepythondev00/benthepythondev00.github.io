# Cold Outbound Deliverability & ICP Ops Pack: free outbound delivery review CLI

`outbound_review.py` is a free, MIT-licensed Python 3.9+ command line tool that reviews hard-bounce and outbound delivery readings in one pass. It validates every row, compares consecutive readings by id and unit, flags changes at or above 10 percent in either direction, writes CSV, Markdown and JSON reports and serves the reviewed rows from a local read-only JSON API. It uses only the Python standard library, needs no account, API key or network call.

This is the free open-source starter for the [Cold Outbound Deliverability & ICP Ops Pack](https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=github&utm_medium=oss_starter&utm_campaign=oss-cold-outbound-deliverability-icp-pack) ($99 one-time, sold on Gumroad as Outbound delivery review for n8n, manual kit). The paid manual kit adds 650 synthetic observations, an importable inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. The CLI works on its own.

- Source: https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/cold-outbound-deliverability-icp-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-cold-outbound-deliverability-icp-pack/cold-outbound-deliverability-icp-ops
- Install the agent skill: `npx skills add benthepythondev00/oss-cold-outbound-deliverability-icp-pack`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 1.0.0 (verified 2026-12-20)

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys, no data upload.
- **Compares like with like.** Series are grouped by `id` and `unit` and sorted by `captured_at`, so readings for one sending domain or partner cohort are compared only with that series. The 5-column schema from the paid kit (`id, entity_name, metric_value, currency, captured_at`) loads directly.
- **The same 10 percent rule as the paid workflow.** `change_percent = (metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals. A change is material when the absolute raw percent is at or above `--min-percent` (default 10), up or down.
- **A verified expected result.** The committed `examples/partner_cohort.csv` reproduces partner cohort 1 from the paid kit: 20 bounces, then 24 (+20%), a flat reading at 24 and 18 (-25%). The two material rows are committed in `examples/expected_flags.csv` and checked by the unit tests.
- **Duplicate and conflict handling.** Exact duplicate rows at one timestamp and value collapse into one row flagged `duplicate_observation`. Two different values at one timestamp in one series stop the run with the CSV line number and exit code 2 before any output file is written.
- **Local JSON API.** `outbound_review.py serve` exposes `/health`, `/schema`, `/summary`, `/observations`, `/observations/{id}`, `/changes` and `/series` for n8n, Postman or your own scripts.
- **Developer files included.** OpenAPI 3.1 spec, Postman Collection v2.1, `SKILL.md` for coding agents, skills folder mirror, `context7.json`, `llms.txt` and an APIs.io `apis.json` manifest.
- **Runs in CI.** The included GitHub Actions workflow reviews a CSV on a push or a schedule and uploads the CSV, Markdown and JSON reports as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack.git
cd oss-cold-outbound-deliverability-icp-pack
python3 outbound_review.py review examples/partner_cohort.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
python3 outbound_review.py validate examples/observations.csv
python3 outbound_review.py review examples/observations.csv
python3 outbound_review.py serve examples/observations.csv --port 8765
```

The included sample files are fictional and small so you can see the output before loading your own export.

On the partner cohort example the review reports:

```text
- Observations: 4
- Series: 1
- Changes reviewed: 3
- Material changes (abs >= 10%): 2
- Within threshold: 1
- Baselines: 1
- Duplicate observations skipped: 0
- Units: hard_bounces
- Date range: 2026-12-01T09:00:00Z to 2026-12-04T09:00:00Z
- Largest increase: cohort-1 hard_bounces +20.00% (2026-12-02T09:00:00Z)
- Largest decrease: cohort-1 hard_bounces -25.00% (2026-12-04T09:00:00Z)
```

On the larger example observations file the review reports:

```text
- Observations: 12
- Series: 5
- Changes reviewed: 7
- Material changes (abs >= 10%): 3
- Within threshold: 4
- Baselines: 5
- Duplicate observations skipped: 1
- Units: complaints, hard_bounces, soft_bounces
- Date range: 2026-12-01T09:00:00Z to 2026-12-20T09:00:00Z
- Largest increase: send.brightpath.example hard_bounces +20.00% (2026-12-05T09:00:00Z)
- Largest decrease: send.brightpath.example hard_bounces -8.33% (2026-12-15T09:00:00Z)
```

## Input columns

Required columns are `id`, `metric_value` and `captured_at`. Optional columns are `entity_name`, `unit` and `currency`. Any other column is preserved in the reviewed CSV and JSON output.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `id` | yes | text | Stable series identifier, for example a sending domain or partner cohort id. |
| `metric_value` | yes | number | Reading value, zero or greater. Plain (`24`), comma grouped (`1,200`) or dollar prefixed (`$24.50`) numbers are accepted. |
| `captured_at` | yes | date or datetime | `YYYY-MM-DD` or an ISO 8601 datetime with a timezone (`Z` or `+/-HH:MM`). Naive datetimes are rejected. |
| `entity_name` | no | text | Display name held constant inside one series. Defaults to `id`. |
| `unit` | no | text | Unit for the reading, for example `hard_bounces`. Defaults to `currency` when blank or absent, then `default`. |
| `currency` | no | text | Uppercased on load. Used as the unit only when `unit` is blank or absent. |
| anything else | no | text | Preserved in the reviewed CSV and JSON output, for example `note`. |

The paid kit's 5-column schema (`id, entity_name, metric_value, currency, captured_at`) loads directly with `currency` as the unit. See `examples/pack_schema_sample.csv`.

Invalid headers, numbers, dates, duplicate ids inside a series with conflicting values, or an `entity_name` change inside a series stop the run with the CSV line number and exit code 2 before any output file is written.

## Change review rules

- Series are grouped by `id` and `unit` and sorted by `captured_at`. Input order is kept in the output rows.
- `previous_metric_value` is the previous reading in the series, rounded to 2 decimals; blank on a baseline row.
- `change_percent = (metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals; blank on a baseline row.
- `material_change` is `yes` when the absolute raw percent change is at or above `--min-percent` (default 10), otherwise `no`. The baseline row is `no`.
- `direction` is `baseline` on the first row, then `up`, `down` or `flat` against the previous reading.
- A change from 0 to a positive value has no percent change: `change_percent` is blank, `material_change` is `yes` and the row carries the flags `material_change` and `from_zero`. A 0 to 0 change is `0.00` percent and `within_threshold`.
- Exact duplicate readings at the same timestamp and value are collapsed into one row in the series, flagged `duplicate_observation` and counted in `duplicate_observations`. The kept row is the first duplicate row in input order.
- Two different values at the same timestamp in one series stop the run with the CSV line number and exit code 2.
- Flags are written in a fixed order as a comma-separated column in CSV and an array in JSON: `baseline`, `material_change`, `within_threshold`, `from_zero`, `duplicate_observation`.

## Options

| Option | Default | What it does |
| --- | --- | --- |
| `--min-percent N` | `10` | Absolute percent change that counts as material on `review` and `serve`. Must be 0 or greater. |
| `--csv PATH` | not written | Write the reviewed rows with computed columns and preserved extras. |
| `--md PATH` | not written | Write the Markdown summary and flagged changes table. |
| `--json PATH` | not written | Write the full JSON result (summary, series, observations, changes). |
| `--quiet` | off | Skip printing the Markdown summary on stdout. |
| `--host HOST` | `127.0.0.1` | Bind host for `serve`. |
| `--port PORT` | `8765` | Bind port for `serve`. |

## Commands

| Command | Purpose |
| --- | --- |
| `outbound_review.py validate FILE [--min-percent N]` | Validate a CSV without writing files. |
| `outbound_review.py review FILE [--min-percent N] [--csv OUT] [--md OUT] [--json OUT] [--quiet]` | Compare consecutive readings, flag material changes and write reports. |
| `outbound_review.py serve FILE [--min-percent N] [--host 127.0.0.1] [--port 8765]` | Start the local read-only JSON API. |
| `outbound_review.py scaffold DIR [--force]` | Create a workspace with the sample cohort CSV, expected flags CSV and a quickstart README. |

## Local JSON API

Start the read-only server:

```bash
python3 outbound_review.py serve examples/observations.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/changes
```

| Route | Returns |
| --- | --- |
| `GET /health` | Status, version, observation count, series count and threshold. |
| `GET /schema` | JSON Schema and review rules for one observation row. |
| `GET /summary` | Review totals, threshold, units, date range, largest increase and decrease. |
| `GET /observations` | All reviewed readings in input order. |
| `GET /observations/{id}` | Readings for one series `id`, or JSON 404 `observation_not_found`. |
| `GET /changes` | Material changes only, sorted by absolute change descending. |
| `GET /series` | Per-series counts, changes, date bounds and latest value. |

The server binds to `127.0.0.1` by default, has no authentication and makes no outbound calls. The OpenAPI 3.1 spec is [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is [postman_collection.json](postman_collection.json). A public copy lives in the [Postman workspace](https://www.postman.com/benthepythondev0/cold-outbound-deliverability-icp-ops-pack-starter/overview).

## Sample files

- `examples/partner_cohort.csv`: 4 fictional readings for partner cohort 1 (20, 24, 24, 18 hard bounces), the same series shown in the paid kit.
- `examples/expected_flags.csv`: the two material changes for partner cohort 1 (+20.00% and -25.00%), used by the tests to verify the CLI.
- `examples/observations.csv`: 12 fictional readings across 5 series and 3 units, including one duplicate export row, material and small changes, and a float reading.
- `examples/pack_schema_sample.csv`: 4 fictional rows in the 5-column schema used by the paid kit.
- `examples/sample-report.md`, `examples/sample-review.json`, `examples/sample-review.csv`: output generated from `examples/observations.csv`.

## What the $99 manual kit adds

One-time $99 on Gumroad, instant ZIP download after checkout. Gumroad handles VAT and sales tax. Sold as Outbound delivery review for n8n (manual kit). The download includes:

- 650 synthetic observations for comparing consecutive readings by id and unit.
- An inactive n8n workflow with four built-in observations that run without credentials. Compare the two flags with the expected CSV.
- An expected CSV with the two flags.
- A review worksheet for spreadsheets or Notion, a time budget calculator, a setup guide and the START-HERE archive. The original archive remains for reference and its workflow has empty settings.
- The workflow compares consecutive readings by ID and unit and flags changes of 10 percent or more in either direction. In partner cohort 1, bounces rise from 20 to 24 (+20%), stay flat at 24 and then fall to 18 (-25%). Compare equal send volumes and inspect provider rejection categories before another send.

For your own data you connect a CSV reader and map your fields. The listing states that no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. The kit was created with AI assistance. Check the listing for the current contents and terms.

Get the kit: https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=github&utm_medium=oss_starter&utm_campaign=oss-cold-outbound-deliverability-icp-pack

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 outbound_review.py validate examples/observations.csv
python3 outbound_review.py review examples/partner_cohort.csv
python3 outbound_review.py review examples/pack_schema_sample.csv
```

## Limits

- The starter computes only from the CSV you supply. It does not send email, connect to an ESP or SMTP provider, scrape, verify SPF, DKIM or DMARC records or change sending settings.
- Sample rows are fictional. Do not include personal data, access tokens or credentials in a CSV.
- A flagged change is a signal to review. It does not prove a deliverability problem, predict inbox placement or replace inspecting provider rejection categories.
- The CLI applies the same 10 percent math as the described paid workflow, but the paid n8n workflow is a separate file and is not bundled here.
- Not affiliated with n8n, Gumroad, Google, Microsoft or any email provider. All names are trademarks of their owners.

## License

MIT. See `LICENSE`.
