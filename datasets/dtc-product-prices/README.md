---
license: cc-by-4.0
language:
- en
pretty_name: DTC Product Prices from Shopify Storefronts
tags:
- ecommerce
- prices
- price-monitoring
- shopify
- retail
- dtc
- csv
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: dtc-product-prices.csv
---

# DTC Product Prices from Shopify Storefronts

A free CSV with one row per product variant from the feeds these stores publish for their own storefronts: price, list price, discount, stock status, SKU and the date the variant changed. 15 stores, one snapshot, no key.

This is the free sample behind the managed data feed at [Listingrail pricing](https://listingrail.com/pricing/). The page for this dataset, with a live preview of the first rows and the field dictionary, is https://benthepythondev00.github.io/snapshots/dtc-product-prices/.

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | 1191 |
| Columns | 13 |
| Snapshot | 2026-12-07 |
| Category | Ecommerce prices |
| Coverage | United States |
| License | CC-BY-4.0 (attribution required) |

## Columns

| Column | Meaning | Unit |
|---|---|---|
| `store` | Storefront domain | text |
| `vendor` | Brand as the store declares it | text |
| `product_type` | Product category as the store declares it | text |
| `product_title` | Product name | text |
| `variant_title` | Variant name, usually the size or colour | text |
| `sku` | Stock keeping unit when the store publishes one | text |
| `price` | Current selling price | store currency |
| `list_price` | Compare-at price when the store shows a markdown | store currency |
| `discount_pct` | Markdown against the list price | percent |
| `available` | Whether the variant can be bought | yes | no |
| `published_date` | Product first published | YYYY-MM-DD |
| `updated_date` | Variant last changed | YYYY-MM-DD |
| `product_url` | Public product page | URL |

## How it was collected

- Each store publishes a public products feed for its own storefront (the Shopify products endpoint). The sample reads that endpoint, which is what a browser or a storefront theme reads too.
- One row per variant, not per product, because that is where the price and stock status actually live. A shoe in six sizes is six rows.
- Prices are the store's own selling price in the store's currency, with the compare-at price kept in a separate column so a markdown can be checked rather than trusted.
- Not included: personal data, customer data, seller contact details, shipping cost or tax, or any price behind a login or a members-only page.

## Use it

- **Watch a competitor's markdowns.** Daily rows show whether a sale is real or a permanent compare-at price that never changes.
- **Price a matching product.** Compare your price against the same category across 15 brands instead of a single marketplace.
- **Spot stockouts.** The available column turns a price file into a demand signal: a sold-out best seller at full price tells you more than a discount.

## License and attribution

CC-BY-4.0. Attribute the source as "Listingrail, DTC Product Prices from Shopify Storefronts, https://benthepythondev00.github.io/snapshots/dtc-product-prices/" and keep this licence notice with any rows you republish. The managed feed with daily or weekly delivery is at https://listingrail.com/pricing/.
