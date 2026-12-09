# Listing research and audit: E-Commerce Competitor Pricing & SKU Audit Pack

Store: Gumroad, https://benthepythondev.gumroad.com/l/oncwp, $59 one time, 0 sales on 9 December 2026.
Registry: `config/ecom-catalog-pricing-pack.json` is the single source the page, the pack builder and the
listing copy read for the price, row count, file names, guarantee and support address.

## Why the listing was rewritten

The delivered pack, read from the Gumroad file on 9 December 2026, did not match the page:

- The n8n workflow had five nodes and every node's `parameters` was `{}`: imported, it fetched nothing, computed
  nothing and wrote nothing. The description called it "pre-wired automation nodes".
- The 750-row CSV had five columns (`id`, `entity_name`, `metric_value`, `currency`, `captured_at`) and rows such as
  `Ecom Merchants Record 1, 52.75`. Nothing about SKUs, competitors, margins or MAP, which is the product's name.
- The Notion blueprint was six lines naming three views.
- The calculator held one hardcoded ROI line ($910) and no formulas.
- The cover said "750 verified CSV rows" and "Notion Margin Hub, watchlist & gap views", and the listing said
  "verified in code".

Each of those is now built from a source file in this repo and asserted in `tests/test_ecom_pricing_pack.py`.

## Competitor prices, read 9 December 2026

| Tool | Price on its own page | What the page says it does |
| --- | --- | --- |
| [Prisync](https://prisync.com/compare-plans/) | $99/mo Professional (100 products), $199/mo Premium (1,000), $399/mo Platinum (5,000); 14-day trial; API access +20% | Automatic competitor price monitoring, three updates a day, MAP monitoring on higher plans |
| [Priceva](https://priceva.com/subscription) | Free Starter, $99/mo Business (35,000 checks, extra check $0.0029), $199/mo Pro (100,000 checks) | Monitoring of any country and currency, repricing module, MAP/MSRP |
| [Repricer.com](https://www.repricer.com/pricing/) | $99, $299, $499 per month | Buy Box repricing across Amazon, eBay and Walmart |
| [Workflow Blueprints: Full Library](https://hoxy.gumroad.com/l/workflow-blueprints-library) | $127 one time | 100+ n8n, Make and Zapier blueprints |

No subscription is the difference this pack can defend: a one-time $59 spreadsheet-and-workflow kit for a first
audit, with no scraping and no hosted monitoring, is a different purchase from a $99/mo monitor. The page says so
and tells the buyer to buy a monitor instead when they need one.

## Voice of the customer

From [Prisync's published testimonials](https://prisync.com/testimonials/):

- "We run a store with 1,000s of SKUs. Manually monitoring and managing prices is not sustainable." (IncontinenceProducts.com.au)
- "Great app, helped us tremendously with increasing sales by staying competitive on price!" (My Coffee Shop)

The pain the pack answers is the one in the first quote: catalog size. The second is why a store keeps paying a
monitor after the first audit.

## What was not available

- No market-size figure for "SKU audit pack" was found and none is claimed on the page.
- G2, Capterra and Trustpilot refuse this host, so no star rating or user count is quoted for Prisync, Priceva or
  Repricer.com. Their pricing pages are the source for prices.
- Our own listing has 0 sales and 0 ratings, so there is no review evidence to quote yet.
