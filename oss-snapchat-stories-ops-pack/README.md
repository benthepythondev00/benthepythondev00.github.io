# Snapchat Story Metric Change Review CLI: Free CSV Validator and Local API

Review a CSV of Snapchat story metric observations in one command. `story_ops.py` is a zero-dependency Python 3.9+ CLI that validates every row, compares consecutive observations per series, flags material percent changes and writes an enriched CSV, a Markdown summary or JSON. A local read-only HTTP API (`serve`) exposes the same reviewed rows for n8n, Postman or a script.

This is the free MIT starter for the [Snapchat Stories Ops Pack](https://benthepythondev.gumroad.com/l/plwkgl?utm_source=github&utm_medium=oss_starter&utm_campaign=snapchat-stories-ops-pack). The CLI covers validation, change math and triage for free. The paid pack adds the 400-row synthetic dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.

Public Postman workspace: [Snapchat Stories Ops Pack Starter](https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview)

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys.
- **Change review math that matches the pack workflow.** Series are grouped by `id` and `currency`, sorted by `captured_at`, and each observation is compared with the previous one. A change at or above the threshold in either direction is a `material_change`.
- **Safe with bad rows.** Invalid numbers, missing fields, naive timestamps and conflicting observations stop the run with the CSV line number and exit code 2 before any output file is written.
- **Local JSON API.** `story_ops.py serve` exposes `/observations`, `/observations/{id}`, `/changes`, `/series`, `/summary`, `/schema` and `/health` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow reviews a metrics CSV on a schedule and uploads the enriched CSV, Markdown summary and JSON as artifacts.
- **No live Snapchat connection.** It computes from the CSV you supply. It does not log in to Snapchat, scrape profiles or call any external service. Not affiliated with Snap Inc.

## Quick start

```bash
git clone https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter.git
cd snapchat-stories-ops-pack-starter
python3 story_ops.py review examples/story_metrics.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
```

The command prints a Markdown summary, writes `reports/review.csv` with every computed column and saves the summary and JSON. The example file uses 12 fictional observations across five fictional series, so you can see the output before loading your own data.

On the included example the review reports:

```text
- Observations: 12
- Series: 5
- Changes reviewed: 7
- Material changes (abs >= 10%): 5
- Within threshold: 2
- Baselines: 5
- Duplicate observations skipped: 0
- Currencies: EUR, USD
- Date range: 2026-12-01T09:00:00Z to 2026-12-02T10:30:00Z
- Largest increase: story-001 USD +10.00% (2026-12-01T11:00:00Z)
- Largest decrease: story-001 USD -25.45% (2026-12-01T13:00:00Z)
```

## Input CSV

The file needs a header row. Five columns are required. Extra columns such as `story_status`, `snap_type` or `notes` are preserved in the enriched CSV and the JSON output.

| Column | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Stable series, story or entity identifier. Observations with the same `id` and `currency` form one series. |
| `entity_name` | yes | Display name for the entity. Every row in one series must use the same name. |
| `metric_value` | yes | Positive number. Plain (`100`), with `$` (`$100`) or with thousands commas (`1,250.50`). Zero and negative values are rejected. |
| `currency` | yes | Currency or unit code such as `USD` or `EUR`. Uppercased on load. |
| `captured_at` | yes | ISO 8601 timestamp with a timezone (`Z` or `+/-HH:MM`). Naive timestamps are rejected. |

Computed columns appended by the CLI:

| Column | Formula or rule |
| --- | --- |
| `previous_metric_value` | The previous observation's value in the same series, rounded to 2 decimals. Blank on the baseline row. |
| `change_percent` | `(metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals. Blank on the baseline row. |
| `material_change` | `yes` when the absolute raw percent change is at or above `--min-percent`, else `no`. The baseline row is `no`. |
| `flags` | Comma-separated flags for the row. |

## Flags

| Flag | Meaning |
| --- | --- |
| `baseline` | First observation in the series. There is no previous value to compare. |
| `material_change` | The absolute percent change from the previous observation is at or above `--min-percent`. |
| `within_threshold` | The row has a previous observation and the change is below `--min-percent`. |
| `duplicate_observation` | An exact duplicate row at the same timestamp was collapsed into this row. |

Exact duplicate observations (same `id`, `currency`, `captured_at` and value) are collapsed and counted in the summary. Two different values at the same timestamp in one series stop the run with the CSV line number.

## Options

| Option | Default | What it does |
| --- | --- | --- |
| `csv_path` | required | Metric observations CSV to review. |
| `--min-percent N` | `10` | Absolute percent change that counts as material. Must be greater than 0. |
| `--csv PATH` | not written | Write the enriched table. |
| `--md PATH` | not written | Write the Markdown summary. |
| `--json PATH` | not written | Write the review, summary and material changes as JSON. |
| `--quiet` | off | Skip printing the Markdown summary. |

## Commands

| Command | Purpose |
| --- | --- |
| `story_ops.py validate FILE` | Validate columns, dates, numbers and duplicate timestamps. |
| `story_ops.py review FILE --min-percent N [--csv PATH] [--md PATH] [--json PATH]` | Review observations and flag material changes. |
| `story_ops.py serve FILE [--port 8765] [--min-percent N]` | Start the local read-only JSON API. |
| `story_ops.py scaffold DIR [--force]` | Create a workspace with the example CSV and a quickstart README. |

## Local HTTP API

Start a read-only server over your reviewed observations:

```bash
python3 story_ops.py serve examples/story_metrics.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

| Route | Returns |
| --- | --- |
| `GET /observations` | All reviewed observations in input order. |
| `GET /observations/{id}` | All reviewed observations for one `id`, or JSON 404 `observation_not_found`. |
| `GET /changes` | Material changes only, sorted by absolute change descending. |
| `GET /series` | Per-series counts, date bounds and latest value. |
| `GET /summary` | Totals, threshold, currencies, date range, largest increase and largest decrease. |
| `GET /schema` | JSON Schema for one input row. |
| `GET /health` | Server status, observation count, series count and threshold. |

The OpenAPI 3.1 spec is `openapi-3.1.json`. The Postman Collection v2.1 is `postman_collection.json`.

## What the $59 Ops Pack adds

One-time $59 on Gumroad, instant ZIP download after checkout. Gumroad handles VAT and sales tax. The pack contains:

| File | Contents |
| --- | --- |
| `snapchat-stories-ops-pack_workflow.json` | Importable 3-node n8n workflow: manual trigger, sample observations and material change flags (the example flags +10% and -25.45%). Runs offline with no credentials. |
| `snapchat-stories-ops-pack_sample_400.csv` | 400 synthetic observations with `id`, `entity_name`, `metric_value`, `currency` and `captured_at` for schema checks. |
| `NOTION_TEMPLATE.md` | Notion workspace blueprint with a master dashboard and table, pipeline and alerts views. |
| `snapchat-stories-ops-pack_calculator.csv` | Editable ROI spreadsheet calculator: records per month, hourly analyst rate, minutes saved per record and monthly cost. |
| `PLAYBOOK.md` | Quickstart with the manual test, expected output and instructions for your own data. |

No live feed, credentials, data license or vendor integration is included in the paid pack or the free starter. All sample records are synthetic.

Get the pack: https://benthepythondev.gumroad.com/l/plwkgl?utm_source=github&utm_medium=oss_starter&utm_campaign=snapchat-stories-ops-pack

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 story_ops.py validate examples/story_metrics.csv
```

## Limits

- The starter reviews only the CSV you supply. It does not connect to Snapchat, verify viewer numbers against Snapchat or monitor profiles live.
- `metric_value` is compared only within one `id` and `currency`. Only compare observations that use the same unit.
- Percent change is a simple two-point comparison. It is an operational heuristic, not a statistical anomaly detector.
- Not affiliated with Snap Inc. Snapchat is a trademark of Snap Inc.

## License

MIT. See `LICENSE`.
