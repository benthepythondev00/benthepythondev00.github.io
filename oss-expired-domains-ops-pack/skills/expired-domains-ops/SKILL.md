---
name: expired-domains-ops
description: "Split domain registry snapshots from CSV or JSON into upcoming_expiry, status_changed, past_expiry_status_unconfirmed and monitored_unchanged with a zero-dependency Python CLI and local JSON API. Compares the latest status with the previous snapshot, keeps available_confirmed false on every result, resolves the time budget workbook and serves split domains locally. Use when asked to triage an expired domain snapshot CSV, compare domain registry status between snapshots, find upcoming domain expiries or check an n8n domain split export. Free MIT starter for the Expired Domains Ops Pack V2 Domain Expiry and Status Split kit."
---

# Domain Expiry and Status Split (free starter CLI)

`domain_ops.py` is a Python 3.9+ standard-library CLI and local read-only HTTP API that turns domain registry snapshot exports into a domain bucket review with previous and current status, expiry date, days to expiry and an explicit `available_confirmed: false` on every result. It also resolves the raw-grid time budget workbook. No account, API key, n8n login or network call.

- Free CLI docs: https://github.com/benthepythondev00/oss-expired-domains-ops-pack/blob/main/README.md
- Source: https://github.com/benthepythondev00/oss-expired-domains-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops
- Paid V2 kit ($59 one-time, 400 synthetic rows across 300 unique domains, inactive 3-node n8n workflow with 3 verified reference results, Notion blueprint, spreadsheet calculator and setup playbook, V2 ZIP): https://benthepythondev.gumroad.com/l/yvjml?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=oss-expired-domains-ops-pack

## When to use

Use this skill when the user has domain registry snapshots in a CSV or JSON file with `domain`, `observed_date`, `status` and `expiry_date` columns and wants to validate the rows, group them by domain, compare the latest status with the previous snapshot, split domains into `upcoming_expiry`, `status_changed`, `past_expiry_status_unconfirmed` or `monitored_unchanged`, resolve the time budget workbook, or query the split result from a local JSON API.

Not for: performing WHOIS or RDAP lookups, confirming domain availability, checking a registrar, buying domains, scraping listing sites, sending outreach or making registration decisions. The tool computes only from rows the user supplies, and every result keeps `available_confirmed: false`.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-expired-domains-ops-pack.git
cd oss-expired-domains-ops-pack
python3 domain_ops.py split path/to/snapshots.csv --upcoming-days 30 --csv reports/domains.csv --md reports/summary.md --json reports/report.json
python3 domain_ops.py budget examples/time_budget_template.csv --set monthly_records=600 --set minutes_saved_per_record=1 --set monthly_cost_usd=50
python3 domain_ops.py serve examples/reference_sample.csv --port 8765
```

`scaffold DIR` copies the example CSV and JSON files. `serve` starts the local JSON API. `--strict` exits 1 when at least one domain is outside `monitored_unchanged`.

## Input schema

Required columns for `split`: `domain`, `observed_date`, `status` and `expiry_date`. Dates must be `YYYY-MM-DD` calendar dates. Header names are matched case-insensitively with spaces, hyphens and slashes treated as underscores. Extra columns are ignored.

| Column | Required | Notes |
| --- | --- | --- |
| `domain` | yes | Normalized to lowercase ASCII without scheme, path, `www.` prefix or trailing dot. Invalid or empty domains stop the run with the line number. |
| `observed_date` | yes | `YYYY-MM-DD` calendar date. Naive or malformed formats are rejected. |
| `status` | yes | Trimmed and lowercased, for example `active`, `pending_delete` or `inactive`. Empty values stop the run. |
| `expiry_date` | yes | `YYYY-MM-DD` calendar date. |

Accepted aliases include `domain_name`, `host`, `name`, `entity_name`, `snapshot_date`, `observed_at`, `date`, `registry_status`, `state`, `expiration_date`, `expires` and `expiry`.

## What it computes

- Snapshots are grouped by normalized domain and ordered by `observed_date`. The latest snapshot is the current snapshot; the second latest is the previous snapshot. A domain with one snapshot has `previous_status: null`.
- `days_to_expiry = expiry_date - observed_date` in days, using the latest snapshot.
- Bucket precedence, checked in order:
  1. The latest two snapshots have different statuses: `status_changed`.
  2. Otherwise `days_to_expiry` is below 0: `past_expiry_status_unconfirmed`.
  3. Otherwise `days_to_expiry` is at or below `--upcoming-days` (default 30): `upcoming_expiry`.
  4. Otherwise: `monitored_unchanged`.
- Every result keeps `available_confirmed: false` and `availability_note: "Expiration date alone never establishes registration availability."`.
- Exact duplicate snapshots for one domain and `observed_date` are skipped and counted. Conflicting status or `expiry_date` values at one domain and `observed_date` stop the run with the CSV line number and exit code 2 before any output file is written.
- `examples/reference_sample.csv` reproduces the 3 verified reference results: `alpha.example` `upcoming_expiry` at 6 days, `beta.example` `status_changed` at -9 days and `gamma.example` `past_expiry_status_unconfirmed` at -18 days.
- Output columns: `domain`, `bucket`, `previous_status`, `current_status`, `expiry_date`, `days_to_expiry`, `available_confirmed`, `availability_note`.

## Local JSON API

```bash
python3 domain_ops.py serve examples/reference_sample.csv --port 8765
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /domains` (filters `bucket`, `status`, `q`), `GET /domains/{domain}`, `GET /buckets`, `GET /snapshots`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 domain_ops.py split examples/reference_sample.csv --quiet
python3 domain_ops.py budget examples/time_budget_template.csv --set monthly_records=600 --set minutes_saved_per_record=1 --set monthly_cost_usd=50
```

## Limits

All sample domains and dates are synthetic and use the reserved `.example` suffix. The CLI does not perform WHOIS or RDAP lookups, verify live registrar availability, scrape listing sites, buy domains, send outreach or connect to n8n. A snapshot status and expiry date can be stale or wrong, and an expiration date alone never establishes registration availability. Verify live registrar availability separately before acting on a domain. The paid V2 n8n workflow and 400-row sample dataset are separate files and are not bundled here. Not affiliated with n8n, Gumroad, Notion or any registrar; all names are trademarks of their owners.

## Full pack

The paid [Expired Domains Ops Pack](https://benthepythondev.gumroad.com/l/yvjml?utm_source=agent-skill&utm_medium=skill-md-footer&utm_campaign=oss-expired-domains-ops-pack) is $59 one time and covers the V2 Domain Expiry and Status Split kit. It adds 400 synthetic rows across 300 unique domains, an inactive 3-node n8n workflow (`expired-domains-ops-pack_workflow_v2.json`), 3 verified reference results, a Notion workspace blueprint with 3 views, a spreadsheet calculator (`=C2*C4/60` and `=C6*C3-C5`) and a setup playbook in the V2 ZIP. No WHOIS/RDAP query tool, registrar purchase integration, live feed or credentials are included.
