# FMCSA Freight Broker Intake & Carrier Ops Pack

> A one-time $99 operating kit for US freight brokers: a 7-node n8n workflow that scores carrier intake rows against editable authority and insurance rules, a 600-row 17-column carrier vetting CSV, a Notion pipeline blueprint, an ROI calculator and a setup playbook.

- **Price:** $99 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/wycmc?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | US freight brokers & carrier onboarding teams |
| Category | Freight & Logistics |
| Price | $99 one-time |
| ZIP archive | 25.1 KB |
| Sample CSV | 600 rows (fmcsa-freight-broker-intake-pack_sample_600.csv) |
| n8n workflow | 7 nodes (fmcsa-freight-broker-intake-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

Freight brokers and 3PL carrier onboarding teams check authority status, insurance limits, certificate expiry and fleet size by hand for every inbound carrier, or pay a hosted portal starting at $500 per month for a team that still needs its own written vetting rules applied consistently.

- Importable 7-node n8n Workflow JSON — daily schedule, editable Vetting Rules, Google Sheets read, scoring Code node, Hold branch and two Google Sheets append targets
- 600-Row Carrier Intake Sample CSV, 17 columns — synthetic records covering PASS, REVIEW and HOLD decisions for schema and workflow testing
- Notion Workspace Blueprint — three linked databases, property types, formula text and six saved views
- ROI Calculator CSV — live spreadsheet formulas for review minutes, hourly rate and avoided SaaS cost
- Quickstart Playbook (Markdown) — 15-minute setup, scoring rules, column dictionary, live-lookup wiring and limits

## Free sample preview

Daily n8n workflow that reads your Carrier Intake Google Sheet, applies editable hard and soft vetting rules in a Code node, routes failed rows to a Hold Queue sheet and logs every scored row to a Vetting Log.

### Sample CSV: fmcsa-freight-broker-intake-pack_sample_600.csv (600 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| intake_id | carrier_legal_name | mc_number | dot_number | state | fleet_size | authority_status | authority_granted_date | insurance_on_file | insurance_limit_usd | insurance_expiry | commodity | intake_source | last_verified_at | vetting_decision | risk_score | hold_reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CI-0004 | Redwood Express Transport LLC | MC-123757 | 2314187 | OK | 26 | ACTIVE | 2025-08-15 | yes | 1000000 | 2027-06-04 | General Freight | Referral | 2026-12-06 | PASS | 0 |  |
| CI-0005 | Twin Logistics Haul LLC | MC-131676 | 2418916 | TX | 3 | ACTIVE | 2026-10-19 | yes | 1000000 | 2027-07-11 | Flatbed | Load Board | 2026-12-03 | REVIEW | 20 | new authority under 90 days |
| CI-0014 | Timberline Transport Logistics LLC | MC-202947 | 3361477 | OH | 36 | ACTIVE | 2024-10-29 | yes | 1000000 | 2026-12-01 | Flatbed | Referral | 2026-12-06 | HOLD | 30 | insurance expired |
| CI-0018 | Riverbend Trucking Transport LLC | MC-234623 | 3780393 | OH | 64 | ACTIVE | 2024-07-05 | no | 1000000 | 2028-11-03 | LTL | Carrier Packet | 2026-11-24 | HOLD | 25 | missing insurance certificate |

### n8n workflow: fmcsa-freight-broker-intake-pack_workflow.json (7 nodes)

```json
{
  "name": "FMCSA Freight Broker Intake & Carrier Ops Pack Daily Sync",
  "nodes": [
    {
      "name": "Daily Intake Sync",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Vetting Rules",
      "type": "n8n-nodes-base.set"
    },
    {
      "name": "Read Carrier Intake",
      "type": "n8n-nodes-base.googleSheets"
    },
    {
      "name": "Score & Decide",
      "type": "n8n-nodes-base.code"
    },
    {
      "name": "Is Hold?",
      "type": "n8n-nodes-base.if"
    },
    {
      "name": "Append Hold Queue",
      "type": "n8n-nodes-base.googleSheets"
    },
    {
      "name": "Append Vetting Log",
      "type": "n8n-nodes-base.googleSheets"
    }
  ],
  "connections": {
    "Daily Intake Sync": {
      "main": [
        [
          {
            "node": "Vetting Rules"
          }
        ]
      ]
    },
    "Vetting Rules": {
      "main": [
        [
          {
            "node": "Read Carrier Intake"
          }
        ]
      ]
    },
    "Read Carrier Intake": {
      "main": [
        [
          {
            "node": "Score & Decide"
          }
        ]
      ]
    },
    "Score & Decide": {
      "main": [
        [
          {
            "node": "Is Hold?"
          }
        ]
      ]
    },
    "Is Hold?": {
      "main": [
        [
          {
            "node": "Append Hold Queue"
          }
        ],
        [
          {
            "node": "Append Vetting Log"
          }
        ]
      ]
    }
  }
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- Needs Review Board (Vetting Decision = REVIEW, sorted by Risk Score)
- Hold Queue (Vetting Decision = HOLD, sorted by Insurance Expiry)
- Insurance Expiring Soon (Days To Insurance Expiry <= 30)
- Active Passed Carriers (PASS + ACTIVE authority)
- Intake Source Breakdown (board grouped by Intake Source)
- High-Risk New Authorities (Authority Age < 90 days and Risk Score >= 40)

Core database properties: `Carrier Legal Name`, `MC Number`, `DOT Number`, `Authority Status`, `Insurance Limit USD`, `Insurance Expiry`, `Vetting Decision`, `Risk Score`

### ROI calculator defaults

- Manual ops hours saved per week: 25.0
- Blended team hourly rate: $32
- Replaced SaaS monthly cost: $500
- Pack price used for payback: $99

Open https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $99 one-time | Self-hosted n8n + Google Sheets + Notion + CSV | Brokers wanting a self-owned carrier intake and vetting queue | You supply n8n, Google Sheets and any lookup API key |
| Descartes MyCarrierPortal | From $500/mo | Hosted carrier onboarding + FMCSA/DOT monitoring | Brokers needing turnkey identity, insurance validation and TMS integration | Recurring cost; hosted portal rather than self-owned workflow |
| Truckstop Carrier Hub | Quote-based | Carrier data + monitoring inside Truckstop | Brokers already running loads through Truckstop | Public page lists no standalone price; tied to a Truckstop account |
| Manual Sheets + FMCSA SAFER | $0 software | Manual authority and insurance lookups | Occasional intakes or very small brokerages | Roughly 12 minutes of re-keying and checking per carrier |

## Tradeoffs and limits

- Not a hosted onboarding portal or live FMCSA database — the workflow scores rows in your own Google Sheet, and you connect any lookup API key or Apify actor.
- Does not bundle an FMCSA QCMobile API key; the sample CSV is synthetic data with fictional company names and numbers, not live carrier leads.
- Rule thresholds are editable operating defaults, not legal advice; verify authority and insurance on official FMCSA SAFER / QCMobile sources before tendering a load.
- Requires n8n (Cloud or self-hosted) and a Google Sheets credential; the Notion blueprint is optional.

## FAQ

**What exact files are inside the FMCSA Freight Broker Intake & Carrier Ops Pack ZIP?**

The 25.1 KB instant download ZIP contains a 7-node n8n workflow JSON, a 600-row 17-column carrier intake sample CSV, a three-database Notion blueprint in Markdown, an ROI calculator CSV with live formulas, and a quickstart setup playbook.

**Does this pack pull live FMCSA carrier records automatically?**

No. The workflow scores rows in your Carrier Intake Google Sheet against editable rules. Connect your own FMCSA QCMobile API key through an HTTP Request node or map output from your own lookup tool or Apify actor. The 600-row CSV is synthetic sample data with fictional company names and numbers, not real FMCSA carrier records.

**How are PASS, REVIEW and HOLD decisions calculated?**

HOLD fires on any hard rule: authority status not ACTIVE, insurance not on file, insurance expired before the as-of date, or insurance limit below $750,000. REVIEW fires on soft rules: limit below $1,000,000, authority granted under 90 days ago, or fleet size under 3 power units. PASS fires when no rule matched. Every threshold is editable in the Vetting Rules node and the risk score ranges from 0 to 100.

**Do I need n8n Cloud or a Notion account?**

No Notion account is required to run the workflow; the blueprint is optional. You need n8n (Cloud or self-hosted) and a Google Sheets credential. The workflow ships inactive so the first test run does not write to your sheet until you connect it.

**Is this pack legal or compliance advice?**

No. It is a workflow template with editable rule-of-thumb thresholds. Verify authority, insurance and safety records on the official FMCSA SAFER or QCMobile sources and follow your brokerage's written vetting policy before tendering a load.

**What is the license and refund policy?**

One team, unlimited internal carriers; resale or redistribution of the files is not allowed. The pack carries a 60-day money-back guarantee: email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded.

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `fmcsa-freight-broker-intake-pack_workflow.json`, `fmcsa-freight-broker-intake-pack_sample_600.csv`, `NOTION_TEMPLATE.md`, the ROI calculator CSV, and the quickstart playbook.
3. Import `fmcsa-freight-broker-intake-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `fmcsa-freight-broker-intake-pack_sample_600.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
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
