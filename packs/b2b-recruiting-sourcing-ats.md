# B2B Recruiting Sourcing & ATS Ops Pack

> A one-time $79 operational kit for recruiting ops teams combining an importable 3-node n8n workflow, a 600-row structured sample CSV, a Notion workspace blueprint, and an ROI spreadsheet calculator.

- **Price:** $79 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/b2b-recruiting-sourcing-ats/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Recruiting & talent ops teams |
| Category | Recruiting Ops |
| Price | $79 one-time |
| ZIP archive | 7.39 KB |
| Sample CSV | 600 rows (b2b-recruiting-sourcing-ops-pack_sample_600.csv) |
| n8n workflow | 3 nodes (b2b-recruiting-sourcing-ops-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

Recruiting agencies and internal talent teams juggle candidate exports from LinkedIn, Wellfound, and Greenhouse/Lever while paying $99-$500+/month for sourcing CRMs that still require manual stage updates and duplicate cleanup.

- Importable n8n Workflow (b2b-recruiting-sourcing-ops-pack_workflow.json) — 3-node starter pipeline
- Structured Sample Dataset (b2b-recruiting-sourcing-ops-pack_sample_600.csv) — 600 populated rows across id, entity_name, metric_value, currency, captured_at
- Notion Workspace Blueprint (NOTION_TEMPLATE.md) — pre-structured database views for tables and pipelines
- ROI Spreadsheet Calculator CSV — model sourcing hours saved per recruiter

## Free sample preview

Importable 3-node n8n automation starter ready to connect your candidate intake webhook or schedule to your ATS or Notion recruiting workspace.

### Sample CSV: b2b-recruiting-sourcing-ops-pack_sample_600.csv (600 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| id | entity_name | metric_value | currency | captured_at |
| --- | --- | --- | --- | --- |
| REC-001 | Senior Backend Engineer — Berlin | 95000 | EUR | 2026-12-01T08:00:00Z |
| REC-002 | Staff Data Engineer — Remote US | 185000 | USD | 2026-12-01T08:05:00Z |
| REC-003 | Principal DevOps Lead — London | 118000 | GBP | 2026-12-01T08:10:00Z |
| REC-004 | Head of RevOps — Austin | 162000 | USD | 2026-12-01T08:15:00Z |

### n8n workflow: b2b-recruiting-sourcing-ops-pack_workflow.json (3 nodes)

```json
{
  "name": "B2B Recruiting Sourcing & ATS Pipeline",
  "nodes": [
    {
      "name": "Sourcing Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Fetch & Map Candidate Rows",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "name": "Format ATS Handoff Payload",
      "type": "n8n-nodes-base.set"
    }
  ],
  "connections": {
    "Sourcing Schedule Trigger": {
      "main": [
        [
          {
            "node": "Fetch & Map Candidate Rows"
          }
        ]
      ]
    },
    "Fetch & Map Candidate Rows": {
      "main": [
        [
          {
            "node": "Format ATS Handoff Payload"
          }
        ]
      ]
    }
  }
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- Requisition Pipeline Table (role, compensation band, stage, owner)
- Sourcing Funnel Board (Sourced -> Screened -> Submitted -> Offer)
- Weekly Placement Velocity Summary

Core database properties: `Requisition ID`, `Role / Entity`, `Comp Metric`, `Currency`, `Captured Timestamp`, `Pipeline Stage`

### ROI calculator defaults

- Manual ops hours saved per week: 4.5
- Blended team hourly rate: $75
- Replaced SaaS monthly cost: $129
- Pack price used for payback: $79

Open https://listingrail.com/packs/b2b-recruiting-sourcing-ats/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $79 one-time | n8n JSON + Notion + 600-row CSV | Lean recruiting teams building a custom n8n + Notion sourcing bridge | Starter 3-node workflow requires adding your ATS API credentials |
| Recruiterflow | $99-$129/user/mo | Hosted Recruiting CRM/ATS | Agencies wanting built-in email sequences and Chrome extension | Per-seat recurring subscription every month |
| Gem | Custom (~$500+/mo) | Enterprise Sourcing CRM | In-house enterprise talent teams needing deep Greenhouse/Workday sync | Annual enterprise contract and implementation overhead |
| Greenhouse / Lever | $300+/mo | Full ATS Platform | Companies needing compliant job boards, scorecards, and offer letters | Heavyweight when you only need a lightweight sourcing ops layer |

## Tradeoffs and limits

- The 3-node n8n workflow is a starter pipeline skeleton — you configure your own ATS API endpoint (Greenhouse, Lever, Ashby) and credentials inside n8n.
- The 600-row CSV uses a generic 5-column schema (id, entity_name, metric_value, currency, captured_at) for immediate import and schema checks; extend columns to match your ATS.
- Does not include LinkedIn scraping or candidate email lookup credits.

## FAQ

**What columns are in the 600-row sample CSV?**

The live file b2b-recruiting-sourcing-ops-pack_sample_600.csv contains 600 populated records across five schema-check columns: id, entity_name, metric_value, currency, and captured_at.

**Does this replace Greenhouse, Lever, or Ashby?**

No. It is a lightweight ops bridge and Notion workspace blueprint that pairs with an existing ATS or runs a boutique agency's sourcing pipeline without per-seat CRM fees.

**How many nodes are in the included n8n workflow?**

It ships as a clean 3-node importable n8n JSON workflow (b2b-recruiting-sourcing-ops-pack_workflow.json) ready to import and bind to your ATS or job-board API credentials.

**Is there a recurring subscription?**

No. It is a single $79 one-time payment on Gumroad with instant ZIP download (7.39 KB).

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `b2b-recruiting-sourcing-ops-pack_workflow.json`, `b2b-recruiting-sourcing-ops-pack_sample_600.csv`, `NOTION_TEMPLATE.md`, and the ROI calculator CSV.
3. Import `b2b-recruiting-sourcing-ops-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `b2b-recruiting-sourcing-ops-pack_sample_600.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
5. Copy `NOTION_TEMPLATE.md` into Notion and adapt the views and properties to your team.
6. Model payback with the ROI calculator CSV before connecting live data.

## Related packs

- [Agency Automated Client KPI & Alerting Pack](https://listingrail.com/packs/agency-client-kpi-alerting.md): $49 one-time, 300-row sample CSV, 4-node n8n JSON.
- [B2B Data Ops & Enrichment Automation Pack](https://listingrail.com/packs/b2b-data-ops-enrichment.md): $129 one-time, 1,000-row sample CSV, 4-node n8n JSON.
- [Cars.com Ops Pack](https://listingrail.com/packs/cars-com-ops.md): $59 one-time, 400-row sample CSV, 3-node n8n JSON.

## Discovery links

- All 13 B2B ops packs (HTML): https://listingrail.com/packs/
- Markdown index: https://listingrail.com/packs/index.md
- Agent index (llms.txt): https://listingrail.com/packs/llms.txt
- Conversational NLWeb API (POST /ask): https://factory-bundles-nlweb.netlify.app/ask
- Schema.org MCP server (POST /mcp): https://factory-bundles-nlweb.netlify.app/mcp
- Agent API guide: https://factory-bundles-nlweb.netlify.app/llms.txt
- Official Gumroad storefront: https://benthepythondev.gumroad.com/
