---
name: tiktok-profile-ops-pack
description: "Audit TikTok profile snapshots from a CSV or JSON export: validate rows, compute likes per video, average view rate, average like rate and posting recency, flag data gaps and stale profiles, review material percent changes between snapshots, and serve scored rows from a local read-only JSON API. Use when a user asks which TikTok profiles need review, which profile metrics moved past a threshold, or whether a profile export is clean before an n8n workflow or spreadsheet. Free MIT starter for the TikTok Profile Ops Pack."
---

# TikTok Profile Snapshot Audit CLI

Audit TikTok profile snapshots without uploading data to a service. `tiktok_ops.py` from the [TikTok Profile Ops Pack starter](https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack) reads a CSV or JSON file, validates every row, computes rates, flags data gaps and stale profiles, and writes an enriched CSV, a Markdown summary or JSON. A second command reviews metric observations in the 5-column change schema and flags material percent changes.

## When to use

Use this when a user wants to review their own TikTok profile snapshots: which profiles are missing follower or view data, which have low average views per follower, which have gone stale, which changed by more than a threshold, or whether a CSV is ready for an n8n workflow or spreadsheet. Use it for exports from an analytics tool, a scraper or a manual snapshot sheet.

Not for: logging in to TikTok, scraping profiles, calling TikTok APIs, predicting virality, buying ads or writing captions. The tool computes only from rows the user supplies. All example rows are fictional.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack.git
cd oss-tiktok-profile-ops-pack
python3 tiktok_ops.py audit examples/profile_snapshots.csv --as-of 2026-12-15 --csv reports/audit.csv --md reports/summary.md --json reports/report.json
python3 tiktok_ops.py changes examples/pack_schema_sample.csv --threshold 10 --json reports/changes.json
python3 tiktok_ops.py payback
```

Audit input columns: `profile_id`, `username` and `captured_at` are required. Optional columns are `display_name`, `profile_url`, `followers`, `following`, `likes`, `videos`, `avg_views`, `avg_likes`, `verified`, `last_post_date` and `bio`. Extra columns are preserved. Header aliases such as `id`, `handle`, `follower_count` and `views_per_video` are matched case-insensitively.

Options for `audit`: `--as-of YYYY-MM-DD` (default today UTC), `--high-views N` (default 100000), `--min-view-rate PCT` (default 20.0), `--stale-days N` (default 30), `--csv PATH`, `--md PATH`, `--json PATH` and `--quiet`. `changes` accepts `--threshold PCT` (default 10) and the same output flags. Run `audit --quiet` to validate without printing. `scaffold DIR` copies the example CSVs into a workspace.

## Computed columns

- `likes_per_video`: `likes / videos`, rounded to 2 decimals. Blank when `videos` is 0 or missing.
- `avg_view_rate_pct`: `avg_views / followers * 100`, rounded to 2 decimals. Blank when `followers` is 0 or missing.
- `avg_like_rate_pct`: `avg_likes / avg_views * 100`, rounded to 2 decimals. Blank when `avg_views` is 0 or missing.
- `days_since_last_post`: `as_of` minus `last_post_date` in days. Blank when no post date is supplied.
- `flags`: comma-separated values from `future_post_date`, `missing_profile_url`, `invalid_profile_url`, `missing_followers`, `zero_followers`, `missing_videos`, `zero_videos`, `missing_avg_views`, `low_view_rate`, `high_views`, `no_post_date`, `stale_profile` and `inactive_profile`.

`stale_profile` is 1 to 90 days past `--stale-days` (default 30) and `inactive_profile` is more than 90 days. A future `last_post_date` gets `future_post_date` instead. `low_view_rate` fires when a view rate is computable and below `--min-view-rate`. `high_views` fires when `avg_views` is at or above `--high-views`. A missing count is never guessed as 0.

Invalid numbers, dates, yes/no values or URLs, missing required columns, and conflicting snapshots for one `profile_id` at one `captured_at` stop the run with the CSV line number and exit code 2 before any output file is written. Exact duplicate snapshots are ignored and counted.

## Change review (5-column pack schema)

Required columns: `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. Group observations by `(id, currency)` and sort by `captured_at`. `change_percent = (value - previous) / previous * 100`, rounded half-up to 2 decimals. A change is material when the absolute percent change is at or above `--threshold` (default 10). `metric_value` must be greater than 0. `captured_at` must be ISO 8601 and may be a date or datetime. Exact duplicates at one timestamp are ignored and counted; conflicting values at one timestamp stop the run with the line number.

The `currency` field is a 1 to 12 character unit code such as `USD`, `VIEWS` or `AVG_VIEWS`. It groups series; compare only observations in one unit.

## Local JSON API

Start a read-only local server for n8n or scripts:

```bash
python3 tiktok_ops.py serve examples/profile_snapshots.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Routes: `GET /profiles`, `GET /profiles/{profile_id}`, `GET /summary`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 tiktok_ops.py audit examples/profile_snapshots.csv --as-of 2026-12-15 --quiet
```

## Limits

The sample rows are fictional. The CLI does not connect to TikTok, scrape profiles, call external services or verify platform numbers. View and like rates are computed from the averages the user supplies, not from individual videos. Flag thresholds are operational heuristics you control, not platform rules. Not affiliated with TikTok or ByteDance.

## Full pack

The paid [TikTok Profile Ops Pack](https://benthepythondev.gumroad.com/l/zookrm?utm_source=github_oss&utm_medium=skill_md&utm_campaign=tiktok-profile-ops-pack) is $59 one time on Gumroad. It adds the 400-row synthetic dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.
