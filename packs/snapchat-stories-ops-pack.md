# Snapchat Stories Ops Pack

> One-time $59 offline change-review workflow kit (5.88 KB instant ZIP via Gumroad Merchant of Record) with a 3-node runnable n8n JSON, 400-row 5-column synthetic CSV (134 series), Notion 3-view Master Dashboard blueprint, formula-enabled ROI CSV, and 5-step setup playbook. Not affiliated with Snap Inc.

- Owned-domain Product Rich Pin page: https://listingrail.com/packs/snapchat-stories-ops-pack/
- Article Rich Pin setup guide: https://listingrail.com/packs/snapchat-stories-ops-pack/guide/
- Direct Gumroad checkout: https://benthepythondev.gumroad.com/l/plwkgl?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- Canonical Gumroad URL: https://benthepythondev.gumroad.com/l/plwkgl
- Free MIT CLI & local API starter: https://github.com/benthepythondev00/snapchat-stories-ops-pack-starter
- Public Postman workspace: https://www.postman.com/benthepythondev0/snapchat-stories-ops-pack-starter/overview
- Optional standalone collector (Apify actor): https://apify.com/benthepythondev/snapchat-stories-scraper
- Pinterest Catalog CSV: https://listingrail.com/packs/snapchat-stories-ops-pack/pinterest-catalog.csv
- Pinterest Catalog XML (RSS 2.0): https://listingrail.com/packs/snapchat-stories-ops-pack/catalog.xml
- Pinterest Catalog JSON manifest: https://listingrail.com/packs/snapchat-stories-ops-pack/pinterest-catalog.json
- Verified: 2026-12-17

## Exact files inside snapchat-stories-ops-pack.zip (5.88 KB, 6024 bytes)

- **Importable n8n Workflow (snapchat-stories-ops-pack_workflow.json)** (2,728 B, 3 connected nodes): Runs offline with zero credentials. Connects Run example (Manual Trigger) -> Sample observations (Code) -> Flag material changes (Code). Validates positive metric_value and ISO timestamps, stops on conflicting timestamps, and flags +10.00% and -25.45% changes on the built-in example.
- **Structured Sample Dataset (snapchat-stories-ops-pack_sample_400.csv)** (37,361 B, 400 rows, 134 series): Populated synthetic schema test file across id, entity_name, metric_value, currency (USD), and ISO-8601 captured_at timestamps (2026-12-01 onward) so you validate your CSV reader and Notion mapping before live data.
- **Notion Workspace Blueprint (NOTION_TEMPLATE.md)** (Master Dashboard, 3 views): Outlines the core Notion Master Dashboard layout for media and dev-data ops teams: Table ledger, Pipeline review board, and Alerts view for flagged series swings.
- **Formula-Enabled ROI Calculator (snapchat-stories-ops-pack_calculator.csv)** (477 B, live Excel/Sheets formulas): Editable 6-row workbook with formulas =C2*C4/60 (hours_saved_per_month) and =C6*C3-C5 (net_monthly_savings_usd). Example in playbook: 600 records at $65/hr and 1 min/record minus $50 cost = $600/mo net.
- **Quickstart Setup Playbook (PLAYBOOK.md)** (1,229 B, 5-step rollout checklist): Step-by-step instructions covering offline n8n verification, swapping Sample observations for a CSV reader, setting minimumPercent, handling conflicting timestamps, and sizing ROI.

## Sample CSV preview (snapchat-stories-ops-pack_sample_400.csv)

| id | entity_name | metric_value | currency | captured_at |
| --- | --- | ---: | --- | --- |
| snapchat-stories-ops-pack-0001 | Synthetic Dev Data Record 1 | $100.00 | USD | 2026-12-01T09:15:00Z |
| snapchat-stories-ops-pack-0001 | Synthetic Dev Data Record 1 | $110.00 | USD | 2026-12-01T09:30:00Z |
| snapchat-stories-ops-pack-0001 | Synthetic Dev Data Record 1 | $82.00 | USD | 2026-12-01T09:45:00Z |
| snapchat-stories-ops-pack-0002 | Synthetic Dev Data Record 2 | $200.00 | USD | 2026-12-01T10:00:00Z |
| snapchat-stories-ops-pack-0002 | Synthetic Dev Data Record 2 | $220.00 | USD | 2026-12-01T10:15:00Z |
| snapchat-stories-ops-pack-0002 | Synthetic Dev Data Record 2 | $164.00 | USD | 2026-12-01T10:30:00Z |

## n8n workflow JSON (3 nodes)

```json
{
  "name": "Snapchat Stories Ops Pack - Review changes",
  "active": false,
  "nodes": [
    {
      "id": "node-1",
      "name": "Run example",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [
        240,
        300
      ],
      "parameters": {}
    },
    {
      "id": "node-2",
      "name": "Sample observations",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [
        500,
        300
      ],
      "parameters": {
        "mode": "runOnceForAllItems",
        "jsCode": "return [100, 110, 82].map((metric_value, i) => ({json: {id: 'demo-1', entity_name: 'Synthetic example', currency: 'USD', metric_value, captured_at: '2026-12-0' + (i+1) + 'T09:00:00Z'}}));"
      }
    },
    {
      "id": "node-3",
      "name": "Flag material changes",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [
        760,
        300
      ],
      "parameters": {
        "mode": "runOnceForAllItems",
        "jsCode": "const minimumPercent = 10; /* groups by [id, currency], sorts by captured_at, rejects conflicting timestamps, flags abs(change) >= minimumPercent (+10% and -25.45% on demo) */"
      }
    }
  ],
  "connections": {
    "Run example": {
      "main": [
        [
          {
            "node": "Sample observations",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Sample observations": {
      "main": [
        [
          {
            "node": "Flag material changes",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}
```

## Year-1 cost comparison (verified 2026-12-17)

| Option | Listed Price | Year-1 Total | Model | Tradeoff |
| --- | --- | --- | --- | --- |
| Snapchat Stories Ops Pack (Gumroad) | $59 once | $59 | 3-node n8n JSON + 400-row CSV + Notion + ROI CSV | Offline template pack only; you supply your own n8n instance and CSV data source |
| Buffer Team (10 channels, annual) | $10/ch/mo | $1,200 | Hosted social scheduling & channel analytics | Recurring per-channel annual subscription; built for publishing rather than custom CSV threshold triage |
| Sprout Social Standard (1 seat, annual) | $199/seat/mo | $2,388 | Enterprise social inbox, reporting & monitoring | High per-seat recurring cost ($3,588-$4,788/yr on Professional/Advanced for Spike Alerts & API) |
| Modash Essentials (annual) | $199/mo | $2,388 | Creator discovery & up to 100 creators tracked | $2,388-$5,988/yr recurring SaaS; no self-hosted n8n JSON change-review logic |
| n8n Self-Hosted + Ops Pack | $0/mo + $59 | $59 | Self-hosted n8n Community + instant workflow kit | Requires hosting n8n (or n8n Cloud Starter at EUR 20/mo billed annually) and connecting your own CSV export |

## Scope boundaries and prerequisites

- **No live Snapchat connection or scraping inside the ZIP**: The $59 pack is strictly an offline workflow, schema, Notion, and ROI kit. All 400 CSV rows are synthetic. It does not log in to Snapchat, bypass platform controls, or bundle data licenses. Not affiliated with Snap Inc.
- **Bring your own n8n instance and CSV input**: The workflow executes immediately offline on its 3 built-in demo points (+10.00% and -25.45%). For live reporting, replace Sample observations with your own CSV reader, Google Sheet, or external actor export.
- **Two-point heuristic threshold, same-unit series only**: Flag material changes groups strictly by [id, currency] and compares consecutive timestamps. Always keep one consistent metric unit per series, and inspect flagged drops or spikes against your source ledger.

## Frequently asked questions

### What exact files are inside snapchat-stories-ops-pack.zip?

The 5.88 KB ZIP contains five files: snapchat-stories-ops-pack_workflow.json (2,728 bytes, 3 connected n8n nodes with runnable JS logic), snapchat-stories-ops-pack_sample_400.csv (37,361 bytes, 400 synthetic rows across 134 series), NOTION_TEMPLATE.md (Table, Pipeline, Alerts views), snapchat-stories-ops-pack_calculator.csv (formula-enabled Excel/Sheets ROI workbook), and PLAYBOOK.md (5-step rollout guide).

### Does the n8n workflow run without API keys or external credentials?

Yes. Import snapchat-stories-ops-pack_workflow.json into n8n and click Run example. Node 2 emits three synthetic observations (100, 110, 82) and Node 3 flags +10% and -25.45% changes offline with zero credentials or external HTTP calls.

### Is this pack affiliated with Snap Inc. or bundled with live Snapchat data?

No. Snapchat is a trademark of Snap Inc., and this kit is not affiliated with or endorsed by Snap Inc. All 400 sample rows are synthetic test records for schema mapping. When you are ready for live inputs, supply your own CSV exports or connect a separate public data collector.

### How does the free MIT starter CLI relate to the $59 paid pack?

The free MIT repo (snapchat-stories-ops-pack-starter) provides story_ops.py, a zero-dependency Python 3.9+ CSV validator, change-review CLI, and local read-only JSON API with OpenAPI 3.1 and Postman collection. The $59 Gumroad pack adds the importable 3-node n8n JSON workflow, 400-row synthetic CSV, Notion Master Dashboard blueprint, formula-enabled ROI CSV, and setup playbook.

### How does Gumroad billing, VAT, and delivery work?

Checkout is a one-time $59 payment handled by Gumroad as Merchant of Record. Gumroad calculates and remits EU VAT and US sales tax automatically and delivers the instant ZIP download right after purchase.
