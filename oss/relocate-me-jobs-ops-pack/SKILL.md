---
name: relocate-me-jobs-ops
description: "Audit, diff and shortlist Relocate.me-style relocation job snapshots with the local relocate-ops CLI. Use when asked to review new, closed or changed relocation roles or to filter visa-sponsored jobs from a CSV export; no upload, account or API key."
---

# Relocate.me Jobs Ops (relocate-ops)

A local, zero-dependency Python CLI that validates a relocation job snapshot, compares two snapshots into a manual change review and shortlists roles by country, visa sponsorship, remote status and salary. It is the free open-source starter for the Relocate.me Jobs Ops Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/relocate-me-jobs-ops-pack
- Docs: https://benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack/
- Paid ops pack ($79 one-time): https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=github_oss&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a CSV or JSON export of Relocate.me-style relocation roles and wants to:

- validate the rows and list missing ids, bad booleans, bad salaries, bad URLs, bad dates or bad currency codes;
- compare an old and a new snapshot and review which roles were added, closed or changed;
- shortlist visa-sponsored, remote or country-specific roles above a salary threshold;
- model the time saved and payback for the $79 ops pack.

Do not use it for scraping job boards, sending email or changing an ATS. It is read-only analysis on local files.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack
python3 relocate_ops.py audit examples/sample_jobs.csv
python3 relocate_ops.py review examples/sample_jobs.csv examples/sample_jobs_next.csv --out out
python3 relocate_ops.py shortlist examples/sample_jobs.csv --country DE --visa-only --min-salary 70000 --currency EUR
python3 relocate_ops.py payback
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss/relocate-me-jobs-ops-pack` if you want `relocate-ops` on PATH.

## Input schema

Core columns: `job_id`, `title`, `employer`, `country`, `city`, `remote`, `visa_sponsorship`, `salary`, `currency`, `url`, `posted_at`, `closes_at`, `captured_at`, `source`. Common header aliases are accepted, including the paid pack's 5-column schema `id, entity_name, metric_value, currency, captured_at`.

Use `--strict` with `audit` or `review` to exit 1 when any duplicate or warning exists.

## Change review rules

`review` compares accepted rows by `job_id` and classifies each role as `new`, `closed`, `changed` or `unchanged`. Tracked fields are `title`, `employer`, `country`, `city`, `remote`, `visa_sponsorship`, `salary`, `currency`, `url`, `posted_at`, `closes_at` and `source`. `captured_at` is ignored so a fresh fetch timestamp does not create a false change. The command writes `changes.json`, `changes.csv`, `review.md` and `report.json`.

## Output

`audit` prints `accepted`, `duplicates`, `rows_read`, `warnings_count`, `warning_counts`, `country_counts`, `currency_counts`, `remote_counts`, `visa_counts`, `warnings` and `duplicate_rows`.

`shortlist --format json` returns `count`, `filters` and `jobs`. Boolean fields are JSON booleans in `changes.json` and `audit` output, and lowercase `true`/`false` in CSV files.

`payback` returns `inputs`, `monthly_time_value_usd`, `monthly_benefit_usd`, `payback_days`, `first_year_net_usd` and `pack_url`. Defaults: 5 hours saved weekly, $45 per hour, $0 per month replaced SaaS, $79 pack price, $975.00 monthly benefit, 2.43 days payback, $11,621.00 first-year net.

## Boundaries

- Amounts use one currency per row and are not converted.
- The free starter does not scrape job boards, schedule runs, write to Google Sheets or sync Notion.
- The paid Relocate.me Jobs Ops Pack provides the 3-node n8n workflow, 500-row dataset, Notion workspace blueprint, ROI calculator and setup playbook.
