---
name: saas-churn-renewal-ops
description: "Calculate SaaS churn, NRR, GRR, upcoming renewals and renewal risk from a subscription CSV with the local churnops CLI. Use when asked to measure churn or rank at-risk renewing accounts from an export; no upload, account or API key."
---

# SaaS Churn & Renewal Ops (churnops)

A local, zero-dependency Python CLI that turns a subscription snapshot CSV into churn metrics, retention ratios, renewal windows and a transparent renewal-risk ranking. It is the free open-source starter for the SaaS Churn & Renewal Ops Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-saas-churn-renewal-ops-pack
- Docs: https://benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack/
- Paid ops pack ($119 one-time): https://benthepythondev.gumroad.com/l/pclgsc?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a subscription CSV export (Stripe, Chargebee, Recurly, warehouse) and wants to:

- calculate active MRR, ARR, gross revenue churn, logo churn, NRR and GRR;
- list renewals due in the next 30, 60 or 90 days;
- rank active accounts by renewal risk with the signals behind each score;
- validate a subscription CSV schema before loading it into another tool.

Do not use it for invoicing, payment collection or live billing changes. It is read-only analysis on a local file.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack
python3 -m churnops validate templates/subscriptions.csv --as-of 2026-12-15
python3 -m churnops analyze templates/subscriptions.csv --as-of 2026-12-15 --format json
python3 -m churnops renewals templates/subscriptions.csv --as-of 2026-12-15 --days 30
python3 -m churnops risk templates/subscriptions.csv --as-of 2026-12-15 --days 90 --format json
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-saas-churn-renewal-ops-pack` if you want `churnops` on PATH.

## Input schema

Required columns: `customer_id`, `mrr`, `status`, `started_at`.

Conditional columns: `renews_at` for active rows, `churned_at` for churned rows.

Optional columns: `customer_name`, `plan`, `previous_mrr`, `usage_score`, `support_tickets_30d`, `payment_failures_30d`, `days_since_login`, `contract_months`.

Use `--as-of YYYY-MM-DD` for reproducible results. Without it the CLI uses today.

## Output

`analyze --format json` returns `as_of`, `metrics` and `top_risk_accounts`. Metrics include `active_customers`, `active_mrr`, `arr`, `churned_customers_30d`, `churned_mrr_30d`, `gross_revenue_churn_rate_pct`, `logo_churn_rate_pct`, `nrr_pct`, `grr_pct`, `renewals_due_30d`, `renewals_due_60d`, `renewals_due_90d`, `high_risk_customers` and `high_risk_mrr`.

Each risk row has `customer_id`, `customer_name`, `plan`, `mrr`, `renews_at`, `days_to_renewal`, `risk_score`, `risk_band`, `next_step` and `signals`.

## Risk rules

Default weights: payment failure 35 plus 10 per extra failure, usage below 25 adds 20, usage below 50 adds 10, login over 60 days ago adds 20, login over 30 days ago adds 10, 5 or more support tickets adds 15, 3 or 4 tickets adds 10, month-to-month contract adds 10, account younger than 90 days adds 10. The score caps at 100. Bands are high (60+), medium (30-59) and low (0-29).

Override weights, thresholds and bands with `--config risk-config.json`. Unknown config keys are rejected.

## Boundaries

- Amounts use one currency and print with a dollar sign.
- NRR and GRR use a trailing 30-day cohort and exclude accounts started inside the window.
- The free starter does not schedule runs, write to Google Sheets or sync a Notion workspace. The paid SaaS Churn & Renewal Ops Pack provides the 3-node n8n workflow, 500-row dataset, Notion blueprint, ROI calculator and setup playbook.
