# SaaS churn and renewal report (2026-12-15)

## Summary

| Metric | Value |
| --- | --- |
| Active customers | 16 |
| Active MRR | $16,250.00 |
| ARR | $195,000.00 |
| Gross revenue churn (30d) | 10.47% |
| Logo churn (30d) | 15.79% |
| Net revenue retention (30d) | 90.43% |
| Gross revenue retention (30d) | 88.12% |
| Churned MRR (30d) | $1,900.00 |
| Renewals due in 30d | 7 accounts / $6,600.00 |
| Renewals due in 60d | 10 accounts / $8,550.00 |
| Renewals due in 90d | 13 accounts / $12,550.00 |
| High-risk accounts | 2 accounts / $2,400.00 |

## Top renewal-risk accounts

| Customer | Plan | MRR | Renews | Days | Score | Band | Next step |
| --- | --- | --- | --- | --- | --- | --- | --- |
| lumen-grid | Growth | $1,500.00 | 2026-12-22 | 7 | 100 | high | Payment recovery: confirm card and retry charge |
| cobalt-health | Growth | $900.00 | 2026-12-20 | 5 | 85 | high | Payment recovery: confirm card and retry charge |
| granite-ai | Growth | $1,800.00 | 2026-12-30 | 15 | 30 | medium | Check in on usage and open tickets |
| fern-co | Starter | $450.00 | 2027-02-01 | 48 | 30 | medium | Check in on usage and open tickets |
| northstar-bi | Growth | $800.00 | 2027-05-01 | 137 | 30 | medium | Check in on usage and open tickets |

## How the numbers are calculated

- Active MRR is the sum of `mrr` for rows with `status=active` and `started_at` on or before the as-of date.
- Gross revenue churn uses accounts churned in the trailing 30 days divided by active MRR plus that churned MRR.
- Logo churn uses churned accounts in the trailing 30 days divided by active accounts plus those churned accounts.
- NRR and GRR use the cohort that started on or before the trailing 30-day window with `previous_mrr` as the starting value; new accounts started inside the window are excluded.
- Renewal risk is a deterministic weighted score (0-100) from payment failures, usage, login recency, support tickets, contract length and account age. Adjust weights in `risk-config.json`.
- This report is generated locally from the CSV you supply. No data leaves your machine.
