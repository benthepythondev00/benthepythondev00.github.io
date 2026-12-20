---
name: cold-outbound-deliverability-icp-ops
description: "Review a hard-bounce or outbound delivery CSV with a zero-dependency Python CLI and local JSON API. Flags changes at or above 10 percent in either direction per id and unit, matches an expected flags CSV and serves reviewed rows locally. Use when asked to review outbound bounce readings, compare consecutive hard-bounce observations or validate a partner cohort CSV. Free MIT starter for the Cold Outbound Deliverability & ICP Ops Pack."
---

# Cold Outbound Delivery Review (free starter CLI)

`outbound_review.py` is a Python 3.9+ standard-library CLI and local read-only HTTP API that turns an outbound delivery observation CSV into reviewed rows with previous values, change percent, direction, 10 percent material-change flags and per-series summaries. No account, API key, ESP login or network call.

- Free CLI docs: https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack/blob/main/README.md
- Source: https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/cold-outbound-deliverability-icp-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-cold-outbound-deliverability-icp-pack/cold-outbound-deliverability-icp-ops
- Paid manual kit ($99 one-time: 650 synthetic observations, inactive n8n workflow with four built-in observations that run without credentials, expected CSV with two flags, review worksheet, time budget calculator, setup guide): https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-cold-outbound-deliverability-icp-pack

## When to use

Use this skill when the user has outbound delivery readings in a CSV, for example hard bounces per sending domain or partner cohort, and wants to validate the rows, compare consecutive readings per id and unit, flag changes at or above a percent threshold in either direction, check a partner cohort against an expected flags CSV or query the reviewed rows from a local JSON API. It accepts the 5-column schema from the paid kit (`id, entity_name, metric_value, currency, captured_at`).

Not for: sending email, connecting to an ESP, scraping, running DNS or SPF/DKIM/DMARC checks, changing sending settings or making deliverability guarantees. The tool only computes from rows the user supplies.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-cold-outbound-deliverability-icp-pack.git
cd oss-cold-outbound-deliverability-icp-pack
python3 outbound_review.py review path/to/observations.csv --min-percent 10 --csv reports/review.csv --md reports/summary.md --json reports/review.json
python3 outbound_review.py validate path/to/observations.csv
python3 outbound_review.py review examples/partner_cohort.csv
```

`scaffold DIR` copies the sample partner cohort CSV, expected flags CSV and a quickstart README. `serve` starts the local JSON API.

## Input schema

Required columns: `id`, `metric_value`, `captured_at`. Optional columns: `entity_name` (defaults to `id`), `unit` and `currency`. Extra columns are preserved in outputs.

| Column | Required | Notes |
| --- | --- | --- |
| `id` | yes | Stable series id, for example a sending domain or cohort id. |
| `metric_value` | yes | Number, zero or greater. Plain, comma grouped or dollar prefixed values accepted. |
| `captured_at` | yes | `YYYY-MM-DD` or ISO 8601 datetime with timezone (`Z` or `+/-HH:MM`). Naive datetimes rejected. |
| `entity_name` | no | Display name, held constant inside one series. |
| `unit` | no | Unit for the reading; defaults to `currency`, then `default`. |
| `currency` | no | Uppercased; used as the unit only when `unit` is blank or absent. |

## What it computes

- Series are grouped by `id` and `unit` and sorted by `captured_at`. Input order is kept in the output.
- `previous_metric_value` is the prior reading in the series; `change_percent = (metric_value - previous_metric_value) / previous_metric_value * 100`, rounded half-up to 2 decimals. Both are blank on the baseline.
- `material_change` is `yes` when the absolute raw percent change is at or above `--min-percent`, default 10. `direction` is `baseline`, `up`, `down` or `flat`.
- A change from 0 to a positive value has a blank `change_percent` and is flagged `material_change` and `from_zero`. A 0 to 0 change is `0.00` percent and `within_threshold`.
- Exact duplicate readings at one timestamp and value collapse into one row flagged `duplicate_observation`. Conflicting values at one timestamp in one series stop the run with the CSV line number and exit code 2.
- `entity_name` must stay constant inside one series; a change stops the run with the CSV line number and exit code 2.
- Flags: `baseline`, `material_change`, `within_threshold`, `from_zero`, `duplicate_observation`.

## Local JSON API

```bash
python3 outbound_review.py serve examples/observations.csv --port 8765
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /observations`, `GET /observations/{id}`, `GET /changes`, `GET /series`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 outbound_review.py validate examples/observations.csv
python3 outbound_review.py review examples/partner_cohort.csv
```

## Limits

Sample rows are fictional. The CLI does not connect to an ESP, send email, scrape or verify SPF, DKIM or DMARC records. A flagged change is a signal to review, not a deliverability verdict. The paid n8n workflow is a separate file and is not bundled here. Not affiliated with n8n, Gumroad, Google, Microsoft or any email provider; all names are trademarks of their owners.

## Full pack

The paid [Cold Outbound Deliverability & ICP Ops Pack](https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-cold-outbound-deliverability-icp-pack), sold as Outbound delivery review for n8n (manual kit), is $99 one time. It adds 650 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide, with no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration.
