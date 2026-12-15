# Remote Jobs Ops Pack

> A one-time $99 operating kit for recruiting ops teams: a 4-node n8n workflow that fetches public Jobicy remote jobs and appends normalized rows to Google Sheets, a 500-row 13-column Jobicy snapshot CSV, a Notion tracker blueprint, an ROI calculator and a setup playbook.

- **Price:** $99 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/wbpri?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/remote-jobs-ops-pack/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Recruiting ops, talent research teams & boutique agencies |
| Category | Recruiting Ops |
| Price | $99 one-time |
| ZIP archive | 29.1 KB |
| Sample CSV | 500 rows (remote-jobs-ops-pack_sample_500.csv) |
| n8n workflow | 4 nodes (remote-jobs-ops-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

Recruiting ops teams, talent researchers and boutique agencies re-type remote job listings from multiple boards into spreadsheets by hand, or pay per-seat sourcing subscriptions that still need manual stage updates and follow-up tracking.

- Importable 4-node n8n Workflow JSON — daily schedule, Jobicy API HTTP request, normalization Code node and Google Sheets append target
- 500-Row Remote Job Sample CSV, 13 columns — real Jobicy listings fetched 2026-12-15 with titles, companies, locations, dates and traceable URLs
- Notion Workspace Blueprint — two databases, property types, formula text and three saved views for triage, pipeline and follow-ups
- ROI Calculator CSV — live spreadsheet formulas for review minutes, hours saved, tool costs and payback on the $99 pack
- Quickstart Playbook (Markdown) — 10-minute setup, workflow steps, column dictionary, limits and refund terms

## Free sample preview

Daily n8n workflow that calls the public Jobicy remote jobs API, normalizes each job into 13 fields in a Code node, and appends the rows to a Remote Jobs Google Sheet tab.

### Sample CSV: remote-jobs-ops-pack_sample_500.csv (500 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| job_id | title | company | category | job_type | experience_level | location | published_at | expires_at | url | source | tags | fetched_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 169235 | Senior PR Manager, Europe (m/w/d) | Wellhub | Marketing & Sales | Part-Time | Director | Germany | 2026-12-15T13:45:52+00:00 | 2027-01-14T23:59:59+00:00 | https://jobicy.com/jobs/169235-senior-pr-manager-europe-m-w-d | jobicy | Marketing & Sales; Part-Time; Director | 2026-12-15 |
| 169233 | Senior PR Manager, Europe | Wellhub | Marketing & Sales | Part-Time | Director | UK | 2026-12-15T13:45:08+00:00 | 2027-01-14T23:59:59+00:00 | https://jobicy.com/jobs/169233-senior-pr-manager-europe | jobicy | Marketing & Sales; Part-Time; Director | 2026-12-15 |
| 169232 | Senior Engineering Manager – Payments (100% Remote within Spain) | Docplanner | Software Engineering | Full-Time | Senior | Spain | 2026-12-15T13:44:39+00:00 | 2027-01-14T23:59:59+00:00 | https://jobicy.com/jobs/169232-senior-engineering-manager-payments-100-remote-within-spain | jobicy | Software Engineering; Full-Time; Senior | 2026-12-15 |
| 169231 | Site Reliability Engineer (f/m/d) | ecosio | DevOps & Infrastructure | Full-Time | Any | Austria,  Croatia,  Germany,  Hungary,  Italy,  Poland,  UK | 2026-12-15T13:44:37+00:00 | 2027-01-14T23:59:59+00:00 | https://jobicy.com/jobs/169231-site-reliability-engineer-f-m-d-2 | jobicy | DevOps & Infrastructure; Full-Time; Any | 2026-12-15 |

### n8n workflow: remote-jobs-ops-pack_workflow.json (4 nodes)

```json
{
  "name": "Remote Jobs Ops Pack \u2014 daily Jobicy remote jobs sync",
  "nodes": [
    {
      "name": "Daily remote jobs sync",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Fetch Jobicy remote jobs",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "name": "Normalize Jobicy rows",
      "type": "n8n-nodes-base.code"
    },
    {
      "name": "Append to Remote Jobs sheet",
      "type": "n8n-nodes-base.googleSheets"
    }
  ],
  "connections": {
    "Daily remote jobs sync": {
      "main": [
        [
          {
            "node": "Fetch Jobicy remote jobs"
          }
        ]
      ]
    },
    "Fetch Jobicy remote jobs": {
      "main": [
        [
          {
            "node": "Normalize Jobicy rows"
          }
        ]
      ]
    },
    "Normalize Jobicy rows": {
      "main": [
        [
          {
            "node": "Append to Remote Jobs sheet"
          }
        ]
      ]
    }
  }
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- New Remote Jobs (table, published in the last 30 days)
- Recruiting Pipeline (board grouped by Stage)
- Follow-ups Due (table, open roles with Next Action on or before today)

Core database properties: `Title`, `Company`, `Category`, `Job Type`, `Location`, `Published`, `Expires`, `Apply URL`, `Stage`, `Owner`, `Next Action`

### ROI calculator defaults

- Manual ops hours saved per week: 10.0
- Blended team hourly rate: $65
- Replaced SaaS monthly cost: $0
- Pack price used for payback: $99

Open https://listingrail.com/packs/remote-jobs-ops-pack/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $99 one-time | Self-hosted n8n + Google Sheets + Notion + CSV | Recruiting ops teams wanting a self-owned Jobicy feed and tracker | You supply n8n and a Google Sheets credential |
| n8n.io community template #22165 | Free template | n8n + Apify + OpenAI + Google Sheets + Slack/Gmail | Teams already paying for Apify and OpenAI who want AI ranking | Requires your own Apify actor, OpenAI key, Sheets, Slack and Gmail |
| n8n.io community template #18105 | Free template | n8n + Groq + Google Sheets + Gmail | Teams matching CVs against Remotive and Arbeitnow jobs with an LLM | Requires Groq API key and CV intake setup |
| Apify Jobicy Remote Jobs Scraper | From $2.00 per 1,000 results | Hosted pay-per-result Jobicy feed | Teams wanting hosted extraction with keyword filters and JSON/CSV output | Pay per result; still need your own sheet and tracker |
| Manual spreadsheet | $0 software | Manual copy and paste | Occasional checks or very small teams | Someone re-types every title, company, location and expiry date |

## Tradeoffs and limits

- Not a hosted job board, ATS or recruiting CRM — you run n8n and supply a Google Sheets credential.
- Reads the public Jobicy API only; it does not scrape LinkedIn, Indeed, Greenhouse or other boards.
- The 500-row CSV is a point-in-time snapshot fetched 2026-12-15, not a live feed; listings expire and change.
- The workflow fetches up to 100 current Jobicy jobs per daily run and needs n8n Cloud or self-hosted n8n.
- ROI defaults are illustrative inputs for one team; replace them with your own volume and hourly cost.

## FAQ

**What exact files are inside the Remote Jobs Ops Pack ZIP?**

The 29.1 KB instant download ZIP contains a 4-node n8n workflow JSON, a 500-row 13-column Jobicy sample CSV, a two-database Notion tracker blueprint with three saved views, an ROI calculator CSV with live formulas, and a quickstart setup playbook.

**Do I need a paid API key to run the workflow?**

No API key is needed for the Jobicy request. You need an n8n instance (Cloud or self-hosted) and a Google Sheets credential so the append node can write to your sheet.

**Is the 500-row CSV live data or a sample?**

It is a real point-in-time snapshot of public Jobicy listings fetched on 2026-12-15, not a live feed. Listings expire, so open the Jobicy URL before applying or sharing a role. The workflow fetches up to 100 current Jobicy jobs per daily run.

**Does it read other job boards or replace an ATS?**

No. The workflow reads the public Jobicy API only. It is not a hosted job board, ATS or recruiting CRM; it is a self-owned n8n and Google Sheets ops template with a Notion tracker blueprint.

**What is the license and refund policy?**

One team, unlimited internal use; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded.

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `remote-jobs-ops-pack_workflow.json`, `remote-jobs-ops-pack_sample_500.csv`, `NOTION_TEMPLATE.md`, the ROI calculator CSV, and the quickstart playbook.
3. Import `remote-jobs-ops-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `remote-jobs-ops-pack_sample_500.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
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
