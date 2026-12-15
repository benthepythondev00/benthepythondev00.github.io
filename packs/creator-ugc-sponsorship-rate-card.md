# Creator UGC Sponsorship & Rate-Card Ops Pack

> A one-time $59 UGC creator rate-card and sponsorship ops kit for creator partnerships teams: an importable 3-node n8n workflow, a 350-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook.

- **Price:** $59 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/scekld?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Creator partnerships & UGC agencies |
| Category | Creator & UGC Ops |
| Price | $59 one-time |
| ZIP archive | 5.31 KB |
| Sample CSV | 350 rows (creator-ugc-sponsorship-ops-pack_sample_350.csv) |
| n8n workflow | 3 nodes (creator-ugc-sponsorship-ops-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

DTC brands and UGC agencies managing 20 to 150 creators pay $199 to $1,500+/month for influencer CRMs like Modash or Grin just to track creator rate cards, usage-rights windows, and deliverable approvals that fit cleanly inside a spreadsheet and n8n.

- Importable n8n Workflow (creator-ugc-sponsorship-ops-pack_workflow.json) — 3 nodes: Schedule Trigger, HTTP Request, Google Sheets upsert
- Structured Sample Dataset (creator-ugc-sponsorship-ops-pack_sample_350.csv) — 350 rows for schema checks
- Notion Workspace Blueprint (NOTION_TEMPLATE.md) — Master Dashboard with Table, Pipeline and Alerts views
- ROI Spreadsheet Calculator (creator-ugc-sponsorship-ops-pack_calculator.csv) — hours-saved and monthly ROI model
- Quickstart Setup Playbook (PLAYBOOK.md) — rollout checklist for credentials and schedule activation

## Free sample preview

Importable 3-node n8n workflow (Schedule Trigger -> HTTP Request Fetch Data -> Google Sheets Upsert Sheet) that pulls creator metric rows on a schedule and upserts them into a Google Sheet.

### Sample CSV: creator-ugc-sponsorship-ops-pack_sample_350.csv (350 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| id | entity_name | metric_value | currency | captured_at |
| --- | --- | --- | --- | --- |
| creator-ugc-sponsorship-ops-pack-0001 | Creator Partnerships Record 1 | 52.75 | USD | 2026-12-01T09:15:00Z |
| creator-ugc-sponsorship-ops-pack-0002 | Creator Partnerships Record 2 | 56.50 | USD | 2026-12-01T09:30:00Z |
| creator-ugc-sponsorship-ops-pack-0003 | Creator Partnerships Record 3 | 60.25 | USD | 2026-12-01T09:45:00Z |
| creator-ugc-sponsorship-ops-pack-0004 | Creator Partnerships Record 4 | 64.00 | USD | 2026-12-01T10:00:00Z |

### n8n workflow: creator-ugc-sponsorship-ops-pack_workflow.json (3 nodes)

```json
{
  "name": "Creator UGC Sponsorship & Rate-Card Ops Pack Daily Sync",
  "active": false,
  "nodes": [
    {
      "name": "Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Fetch Data",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "name": "Upsert Sheet",
      "type": "n8n-nodes-base.googleSheets"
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
  }
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- Master Dashboard — Table view
- Master Dashboard — Pipeline view
- Master Dashboard — Alerts view

### ROI calculator defaults

- Manual ops hours saved per week: 4.0
- Blended team hourly rate: $70
- Replaced SaaS monthly cost: $199
- Pack price used for payback: $59

Open https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $59 one-time | n8n JSON + Notion + 350-row CSV | DTC brands & UGC agencies managing active creator rosters and rate cards | No built-in influencer discovery database or payout rail |
| Modash | $199-$499/mo (billed yearly) | Hosted SaaS | Brands needing audience-demographics search across 250M+ profiles | Recurring monthly spend even during off-season months |
| Grin | $200-$1,500/mo + 5-10% fee | Creator marketing platform | Large consumer brands running gifting + affiliate payouts at scale | Plan minimum plus a management fee on creator wallet deposits |
| Aspire | Custom annual | Enterprise Creator Platform | High-volume ambassador programs with managed marketplace | High platform fee and multi-week onboarding |

## Tradeoffs and limits

- Does not include a searchable database of millions of influencer profiles (use Modash or TikTok Creator Marketplace for cold discovery).
- Does not process creator payouts or 1099/W-9 tax forms natively; keep Stripe, Wise, or Bill.com for disbursements.
- The 350-row CSV uses a 5-column schema-check structure (id, entity_name, metric_value, currency, captured_at) for immediate testing.
- The Notion blueprint is a lightweight Markdown starter (one Master Dashboard with Table, Pipeline and Alerts views), not a multi-database CRM.
- The n8n workflow imports with empty node parameters; connect your own HTTP source and Google Sheets credentials before activating it.

## FAQ

**What is the Creator UGC Sponsorship & Rate-Card Ops Pack and who is it for?**

It is a one-time $59 operational kit for DTC brands, talent managers and UGC agencies that already source creators and want a repeatable rate-card and sponsorship workflow. It ships an importable 3-node n8n workflow, a 350-row sample CSV, a Notion dashboard blueprint, an ROI calculator and a setup playbook.

**What files are included in the 5.31 KB ZIP?**

creator-ugc-sponsorship-ops-pack_workflow.json (3-node n8n workflow), creator-ugc-sponsorship-ops-pack_sample_350.csv (350 rows across id, entity_name, metric_value, currency, captured_at), NOTION_TEMPLATE.md (Master Dashboard with Table, Pipeline and Alerts views), creator-ugc-sponsorship-ops-pack_calculator.csv (ROI model) and PLAYBOOK.md (setup checklist).

**Does this pack include influencer discovery or a database of creator profiles?**

No. It is the operations layer after discovery: a sample CSV schema, n8n workflow, Notion dashboard blueprint, ROI calculator and playbook. Use Modash, TikTok Creator Marketplace or your own outreach list to find creators, and use a creator stats source to refresh follower metrics inside the n8n HTTP Request node.

**How do I connect live creator stats to the n8n workflow?**

Point the Fetch Data HTTP Request node at your own creator stats source, such as our Agency Creator Stats Data Feed or SocialBlade MCP endpoints, then map the response into the Google Sheets Upsert Sheet node. The 350-row CSV is a schema-check sample, not a live dump of creator profiles.

**Does the pack process creator payouts or 1099/W-9 tax forms?**

No. It does not move money or file tax forms. Keep Stripe, Wise, Bill.com or your accounts-payable tool for creator disbursements and tax reporting.

**What is inside the Notion blueprint?**

NOTION_TEMPLATE.md is a lightweight starter blueprint with one Master Dashboard and three views (Table, Pipeline and Alerts). It is not a pre-built multi-database CRM, so you can adapt the views to your own rate-card and deliverable fields in a few minutes.

**How does the n8n workflow work?**

The workflow has three nodes: Schedule Trigger, Fetch Data (HTTP Request) and Upsert Sheet (Google Sheets), wired in that order. The JSON imports with empty parameters, so you connect your HTTP source and Google Sheets credentials, test the mapping with the sample CSV, and then activate the schedule.

**Is this a one-time purchase or a subscription?**

It is a one-time $59 purchase on Gumroad with instant ZIP download and no recurring subscription. Gumroad is the Merchant of Record and issues the VAT or sales-tax receipt at checkout.

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `creator-ugc-sponsorship-ops-pack_workflow.json`, `creator-ugc-sponsorship-ops-pack_sample_350.csv`, `NOTION_TEMPLATE.md`, the ROI calculator CSV, and the quickstart playbook.
3. Import `creator-ugc-sponsorship-ops-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `creator-ugc-sponsorship-ops-pack_sample_350.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
5. Copy `NOTION_TEMPLATE.md` into Notion and adapt the views and properties to your team.
6. Model payback with the ROI calculator CSV, then follow the quickstart playbook checklist to activate the workflow.

## Related packs

- [Agency Automated Client KPI & Alerting Pack](https://listingrail.com/packs/agency-client-kpi-alerting.md): $49 one-time, 300-row sample CSV, 4-node n8n JSON.
- [B2B Data Ops & Enrichment Automation Pack](https://listingrail.com/packs/b2b-data-ops-enrichment.md): $129 one-time, 1,000-row sample CSV, 4-node n8n JSON.
- [B2B Recruiting Sourcing & ATS Ops Pack](https://listingrail.com/packs/b2b-recruiting-sourcing-ats.md): $79 one-time, 600-row sample CSV, 3-node n8n JSON.

## Discovery links

- All 13 B2B ops packs (HTML): https://listingrail.com/packs/
- Markdown index: https://listingrail.com/packs/index.md
- Agent index (llms.txt): https://listingrail.com/packs/llms.txt
- Conversational NLWeb API (POST /ask): https://factory-bundles-nlweb.netlify.app/ask
- Schema.org MCP server (POST /mcp): https://factory-bundles-nlweb.netlify.app/mcp
- Agent API guide: https://factory-bundles-nlweb.netlify.app/llms.txt
- Official Gumroad storefront: https://benthepythondev.gumroad.com/
