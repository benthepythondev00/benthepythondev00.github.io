# SaaS Churn & Renewal Ops Pack, open-source starter

`churnops` is a local Python CLI for B2B SaaS ops teams. Point it at a subscription CSV and it validates the rows, calculates MRR churn, NRR and GRR, lists upcoming renewals, and ranks accounts by renewal risk. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Live docs page: https://benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-saas-churn-renewal-ops-pack
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-15)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack
python3 -m churnops validate templates/subscriptions.csv --as-of 2026-12-15
python3 -m churnops analyze templates/subscriptions.csv --as-of 2026-12-15
python3 -m churnops renewals templates/subscriptions.csv --as-of 2026-12-15 --days 30
python3 -m churnops risk templates/subscriptions.csv --as-of 2026-12-15 --days 90
```

Create a fresh workspace from the sample data and config:

```bash
python3 -m churnops scaffold ~/churnops-workspace
```

Install the `churnops` command with pip if you prefer:

```bash
python3 -m pip install ./oss-saas-churn-renewal-ops-pack
churnops analyze subscriptions.csv --as-of 2026-12-15
```

The sample CSV in `templates/subscriptions.csv` contains 20 fictional accounts dated for a 2026-12-15 snapshot. Replace it with an export from Stripe, Chargebee, Recurly or your own warehouse that uses the columns below.

## What it calculates

| Metric | Formula or rule |
| --- | --- |
| Active MRR | Sum of `mrr` for `status=active` accounts with `started_at` on or before `--as-of` |
| ARR | Active MRR multiplied by 12 |
| Gross revenue churn (30d) | Churned MRR in the trailing 30 days divided by active MRR plus that churned MRR |
| Logo churn (30d) | Churned accounts in the trailing 30 days divided by active accounts plus those churned accounts |
| NRR (30d) | `(starting MRR + expansion - contraction - churned starting MRR) / starting MRR` for accounts started on or before the window |
| GRR (30d) | `(starting MRR - contraction - churned starting MRR) / starting MRR` for the same cohort |
| Renewals due | Active accounts with `renews_at` inside the next 30, 60 or 90 days |
| Renewal risk | Deterministic 0-100 weighted score from payment failures, usage, login recency, support tickets, contract length and account age |

The retention cohort excludes accounts that started inside the trailing window. `previous_mrr` is optional: when it is blank, the current `mrr` is used as the starting value, so expansion and contraction are zero.

### Verified sample result (2026-12-15)

The committed sample report in [examples/sample-report.md](examples/sample-report.md) is generated from the committed CSV. The unit tests recompute it and fail if any number drifts.

| Metric | Sample value |
| --- | --- |
| Active customers | 16 |
| Active MRR | $16,250.00 |
| ARR | $195,000.00 |
| Gross revenue churn (30d) | 10.47% |
| Logo churn (30d) | 15.79% |
| NRR (30d) | 90.43% |
| GRR (30d) | 88.12% |
| Renewals due in 30 days | 7 accounts / $6,600.00 |
| High-risk accounts | 2 accounts / $2,400.00 |

## CSV schema

Required columns: `customer_id`, `mrr`, `status`, `started_at`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `customer_id` | Yes | text | Unique per row |
| `mrr` | Yes | number | Monthly recurring revenue in one currency, 0 or more |
| `status` | Yes | `active` or `churned` | Lowercase |
| `started_at` | Yes | `YYYY-MM-DD` | Must not be after `--as-of` |
| `renews_at` | Active rows | `YYYY-MM-DD` | Renewal date for active accounts |
| `churned_at` | Churned rows | `YYYY-MM-DD` | Must not be after `--as-of` |
| `previous_mrr` | No | number | Prior-period MRR for expansion, contraction and NRR |
| `usage_score` | No | 0-100 | Lower score means a bigger churn signal |
| `support_tickets_30d` | No | integer | Open or created tickets in the last 30 days |
| `payment_failures_30d` | No | integer | Failed charges in the last 30 days |
| `days_since_login` | No | integer | Days since the last active login |
| `contract_months` | No | integer | `1` or less is treated as month-to-month |
| `customer_name`, `plan` | No | text | Labels shown in tables and reports |

## Renewal risk scoring

The default score is capped at 100 and mapped to bands: `high` at 60 or more, `medium` at 30 to 59, `low` below 30.

| Signal | Default points |
| --- | --- |
| Payment failure in the last 30 days | 35, plus 10 for each extra failure |
| Usage score below 25 | 20 |
| Usage score below 50 | 10 |
| No login for more than 60 days | 20 |
| No login for more than 30 days | 10 |
| 5 or more support tickets in 30 days | 15 |
| 3 or 4 support tickets in 30 days | 10 |
| Month-to-month contract | 10 |
| Account younger than 90 days | 10 |

Edit `templates/risk-config.json` or pass `--config risk-config.json` to change weights, thresholds and band cutoffs. The config parser rejects unknown keys so typos fail loudly.

## Commands

| Command | Purpose |
| --- | --- |
| `churnops validate FILE --as-of DATE` | Check headers, dates, numbers, duplicates and required fields |
| `churnops analyze FILE --as-of DATE [--format markdown\|json]` | Print churn, retention and renewal summary |
| `churnops renewals FILE --as-of DATE [--days N] [--format table\|json\|csv]` | List active renewals in date order |
| `churnops risk FILE --as-of DATE [--days N] [--band low\|medium\|high] [--format table\|json\|csv]` | Rank active accounts by renewal risk |
| `churnops scaffold DIR [--force]` | Copy the sample CSV, risk config and workspace README |

`--as-of` defaults to today. Pass a fixed date when you need reproducible output.

## Sample files

- `templates/subscriptions.csv`: 20 fictional accounts for the 2026-12-15 snapshot
- `templates/risk-config.json`: editable score weights
- `examples/sample-report.md`: full Markdown report
- `examples/sample-analysis.json`: machine-readable summary and top risk accounts
- `examples/sample-renewals.json`: renewals due in 30 days
- `examples/sample-risk.json`: risk ranking for 90-day renewals

## Tests

```bash
cd oss-saas-churn-renewal-ops-pack
python3 -m unittest discover -s tests -v
```

The test suite covers schema validation, hand-calculated metrics, risk scores, CLI exit codes, scaffold behavior and the committed sample outputs.

## Free CLI vs paid ops pack

The starter is free and MIT licensed. It runs locally from a CSV and gives you the calculation engine and audit trail.

The paid [SaaS Churn & Renewal Ops Pack](https://benthepythondev.gumroad.com/l/pclgsc?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles) ($119 one-time, Gumroad Merchant of Record) adds the no-code rollout pieces:

- 3-node n8n workflow (`saas-churn-renewal-ops-pack_workflow.json`)
- 500-row sample dataset (`saas-churn-renewal-ops-pack_sample_500.csv`)
- Notion workspace blueprint (`NOTION_TEMPLATE.md`)
- ROI spreadsheet calculator (`saas-churn-renewal-ops-pack_calculator.csv`)
- Quickstart setup playbook (`PLAYBOOK.md`)

Use the free CLI first. Buy the pack when you want the scheduled n8n pipeline and the Notion rollout templates without wiring them yourself. The Gumroad page is the only checkout.

## FAQ

**Does churnops send my data anywhere?**
No. It reads the CSV from disk and prints to stdout. There is no network code, telemetry, login or API key.

**How is NRR different from gross revenue churn?**
Gross revenue churn looks at revenue lost in the trailing 30 days. NRR also counts expansion and contraction for the cohort that existed at the start of the window. GRR keeps expansion out.

**Can I use a different currency?**
Yes. All amounts are treated as one currency. The output uses a dollar sign for formatting; divide or relabel in your own pipeline if you report in another currency.

**Are the sample accounts real?**
No. All 20 customer names and amounts are fictional and exist to verify the schema and formulas.

**Is there an n8n version?**
Yes. The paid pack linked above includes a 3-node n8n workflow that calls an HTTP source and upserts rows into Google Sheets.

## License

MIT. See [LICENSE](LICENSE).
