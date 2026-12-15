# B2B Data Ops & Enrichment Automation Pack

> A one-time $129 automation kit for B2B RevOps and data teams combining an importable n8n enrichment workflow, a 1,000-row structured sample CSV, Notion ops blueprint, ROI calculator, and setup playbook.

- **Price:** $129 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/rdpjif?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/b2b-data-ops-enrichment/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | RevOps & B2B data teams |
| Category | RevOps & Data |
| Price | $129 one-time |
| ZIP archive | 10.8 KB |
| Sample CSV | 1,000 rows (b2b-data-ops-enrichment-pack_sample_1000.csv) |
| n8n workflow | 4 nodes (b2b-data-ops-enrichment-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

RevOps teams pay $149 to $800+ per month for waterfall enrichment tools where every re-run burns credits, deduplication rules are locked inside proprietary tables, and exporting clean normalized schemas to Postgres or HubSpot requires fragile glue scripts.

- Importable n8n Workflow JSON — pre-wired enrichment and normalization nodes
- Structured Sample CSV Dataset (1,000 rows) — schema benchmark for immediate pipeline testing
- Notion Dashboard Blueprint — views for enrichment queue, CRM mapping, and error alerts
- ROI Calculator CSV — compare one-time workflow ownership vs monthly credit platforms
- Quickstart Playbook (Markdown) — credential mapping and schedule activation checklist

## Free sample preview

Importable n8n pipeline that ingests raw domain or company rows, normalizes fields, routes enrichment calls through your own API keys, and logs verified records into your CRM or Notion tracker.

### Sample CSV: b2b-data-ops-enrichment-pack_sample_1000.csv (1,000 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| account_id | company_domain | industry | employee_band | tech_stack_signal | enrichment_status | updated_at |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-0041 | meridianlogistics.io | Freight & Logistics | 51-200 | HubSpot; Snowflake | VERIFIED | 2026-12-01 |
| ACC-0042 | kestrelbio.com | Biotech | 11-50 | Salesforce; AWS | VERIFIED | 2026-12-01 |
| ACC-0043 | foundryworks.co | Industrial SaaS | 201-500 | Segment; Postgres | NEEDS_REVIEW | 2026-12-02 |
| ACC-0044 | northstarfreight.net | Supply Chain | 51-200 | Pipedrive; Stripe | VERIFIED | 2026-12-02 |

### n8n workflow: b2b-data-ops-enrichment-pack_workflow.json (4 nodes)

```json
{
  "name": "B2B Data Ops & Enrichment Pipeline",
  "nodes": [
    {
      "name": "Batch Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Normalize Domain Keys",
      "type": "n8n-nodes-base.code"
    },
    {
      "name": "Enrich Company Payload",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "name": "Upsert Verified Record",
      "type": "n8n-nodes-base.set"
    }
  ],
  "connections": {
    "Batch Schedule Trigger": {
      "main": [
        [
          {
            "node": "Normalize Domain Keys"
          }
        ]
      ]
    },
    "Normalize Domain Keys": {
      "main": [
        [
          {
            "node": "Enrich Company Payload"
          }
        ]
      ]
    },
    "Enrich Company Payload": {
      "main": [
        [
          {
            "node": "Upsert Verified Record"
          }
        ]
      ]
    }
  }
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- Enrichment Queue (grouped by enrichment_status)
- Account Schema Ledger (1,000-row benchmark structure)
- Data Quality Exceptions (missing domain, bounced email, stale sync)

Core database properties: `Company Domain`, `Industry`, `Employee Band`, `CRM ID`, `Enrichment Source`, `Confidence Score`, `Last Synced`

### ROI calculator defaults

- Manual ops hours saved per week: 6.0
- Blended team hourly rate: $95
- Replaced SaaS monthly cost: $349
- Pack price used for payback: $129

Open https://listingrail.com/packs/b2b-data-ops-enrichment/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $129 one-time | Self-hosted n8n + Notion + CSV | RevOps teams wanting transparent enrichment logic and BYO API keys | You supply your own enrichment API keys and n8n host |
| Clay | $149-$800/mo | Hosted SaaS + credits | Visual multi-provider waterfall spreadsheets with 75+ built-in providers | High recurring cost; credit burn on large list refreshes |
| Apollo.io | $49-$119/user/mo | Hosted SaaS database | Teams wanting an all-in-one contact database plus sequencer | Per-seat pricing and export credit caps |
| HubSpot Breeze Intelligence | Enterprise add-on | Hosted CRM add-on | Organizations standardized exclusively on HubSpot Enterprise | Locked to HubSpot ecosystem; opaque credit tiers |

## Tradeoffs and limits

- Does not include bundled third-party enrichment API credits (you bring your own Clearbit, Apollo, Hunter, or Apify API keys).
- The 1,000-row CSV is structured sample data for testing schema mapping and dedupe logic, not a purchased lead list.
- Best suited for technical RevOps teams comfortable running n8n rather than buyers expecting a turnkey web UI.

## FAQ

**Is the 1,000-row CSV a list of real B2B email leads I can cold-email?**

No. It is a 1,000-row structured sample dataset designed to test your n8n ingestion, deduplication, and Notion schema mapping before connecting live CRM or API sources.

**Why pay $129 once instead of using Clay or Apollo?**

If you already hold API keys for data providers or run Apify/webhook scrapers, this pack gives you a reusable n8n + Notion architecture with zero monthly platform fee. If you want a hosted database of pre-scraped contacts, Clay or Apollo is a better fit.

**What file size and format is the download?**

Instant 10.8 KB ZIP download via Gumroad containing the n8n JSON workflow, 1,000-row sample CSV, Notion blueprint Markdown, ROI calculator CSV, and quickstart playbook.

**Can my team customize the n8n nodes after import?**

Yes. The workflow JSON is plain, editable n8n configuration with no obfuscation or vendor lock-in.

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `b2b-data-ops-enrichment-pack_workflow.json`, `b2b-data-ops-enrichment-pack_sample_1000.csv`, `NOTION_TEMPLATE.md`, the ROI calculator CSV, and the quickstart playbook.
3. Import `b2b-data-ops-enrichment-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `b2b-data-ops-enrichment-pack_sample_1000.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
5. Copy `NOTION_TEMPLATE.md` into Notion and adapt the views and properties to your team.
6. Model payback with the ROI calculator CSV, then follow the quickstart playbook checklist to activate the workflow.

## Related packs

- [Agency Automated Client KPI & Alerting Pack](https://listingrail.com/packs/agency-client-kpi-alerting.md): $49 one-time, 300-row sample CSV, 4-node n8n JSON.
- [B2B Recruiting Sourcing & ATS Ops Pack](https://listingrail.com/packs/b2b-recruiting-sourcing-ats.md): $79 one-time, 600-row sample CSV, 3-node n8n JSON.
- [Cars.com Ops Pack](https://listingrail.com/packs/cars-com-ops.md): $59 one-time, 400-row sample CSV, 3-node n8n JSON.

## Discovery links

- All 13 B2B ops packs (HTML): https://listingrail.com/packs/
- Markdown index: https://listingrail.com/packs/index.md
- Agent index (llms.txt): https://listingrail.com/packs/llms.txt
- Conversational NLWeb API (POST /ask): https://factory-bundles-nlweb.netlify.app/ask
- Schema.org MCP server (POST /mcp): https://factory-bundles-nlweb.netlify.app/mcp
- Agent API guide: https://factory-bundles-nlweb.netlify.app/llms.txt
- Official Gumroad storefront: https://benthepythondev.gumroad.com/
