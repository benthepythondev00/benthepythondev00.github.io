# E-Commerce Competitor Pricing & SKU Audit Pack

> A one-time $59 kit for Shopify and DTC catalog teams: a 750-row 16-column SKU audit sheet, an importable 5-node n8n workflow that fetches your Shopify catalog and computes variant margins, a 2-database Notion tracker with exact formulas, an ROI calculator, and a setup playbook.

- **Price:** $59 one-time, instant ZIP download
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/oncwp?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **HTML buyer guide:** https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/
- **Markdown index:** https://listingrail.com/packs/index.md
- **Agent index (llms.txt):** https://listingrail.com/packs/llms.txt
- **Merchant of Record:** Gumroad (VAT receipt)
- **Verified:** 2026-12-15

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Shopify & DTC catalog teams |
| Category | E-Commerce Ops |
| Price | $59 one-time |
| ZIP archive | 28.9 KB |
| Sample CSV | 750 rows (ecom-catalog-pricing-pack_sku_audit_750.csv) |
| n8n workflow | 5 nodes (ecom-catalog-pricing-pack_workflow.json) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-15 |

## What is inside the ZIP

Catalog managers who only need weekly or monthly SKU margin and MAP audits are forced into $99-$399/month repricing subscriptions like Prisync or Priceva, even when they already receive competitor price sheets from distributors or run periodic spot checks.

- SKU Audit Sheet (ecom-catalog-pricing-pack_sku_audit_750.csv) — 750 rows across 16 columns (competitor price, our price, landed cost, gross margin, price gap $ and %, MAP price, below-MAP flag, stock state, timestamp)
- 5-Node n8n Workflow (ecom-catalog-pricing-pack_workflow.json) — daily trigger, settings, Shopify catalog fetch, Code node computing margin per variant, Google Sheets append
- Notion Tracker Blueprint (NOTION_TEMPLATE.md) — 2 databases, exact formula text for margin, gap, and below-MAP, plus 3 saved views
- ROI Calculator CSV (ecom-catalog-pricing-pack_calculator.csv) — every formula written out for payback and Year-1 savings
- Setup Playbook (PLAYBOOK.md) — step-by-step Shopify read_products token and Google Sheets wiring

## Free sample preview

5 working n8n nodes (daily trigger, settings, Shopify Admin API catalog fetch, Code node computing gross margin per variant, and Google Sheets append) plus an embedded setup note.

### Sample CSV: ecom-catalog-pricing-pack_sku_audit_750.csv (750 rows)

Four representative rows from the sample dataset. The full CSV is structured sample data for schema, import and formula testing, not live scraped leads.

| sku | our_price | competitor_price | landed_cost | gross_margin_pct | price_gap_usd | map_price | below_map_flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SKU-1001 | 89.00 | 84.00 | 34.50 | 61.2% | +5.00 | 85.00 | TRUE |
| SKU-1002 | 129.00 | 139.00 | 51.00 | 60.5% | -10.00 | 125.00 | FALSE |
| SKU-1003 | 44.00 | 42.50 | 19.80 | 55.0% | +1.50 | 44.00 | TRUE |
| SKU-1004 | 210.00 | 210.00 | 88.00 | 58.1% | 0.00 | 199.00 | FALSE |

### n8n workflow: ecom-catalog-pricing-pack_workflow.json (5 nodes)

```json
{
  "name": "Shopify SKU Margin & Audit Append",
  "nodes": [
    {
      "name": "Daily Catalog Trigger",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "name": "Store & Margin Settings",
      "type": "n8n-nodes-base.set"
    },
    {
      "name": "Fetch Shopify Catalog",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "name": "Compute Variant Margin & Gap",
      "type": "n8n-nodes-base.code"
    },
    {
      "name": "Append Audit Row to Sheets",
      "type": "n8n-nodes-base.googleSheets"
    }
  ]
}
```

### Notion blueprint: NOTION_TEMPLATE.md

Views:

- Below-MAP Alert View (filtered to below_map_flag = TRUE)
- Low-Margin SKU Audit Table (sorted ascending by gross_margin_pct)
- Catalog Price-Gap Board (grouped by price competitiveness)

Core database properties: `SKU`, `Our Price`, `Competitor Price`, `Landed Cost`, `Gross Margin Formula`, `Price Gap ($ / %)`, `MAP Price`, `Below-MAP Flag`, `Stock State`

### ROI calculator defaults

- Manual ops hours saved per week: 4.0
- Blended team hourly rate: $75
- Replaced SaaS monthly cost: $199
- Pack price used for payback: $59

Open https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/ for the interactive payback calculator.

## Honest comparison: one-time pack vs recurring SaaS

| Option | Pricing | Delivery model | Best for | Main tradeoff |
| --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $59 one-time | 5-node n8n + 16-col CSV + Notion | Shopify & DTC teams auditing catalog margins and MAP on their own schedule | Does not scrape rival websites automatically |
| Prisync | $99-$399/mo | Hosted SaaS monitoring | Stores needing automated daily scraping of 100 to 5,000 competitor URLs | Recurring monthly cost ($1,188-$4,788/yr) |
| Priceva | $0-$199/mo | Hosted SaaS (metered checks) | Teams wanting a managed competitor price tracker with a small free tier | Metered check limits; monthly subscription for scale |
| Repricer.com | $99-$499/mo | Automated marketplace repricer | High-volume Amazon, eBay, and Walmart Buy Box sellers | Built for marketplace Buy Box automation, not DTC margin audits |

## Tradeoffs and limits

- No competitor website scraping and no hosted monitoring — the n8n workflow reads your own Shopify catalog; competitor prices stay blank until you paste a distributor sheet or connect a feed you own.
- The 750 rows in the CSV are generated fictional sample data for schema and formula testing, not live retail prices.
- Requires n8n, a Google Sheet, and a Shopify Admin API token with read_products scope.

## FAQ

**Does the E-Commerce Competitor Pricing & SKU Audit Pack scrape competitor sites?**

No. The 5-node n8n workflow reads your own Shopify catalog via read_products and appends variant margins to Google Sheets. You supply competitor prices from your own feed, distributor sheet, or scraper.

**How many columns and rows are in the audit CSV?**

750 sample rows across 16 columns including competitor price, our price, landed cost, gross margin, price gap in dollars and percent, MAP price, below-MAP flag, stock state, and timestamp.

**Does it include a refund guarantee?**

Yes — $59 one-time purchase on Gumroad with instant 28.9 KB ZIP download and a 60-day money-back guarantee.

**What do I need to run the workflow?**

An n8n workspace (self-hosted or cloud), a Google Sheet, and a Shopify Admin API token with read_products permission.

## How to set it up and use it

1. Complete checkout on Gumroad and download the ZIP file.
2. Unzip the archive and locate `ecom-catalog-pricing-pack_workflow.json`, `ecom-catalog-pricing-pack_sku_audit_750.csv`, `NOTION_TEMPLATE.md`, the ROI calculator CSV, and the quickstart playbook.
3. Import `ecom-catalog-pricing-pack_workflow.json` into your n8n instance, then connect your own credentials and schedule.
4. Open `ecom-catalog-pricing-pack_sku_audit_750.csv` in Google Sheets or your database to validate the schema and formulas before connecting live data.
5. Copy `NOTION_TEMPLATE.md` into Notion and adapt the views and properties to your team.
6. Model payback with the ROI calculator CSV, then follow the quickstart playbook checklist to activate the workflow.

## Related packs

- [Competitor Price, Stock-Out & MAP & API Ops Pack buyer guide](https://listingrail.com/packs/best-competitor-price-stock-out-map-api-ops-n8n-workflow-template/): $119 one-time offline 3-node n8n MAP-floor breach and rival stockout detector.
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
