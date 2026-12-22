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

The free MIT `takeoffops` starter CLI validates bid logs, reviews consecutive bid revision changes at or above 10 percent, routes a bid revision worksheet, resolves a time budget workbook and serves a local read-only JSON API. The paid Construction Takeoff & Bid Tracking Ops Pack ($139 one-time) adds 550 synthetic observations, an inactive n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a review worksheet for spreadsheets or Notion, a time budget calculator, a setup guide and the START-HERE archive. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Created with AI assistance: https://benthepythondev.gumroad.com/l/noheb?utm_source=oss_starter&utm_medium=scaffold&utm_campaign=factory_bundles
