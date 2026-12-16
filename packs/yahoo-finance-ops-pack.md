# Yahoo Finance Ops Pack

> One-time $129 Private Capital Ops workflow pack (9.11 KB instant ZIP via Gumroad Merchant of Record) with a 3-node n8n daily sync JSON, 800-row 5-column sample CSV, Notion 3-view Master Dashboard blueprint, editable ROI calculator CSV, and 3-step setup playbook.

- Owned-domain Product Rich Pin page: https://listingrail.com/packs/yahoo-finance-ops-pack/
- Article Rich Pin setup guide: https://listingrail.com/packs/yahoo-finance-ops-pack/guide/
- Direct Gumroad checkout: https://benthepythondev.gumroad.com/l/fdgec?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- Canonical Gumroad URL: https://benthepythondev.gumroad.com/l/fdgec
- Free MIT snapshot audit CLI starter: https://github.com/benthepythondev00/yahoo-finance-ops-pack-starter
- Optional live HTTP feed (Apify actor): https://apify.com/benthepythondev/yahoo-finance-scraper
- Pinterest Catalog CSV: https://listingrail.com/packs/yahoo-finance-ops-pack/pinterest-catalog.csv
- Pinterest Catalog XML (RSS 2.0): https://listingrail.com/packs/yahoo-finance-ops-pack/catalog.xml
- Pinterest Catalog JSON manifest: https://listingrail.com/packs/yahoo-finance-ops-pack/pinterest-catalog.json
- Verified: 2026-12-16

## Exact files inside yahoo-finance-ops-pack.zip (9.11 KB)

- **Importable n8n Workflow (yahoo-finance-ops-pack_workflow.json)** (1,234 B, 3 connected nodes): Named Yahoo Finance Ops Pack Daily Sync. Connects Schedule Trigger -> Fetch Data (HTTP Request) -> Upsert Sheet (Google Sheets) so you plug in your preferred Yahoo Finance HTTP endpoint and sheet ID.
- **Structured Sample Dataset (yahoo-finance-ops-pack_sample_800.csv)** (73,445 B, 800 rows, 5 columns): Populated synthetic schema benchmark across id, entity_name, metric_value (49.00 to 495.25), currency (USD), and ISO-8601 captured_at timestamps (2026-12-01 to 2026-12-09) for dry-run sheet mapping.
- **Notion Workspace Blueprint (NOTION_TEMPLATE.md)** (Master Dashboard, 3 views): Defines the core Master Dashboard structure for Private Capital Ops teams: Table ledger, Pipeline review board, and Alerts view for exception triage.
- **ROI Spreadsheet Calculator (yahoo-finance-ops-pack_calculator.csv)** (Editable 4-row savings model): Models monthly_records (800), hourly_analyst_rate_usd ($65.00), hours_saved_per_month (14.0), and estimated_monthly_roi_usd ($910.00) in Excel or Google Sheets.
- **Quickstart Setup Playbook (PLAYBOOK.md)** (3-step rollout checklist): Covers n8n JSON import, HTTP data source plus Google Sheets credential wiring, and sample CSV validation before activating your recurring schedule.

## Sample CSV preview (yahoo-finance-ops-pack_sample_800.csv)

| id | entity_name | metric_value | currency | captured_at |
| --- | --- | ---: | --- | --- |
| yahoo-finance-ops-pack-0001 | Private Capital Ops Record 1 | $52.75 | USD | 2026-12-01T09:15:00Z |
| yahoo-finance-ops-pack-0002 | Private Capital Ops Record 2 | $56.50 | USD | 2026-12-01T09:30:00Z |
| yahoo-finance-ops-pack-0003 | Private Capital Ops Record 3 | $60.25 | USD | 2026-12-01T09:45:00Z |
| yahoo-finance-ops-pack-0004 | Private Capital Ops Record 4 | $64.00 | USD | 2026-12-01T10:00:00Z |
| yahoo-finance-ops-pack-0005 | Private Capital Ops Record 5 | $67.75 | USD | 2026-12-01T10:15:00Z |

## n8n workflow JSON (3 nodes)

```json
{
  "name": "Yahoo Finance Ops Pack Daily Sync",
  "active": false,
  "nodes": [
    {
      "id": "node-1",
      "name": "Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger",
      "typeVersion": 1,
      "position": [
        240,
        300
      ],
      "parameters": {}
    },
    {
      "id": "node-2",
      "name": "Fetch Data",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [
        500,
        300
      ],
      "parameters": {}
    },
    {
      "id": "node-3",
      "name": "Upsert Sheet",
      "type": "n8n-nodes-base.googleSheets",
      "typeVersion": 1,
      "position": [
        760,
        300
      ],
      "parameters": {}
    }
  ],
  "connections": {
    "Schedule Trigger": {
      "main": [
        [
          {
            "node": "Fetch Data",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Fetch Data": {
      "main": [
        [
          {
            "node": "Upsert Sheet",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "settings": {
    "executionOrder": "v1"
  },
  "meta": {
    "instanceId": "factory-core-yahoo-finance-ops-pack"
  }
}
```

## Year-1 cost comparison (verified Dec 16, 2026)

| Option | Listed Price | Year-1 Total | Model | Tradeoff |
| --- | --- | --- | --- | --- |
| Yahoo Finance Ops Pack (Gumroad) | $129 once | $129 | 3-node n8n JSON + 800-row CSV + Notion + ROI CSV | You supply your own n8n instance and live HTTP market data source |
| Financial Modeling Prep API | $19-$99/mo (annual) | $228-$1,188 | Hosted equity & fundamentals REST API ($29-$139/mo monthly) | API subscription only; commercial display license separate; no n8n or Notion ops boilerplate |
| Koyfin | $39-$299/mo (annual) | $468-$3,588 | Hosted web terminal (Plus $39, Premium $79, Advisor $209-$299) | Recurring per-seat SaaS inside Koyfin; no self-hosted n8n JSON pipeline |
| Alpha Vantage Premium | $49.99-$249.99/mo | $499-$2,499 | Hosted market & options API key (75 to 1,200 req/min) | Raw API access only; ops teams still build schedule sync, sheet upsert, and alert tracking |

## Tradeoffs and prerequisites

- **Bring your own HTTP market data source**: The Fetch Data node in yahoo-finance-ops-pack_workflow.json ships with empty parameters so you can bind your own HTTP feed (such as the benthepythondev/yahoo-finance-scraper Apify actor, an internal gateway, or a licensed market API) without hard-coded secrets.
- **800-row CSV is synthetic schema test data**: Every record in yahoo-finance-ops-pack_sample_800.csv uses structured benchmark rows (Private Capital Ops Record 1 through 800, 49.00 to 495.25 USD) so you can validate Google Sheets upsert columns and downstream formulas before attaching live tickers.
- **Lightweight starter scaffold, not a hosted terminal**: The entire ZIP is 9.11 KB across 5 plain files (JSON, CSV, Markdown). There is no hosted dashboard, no bundled OAuth connectors, and no per-seat cloud login on our servers.
- **Pair with our free MIT snapshot audit CLI before buying**: If you want to verify snapshot drift, stale feeds, duplicate timestamps, or currency flips in Python right now at $0, start with the open-source yahoo-finance-ops-pack-starter repository first.

## Frequently asked questions

### What exact files come inside the Yahoo Finance Ops Pack ZIP?

The 9.11 KB instant download ZIP contains five files: yahoo-finance-ops-pack_workflow.json (3-node n8n workflow), yahoo-finance-ops-pack_sample_800.csv (800-row 5-column sample CSV), NOTION_TEMPLATE.md (Master Dashboard blueprint with Table, Pipeline, and Alerts views), yahoo-finance-ops-pack_calculator.csv (4-row ROI model), and PLAYBOOK.md (3-step setup checklist).

### Does the pack include a live Yahoo Finance API key or live stock prices?

No. The 800-row CSV is synthetic benchmark data for verifying column mapping, and the n8n Fetch Data HTTP Request node ships ready for your own endpoint URL and credentials. For live Yahoo Finance quotes, fundamentals, and OHLCV history without API keys, teams commonly point the HTTP node at the benthepythondev/yahoo-finance-scraper Apify actor.

### How does the one-time $129 price compare to Koyfin, FMP, or Alpha Vantage?

Koyfin ($39-$299/mo billed annually), Financial Modeling Prep ($19-$99/mo annual, $29-$139/mo monthly), and Alpha Vantage Premium ($49.99-$249.99/mo) are recurring subscriptions for hosted terminals or raw API feeds. Yahoo Finance Ops Pack is a one-time $129 operational workflow template pack sold via Gumroad Merchant of Record with EU VAT and tax invoicing handled at checkout.

### Can I test the snapshot audit workflow for free before paying $129?

Yes. The companion open-source yahoo-finance-ops-pack-starter on GitHub (MIT license, zero third-party Python dependencies) lets you audit metric snapshot CSVs for stale feeds, large moves, currency changes, and duplicates locally before purchasing the n8n, Notion, and ROI bundle.

### What is the license and refund policy?

Gumroad acts as Merchant of Record with instant ZIP delivery and automatic VAT or sales tax invoices. One purchase covers internal team use inside your organization; resale or redistribution of the files is not permitted. Email benthepythondev0@gmail.com with your Gumroad receipt within 60 days for a refund.
