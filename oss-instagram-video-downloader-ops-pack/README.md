# reelops: free Instagram video insights change-review CLI

Review an Instagram video-play export in one command. `reelops.py` is a zero-dependency Python 3.9+ CLI that validates every row of a CSV or JSON export, groups readings by `id` and `unit`, compares consecutive readings, flags changes at or above your threshold in either direction, and writes a flags CSV, a Markdown review or a JSON report. A second command resolves the raw-grid time budget workbook formula, and a local read-only HTTP API (`serve`) exposes the validated rows for n8n, Postman or a script.

This is the free MIT starter for the [Instagram Video Downloader Ops Pack](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=instagram-video-downloader-ops-pack) ($59 one-time, 60-day money-back guarantee). The paid pack is a manual n8n video insights review kit with an inactive 3-node n8n workflow, 400 synthetic observations, expected flags, a review worksheet, a time budget calculator and a setup guide. The kit reviews exported video-play counts. It does not download Instagram videos, scrape live data, run a scheduled sync or connect to Google Sheets.

- Source: https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack
- Postman workspace: https://www.postman.com/benthepythondev0/instagram-video-downloader-ops-pack-starter/overview
- License: MIT
- Version: 1.0.0 (verified 2026-12-20)

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys and no network calls.
- **Same review rule as the paid kit.** Compares consecutive readings by `id` and `unit` and flags changes of 10% or more in either direction. The committed 4-row sample produces the documented +20% and -25% flags.
- **Safe with bad data.** Invalid numbers, missing columns, naive timestamps and conflicting values at one timestamp stop the run with the line number and exit code 2 before any output file is written. Identical duplicate readings are skipped and counted.
- **Deterministic outputs.** The flags CSV has the same columns as the pack expected flags file, so you can diff them directly.
- **Time budget checker.** Resolves the raw-grid workbook formula `=B2*B3/60*B4-B5` from the pack calculator with optional input overrides.
- **Local JSON API.** `reelops.py serve` exposes `/health`, `/schema`, `/summary`, `/observations`, `/observations/{id}`, `/series` and `/changes` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow reviews an export on a schedule and uploads the CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack.git
cd oss-instagram-video-downloader-ops-pack
python3 reelops.py review examples/studio_reel_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/report.json
python3 reelops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 reelops.py serve examples/studio_reel_sample.csv --port 8765
```

On the included 4-row sample, the review reports:

```text
# Instagram Video Insights Change Review

- Threshold: 10%
- Observations: 4
- Series: 1
- Comparisons: 3
- Material changes: 2
- Within threshold: 1
- Duplicate observations skipped: 0
- Increases: 1, decreases: 1
- Top increase: sample-1 +20.00%
- Top decrease: sample-1 -25.00%

| ID | Entity | Unit | Captured at | Previous | Video plays | Change % |
| --- | --- | --- | --- | --- | --- | --- |
| sample-1 | Studio reel 1 | plays | 2026-01-02T09:00:00Z | 5,000 | 6,000 | +20.00% |
| sample-1 | Studio reel 1 | plays | 2026-01-04T09:00:00Z | 6,000 | 4,500 | -25.00% |
```

`reports/flags.csv` matches `examples/expected_flags.csv`:

```csv
id,entity_name,video_plays,unit,captured_at,previous,change_percent
sample-1,Studio reel 1,6000,plays,2026-01-02T09:00:00Z,5000,20
sample-1,Studio reel 1,4500,plays,2026-01-04T09:00:00Z,6000,-25
```

The 12-row `examples/sample_observations.csv` has 3 series, 9 comparisons, 5 material changes (3 up, 2 down), 4 within threshold, top increase `reel-101` +20.00% and top decrease `reel-101` -25.00%. It includes an exact 10% boundary case (`reel-102` +10.00%) and a -10.00% case (`post-201`). The committed files in `examples/` are verified by the tests and fail if any number drifts.

The budget command prints `net_usd: 0.0` with the default template inputs and `net_usd: 250.0` with `monthly_reviews=120`, `minutes_saved=5`, `hourly_cost_usd=30` and `monthly_expenses_usd=50`, matching the pack calculator example.

## Commands

| Command | What it does |
| --- | --- |
| `review INPUT [--threshold PCT] [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Validate observations and flag material percent changes. Writes the flags CSV, Markdown review and JSON report when paths are given. `--strict` exits 1 when at least one material change is flagged. |
| `budget INPUT [--set LABEL=VALUE ...] [--json PATH] [--quiet]` | Resolve a raw-grid CSV workbook with cell references and the `+ - * /` operators. Override inputs by row label. |
| `serve INPUT [--port 8765] [--threshold PCT]` | Serve validated observations, series summaries and material changes from a local read-only JSON API on 127.0.0.1. |
| `scaffold DIR [--force]` | Copy the example CSV files into a workspace directory. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv`, `.json` or `.jsonl` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `observations`, `data` or `items` array.

## Input schema

The file needs a header row (or matching keys in JSON). Header names are matched case-insensitively, with spaces, hyphens and slashes treated as underscores. The five required columns are the pack observations schema:

| Column | Accepted headers | Notes |
| --- | --- | --- |
| `id` | `id`, `series_id`, `video_id`, `post_id`, `reel_id`, `entity_id`, `episode_id` | Stable across revisions. Combined with `unit` to form one series. |
| `entity_name` | `entity_name`, `name`, `video_title`, `title`, `label`, `entity` | Descriptive label shown in outputs. |
| `video_plays` | `video_plays`, `plays`, `views`, `metric_value`, `value`, `play_count`, `video_views` | Finite number greater than 0. |
| `unit` | `unit`, `metric_unit`, `currency`, `measure` | Readings with the same `id` but a different `unit` are separate series. Use one consistent unit per series, for example `plays`. |
| `captured_at` | `captured_at`, `timestamp`, `captured`, `date`, `time`, `snapshot_date`, `snapshot_at`, `recorded_at` | ISO 8601 timestamp with a time zone, for example `2026-01-02T09:00:00Z`. Values convert to UTC for ordering and display in the report. |

Extra columns are ignored. Compare equal time windows and separate promoted plays when you prepare an export.

## What it computes

- Readings are grouped by `(id, unit)` and ordered by `captured_at` in UTC.
- Each consecutive pair is one comparison. `change_percent = (video_plays - previous) / previous * 100`, rounded half-up to 2 decimals.
- A change is material when its absolute percent change is at or above `--threshold` (default 10) in either direction. The threshold is inclusive, so +10.00% and -10.00% are flagged.
- `direction` is `increase`, `decrease` or `flat`.
- Duplicate rows with the same `id`, `unit`, `captured_at` and `video_plays` are skipped and counted. Conflicting values at one timestamp stop the run with the line number and exit code 2.
- Zero, negative or non-numeric `video_plays` values, missing fields, bad timestamps and naive timestamps stop the run with the line number before any output file is written.

## Output files

| File | Contents |
| --- | --- |
| `review --csv PATH` | Material changes only, with the same columns as the pack expected flags file: `id,entity_name,video_plays,unit,captured_at,previous,change_percent`. |
| `review --md PATH` | Markdown review with counts, top changes and a table of material changes. |
| `review --json PATH` | Object with `generated_by`, `product`, `threshold_percent`, `summary`, `series`, `changes` and paid pack `attribution`. |
| `budget --json PATH` | Object with `generated_by`, `workbook`, `formula`, resolved `values` and paid pack `attribution`. |

All outputs are deterministic for the same input. The JSON report omits the full observation list; use the local API or your input file for row-level data.

## Local HTTP API

Start a read-only server over your observations:

```bash
python3 reelops.py serve examples/studio_reel_sample.csv --port 8765
```

Then call it:

```bash
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/schema
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/observations
curl -sS http://127.0.0.1:8765/observations/sample-1
curl -sS http://127.0.0.1:8765/series
curl -sS http://127.0.0.1:8765/changes
```

The server binds to `127.0.0.1` by default. It has no authentication and is meant for local automation, not public hosting. Unknown paths return JSON 404, and non-GET methods return JSON 405 with `allowed: ["GET"]`. The OpenAPI 3.1 spec is in [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is in [postman_collection.json](postman_collection.json). Import the collection, set `baseUrl` to your local server, and send the requests.

## Time budget workbook

`budget` reads a raw CSV grid like a spreadsheet, addressing cells by column letter and row number. The committed template is:

```csv
input,value
monthly_reviews,120
minutes_saved,0
hourly_cost_usd,30
monthly_expenses_usd,0
net_usd,=B2*B3/60*B4-B5
```

`python3 reelops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50` returns `net_usd: 250.0`. Only numbers, cell references, parentheses and `+ - * /` are accepted. Circular references and other operations stop with exit code 2.

## Use it in a GitHub Action

Copy [.github/workflows/reel-insights-review.yml](.github/workflows/reel-insights-review.yml) into your repository, point it at your own CSV, and run it manually or on a schedule. It uploads the flags CSV, the Markdown review and the JSON report as build artifacts.

## Limits and platform risk

The sample rows are fictional. This tool does not connect to Instagram, scrape pages, call external services, download media or read private accounts. It only computes from rows you supply. The 10% threshold is an operational review rule you control, not a platform rule. Instagram video-play exports can change shape; map your columns to the five required names before running a review. Not affiliated with Instagram or Meta.

## Files

`reelops.py`, `README.md`, `SKILL.md`, `skills/instagram-video-downloader-ops-pack/SKILL.md`, `llms.txt`, `openapi-3.1.json`, `postman_collection.json`, `context7.json`, `apis.json`, `LICENSE`, `.gitignore`, `examples/studio_reel_sample.csv`, `examples/expected_flags.csv`, `examples/time_budget_template.csv`, `examples/sample_observations.csv`, `examples/sample_flags.csv`, `examples/sample_review.json`, `examples/sample_summary.md`, `tests/test_reelops.py`, `.github/workflows/ci.yml` and `.github/workflows/reel-insights-review.yml`.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
python3 reelops.py review examples/studio_reel_sample.csv --threshold 10 --quiet
diff -u examples/expected_flags.csv reports/flags.csv
```

## Attribution

- Live product and checkout ($59 one-time, 60-day money-back guarantee): https://benthepythondev.gumroad.com/l/hngpcu?utm_source=github_oss&utm_medium=readme_footer&utm_campaign=instagram-video-downloader-ops-pack
- Source and docs: https://github.com/benthepythondev00/oss-instagram-video-downloader-ops-pack
- Postman workspace: https://www.postman.com/benthepythondev0/instagram-video-downloader-ops-pack-starter/overview
- OpenAPI 3.1: https://raw.githubusercontent.com/benthepythondev00/oss-instagram-video-downloader-ops-pack/main/openapi-3.1.json
- Agent skill: https://raw.githubusercontent.com/benthepythondev00/oss-instagram-video-downloader-ops-pack/main/SKILL.md
- Related live downloader API (separate product): https://api.market/store/benthepythondev/instagram-video-downloader
- Support: benthepythondev0@gmail.com
