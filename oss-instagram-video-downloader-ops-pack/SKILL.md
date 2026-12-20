---
name: instagram-video-downloader-ops-pack
description: "Review exported Instagram video-play counts from a CSV or JSON file: validate rows, group readings by id and unit, compare consecutive readings, flag changes at or above a threshold in either direction, resolve the raw-grid time budget workbook formula, and serve results from a local read-only JSON API. Use when a user asks which Instagram videos changed in plays, whether a video-play export is clean before an n8n workflow or spreadsheet, or how the pack time budget formula resolves. Free MIT starter for the Instagram Video Downloader Ops Pack."
---

# Instagram Video Insights Change Review CLI

Review Instagram video-play counts without uploading data to a service. `reelops.py` from the [Instagram Video Downloader Ops Pack starter](https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack) reads a CSV or JSON export, validates every row, compares consecutive readings by `id` and `unit`, and writes a flags CSV, a Markdown review or a JSON report. A second command resolves the raw-grid time budget workbook, and a local read-only JSON API serves the same data.

## When to use

Use this when a user wants to review exported Instagram video-play counts: which videos moved by 10% or more in either direction, which export rows are invalid or conflicting, whether an export is ready for an n8n workflow or spreadsheet, or whether the pack time budget formula resolves to the expected value. Use it with exports from your own analytics tool or a manual observations sheet.

Not for: logging in to Instagram, scraping pages, downloading videos, calling APIs, scheduling syncs or editing a Google Sheet. The tool computes only from rows the user supplies. All sample rows are fictional.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack.git
cd oss-instagram-video-downloader-ops-pack
python3 reelops.py review examples/studio_reel_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/report.json
python3 reelops.py review examples/sample_observations.csv --threshold 10 --quiet --strict
python3 reelops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 reelops.py serve examples/studio_reel_sample.csv --port 8765
```

On `examples/studio_reel_sample.csv`, the review reports 4 observations, 1 series, 3 comparisons and 2 material changes: sample-1 +20.00% and sample-1 -25.00%. `reports/flags.csv` matches `examples/expected_flags.csv`. On `examples/sample_observations.csv`, it reports 12 observations, 3 series, 9 comparisons and 5 material changes (3 up, 2 down), including the +10.00% and -10.00% inclusive threshold cases. The budget example returns `net_usd: 250.0`.

Options for `review`: `--threshold PCT` (default 10), `--csv PATH`, `--md PATH`, `--json PATH`, `--quiet` and `--strict` (exit 1 when at least one material change is flagged). `budget` accepts `--set LABEL=VALUE` (repeatable), `--json PATH` and `--quiet`. `serve` accepts `--port` (default 8765) and `--threshold`. `scaffold DIR [--force]` copies the example CSV files into a workspace.

## Input schema

Required columns: `id`, `entity_name`, `video_plays`, `unit` and `captured_at`. Header aliases such as `series_id`, `video_id`, `title`, `plays`, `views`, `metric_value`, `timestamp` and `snapshot_date` are matched case-insensitively, with spaces, hyphens and slashes treated as underscores.

- `video_plays` must be a finite number greater than 0.
- `captured_at` must be an ISO 8601 timestamp with a time zone, for example `2026-01-02T09:00:00Z`.
- Readings are grouped by `(id, unit)` and ordered by `captured_at` in UTC. Compare equal time windows and separate promoted plays when you prepare an export.
- Exact duplicate readings at one timestamp are skipped and counted. Conflicting values at one `id`, `unit` and timestamp stop the run with the line number and exit code 2 before any output file is written.
- `INPUT` may be `.csv`, `.json` or `.jsonl`, or `-` for stdin. JSON may be a list or an object with a `rows`, `observations`, `data` or `items` array.

## What it computes

`change_percent = (video_plays - previous) / previous * 100`, rounded half-up to 2 decimals. Each consecutive pair in a series is one comparison. A change is material when its absolute percent change is at or above `--threshold` (default 10) in either direction; the threshold is inclusive. `direction` is `increase`, `decrease` or `flat`.

The flags CSV columns are `id,entity_name,video_plays,unit,captured_at,previous,change_percent`, matching the pack expected flags file. The Markdown review reports counts, top increase, top decrease and a table of material changes. The JSON report includes `generated_by`, `product`, `threshold_percent`, `summary`, `series`, `changes` and `attribution`.

`budget` reads a raw CSV grid by cell coordinates and evaluates arithmetic formulas with `+ - * /` and parentheses. It rejects circular references and other operations with exit code 2. The pack template formula `=B2*B3/60*B4-B5` resolves to `net_usd: 0.0` with default inputs and `250.0` with `minutes_saved=5` and `monthly_expenses_usd=50`.

## Local JSON API

Start a read-only local server:

```bash
python3 reelops.py serve examples/studio_reel_sample.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /observations`, `GET /observations/{id}`, `GET /series`, `GET /changes`. Unknown paths return JSON 404; non-GET methods return JSON 405 with `allowed: ["GET"]`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 reelops.py review examples/studio_reel_sample.csv --threshold 10 --quiet
python3 reelops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50 --quiet
```

## Limits

The sample rows are fictional. The CLI does not connect to Instagram, scrape pages, call external services, download videos or read private accounts. It computes only from the rows supplied. The threshold is an operational review rule you control, not a platform rule. Not affiliated with Instagram or Meta.

## Full pack

The paid [Instagram Video Downloader Ops Pack](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=github_oss&utm_medium=skill_md&utm_campaign=instagram-video-downloader-ops-pack) is $59 one time on Gumroad with a 60-day money-back guarantee. It is a manual n8n video insights review kit with an inactive 3-node n8n workflow, 400 synthetic observations, expected flags, a review worksheet, a time budget calculator and a setup guide. It reviews exported video-play counts and does not download Instagram videos, scrape live data or include a scheduled sync or connected Google Sheets integration.
