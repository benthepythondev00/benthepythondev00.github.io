---
name: saas-onboarding-billing-ops
description: "Validate SaaS onboarding and first-invoice-paid CSV or JSON exports, flag consecutive percent changes at or above 10 percent, reconcile onboarding invoices by stage and currency, and evaluate time-budget workbooks with a zero-dependency Python CLI and local JSON API. Free MIT starter for the SaaS Onboarding & Billing Ops Pack."
---

# SaaS Onboarding & Billing Ops CLI (billingops)

Review SaaS onboarding and first-invoice-paid exports locally without uploading customer billing records. `billingops.py` from the [SaaS Onboarding & Billing Ops starter](https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack) reads CSV or JSON files, validates every row, groups observations by `(id, unit)`, flags consecutive percent changes at or above threshold, reconciles onboarding invoices by stage and currency, evaluates time-budget workbooks and serves scored data over a local read-only JSON API.

## When to use

Use this skill when a RevOps, FinOps or engineering team asks to:
- Flag week-over-week or day-over-day swings in first invoices paid across signup cohorts (inclusive 10% default threshold).
- Reconcile an onboarding billing worksheet so `Invoice Check` rows are separated by currency while `Provisioning` and `Reconciled` rows stay out of the open invoice queue.
- Validate a 5-column billing export (`id, entity_name, metric_value, currency, captured_at` or `unit`) before importing it into n8n, Notion or a spreadsheet.
- Compute monthly time savings and payback days for a manual billing review workflow.

Not for: connecting to Stripe, Paddle or Chargebee APIs, charging cards, sending dunning emails, scraping dashboards or running hosted cron syncs. The tool processes local rows only and makes no network call.

## Run it

Requires Python 3.9 or newer. Standard library only.

```bash
git clone https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack.git
cd oss-saas-onboarding-billing-ops-pack
python3 billingops.py review examples/self_serve_signups_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/review.json
python3 billingops.py reconcile examples/onboarding_worksheet.csv --csv reports/reconciled.csv --md reports/reconciled.md --json reports/reconciled.json
python3 billingops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
```

## Change review rules (`review`)

Required columns: `id`, `metric_value`, `captured_at`, plus either `unit` or `currency`. Optional: `entity_name` (defaults to `id`). Header aliases are matched case-insensitively with spaces, hyphens and slashes normalized to underscores.

- Observations are grouped by `(id, unit)` and sorted by UTC `captured_at`.
- `change_percent = (value - previous) / previous * 100`, rounded half-up to 2 decimals.
- Material changes have `abs(change_percent) >= threshold` (inclusive, default 10).
- Exact duplicates at the same `(id, unit, captured_at)` with the same value are skipped and counted. Conflicting values at the same timestamp, naive timestamps, non-positive values or missing columns stop the run with the line number and exit code 2 before writing any output file.

Committed 4-row sample (`examples/self_serve_signups_sample.csv`) output:
- Observations: 4, Series: 1, Comparisons: 3, Material changes: 2, Within threshold: 1
- Top increase: `self-serve-signups-1 +20.00%` (100 to 120)
- Top decrease: `self-serve-signups-1 -25.00%` (120 to 90)

## Onboarding reconciliation rules (`reconcile`)

Required columns: `id`, `account`, `amount`, `currency`, `stage`. Optional: `expected_review`.

- Valid stages: `Invoice Check`, `Provisioning`, `Reconciled` (case-insensitive).
- Formula: `review_amount = amount` when `stage == "Invoice Check"`, else `0`.
- Open invoice check totals are aggregated per 3-letter currency code so currencies are never mixed.
- Flags: `invoice_check`, `provisioning_open`, `duplicate_account`, `expected_mismatch`.
- Duplicate `id`, unknown stage, invalid currency or non-positive amount stops the run with line number and exit code 2.

Committed 5-row worksheet (`examples/onboarding_worksheet.csv`) output:
- Records reviewed: 5 (`Invoice Check`: 2, `Provisioning`: 1, `Reconciled`: 2)
- Open invoice checks by currency: `EUR 1,180`, `USD 4,200`
- Expected review mismatches: 0

## Time budget (`budget`)

Evaluates a 2-column CSV workbook (`input,value`) using an AST-validated arithmetic evaluator (no `eval`). With `minutes_saved=5`, `monthly_expenses_usd=50` and default `$89` pack price: 10.00 hours saved/month, $300.00 labor savings, $250.00 net monthly savings, 10.68 payback days and $2,911.00 first-year net.

## Local JSON API (`serve`)

```bash
python3 billingops.py serve examples/self_serve_signups_sample.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
```

Routes: `GET /health`, `GET /schema`, `GET /summary`, `GET /observations`, `GET /observations/{id}`, `GET /series`, `GET /changes`. OpenAPI 3.1: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Limits

Sample rows are fictional. The CLI makes no network calls, connects to no billing provider and stores no data remotely. Local API binds `127.0.0.1` only without authentication.

## Paid manual kit

The $89 one-time [SaaS Onboarding & Billing Ops Pack](https://benthepythondev.gumroad.com/l/iaftw?utm_source=agent_skill&utm_medium=skill_md&utm_campaign=oss-saas-onboarding-billing-ops-pack) (sold on Gumroad as SaaS onboarding and billing review for n8n, manual kit) adds 450 synthetic observations, an inactive 3-node n8n workflow with four built-in observations, an expected CSV, a Notion/spreadsheet review worksheet, a time budget calculator and a setup guide. Source repository: https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack.
