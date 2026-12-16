# sentimentops starter workspace

This folder was created by `sentimentops scaffold`.

## Files

- `sentiment.csv`: synthetic 20-row observation file dated around 2026-12-16. Replace it with your own export using the same column names.
- `alert-config.json`: editable weights, thresholds and band cutoffs for alert scoring.

## Commands

```bash
python3 -m sentimentops validate sentiment.csv --as-of 2026-12-16
python3 -m sentimentops analyze sentiment.csv --as-of 2026-12-16 --days 7
python3 -m sentimentops entities sentiment.csv --as-of 2026-12-16 --sort delta
python3 -m sentimentops alerts sentiment.csv --as-of 2026-12-16 --band medium
```

The sample dates are fixed around 2026-12-16 so the numbers are reproducible. Use your export date for `--as-of` when you swap in real data.

The CSV columns match the output of the Stock Sentiment Intelligence actor on Apify, so a dataset CSV export works after you add `ticker` as the first column when it is missing. The paid Stock Sentiment Intelligence Ops Pack adds the 400-row synthetic dataset, the importable 3-node n8n workflow, the Notion workspace blueprint, the ROI spreadsheet calculator and the setup playbook: https://benthepythondev.gumroad.com/l/wacqv?utm_source=oss_starter&utm_medium=scaffold&utm_campaign=factory_bundles
