---
name: ecom-returns-margin-recovery
description: "Analyze order and return CSVs for return rates, refund leakage, net margin leak, SKU risk flags and open return priorities with the local returnops CLI. Use when asked to quantify e-commerce returns or rank SKUs and open RMAs; no upload, account or API key."
---

# E-Commerce Returns & Margin Recovery (returnops)

A local, zero-dependency Python CLI that turns order and return CSV exports into return rates, refund leakage, net margin leak, SKU flags and a prioritized open-returns queue. It is the free open-source starter for the E-Commerce Returns & Margin Recovery Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack
- LLM reference: https://benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack/llms.txt
- Paid pack ($69 one-time): https://benthepythondev.gumroad.com/l/cphqkz?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has order line and return exports (Shopify, WooCommerce, BigCommerce, Amazon, warehouse) and wants to:

- calculate units and revenue return rates plus net margin leak;
- rank SKUs by refund leakage and flag high-return or high-leak items;
- break losses down by return reason and disposition;
- list open returns and pending dispositions by priority and next action;
- validate both CSV schemas before loading them into another tool.

Do not use it for refunds, payment collection or live store changes. It is read-only analysis on local files.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack
python3 -m returnops validate templates/orders.csv templates/returns.csv --as-of 2026-12-15
python3 -m returnops analyze templates/orders.csv templates/returns.csv --as-of 2026-12-15 --format json
python3 -m returnops sku templates/orders.csv templates/returns.csv --as-of 2026-12-15 --flag high_leak
python3 -m returnops queue templates/orders.csv templates/returns.csv --as-of 2026-12-15 --format json
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-ecom-returns-margin-recovery-pack` if you want `returnops` on PATH.

## Input schema

`orders.csv` required columns: `order_id`, `sku`, `units_sold`, `gross_revenue`, `shipped_at`. Optional: `product_name`.

`returns.csv` required columns: `return_id`, `order_id`, `sku`, `reason`, `requested_at`, `received_at`, `quantity`, `refund_amount`, `return_shipping`, `restocking_fee`, `resale_value`, `disposition`.

Dispositions: `pending`, `restock`, `refurbish`, `liquidate`, `scrap`. A disposition other than `pending` requires `received_at`.

Use `--as-of YYYY-MM-DD` for reproducible results. Without it the CLI uses today.

## Formulas

- Gross return cost = `refund_amount + return_shipping`
- Recovered total = `restocking_fee + resale_value`
- Net margin leak = gross return cost minus recovered total
- Units return rate = returned units / units sold
- Leak ratio = net margin leak / gross revenue for the SKU
- Recovery rate = recovered total / gross return cost
- Queue priority = exposure (`refund_amount + return_shipping`) plus 5 points per day since `requested_at`

Default thresholds: `high_return_rate_pct` 10, `high_leak_ratio_pct` 10, `aging_days` 7. Override with `--config recovery-config.json`; unknown config keys are rejected.

## Output

`analyze --format json` returns `as_of`, `metrics`, `by_sku`, `by_reason` and `by_disposition`. Metrics include `units_sold`, `gross_revenue`, `returned_units`, `units_return_rate_pct`, `refunded_amount`, `revenue_return_rate_pct`, `return_shipping`, `restocking_fees`, `resale_recovered`, `recovered_total`, `gross_return_cost`, `net_margin_leak`, `recovery_rate_pct`, `average_net_loss_per_return`, `open_returns`, `open_refund_exposure`, `high_return_skus` and `high_leak_skus`.

`queue --format json` returns one row per open return or pending disposition with `return_id`, `order_id`, `sku`, `product_name`, `reason`, `requested_at`, `received_at`, `days_open`, `exposure`, `priority`, `action` and `next_step`. Actions are `chase_return`, `await_return` and `assign_disposition`.

## Boundaries

- Amounts use one currency and print with a dollar sign.
- The CLI does not write to a store, issue refunds or sync a sheet.
- The free starter does not schedule runs. The paid E-Commerce Returns & Margin Recovery Pack provides the 3-node n8n workflow, 600-row sample dataset, Notion blueprint, ROI calculator and setup playbook.
