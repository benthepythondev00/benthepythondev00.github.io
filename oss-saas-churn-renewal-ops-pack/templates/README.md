# churnops starter workspace

This folder was created by `churnops scaffold`.

## Files

- `subscriptions.csv`: fake sample subscription snapshot. Replace it with your own export that has the same column names.
- `risk-config.json`: editable weights and thresholds for the renewal risk score.

## Commands

```bash
python3 -m churnops validate subscriptions.csv --as-of 2026-12-15
python3 -m churnops analyze subscriptions.csv --as-of 2026-12-15
python3 -m churnops risk subscriptions.csv --as-of 2026-12-15 --days 90
python3 -m churnops renewals subscriptions.csv --as-of 2026-12-15 --days 30
```

The sample dates are fixed around 2026-12-15 so the numbers are reproducible. Use your export date for `--as-of` when you swap in real data.

The free CLI calculates churn, retention and renewal risk locally. The paid SaaS Churn & Renewal Ops Pack adds an importable n8n workflow, a 500-row sample dataset, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook: https://benthepythondev.gumroad.com/l/pclgsc?utm_source=oss_starter&utm_medium=scaffold&utm_campaign=factory_bundles
