---
name: arbeitsagentur-jobs-ops-pack
description: Free CLI that normalizes Arbeitsagentur job exports (CSV or JSON) into a duplicate-free alert feed, maps column aliases, flags bad salaries, timestamps, URLs and booleans, writes a Google Sheets-ready CSV and emits only new or changed jobs per monitor id. Use when a recruiting ops team needs to clean Bundesagentur fuer Arbeit job exports before an n8n, webhook or spreadsheet alert step.
---

# Arbeitsagentur Jobs Ops Pack (free starter CLI)

`job-ops` is a Python 3.11+ standard-library CLI that turns raw Arbeitsagentur job exports into a clean, duplicate-free feed. No account, API key or network call.

- Free CLI and docs: https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- Standalone repo: https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- Monorepo mirror: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/arbeitsagentur-jobs-ops-pack
- OpenAPI 3.1: `openapi-3.1.json` | Postman v2.1: `postman_collection.json` | APIs.json: `apis.json` | Context7: `context7.json`
- Localized metadata, landing copy docs and store listing drafts (de, es, fr, pt-BR, ja, ko): `i18n/README.md` and https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/README.md
- Paid sibling pack ($99 one-time, inactive 3-node n8n change-review workflow, 500 synthetic observations, expected flags, review worksheet, time budget calculator, setup guide): https://benthepythondev.gumroad.com/l/zepsx?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has an Arbeitsagentur or job-board export with mixed headers and needs one normalized file to import into n8n, Google Sheets, a webhook or an alert job. It supports job exports and the 5-column sample schema (`id, entity_name, metric_value, currency, captured_at`).

Not for: scraping job boards, sending outreach, calling an ATS API, storing job data in a hosted database, or replacing an n8n workflow.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
python3 job_ops.py normalize path/to/export.csv --out job-ops-out
```

The command prints a one-line JSON summary and writes `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv` and `report.json` into `job-ops-out/`.

Audit only, no files written:

```bash
python3 job_ops.py audit path/to/export.csv
```

Emit only new or changed jobs for a saved search:

```bash
python3 job_ops.py monitor path/to/export.csv --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
```

Model payback for the pack assumptions (4 hours saved per week, $65 per hour, $0 per month replaced SaaS, $99 pack price):

```bash
python3 job_ops.py payback
```

Serve normalized rows over a local read-only JSON HTTP API (`/health`, `/schema`, `/summary`, `/jobs`, `/jobs/{job_id}`):

```bash
python3 job_ops.py serve path/to/export.csv --port 8765
```

Add `--strict` to `normalize`, `audit` or `monitor` to exit 1 when there are duplicates or warnings.

## Input fields

Aliases accepted (case-insensitive, spaces, hyphens and underscores ignored): `job_id` (`id`, `reference`, `ref`), `title` (`job_title`, `position`), `occupation`, `employer` (`company`, `entity_name`), `city` (`location`), `region`, `remote` (`home_office_possible`), `remote_type`, `full_time`, `published_at`, `entry_date`, `url`, `salary` (`comp_amount`, `metric_value`), `currency`, `source`, `captured_at`.

Booleans accept true/false, 1/0, yes/no and ja/nein. Invalid values become false and are flagged.

## Output

`jobs_handoff.json` has `generated_by`, `count` and a `jobs` array with `job_id`, `title`, `occupation`, `employer`, `city`, `region`, `remote`, `remote_type`, `full_time`, `published_at`, `entry_date`, `url`, `salary`, `currency`, `source` and `captured_at`. `sheets.csv` uses the headers `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`.

`monitor` writes `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv` (with a `Change Type` column), `duplicates.csv` and `report.json`, and updates the state file atomically.

## Limits

- No scraping, no API calls, no email sending, no hosted storage.
- Invalid salaries, timestamps, dates, URLs and booleans are flagged and replaced with empty or false values; negative salaries are kept and flagged.
- Repeated `job_id` values are dropped after the first row and listed in `duplicates.csv`.
- The monitor fingerprint excludes `captured_at`, so a fresh fetch timestamp does not count as a job change.
- Output is deterministic for the same input.

## Attribution

- Free tool page: https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/
- Paid pack on Gumroad ($99 one-time): https://benthepythondev.gumroad.com/l/zepsx?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Localized metadata and store listings: https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/README.md
