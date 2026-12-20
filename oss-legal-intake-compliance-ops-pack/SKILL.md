---
name: legal-intake-compliance-ops
description: "Review legal intake backlog observations and route incomplete matter intake submissions with a zero-dependency Python CLI and local JSON API. Flags changes at or above 10 percent per id and unit, checks the Duplicate/Form/Assign/Review worksheet rule and serves reviewed rows locally. Use when asked to review a legal intake backlog CSV, compare consecutive pending-review counts, route intake submissions or validate a matter intake worksheet. Free MIT starter for the Legal Intake & Compliance Ops Pack."
---

# Legal Intake Backlog Review (free starter CLI)

`intakeops.py` is a Python 3.9+ standard-library CLI and local read-only HTTP API that turns a legal intake backlog observation CSV or JSON export into reviewed rows with previous values, change percent, direction, 10 percent material-change flags, matter intake routing queues and per-series summaries. No account, API key, n8n login or network call.

- Free CLI docs: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack/blob/main/README.md
- Source: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/legal-intake-compliance-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-legal-intake-compliance-ops-pack/legal-intake-compliance-ops
- Paid manual kit ($129 one-time, 400 synthetic observations, inactive 3-node n8n workflow with four built-in observations that run without credentials, expected CSV with two flags, matter intake review worksheet, time budget calculator and setup guide): https://benthepythondev.gumroad.com/l/umnkgs?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-legal-intake-compliance-ops-pack

## When to use

Use this skill when the user has legal intake backlog readings in a CSV or JSON file, for example pending reviews per intake team or queue, and wants to validate the rows, compare consecutive readings per id and unit, flag changes at or above a percent threshold in either direction, route incomplete matter intake submissions with the Duplicate/Form/Assign/Review rule, or query the reviewed rows from a local JSON API. It accepts the 5-column schema from the paid kit (`id, entity_name, metric_value, currency, captured_at`).

Not for: performing conflicts checks, verifying identities, establishing compliance, providing legal advice, connecting to a practice-management system, scraping court records or making staffing decisions. The tool only computes from rows the user supplies.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack.git
cd oss-legal-intake-compliance-ops-pack
python3 intakeops.py review path/to/observations.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/report.json
python3 intakeops.py route path/to/intake_worksheet.csv --csv reports/queues.csv --md reports/queues.md --json reports/queues.json
python3 intakeops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 intakeops.py serve examples/intake_team_sample.csv --port 8765
```

`scaffold DIR` copies the example CSV files. `serve` starts the local JSON API.

## Input schema

Required columns for `review`: `id`, `metric_value` and `captured_at`. Optional columns: `entity_name` (defaults to `id`), `unit` and `currency` (uppercased and used as the unit when `unit` is absent, then `default`). Extra columns are ignored.

| Column | Required | Notes |
| --- | --- | --- |
| `id` | yes | Stable series id, for example an intake team or queue id. |
| `metric_value` | yes | Finite number greater than 0. Plain, comma grouped or dollar prefixed values accepted. |
| `captured_at` | yes | `YYYY-MM-DD` or ISO 8601 datetime with timezone (`Z` or `+/-HH:MM`). Naive datetimes rejected. |
| `entity_name` | no | Display name, held constant inside one series. Defaults to `id`. |
| `unit` | no | Unit for the reading, for example `cases`; defaults to `currency`, then `default`. |
| `currency` | no | Uppercased; used as the unit only when `unit` is blank or absent. |

## What it computes

- Series are grouped by `id` and `unit` and sorted by `captured_at` in UTC. Input order is kept in the output.
- `previous` is the prior reading in the series; `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals.
- A change is material when the absolute raw percent change is at or above `--threshold`, default 10, in either direction. Computed changes use direction `increase`, `decrease` or `flat`.
- Exact duplicate readings at one timestamp and value are skipped and counted. Conflicting values at one timestamp in one series stop the run with the CSV line number and exit code 2.
- `entity_name` must stay constant inside one series; a change stops the run with the CSV line number and exit code 2.
- Flags CSV columns: `id,entity_name,metric_value,unit,captured_at,previous,change_percent`.

### Matter intake routing

`route` reads `submission`, `matter_ref`, `duplicate`, `form_complete`, `owner_assigned` and optional `expected_queue`. It applies the worksheet rule in order: `duplicate=1` goes to `Duplicate`; otherwise `form_complete=0` goes to `Form`; otherwise `owner_assigned=0` goes to `Assign`; otherwise `Review`. Submission ids must be unique. Shared matter references are reported and flagged `shared_matter`. An optional `expected_queue` is compared with the computed queue and mismatches are flagged `expected_mismatch`.

## Local JSON API

```bash
python3 intakeops.py serve examples/intake_team_sample.csv --port 8765
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /observations`, `GET /observations/{id}`, `GET /series`, `GET /changes`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 intakeops.py review examples/intake_team_sample.csv --threshold 10 --quiet
python3 intakeops.py route examples/intake_worksheet.csv --quiet
```

## Limits

Sample rows are fictional. The CLI does not perform conflicts checks, verify identities, establish compliance, provide legal advice, scrape court records or connect to n8n or a practice-management system. A flagged change is a signal to review, not a staffing or compliance verdict. The paid n8n workflow is a separate file and is not bundled here. Not affiliated with n8n, Gumroad, Notion or any legal software vendor; all names are trademarks of their owners.

## Full pack

The paid [Legal Intake & Compliance Ops Pack](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=agent-skill&utm_medium=skill-md-footer&utm_campaign=oss-legal-intake-compliance-ops-pack), sold as Legal intake backlog review for n8n (manual kit), is $129 one time. It adds 400 synthetic observations, an inactive 3-node n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a matter intake review worksheet, a time budget calculator and a setup guide, with no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration.
