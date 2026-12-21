# billingops: free SaaS onboarding and billing review CLI

`billingops.py` is a free, MIT-licensed Python 3.9+ command line tool that validates SaaS onboarding and first-invoice-paid observations from CSV or JSON, groups readings by `id` and `unit`, compares consecutive readings, flags changes at or above 10 percent in either direction, reconciles onboarding invoices by stage and currency, evaluates time-budget workbooks and serves the reviewed rows from a local read-only JSON API. It uses only the Python standard library and requires no account, API key or network call.

This is the free open-source starter for the [SaaS Onboarding & Billing Ops Pack](https://benthepythondev.gumroad.com/l/iaftw?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-saas-onboarding-billing-ops-pack) ($89 one-time, sold on Gumroad as SaaS onboarding and billing review for n8n, manual kit). The paid manual kit adds 450 synthetic observations, an inactive 3-node n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. It reviews exported records only and does not include a live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. The CLI works on its own.

- Source: https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/saas-onboarding-billing-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-saas-onboarding-billing-ops-pack/saas-onboarding-billing-ops
- Install the agent skill: `npx skills add benthepythondev00/oss-saas-onboarding-billing-ops-pack --skill saas-onboarding-billing-ops`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 1.0.0 (verified 2026-12-20)

## Why use billingops for SaaS onboarding and billing checks

- **One command, zero dependencies.** Python 3.9+ standard library only. No pip install, no account, no API keys and no data upload.
- **Matches the paid kit change-review rule.** `billingops.py review` compares consecutive readings by `id` and `unit` and flags changes of 10 percent or more in either direction. On the built-in 4-row sample, Self-serve signups 1 starts at 100 invoices, rises to 120 (+20.00%), stays flat at 120, then falls to 90 (-25.00%).
- **Separates open onboarding invoices by currency.** `billingops.py reconcile` applies the worksheet rule `=IF(stage="Invoice Check", amount, 0)` and groups open invoice checks by 3-letter currency code so USD and EUR balances are never summed into one mixed number.
- **Safe with dirty exports.** Invalid numbers, non-positive metric values, missing columns, naive timestamps, duplicate onboarding invoice IDs and conflicting values at the same timestamp stop the run with the line number and exit code 2 before any output file is written. Exact duplicate observations are skipped and counted.
- **Both 5-column schemas load directly.** Both `id, entity_name, metric_value, unit, captured_at` and the paid pack schema `id, entity_name, metric_value, currency, captured_at` work without renaming columns.
- **Local JSON API for n8n and Postman.** `billingops.py serve` binds `127.0.0.1` and exposes `/health`, `/schema`, `/summary`, `/observations`, `/observations/{id}`, `/series` and `/changes`.
- **Runs in CI.** The included GitHub Actions workflows validate exports on a schedule or push and upload CSV, Markdown and JSON reports as build artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack.git
cd oss-saas-onboarding-billing-ops-pack
python3 billingops.py review examples/self_serve_signups_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/review.json
python3 billingops.py review examples/sample_observations.csv --threshold 10 --quiet
python3 billingops.py reconcile examples/onboarding_worksheet.csv --csv reports/reconciled.csv --md reports/reconciled.md --json reports/reconciled.json
python3 billingops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 billingops.py serve examples/self_serve_signups_sample.csv --port 8765
```

On the included 4-row Self-serve signups example, `review` prints:

```text
# SaaS Onboarding & Billing Change Review

- Threshold: 10%
- Observations: 4
- Series: 1
- Comparisons: 3
- Material changes: 2
- Within threshold: 1
- Duplicate observations skipped: 0
- Increases: 1, decreases: 1
- Top increase: self-serve-signups-1 +20.00%
- Top decrease: self-serve-signups-1 -25.00%

| ID | Entity | Unit | Captured at | Previous | Metric value | Change % |
| --- | --- | --- | --- | --- | --- | --- |
| self-serve-signups-1 | Self-serve signups 1 | invoices | 2026-12-02T09:00:00Z | 100 | 120 | +20.00% |
| self-serve-signups-1 | Self-serve signups 1 | invoices | 2026-12-04T09:00:00Z | 120 | 90 | -25.00% |
```

On the 5-row fictional onboarding worksheet (`examples/onboarding_worksheet.csv`), `reconcile` prints:

```text
# SaaS Onboarding Invoice Reconciliation

- Records reviewed: 5
- Invoice Check: 2
- Provisioning: 1
- Reconciled: 2
- Open invoice checks by currency: EUR 1,180, USD 4,200
- Expected review mismatches: 0
```

`OB-1042` (Kestrel Logistics Software, USD 2,850) remains in `Provisioning` rather than entering the open invoice queue, while `OB-1043` (EUR 1,180) and `OB-1047` (USD 4,200) are separated by currency. Running `budget` with `--set minutes_saved=5 --set monthly_expenses_usd=50` reports 10.00 hours saved per month, $300.00 labor savings, $250.00 net monthly savings, 10.68 payback days against the $89 pack and $2,911.00 first-year net. The committed files in `examples/` are checked by the unit tests so no number drifts.

## Commands

| Command | What it does |
| --- | --- |
| `review INPUT [--threshold 10] [--csv PATH] [--md PATH] [--json PATH] [--quiet]` | Validate observations, group by `(id, unit)`, compute consecutive percent changes and flag moves at or above threshold (inclusive). |
| `reconcile INPUT [--csv PATH] [--md PATH] [--json PATH] [--quiet]` | Apply the `Invoice Check` rule to onboarding records, check `expected_review`, flag open provisioning or duplicate accounts and total open invoice checks by currency. |
| `budget INPUT [--set key=value ...] [--pack-price 89] [--md PATH] [--json PATH] [--quiet]` | Evaluate a 2-column CSV time-budget workbook safely (AST-validated arithmetic, no `eval`) and compute monthly net savings, payback days and first-year net. |
| `serve INPUT [--port 8765] [--threshold 10]` | Start a local read-only HTTP JSON API on `127.0.0.1` for n8n, Postman or scripts. |
| `scaffold DIR [--force]` | Copy the 5 bundled example CSV files into a workspace directory. |
| `--version` | Print the CLI version (`billingops 1.0.0`). |

`INPUT` accepts a `.csv` file, a `.json` file or `-` for stdin. JSON input can be an array of objects or an object wrapping one under `observations`, `rows`, `records`, `invoices`, `items` or `data`.

## Input schemas

### 1. Change review schema (`review` and `serve`)

| Column | Required | Accepted aliases | Rules |
| --- | --- | --- | --- |
| `id` | yes | `id`, `series_id`, `record_id`, `cohort_id`, `channel_id`, `entity_id`, `invoice_id` | Non-empty series identifier. |
| `entity_name` | no | `entity_name`, `name`, `label`, `title`, `entity`, `cohort_name`, `account_name` | Defaults to `id` if omitted. |
| `metric_value` | yes | `metric_value`, `value`, `metric`, `invoices`, `first_invoices_paid`, `paid_invoices`, `count`, `amount` | Positive finite number (`> 0`). |
| `unit` or `currency` | one required | `unit`, `metric_unit`, `measure`, `currency`, `curr`, `currency_code` | If `unit` is absent, `currency` must be a 3-letter ISO code (uppercased). |
| `captured_at` | yes | `captured_at`, `timestamp`, `captured`, `date`, `time`, `snapshot_date`, `snapshot_at`, `recorded_at`, `billed_at` | Timezone-aware ISO 8601 timestamp, normalized to UTC. Naive timestamps fail with exit code 2. |

Use equal trial cohorts and the same payment window when comparing first invoices paid across periods, and inspect payment retries before changing onboarding flows.

### 2. Onboarding reconciliation schema (`reconcile`)

| Column | Required | Accepted aliases | Rules |
| --- | --- | --- | --- |
| `id` | yes | `id`, `invoice_id`, `onboarding_id`, `record_id` | Unique per file. Duplicates fail with line number and exit code 2. |
| `account` | yes | `account`, `account_name`, `customer`, `company`, `entity_name` | Non-empty customer or account label. |
| `amount` | yes | `amount`, `invoice_amount`, `metric_value`, `total`, `value` | Positive finite number (`> 0`). |
| `currency` | yes | `currency`, `curr`, `currency_code` | 3-letter currency code, uppercased. |
| `stage` | yes | `stage`, `billing_stage`, `status`, `onboarding_stage` | `Invoice Check`, `Provisioning` or `Reconciled` (case-insensitive). |
| `expected_review` | no | `expected_review`, `expected_amount`, `expected` | Non-negative number checked against computed `review_amount`. |

## Local JSON API

```bash
python3 billingops.py serve examples/self_serve_signups_sample.csv --port 8765
curl -sS http://127.0.0.1:8765/health
curl -sS "http://127.0.0.1:8765/changes?material=true"
```

| Route | Purpose |
| --- | --- |
| `GET /health` | Server status, version, observation count and material change count. |
| `GET /schema` | Required columns, aliases, reconcile stages and route list. |
| `GET /summary` | Aggregate review counts, top increase and top decrease. |
| `GET /observations` | Validated observations. Optional query params: `id`, `unit`, `limit`. |
| `GET /observations/{id}` | All observations and consecutive comparisons for one series id. |
| `GET /series` | Grouped `(id, unit)` series with first/latest values and flag counts. |
| `GET /changes` | Consecutive comparisons. Optional query params: `id`, `unit`, `direction`, `material`. |

Machine-readable API artifacts included in this repository:
- OpenAPI 3.1 spec: `openapi-3.1.json`
- Postman Collection v2.1: `postman_collection.json`
- Public Postman workspace: https://www.postman.com/benthepythondev0/saas-onboarding-billing-ops-pack-starter/overview
- APIs.io manifest: `apis.json`
- Context7 index config: `context7.json`
- Agent skill: `SKILL.md` and `skills/saas-onboarding-billing-ops/SKILL.md`
- LLM reference: `llms.txt`

## Frequently asked questions

### How does billingops decide when a first-invoice change is material?

`billingops.py review` groups rows by `(id, unit)`, sorts each group by UTC `captured_at`, and calculates `change_percent = (value - previous) / previous * 100` rounded half-up to two decimals. Any comparison whose absolute percent change is greater than or equal to `--threshold` (default `10`) is written to the flags CSV and marked `material: true` in JSON.

### Why are onboarding invoice checks separated by currency?

Summing USD, EUR and GBP invoices into one unadjusted total produces a meaningless queue figure. `billingops.py reconcile` aggregates `review_amount` separately per 3-letter currency code (`EUR 1,180` and `USD 4,200` on the bundled worksheet) and keeps `Provisioning` accounts out of the invoice-check queue.

### What is the difference between this free CLI and the $89 paid pack?

| Capability | Free MIT CLI (`billingops`) | Paid Manual Kit ($89 one-time) |
| --- | --- | --- |
| Consecutive percent change review & flags | Included | Included (inactive 3-node n8n workflow + built-in 4-row test) |
| Onboarding invoice reconciliation by currency | Included | Included (review worksheet for spreadsheets or Notion) |
| Time-budget ROI calculation | Included | Included (editable spreadsheet calculator) |
| 450-row structured synthetic dataset | Not included (small fictional samples only) | Included (`saas-onboarding-billing-ops-pack_sample_450.csv`) |
| Setup guide and n8n import JSON | Not included | Included (`START-HERE` ZIP + setup playbook) |

## Verify locally

```bash
python3 -m unittest discover -s tests -v
```

## Limits and data notice

All sample rows in `examples/` are fictional. `billingops.py` makes no network calls, connects to no Stripe, Paddle or billing provider API, reads no credentials and stores no data remotely. The local API binds `127.0.0.1` only and has no authentication. Spreadsheet apps may interpret cell values starting with `=`, `+`, `-` or `@` as formulas when opening untrusted CSV exports.

## Paid manual kit

Need the ready-to-import inactive 3-node n8n workflow, 450-row synthetic CSV dataset, Notion review worksheet, time-budget spreadsheet and setup guide? Get the one-time $89 [SaaS Onboarding & Billing Ops Pack](https://benthepythondev.gumroad.com/l/iaftw?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-saas-onboarding-billing-ops-pack) on Gumroad.
