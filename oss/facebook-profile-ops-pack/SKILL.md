---
name: facebook-profile-ops
description: Audit a Facebook Page or profile export (CSV or JSON) with a free Python CLI and local JSON API. Normalizes headers, merges duplicates, computes a 0-100 completeness score, engagement rate and grade, flags missing fields, stale or inactive profiles and bad contact data. Use when a marketing, growth or data team needs a clean Facebook profile worklist or a repeatable QA report before loading an export into n8n, Notion or Google Sheets.
---

# Facebook Profile Ops (free starter CLI)

`facebook_profile_ops.py` is a Python 3.9+ standard-library CLI and local read-only HTTP API that turns raw Facebook Page or profile exports into a scored operations worklist. No account, API key, Facebook login or network call.

- Free CLI docs: https://github.com/benthepythondev00/oss-facebook-profile-ops-pack/blob/main/README.md
- Source: https://github.com/benthepythondev00/oss-facebook-profile-ops-pack
- Paid sibling pack ($59 one-time: 3-node n8n workflow, 400-row sample dataset, Notion blueprint, ROI calculator, setup playbook): https://benthepythondev.gumroad.com/l/kltowm?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a Facebook Page or profile export (CSV or JSON) and wants to validate it, merge duplicates, score profile completeness, compute engagement rate, or produce an enriched CSV, Notion handoff CSV, JSONL and summary report. It accepts both a normal Facebook export and the 5-column schema from the Facebook Profile Ops Pack (`id, entity_name, metric_value, currency, captured_at`).

Not for: scraping Facebook, logging in to an account, calling the Meta Graph API, sending messages or managing ad spend.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-facebook-profile-ops-pack.git
cd oss-facebook-profile-ops-pack
python3 facebook_profile_ops.py normalize path/to/profiles.csv --out reports
```

The command prints a one-line JSON summary and writes `profiles_enriched.csv`, `profiles.jsonl`, `notion_handoff.csv`, `duplicates.csv`, `report.json` and `report.md` into `reports/`.

Audit only, no files written:

```bash
python3 facebook_profile_ops.py audit path/to/profiles.csv --as-of 2026-12-15
```

Start the local JSON API:

```bash
python3 facebook_profile_ops.py serve examples/sample_profiles.csv --port 8765
```

Routes: `GET /profiles` (filters `flag`, `category`, `grade`, `q`, `min_followers`, `max_followers`, `limit`, `offset`), `GET /profiles/{profile_id}`, `GET /summary`, `GET /schema`, `GET /health`.

Model the pack payback assumptions:

```bash
python3 facebook_profile_ops.py payback
```

Add `--strict` to `normalize` or `audit` to exit 1 when duplicates or warnings exist.

## Input schema

Required: at least one of `profile_id`, `username`, `profile_url` or `profile_name`. Common aliases are accepted case-insensitively (`id`, `entity_name`, `name`, `handle`, `url`, `page_url`, `followers_count`, `fans`, `fan_count`, `metric_value`, `likes_count`, `posts`, `avg_reactions`, `avg_comments`, `avg_shares`, `is_verified`, `website_url`, `email`, `phone`, `last_posted_at`, `captured_at`, `currency`). Extra columns are preserved in the enriched CSV and JSON `extra` object.

Pack schema mapping: `id` to `profile_id`, `entity_name` to `profile_name`, `metric_value` to `followers`, `currency` to `currency`, `captured_at` to `captured_at`.

## Scoring rules

Completeness weights: `profile_url` 15, `username` 10, `category` 10, `followers > 0` 10, `posts_count > 0` 5, valid contact channel 15, last post within 30 days 15, followers and engagement metrics present 10, `verified` is `yes` 10. Total 100.

Grades: A 90-100, B 75-89, C 60-74, D 40-59, F below 40.

Formulas: `avg_interactions` is the sum of non-blank `avg_post_reactions`, `avg_post_comments` and `avg_post_shares` rounded to 2 decimals; `engagement_rate_pct` is `avg_interactions / followers * 100` rounded to 2 decimals and blank when followers is missing or 0; `days_since_last_post` is `as_of - last_post_date`.

Flags: `missing_profile_url`, `missing_username`, `missing_category`, `missing_followers`, `missing_engagement_metrics`, `low_engagement`, `missing_contact`, `no_post_date`, `stale_profile`, `inactive_profile`, `unverified_profile`, `invalid_email`, `invalid_website`.

## Limits

- Computes only from the CSV or JSON supplied by the user.
- Scores and flags are transparent operational heuristics, not Meta ranking factors.
- Bad numbers, dates or profile URLs stop the run with the row line number and exit code 2 before any file is written.
- Sample rows are fictional. Do not put access tokens, credentials or personal data the team has no rights to process in the input.
