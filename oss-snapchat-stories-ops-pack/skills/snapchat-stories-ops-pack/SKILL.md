---
name: snapchat-stories-ops-pack
description: "Validate a Snapchat story metrics CSV and flag material percent changes between observations using a zero-dependency Python CLI and local JSON API. Use when an ops or data team asks which story metric series moved, which observations broke a change threshold or whether a metrics export is clean. Free MIT starter for the Snapchat Stories Ops Pack."
---

# Snapchat Story Metric Change Review CLI

Review a Snapchat story metrics CSV without uploading it to a service. `story_ops.py` from the [Snapchat Stories Ops Pack starter](https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter) reads a CSV, validates every row, compares consecutive observations per series, flags material percent changes and writes an enriched CSV, a Markdown summary or JSON.

## When to use

Use this when a user wants to review their own story metric observations: which series moved at or above a percent threshold, which changes fell below it, which timestamps conflict, or whether a CSV is ready for an n8n workflow or a spreadsheet. Use it for CSV exports from an analytics tool, a scraper or a manual snapshot sheet.

Not for: logging in to Snapchat, scraping profiles, calling Snapchat APIs, predicting virality, buying ads or writing captions. The tool only computes from rows the user supplies. All example rows are synthetic.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter.git
cd snapchat-stories-ops-pack-starter
python3 story_ops.py review examples/story_metrics.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
```

Input CSV columns: `id`, `entity_name`, `metric_value`, `currency` and `captured_at` are required. Extra columns such as `story_status` or `notes` are preserved. `metric_value` must be a positive number. `captured_at` must be ISO 8601 with a timezone (`Z` or `+/-HH:MM`).

Options for `review`: `--min-percent N` sets the material threshold (default 10), `--csv PATH` writes the enriched table, `--md PATH` writes the Markdown summary, `--json PATH` writes the full result and `--quiet` suppresses the printed summary. `validate FILE` checks the CSV without writing files. `scaffold DIR` creates a starter workspace.

## What it computes

- Series are grouped by `id` and `currency` and sorted by `captured_at`.
- `previous_metric_value`: the previous observation in the series, rounded to 2 decimals. Blank on the baseline row.
- `change_percent`: `(metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals. Blank on the baseline row.
- `material_change`: `yes` when the absolute raw percent change is at or above `--min-percent`, else `no`. The baseline row is `no`.
- `flags`: comma-separated values from `baseline`, `material_change`, `within_threshold`, `duplicate_observation`.

Exact duplicate observations at the same timestamp in one series are collapsed into one row and counted in the summary. Conflicting values at the same timestamp stop the run with the CSV line number and exit code 2 before any output file is written. Invalid numbers, missing fields, naive timestamps, missing required columns and inconsistent `entity_name` values for one series are also rejected.

## Local JSON API

Start a read-only local server for n8n or scripts:

```bash
python3 story_ops.py serve examples/story_metrics.csv --port 8765
curl -sS http://127.0.0.1:8765/changes
```

Routes: `GET /observations`, `GET /observations/{id}`, `GET /changes`, `GET /series`, `GET /summary`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 story_ops.py validate examples/story_metrics.csv
```

## Limits

The sample rows are synthetic. The CLI does not connect to Snapchat, scrape profiles, call external services or verify platform numbers. Only compare observations in one unit. Percent change is a two-point operational heuristic, not a statistical anomaly detector. Not affiliated with Snap Inc.

## Full pack

The paid [Snapchat Stories Ops Pack](https://benthepythondev.gumroad.com/l/plwkgl?utm_source=github&utm_medium=oss_starter&utm_campaign=snapchat-stories-ops-pack) is $59 one time. It adds a 400-row synthetic dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook. Public Postman workspace: [Snapchat Stories Ops Pack Starter](https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview).
