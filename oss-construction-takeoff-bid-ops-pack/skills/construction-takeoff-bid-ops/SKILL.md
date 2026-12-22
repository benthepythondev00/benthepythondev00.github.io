---
name: construction-takeoff-bid-ops
description: "Validate a construction bid log CSV, calculate weighted pipeline, deadlines, win rate and takeoff margin, review consecutive bid revision changes at or above 10 percent, route a bid revision worksheet and resolve a time budget workbook with the zero-dependency Python CLI takeoffops and local JSON API. Free MIT starter for the Construction Takeoff & Bid Tracking Ops Pack."
---

# Construction Takeoff & Bid Tracking Ops CLI (takeoffops)

Review construction bid logs and bid revision changes locally without uploading estimating records. `takeoffops` from the [Construction Takeoff & Bid Tracking Ops Pack starter](https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack) reads CSV files, validates every row, calculates weighted pipeline, deadlines, win rate and takeoff margin, compares consecutive bid amount readings by `id` and unit, flags changes at or above threshold, routes a bid revision worksheet and resolves a time budget workbook. It also serves reviewed revision rows over a local read-only JSON API.

- Public Postman workspace: https://www.postman.com/benthepythondev0/construction-takeoff-bid-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-construction-takeoff-bid-ops-pack/construction-takeoff-bid-ops

## When to use

Use this skill when an estimating, preconstruction or bid-desk team asks to:
- Flag consecutive bid amount changes at or above 10 percent in either direction by ID and unit (inclusive threshold).
- Validate a construction bid log CSV and calculate active bid value, weighted pipeline, deadline urgency, win rate and takeoff margin.
- Route bid revision worksheet rows to `Scope Review`, `Addendum Check` or `Ready` using trade match, scope match and addendum checked flags.
- Compute monthly time savings, payback days and first-year net against the $139 pack price.
- Check the 5-column paid schema (`id, entity_name, metric_value, currency, captured_at`) before importing it into n8n, Notion or a spreadsheet.

Not for: measuring PDF drawings, performing a takeoff from plans, approving a bid, connecting to a live bid feed, sending customer email or running hosted cron syncs. The tool processes local rows only and makes no network call.

## Run it

Requires Python 3.9 or newer. Standard library only.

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

## Input schema

### Bid revision review (`review` and `serve`)

Required columns: `id`, `metric_value`, `captured_at`, plus one of `unit` or `currency`. Optional: `entity_name` and the other of `unit` or `currency`. Header aliases are matched case-insensitively with spaces, hyphens and slashes normalized to underscores.

- `metric_value` must be a finite number greater than 0.
- `captured_at` must be `YYYY-MM-DD` or an ISO 8601 datetime with a time zone. Naive datetimes are rejected.
- `unit` defaults to the uppercased `currency` when `unit` is blank or absent.
- The paid pack 5-column schema `id, entity_name, metric_value, currency, captured_at` loads directly.

### Bid log (`validate`, `pipeline`, `deadlines`, `takeoff`)

Required columns: `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. Optional: `stage`, `due_date`, `probability_pct`, `estimator`, `takeoff_qty`, `unit`, `unit_cost`, `notes`. Active stages are `invited`, `takeoff` and `submitted`; decided stages are `awarded` and `lost`. Active rows need `due_date` when the CSV includes that column. `takeoff_qty` and `unit_cost` must be set together or both blank. One currency per file.

### Bid revision worksheet (`worksheet`)

Required columns: `revision_id`, `bid_package`, `trade_match`, `scope_match`, `addendum_checked`. Optional: `expected_status`. Flag fields accept `0` or `1` (also `true`/`false` and `yes`/`no`).

## Rules

- Readings are grouped by `(id, unit)` and sorted by `captured_at` in UTC.
- `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals.
- Material changes have `abs(change_percent) >= threshold` (inclusive, default 10).
- Exact duplicates at the same `(id, unit, captured_at)` with the same entity name and value are skipped and counted. Conflicting values at the same timestamp, naive timestamps, non-positive values or missing columns stop the run with the line number and exit code 2 before writing any output file.
- Worksheet routing order: `trade_match = 0` or `scope_match = 0` -> `Scope Review`; otherwise `addendum_checked = 0` -> `Addendum Check`; otherwise `Ready`. A package with more than one revision adds `shared_package`; a status mismatch with `expected_status` adds `expected_mismatch`.
- Weighted pipeline sums `metric_value * probability / 100` for active bids. Probability is the row's `probability_pct` when set, otherwise the stage default from `bid-config.json` (`invited` 10, `takeoff` 25, `submitted` 50). Overdue bids have a `due_date` before the as-of date. Win rate is awarded bids divided by awarded plus lost bids, blank when nothing is decided.
- Takeoff cost is `takeoff_qty * unit_cost`. Margin is `metric_value - takeoff_cost`. Negative-margin rows are flagged before ok rows.
- The time budget resolver accepts only cell references, numbers, parentheses and `+ - * /`; it is not a full spreadsheet engine.

## What it computes

Committed 4-row Level 2 framing 1 sample (`examples/bid_revision_sample.csv`):
- Observations: 4, Series: 1, Comparisons: 3, Material changes: 2, Within threshold: 1, Duplicate observations skipped: 0
- Material changes: 18,000 USD on 2026-12-02 (+20.00% from 15,000 USD) and 13,500 USD on 2026-12-04 (-25.00% from 18,000 USD). The flat 18,000 USD reading is within threshold.

Committed 12-row sample (`examples/sample_observations.csv`):
- Observations: 11, Series: 3, Comparisons: 8, Material changes: 4, Within threshold: 4, Duplicate observations skipped: 1
- Top increase: `level-2-framing-1 +20.00%`; top decrease: `level-2-framing-1 -25.00%`; includes exact +10.00% and -10.00% boundary cases.

Committed 20-bid bid log (`templates/bid-log.csv`, as of 2026-12-15):
- Active bid value: $7,957,500.00; weighted pipeline: $2,316,025.00; win rate: 50.00%; takeoff margin: $1,047,890.00 (12.96%) across 18 covered bids; one negative-margin bid (BID-417).

Committed 5-row worksheet (`examples/revision_worksheet.csv`):
- Revisions reviewed: 5, bid packages: 4, shared packages: 1, statuses: Scope Review 2, Addendum Check 1, Ready 2, expected status mismatches: 1.

Committed time budget with `minutes_saved=5` and `monthly_expenses_usd=50`:
- 10.00 hours saved per month, $300.00 labor savings, $250.00 net monthly savings, 16.68 payback days and $2,861.00 first-year net against the $139 pack.

## Local JSON API (`serve`)

```bash
python3 -m takeoffops serve examples/sample_observations.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /observations`, `GET /observations/{id}`, `GET /series`, `GET /changes`. The server binds `127.0.0.1` only; unknown paths return JSON 404, invalid query values return JSON 400 and non-GET methods return JSON 405 with `allowed: ["GET"]`. OpenAPI 3.1: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Limits

Sample rows are fictional. The CLI makes no network calls, connects to no live bid feed, estimating provider or n8n instance, and stores no data remotely. Local API binds `127.0.0.1` only without authentication.

## Paid manual kit

The $139 one-time [Construction Takeoff & Bid Tracking Ops Pack](https://benthepythondev.gumroad.com/l/noheb?utm_source=skill_md&utm_medium=skill_md&utm_campaign=factory_bundles) (sold on Gumroad as Construction bid revision review for n8n, manual kit) adds 550 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator, a setup guide and the START-HERE archive. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance. Source repository: https://github.com/benthepythondev00/oss-construction-takeoff-bid-ops-pack.
