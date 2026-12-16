---
name: marketplace-seller-fee-audit-pack
description: "Audit a marketplace seller settlement CSV for total seller fees, fee rate, take rate, net revenue, net profit, net margin, profit per unit and margin flags using a zero-dependency Python CLI and local JSON API. Use when an ecommerce or marketplace ops team asks which SKUs lose money after Amazon, eBay, Etsy, Walmart or TikTok Shop fees, which carry high fee, ad or return rates, or which rows are missing COGS. Free MIT starter for the Marketplace Seller Fee & Margin Audit Pack."
---

# Marketplace Seller Fee & Margin Audit CLI

Audit a marketplace settlement export without uploading sales or cost data to a service. `feeaudit.py` from the [Marketplace Seller Fee & Margin Audit Pack starter](https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter) reads a CSV, validates every row, computes total fees, fee rate, take rate, net revenue, net profit, net margin, profit per unit, ad rate, return rate and marketplace summaries, flags rows that need attention, and writes an enriched CSV, a Markdown summary and JSON.

## When to use

Use this when a user wants to screen their own marketplace settlement export: which SKUs lose money after fees and refunds, which are below a 10% net margin, which carry a fee rate of 15% or more, a take rate of 20% or more, ad spend of 15% or more of revenue, or refunds of 5% or more of revenue, which rows are missing COGS, and which spreadsheet rows fail validation. Use it for Amazon, eBay, Etsy, Walmart or TikTok Shop settlement exports, seller spreadsheets and marketplace payout reports mapped to the documented columns.

Not for: fetching live settlements, scraping marketplaces, calling seller APIs, filing taxes, setting prices or giving accounting advice. This tool only computes from rows the user supplies.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter.git
cd marketplace-seller-fee-audit-pack-starter
python3 feeaudit.py your-settlements.csv --csv reports/audit.csv --md reports/summary.md
```

Required CSV columns: `sku_id`, `marketplace`, `product_name`, `units`, `gross_revenue`, `marketplace_fees`, `fulfillment_fees`. Optional columns: `other_fees` (default 0), `cogs` (blank adds `missing_cogs`), `ad_spend` (default 0), `shipping_cost` (default 0), `returns_refunds` (default 0), `captured_at` (`YYYY-MM-DD`), plus any descriptive columns, which are preserved in the output.

Options: `--csv PATH`, `--md PATH`, `--json PATH`, `--thin-margin N` (default 10.0), `--fee-rate N` (default 15.0), `--take-rate N` (default 20.0), `--ad-rate N` (default 15.0), `--return-rate N` (default 5.0), and `--quiet`.

## What it computes

- `total_fees = marketplace_fees + fulfillment_fees + other_fees`
- `fee_rate_pct = total_fees / gross_revenue * 100`
- `net_revenue = gross_revenue - total_fees - returns_refunds`
- `total_cost = cogs + ad_spend + shipping_cost` (blank when `cogs` is blank)
- `net_profit = net_revenue - total_cost` (blank when `cogs` is blank)
- `net_margin_pct = net_profit / gross_revenue * 100` (blank when `cogs` is blank)
- `profit_per_unit = net_profit / units` (blank when `cogs` is blank)
- `take_rate_pct = (total_fees + returns_refunds) / gross_revenue * 100`
- `ad_rate_pct = ad_spend / gross_revenue * 100`
- `return_rate_pct = returns_refunds / gross_revenue * 100`
- `verdict`: `loss`, `thin`, `healthy` or `missing_cogs`
- `flags`: comma-separated values from `negative_margin`, `thin_margin`, `high_fee_rate`, `high_take_rate`, `high_ad_rate`, `high_return_rate`, `missing_cogs`

A blank `cogs` stays blank and adds `missing_cogs`. Invalid numbers stop the run with the CSV line number and exit code 2 before any output file is written. Duplicate `sku_id` values are rejected. Money rounds to 2 decimals and percents to 1 decimal.

## Local JSON API

Start a read-only local server for n8n or scripts:

```bash
python3 feeaudit.py serve examples/settlements.csv --port 8766
curl -sS http://127.0.0.1:8766/skus
```

Routes: `GET /skus`, `GET /skus/{sku_id}`, `GET /summary`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Paid pack

The free CLI covers the arithmetic and triage. The paid [Marketplace Seller Fee & Margin Audit Pack](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=skill&utm_medium=agent_skill&utm_campaign=marketplace-seller-fee-audit-pack) is a one-time $79 kit with an 800-row sample dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.

## Limits

The sample rows are fictional. The CLI does not fetch live settlements, scrape marketplaces, call a seller API or give accounting or tax advice. The flag thresholds are screening heuristics.
