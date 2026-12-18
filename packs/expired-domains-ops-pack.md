# Expired Domains Ops Pack ($59 One-Time)

> Owned-domain Pinterest Product & Article Rich Pin landing page, 2:3 visual search catalog, ungated 12-row sample CSV, and live 3-node n8n change-review simulator for the **Expired Domains Ops Pack** ($59 one-time ZIP on Gumroad).

- Canonical Product Rich Pin URL: https://listingrail.com/packs/expired-domains-ops-pack/
- Canonical Setup Guide (Article Rich Pin): https://listingrail.com/packs/expired-domains-ops-pack/guide/
- Ungated 12-row Sample CSV: https://listingrail.com/packs/expired-domains-ops-pack/sample_observations.csv
- Gumroad Checkout ($59 one-time, EU VAT handled by Gumroad MoR): https://benthepythondev.gumroad.com/l/yvjml
- Related Live Apify Collector (separate product): https://apify.com/benthepythondev/expired-domains-scraper
- Pinterest Catalog Feeds:
  - CSV: https://listingrail.com/packs/expired-domains-ops-pack/pinterest-catalog.csv
  - RSS/XML: https://listingrail.com/packs/expired-domains-ops-pack/catalog.xml
  - JSON Manifest: https://listingrail.com/packs/expired-domains-ops-pack/pinterest-catalog.json

## Verified ZIP Contents (6.00 KB, 5 Files, SHA-256 d1a773dbc8575c77...)

1. `expired-domains-ops-pack_workflow.json` (2,726 bytes): 3 connected core n8n nodes (`Run example` -> `Sample observations` -> `Flag material changes`) with offline JavaScript validation, `minimumPercent = 10`, `[id, currency]` series key, and same-timestamp conflict fail-stop.
2. `expired-domains-ops-pack_sample_400.csv` (39,361 bytes): 400 synthetic observations across 5 columns (`id, entity_name, metric_value, currency, captured_at`) and 134 series (266 material flags at 10%).
3. `NOTION_TEMPLATE.md` (154 bytes): Master Dashboard outline naming `Table`, `Pipeline`, and `Alerts` views.
4. `expired-domains-ops-pack_calculator.csv` (477 bytes): Editable capacity and monthly savings spreadsheet (`C6 = C2*C4/60`, `C7 = C6*C3-C5`; Playbook example 600 records/mo, $65/hr, 1 min/row, $50/mo cost -> 10.0 hrs/mo, $600 net/mo, 2.95-day payback, $7,141 Year-1 net).
5. `PLAYBOOK.md` (1,231 bytes): 5-step quickstart with expected +10.00% and -25.45% sample output and rollout notes.

## Explicit Limits

- All 400 sample rows are synthetic schema test records, not live expired-domain listings or registrar drop feeds.
- No live domain scraping, WHOIS API keys, proxy credentials, or third-party data licenses are included in the ZIP.
- `NOTION_TEMPLATE.md` is a lightweight 3-view workspace outline, not a hosted Notion template share link.
- Independent workflow kit created with AI tools and verified in code; not affiliated with GoDaddy, ExpiredDomains.net, Ahrefs, Moz, or Majestic.

## Verified Dec 18, 2026 Year-1 Cost Comparison

| Option | Billing | Year-1 Spend |
| --- | --- | --- |
| Expired Domains Ops Pack | $59 one-time ZIP | $59 |
| Majestic Lite | $49.99/mo billed monthly | $600 |
| Moz Pro Standard | $79/mo billed yearly ($99/mo monthly) | $948 |
| Majestic Pro | $99.99/mo billed monthly | $1,200 |
| Moz Pro Medium | $143/mo billed yearly ($179/mo monthly) | $1,716 |
| Moz Pro Large | $239/mo billed yearly ($299/mo monthly) | $2,868 |
| Majestic API | $399.99/mo billed monthly | $4,800 |
