---
name: shopify-plus-margin-sku-audit
description: "Audit Shopify Plus or DTC product margins, inventory value, MAP floors and stock flags from a CSV export with the local marginop CLI. Use when asked to find negative or thin-margin SKUs, price-to-target gaps or below-MAP products; no upload, account or API key."
---

# Shopify Plus Margin & SKU Audit (marginop)

A local, zero-dependency Python CLI that turns a product export CSV into margin metrics, stock flags, MAP checks and a ranked list of SKUs that need a price or cost change. It is the free open-source starter for the Shopify Plus Margin & SKU Audit Kit.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit
- Docs: https://benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit/
- Paid kit ($79 one-time): https://benthepythondev.gumroad.com/l/rshzfi?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a Shopify or DTC product export CSV and wants to:

- validate the export schema and catch duplicate SKUs or bad numbers;
- calculate gross margin per unit, gross margin percent and markup percent;
- value inventory at cost and retail and measure blended margin;
- find negative-margin, below-target-margin, below-MAP, out-of-stock and low-stock SKUs;
- calculate the price or cost cut each flagged SKU needs to reach a target margin.

Do not use it for invoicing, checkout, payment collection or live price edits. It is read-only analysis on a local file.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit
python3 -m marginop validate templates/shopify_products_sample.csv
python3 -m marginop audit templates/shopify_products_sample.csv --config templates/audit-config.json
python3 -m marginop audit templates/shopify_products_sample.csv --config templates/audit-config.json --format json
python3 -m marginop skus templates/shopify_products_sample.csv --below-margin --format markdown
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-shopify-plus-margin-sku-audit-kit` if you want `marginop` on PATH.

## Input schema

Required columns: `sku`, `product_title`, `price`, `unit_cost`, `quantity`.

Optional columns: `variant_title`, `compare_at_price`, `map_price`, `vendor`, `product_type`, `status`.

Accepted Shopify export aliases: `Variant SKU`, `Title`, `Option1 Value`, `Variant Price`, `Cost per item`, `Variant Inventory Qty`, `Variant Compare At Price`, `Type`, `Vendor`.

`status` is `active`, `draft` or `archived`. Duplicate SKUs are rejected. `price`, `unit_cost`, `compare_at_price` and `map_price` must be 0 or more. `quantity` must be a whole number 0 or more.

Config keys in `audit-config.json`: `min_margin_pct` (default 30), `low_stock_threshold` (default 5), `currency_symbol` (default `$`). Unknown keys are rejected. Override with `--min-margin` and `--low-stock`.

## Output

`audit --format json` returns `config`, `metrics` and `flagged_skus`.

`metrics` includes `total_skus`, `active_skus`, `draft_skus`, `archived_skus`, `total_units`, `retail_value_usd`, `inventory_cost_usd`, `gross_margin_value_usd`, `blended_margin_pct`, `negative_margin_skus`, `below_target_skus`, `below_map_skus`, `out_of_stock_skus`, `low_stock_skus`, `zero_price_skus`, `flagged_skus`, `potential_margin_gain_usd`, `target_margin_pct` and `low_stock_threshold`.

`skus --format json` returns `skus`, an array with `sku`, `product_title`, `variant_title`, `price`, `unit_cost`, `quantity`, `gross_margin_usd`, `gross_margin_pct`, `markup_pct`, `retail_value_usd`, `inventory_cost_usd`, `margin_value_usd`, `below_map`, `map_price`, `flag`, `price_to_target_usd`, `potential_margin_gain_usd` and `action`.

## Margin rules

Gross margin is `price - unit_cost`. Gross margin percent is `gross_margin / price * 100` and is `null` when price is 0. Markup percent is `gross_margin / unit_cost * 100`. Target price is `unit_cost / (1 - min_margin_pct / 100)`. Flag priority is `zero_price`, `negative_margin`, `below_target_margin`, `below_map`, `out_of_stock`, `low_stock`, `ok`. Below MAP is true when `map_price` is present and `price < map_price`.

## Boundaries

- Amounts use one currency and print with the configured symbol.
- The 20 committed sample rows are fictional and verify the schema and formulas.
- The free starter does not connect to the Shopify Admin API, schedule runs, scrape competitor sites, write to Google Sheets or sync to Notion. The paid Shopify Plus Margin & SKU Audit Kit provides the importable n8n workflow JSON, 750-row sample CSV, Notion dashboard blueprint, spreadsheet calculator CSV and quickstart setup file.
