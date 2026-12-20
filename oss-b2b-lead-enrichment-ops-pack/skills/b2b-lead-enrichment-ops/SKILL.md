---
name: b2b-lead-enrichment-ops
description: "Normalize B2B account domains, merge duplicates, score enrichment completeness, plan a budgeted provider waterfall and merge enrichment results from CSV with the local lead_ops.py CLI. Use when asked to clean an account list, find missing enrichment fields or estimate lookup cost before running a provider. Free MIT starter for the B2B Data Ops & Enrichment Automation Pack."
---

# B2B Lead Enrichment Ops (lead_ops.py)

A local, zero-dependency Python CLI and read-only JSON API that turns a company account CSV into normalized, deduplicated, scored records and a budgeted enrichment plan. It is the free open-source starter for the B2B Data Ops & Enrichment Automation Pack.

- Source: https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter
- Public Postman workspace: https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview
- Paid ops pack ($129 one-time): https://benthepythondev.gumroad.com/l/rdpjif?utm_source=github_oss&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a company account CSV (from a CRM, scraper, form export or warehouse) and wants to:

- normalize domains and merge duplicate accounts by canonical domain;
- score enrichment completeness and list the next missing field per account;
- plan which BYO enrichment providers to call under a spending budget;
- merge provider results into accounts without overwriting existing values;
- query the normalized accounts from a local JSON API.

Do not use it for calling enrichment providers, verifying email deliverability, scraping websites or writing to a CRM. It reads and writes local CSV files only.

## Install and run

```bash
git clone https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter.git
cd b2b-lead-enrichment-ops-pack-starter
python3 lead_ops.py audit examples/accounts.csv --csv reports/accounts.csv --md reports/summary.md --json reports/audit.json
python3 lead_ops.py waterfall examples/accounts.csv --csv reports/plan.csv --json reports/waterfall.json
python3 lead_ops.py apply examples/accounts.csv examples/enrichment-results.csv --out reports/enriched.csv --json reports/apply.json --as-of 2026-12-15
python3 lead_ops.py serve examples/accounts.csv --port 8765
```

Python 3.9 or newer. No pip packages are required.

## Input schema

Required columns: `account_id`, `company_name`, `company_domain`.

Optional columns: `contact_email`, `industry`, `employee_band`, `tech_stack_signal`, `crm_id`, `updated_at`.

`employee_band` must be one of `1-10`, `11-50`, `51-200`, `201-500`, `501-1000`, `1000+`. Invalid values stop the run with the CSV line number and exit code 2 before any output is written.

## Scoring

Weights: `contact_email` 30, `industry` 20, `employee_band` 20, `tech_stack_signal` 15, `crm_id` 15. Status is `VERIFIED` at 100, `NEEDS_REVIEW` at 50 to 99 and `INCOMPLETE` below 50. Missing fields appear in that priority order and `priority_action` turns the first missing field into a next step.

## Waterfall planning

Providers live in `templates/waterfall.json` or a `--config` file. Each provider lists `name`, `fields`, `cost_per_call`, `priority` and `requires`. Providers run in ascending priority, then cost, then name. A provider is selected only when it fills a missing field; paid calls that would exceed `budget_usd` are skipped; free calls still run at a zero budget. Override the budget with `--budget`.

## Merge results

Results CSV columns: `account_id` or `company_domain`, any enrichment fields, optional `confidence_score` (0 to 1, default 1.0), optional `enrichment_source` (default `csv_import`). Rows below `--min-confidence` (default 0.7) are skipped. Existing account values are kept unless `--overwrite` is passed.

## Local JSON API

```bash
python3 lead_ops.py serve examples/accounts.csv --port 8765
curl -sS http://127.0.0.1:8765/accounts?status=NEEDS_REVIEW
```

Routes: `GET /accounts` (filters: `status`, `missing`, `industry`, `domain`), `GET /accounts/{account_id}`, `GET /summary`, `GET /waterfall` (optional `budget`), `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Limits

The sample data is fictional and uses `.example` domains. The CLI does not call an enrichment provider, verify email deliverability, crawl websites or query a CRM. Scores are transparent rules over the supplied columns.

## Full pack

The paid [B2B Data Ops & Enrichment Automation Pack](https://benthepythondev.gumroad.com/l/rdpjif?utm_source=github_oss&utm_medium=agent_skill&utm_campaign=factory_bundles) is $129 one time from Gumroad. It adds a 1,000-row structured sample CSV, an importable 4-node n8n workflow, a Notion dashboard blueprint, an ROI spreadsheet calculator and a setup playbook. Public Postman workspace: [B2B Lead Enrichment Ops Pack Starter](https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview).
