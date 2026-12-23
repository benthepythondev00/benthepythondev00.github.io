# Douyin Video & Downloader Ops Pack ($59 One-Time)

> Preview the V2 offline n8n checklist. One Gumroad ZIP means V1 only. Look for two ZIPs for V2.

## V2 clip export checklist

The 4,878-byte V2 archive contains a manual n8n workflow, 400 synthetic clip records, the expected
output JSON, a Notion outline, calculator and playbook. It does not download media or grant rights.
[Three example records](https://listingrail.com/packs/douyin-video-downloader-ops-pack/sample_clips.csv) produce one authorized MP4 ready for export, one FLV
format issue and one exclusion for unknown permission. The full CSV gives 265 ready, 68 format issues and 67 exclusions.

- Canonical Product Rich Pin URL: https://listingrail.com/packs/douyin-video-downloader-ops-pack/
- Canonical Setup Guide (Article Rich Pin): https://listingrail.com/packs/douyin-video-downloader-ops-pack/guide/
- Ungated 12-row Sample CSV: https://listingrail.com/packs/douyin-video-downloader-ops-pack/sample_observations.csv
- Gumroad Checkout ($59 one-time, EU VAT handled by Gumroad MoR): https://benthepythondev.gumroad.com/l/uandnc
- Free MIT CLI Companion: https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack
- Related Live Apify Collector (separate product): https://apify.com/benthepythondev/douyin-video-scraper
- Pinterest Catalog Feeds:
  - CSV: https://listingrail.com/packs/douyin-video-downloader-ops-pack/pinterest-catalog.csv
  - RSS/XML: https://listingrail.com/packs/douyin-video-downloader-ops-pack/catalog.xml
  - JSON Manifest: https://listingrail.com/packs/douyin-video-downloader-ops-pack/pinterest-catalog.json

## Original V1 metric tracker (6,123 bytes)

1. `douyin-video-downloader-ops-pack_workflow.json` (2,744 bytes): 3 connected n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, and same-timestamp conflict error guard.
2. `douyin-video-downloader-ops-pack_sample_400.csv` (40,161 bytes): 400 synthetic observations across 134 series (`id, entity_name, metric_value, currency, captured_at`), producing 266 material change flags at 10%.
3. `NOTION_TEMPLATE.md` (174 bytes): Master Dashboard outline with `Table`, `Pipeline`, and `Alerts` views.
4. `douyin-video-downloader-ops-pack_calculator.csv` (477 bytes): Formula-enabled Excel/Google Sheets ROI workbook (`C6 = C2*C4/60`, `C7 = C6*C3-C5`).
5. `PLAYBOOK.md` (1,259 bytes): 5-step offline test and rollout instructions.

## Explicit Limits

- All 400 sample rows are synthetic schema test records.
- No live Douyin scraping, login, credentials, media downloads, or data licenses are included in the ZIP.
- Independent third-party workflow pack; not affiliated with ByteDance Ltd. or Douyin.

## Verified Dec 17, 2026 Year-1 Cost Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
| Douyin Video & Downloader Ops Pack | $59 one-time ZIP | $59 |
| n8n Cloud Pro (10k runs/mo) | EUR 50/mo billed annually | EUR 600 |
| Brand24 Individual (3 keywords) | $199/mo billed annually | $2,388 |
| Sprout Social Standard (1 seat) | $199/seat/mo billed annually | $2,388 |
| Brand24 Pro / Sprout Social Advanced | $399/mo billed annually | $4,788 |
