# E-Commerce Competitor Pricing & SKU Audit Pack

> One-time $59 SKU margin, price-gap, and MAP floor audit kit for Shopify and DTC catalog teams: 750-row 16-column sample CSV, importable 5-node n8n Shopify workflow JSON, 2-database Notion tracker blueprint, ROI payback calculator CSV, setup playbook, and Pinterest Rich Pins 2:3 visual search catalog.

- **Price:** $59 one-time, instant 28.9 KB ZIP download (60-day money-back guarantee)
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/oncwp?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles
- **Product Rich Pin landing page:** https://listingrail.com/packs/ecom-catalog-pricing-pack/
- **Article Rich Pin workflow guide:** https://listingrail.com/packs/ecom-catalog-pricing-pack/guide/
- **Pinterest Visual Catalog CSV:** https://listingrail.com/packs/ecom-catalog-pricing-pack/pinterest-catalog.csv
- **Pinterest Visual Catalog XML (RSS 2.0):** https://listingrail.com/packs/ecom-catalog-pricing-pack/catalog.xml
- **Pinterest Visual Catalog JSON:** https://listingrail.com/packs/ecom-catalog-pricing-pack/pinterest-catalog.json
- **Free MIT SKU Audit CLI:** https://github.com/benthepythondev00/ecom-catalog-pricing-pack-starter
- **Official Gumroad storefront:** https://benthepythondev.gumroad.com/
- **Verified:** 2026-12-16

## Quick facts

| Field | Value |
| --- | --- |
| Target team | Shopify & DTC catalog teams |
| Price | $59 one-time (no recurring seat fee) |
| ZIP archive | 28.9 KB (5 files) |
| Sample CSV | 750 rows across 16 columns (`ecom-catalog-pricing-pack_sku_audit_750.csv`) |
| n8n workflow | 5 working nodes (`ecom-catalog-pricing-pack_workflow.json`) |
| Merchant of Record | Gumroad (VAT receipt) |
| Verified | 2026-12-16 |

## 2:3 Pinterest Visual Search Catalog assets

- **E-Commerce SKU Margin, Price Gap & MAP Audit Sheet ($59 One-Time)** (product Rich Pin): https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-sku-audit-sheet-2x3.png (1400x2100 PNG) | https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-sku-audit-sheet-2x3.webp (1000x1500 WebP)
- **5-Node n8n Shopify Catalog Margin & Google Sheets Append Workflow** (article Rich Pin): https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-n8n-shopify-pipeline-2x3.png (1400x2100 PNG) | https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-n8n-shopify-pipeline-2x3.webp (1000x1500 WebP)
- **One-Time $59 SKU Audit Kit vs $1,188-$5,988/Yr Repricing SaaS** (product Rich Pin): https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-saas-cost-benchmark-2x3.png (1400x2100 PNG) | https://listingrail.com/packs/ecom-catalog-pricing-pack/pin-saas-cost-benchmark-2x3.webp (1000x1500 WebP)

## Sample CSV excerpt (6 of 750 generated schema-test rows)

| sku | product_name | competitor | competitor_price | our_price | unit_cost | margin_pct | gap_pct | map_price | below_map |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BE-1001 | Whipped Shea Jar, Chalk | Juniper Row | $17.15 | $15.99 | $7.85 | 50.9% | -6.8% | $16.43 | yes |
| EL-1002 | Travel Charger 45 W, Rust | Tinhouse Store | $32.77 | $33.10 | $19.84 | 40.1% | +1.0% | $33.41 | yes |
| BB-1003 | Muslin Swaddle, Moss | Bluecrest Goods | $20.32 | $21.36 | $10.36 | 51.5% | +5.1% | $21.70 | yes |
| PS-1004 | Rope Tug Toy, Clay | Anchor and Oak | $7.11 | $7.72 | $4.77 | 38.2% | +8.6% | $7.37 | no |
| SO-1005 | Waxed Canvas Pouch, Oat | Saltmarsh Co. | $32.33 | $30.67 | $15.28 | 50.2% | -5.1% | $30.56 | no |
| OF-1006 | Felt Desk Mat, Ink | Fieldnote Market | $32.56 | $30.97 | $16.59 | 46.4% | -4.9% | $29.81 | no |

## 5-node n8n workflow preview

```json
{
  "name": "Shopify SKU Margin & Audit Append",
  "active": false,
  "nodes": [
    {
      "id": "1",
      "name": "Daily Catalog Trigger",
      "type": "n8n-nodes-base.scheduleTrigger"
    },
    {
      "id": "2",
      "name": "Store & Margin Settings",
      "type": "n8n-nodes-base.set"
    },
    {
      "id": "3",
      "name": "Fetch Shopify Catalog",
      "type": "n8n-nodes-base.httpRequest"
    },
    {
      "id": "4",
      "name": "Compute Variant Margin & Gap",
      "type": "n8n-nodes-base.code"
    },
    {
      "id": "5",
      "name": "Append Audit Row to Sheets",
      "type": "n8n-nodes-base.googleSheets"
    }
  ],
  "connections": {
    "Daily Catalog Trigger": {
      "main": [
        [
          {
            "node": "Store & Margin Settings",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Store & Margin Settings": {
      "main": [
        [
          {
            "node": "Fetch Shopify Catalog",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Fetch Shopify Catalog": {
      "main": [
        [
          {
            "node": "Compute Variant Margin & Gap",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Compute Variant Margin & Gap": {
      "main": [
        [
          {
            "node": "Append Audit Row to Sheets",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}
```

## Honest comparison: one-time kit vs recurring SaaS (prices verified 2026-12-09)

| Product | Pricing | Year-1 Cost | Delivery Model | Best Fit | Main Tradeoff |
| --- | --- | --- | --- | --- | --- |
| This Pack (Gumroad) | $59 once | $59 | 5-node n8n JSON + 16-col CSV + Notion blueprint | Weekly or monthly SKU margin and MAP audits using your own catalog and distributor sheets | Does not scrape rival websites automatically |
| Prisync | $99-$399/mo | $1,188-$4,788 | Hosted SaaS monitoring (100-5,000 SKUs) | Teams needing automated 3x/day scraping of competitor URLs and dynamic repricing rules | Recurring monthly subscription ($1,188/yr minimum) |
| Priceva | $0-$199/mo | $0-$2,388 | Hosted SaaS with metered price checks | Teams wanting managed competitor tracking with a small free Starter tier | Metered check caps; $99-$199/mo Business/Pro tiers |
| Repricer.com | $99-$499/mo | $1,188-$5,988 | Automated marketplace Buy Box repricer | High-volume Amazon, eBay, and Walmart sellers competing for the Buy Box | Built for marketplace Buy Box automation, not DTC margin audits |

## Tradeoffs and limits

- No competitor website scraping: the workflow reads your own Shopify catalog via `read_products`; you supply competitor prices from your own feed or distributor sheets.
- Generated sample rows: all 750 CSV rows use fictional products, brands, and rivals for schema and formula testing.
- Requires n8n (Cloud or self-hosted) and Google Sheets for the automated workflow; the CSV and ROI calculator work standalone in Excel or Google Sheets.

## FAQ

**Does the E-Commerce Competitor Pricing & SKU Audit Pack scrape competitor websites?**

No. The 5-node n8n workflow reads your own Shopify catalog using a read_products Admin API token and appends variant rows to Google Sheets. You supply competitor prices from your own distributor sheet, manual spot-checks, or a licensed price feed.

**Are the 750 sample rows live retail prices?**

No. All 750 rows across the 16 columns are generated fictional sample data so you can verify margin, price-gap, and below-MAP formulas before replacing them with your own store export.

**What tools do I need to use the pack?**

Google Sheets or Excel opens the 750-row audit CSV and ROI calculator immediately. To run the automated catalog sync, you need n8n (Cloud or self-hosted), a Google Sheet, and a Shopify Admin API token with read_products scope.

**How does this compare to Prisync, Priceva, or Repricer.com?**

Those tools are recurring $99-$499/month subscriptions that actively crawl competitor URLs or reprice Amazon Buy Box listings. This $59 one-time kit is for teams that already have rival price inputs and want clean margin, gap, and MAP audit plumbing they own forever.

**What is the refund guarantee?**

Every purchase includes a 60-day money-back guarantee. Write to benthepythondev0@gmail.com with your Gumroad receipt within 60 days for a full refund.
