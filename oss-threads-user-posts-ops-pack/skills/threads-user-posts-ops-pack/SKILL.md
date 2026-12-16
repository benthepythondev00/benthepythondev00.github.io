---
name: threads-user-posts-ops-pack
description: "Audit a Threads user posts CSV or JSON export for engagement, operational flags and data gaps, and flag material metric changes with a zero-dependency Python CLI and local JSON API. Use when a social or dev data team asks which Threads posts are underperforming, which metrics moved at or above a threshold, or how to clean a Threads export. Free MIT starter for the Threads User Posts Ops Pack."
---

# Threads User Posts Ops CLI

Review a Threads post export without uploading it to a service. `threads_ops.py` from the [Threads User Posts starter](https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter) reads a CSV or JSON file, validates every row, computes engagement metrics, flags operational gaps and writes an enriched CSV plus a Markdown summary or JSON. A second command reviews metric observations in the 5-column change schema.

## When to use

Use this when a user wants to review their own Threads user posts export: total engagement, engagement rate from views, days since posting, engagement per day, high-engagement posts, zero-engagement posts, missing views, future timestamps, replies and reposts. Use it for spreadsheets and CSV or JSON exports. Use the `changes` command when they have metric observations over time in the schema `id, entity_name, metric_value, currency, captured_at` and need material percent changes flagged.

Not for: scraping Threads, calling Meta APIs, reading cookies, posting content, sending messages, follower demographics or ad spend. The tool only computes from rows the user supplies and makes no network call.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter.git
cd threads-user-posts-ops-pack-starter
python3 threads_ops.py audit your-posts.csv --as-of 2026-12-15 --csv reports/audit.csv --md reports/summary.md
python3 threads_ops.py changes your-observations.csv --threshold 10 --json reports/changes.json
python3 threads_ops.py payback
```

Audit input columns: `post_id`, `username` and `posted_at` are required. Optional columns: `record_type`, `likes`, `replies`, `reposts`, `quotes`, `shares`, `views`, `text`, `url`, `is_reply`, `is_repost`, plus any descriptive columns, which are preserved in the enriched CSV. Header aliases are matched case-insensitively.

Options: `--csv PATH` writes the enriched table, `--md PATH` writes the Markdown summary, `--json PATH` writes JSON, `--as-of YYYY-MM-DD` sets the reference date, `--high-engagement N` sets the high-engagement threshold (default 1000), `--min-rate PCT` sets the low engagement rate threshold (default 1.0), and `--quiet` suppresses the printed summary.

The committed sample audit prints:

```text
- As of: 2026-12-15
- Posts reviewed: 16
- Total engagement: 7,951 (likes 6,487, replies 763, reposts 515, quotes 112, shares 74)
- Average engagement per post: 496.94
- Weighted engagement rate: 1.01% (views: 786,500)
- High-engagement posts: 2
- Top post: TH-1004 (3,985)
```

## What it computes

- `total_engagement`: `likes + replies + reposts + quotes + shares`.
- `engagement_rate_pct`: `total_engagement / views * 100`, rounded to 2 decimals. Blank when `views` is 0.
- `days_since_post`: `--as-of` date minus the post date in days. Negative for a future post.
- `engagement_per_day`: `total_engagement / max(days_since_post, 1)`, rounded to 2 decimals. Blank when the date is after `--as-of`.
- `flags`: comma-separated values from `future_post`, `zero_engagement`, `no_views`, `low_engagement_rate`, `high_engagement`, `reply_post`, `repost`.

Record types: `post`, `reply`, `repost`. Unknown values stop the run with the CSV line number. Blank `record_type` is derived from `is_reply` and `is_repost`. Invalid numbers or dates stop the run with the CSV line number and exit code 2 before any output file is written. Duplicate `post_id` values are rejected.

## Change review rules

`changes` reads `id`, `entity_name`, `metric_value`, `currency`, `captured_at`. Group by `(id, currency)`, sort by `captured_at`, and compare consecutive observations: `change_percent = (value - previous) / previous * 100`, rounded to 2 decimals. A change is material when the absolute percent change is at or above `--threshold` (default 10). Duplicate rows at the same timestamp with the same value are ignored and counted; conflicting values at the same timestamp stop the run with the line number. `metric_value` must be a finite number greater than 0. Currencies must be 3-letter codes.

On the committed `examples/pack_schema_sample.csv` at threshold 10: 9 observations, 3 series, 6 comparisons, 4 material changes (2 up, 2 down), top increase +20.00%, top decrease -25.45%.

## Local JSON API

Start a read-only local server for n8n or scripts:

```bash
python3 threads_ops.py serve examples/threads_posts.csv --port 8765 --as-of 2026-12-15
curl -sS http://127.0.0.1:8765/posts
```

Routes: `GET /posts`, `GET /posts/{post_id}`, `GET /summary`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Payback defaults

`python3 threads_ops.py payback` uses 600 records per month, $65 per hour, 1 minute saved per record, $50 monthly cost and a $59 pack price. That gives 10.00 hours saved, $650.00 labor savings, $600.00 net monthly savings, 2.95 day payback and $7,141.00 first-year net. Override with `--monthly-records`, `--hourly-rate`, `--minutes-saved-per-record`, `--monthly-cost` and `--pack-price`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Limits

The example rows are fictional. The CLI does not scrape Threads, call Meta APIs, read cookies, send messages or store data. It does not verify post counts against a live account and is not affiliated with Meta or Threads. Flag thresholds are operational heuristics. Text beginning with `=`, `+`, `-` or `@` can be treated as a formula by spreadsheet apps.

## Paid pack

The $59 one-time [Threads User Posts Ops Pack](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=agent_skill&utm_medium=skill_md&utm_campaign=threads-user-posts-ops-pack) adds a 400-row structured sample dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook. Source repository: https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter.
