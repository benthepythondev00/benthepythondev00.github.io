# Tech Stack Detector Ops Pack

> One-time $99 offline n8n change-review kit for B2B SaaS Ops teams: importable 3-node n8n workflow JSON, 600-row synthetic CSV across 200 record IDs (400 flags at 10%), Notion 3-view Master Dashboard outline, raw-grid ROI spreadsheet calculator, and setup playbook.

- Owned-domain Product Rich Pin page: https://listingrail.com/packs/tech-stack-detector-ops-pack/
- Owned-domain Article Rich Pin setup guide: https://listingrail.com/packs/tech-stack-detector-ops-pack/guide/
- Direct Gumroad checkout ($99 one-time, instant ZIP): https://benthepythondev.gumroad.com/l/ntqopa
- Ungated 12-row sample CSV: https://listingrail.com/packs/tech-stack-detector-ops-pack/sample_observations.csv
- Pinterest Visual Catalog CSV: https://listingrail.com/packs/tech-stack-detector-ops-pack/pinterest-catalog.csv
- Pinterest Merchant RSS XML: https://listingrail.com/packs/tech-stack-detector-ops-pack/catalog.xml
- Structured catalog manifest JSON: https://listingrail.com/packs/tech-stack-detector-ops-pack/pinterest-catalog.json
- Live website detection (separate actor): https://apify.com/benthepythondev/tech-stack-detector

## Verified ZIP Contents (7,538 bytes, SHA-256 `ab071cb3bcc0db1d0f711dfb2ae35f1bb4932500949ee76421076c514829111d`)

1. `tech-stack-detector-ops-pack_workflow.json` (2,734 bytes): 3-node offline n8n workflow (`Run example`, `Sample observations`, `Flag material changes`). Default demo flags `+10%` (100 -> 110) and `-25.45%` (110 -> 82).
2. `tech-stack-detector-ops-pack_sample_600.csv` (60,379 bytes): 600 synthetic observations across 200 series (`id,entity_name,metric_value,currency,captured_at`) producing 400 flags at `minimumPercent = 10`.
3. `NOTION_TEMPLATE.md` (162 bytes): Master Dashboard outline naming `Table`, `Pipeline`, and `Alerts` views.
4. `tech-stack-detector-ops-pack_calculator.csv` (477 bytes): Raw-grid ROI spreadsheet (`C6 = =C2*C4/60`, `C7 = =C6*C3-C5`; 600 records x 1 min / 60 = 10 hours; 10 x $65 - $50 = $600 net monthly savings).
5. `PLAYBOOK.md` (1,245 bytes): 5-step quickstart, validation contract, and explicit scope limits.

## Explicit Scope Limits

- Offline CSV review kit: does not scan live websites, send HTTP requests, or query DNS.
- Halts immediately on non-positive `metric_value`, missing `id`/`currency`, invalid `captured_at`, or conflicting values at the same timestamp.
- 600-row CSV is synthetic test data; replace with your own operational export before live review.
- Notion file is a 162-byte structural outline, not a pre-populated hosted workspace.

## 2:3 Pinterest Visual Search Pins (1400x2100 PNG / 1000x1500 WebP)

- Pin 1: [Tech Stack Detector Ops Pack ($99 Once): Offline n8n Change Ledger](https://listingrail.com/packs/tech-stack-detector-ops-pack/pin-metric-diff-ledger-2x3.png)
- Pin 2: [3-Node Offline n8n Change-Review Blueprint + Setup Guide](https://listingrail.com/packs/tech-stack-detector-ops-pack/pin-n8n-3node-blueprint-2x3.png)
- Pin 3: [B2B Ops Change Review: $99 Once vs $2,400-$5,940/Yr SaaS](https://listingrail.com/packs/tech-stack-detector-ops-pack/pin-year1-ops-cost-benchmark-2x3.png)
