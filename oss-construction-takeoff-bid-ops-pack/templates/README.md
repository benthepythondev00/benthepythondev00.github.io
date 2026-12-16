# takeoffops starter workspace

This folder was created by `takeoffops scaffold`.

## Files

- `bid-log.csv`: fake sample bid log for a 2026-12-15 snapshot. Replace it with your own export that has the same column names.
- `bid-config.json`: editable stage probabilities and deadline windows.

## Commands

```bash
python3 -m takeoffops validate bid-log.csv --as-of 2026-12-15
python3 -m takeoffops pipeline bid-log.csv --as-of 2026-12-15
python3 -m takeoffops deadlines bid-log.csv --as-of 2026-12-15 --days 30
python3 -m takeoffops takeoff bid-log.csv --as-of 2026-12-15
```

The sample dates are fixed around 2026-12-15 so the numbers are reproducible. Use your export date for `--as-of` when you swap in real data.

The free CLI validates and summarizes the bid log locally. The paid Construction Takeoff & Bid Tracking Ops Pack adds an importable n8n workflow, a 550-row sample dataset, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook: https://benthepythondev.gumroad.com/l/noheb?utm_source=oss_starter&utm_medium=scaffold&utm_campaign=factory_bundles
