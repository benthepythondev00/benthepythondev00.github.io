# E-Commerce Returns & Margin Recovery Pack, open-source starter

`returnops` is a local Python CLI for e-commerce ops, finance and support teams. Point it at two CSV exports, one for order lines and one for returns, and it validates the rows, calculates return rates, ranks SKUs by net margin leak, breaks losses down by reason and disposition, and lists the open returns that need action. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack
- LLM reference: https://benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack/llms.txt
- Skills.sh listing: https://www.skills.sh/benthepythondev00/benthepythondev00.github.io/ecom-returns-margin-recovery
- Install the agent skill: `npx skills add benthepythondev00/benthepythondev00.github.io --skill ecom-returns-margin-recovery`
- Context7 docs config: `context7.json`
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-16)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack
python3 -m returnops validate templates/orders.csv templates/returns.csv --as-of 2026-12-15
python3 -m returnops analyze templates/orders.csv templates/returns.csv --as-of 2026-12-15
python3 -m returnops sku templates/orders.csv templates/returns.csv --as-of 2026-12-15
python3 -m returnops queue templates/orders.csv templates/returns.csv --as-of 2026-12-15
```

Create a fresh workspace from the sample data and config:

```bash
python3 -m returnops scaffold ~/returnops-workspace
```

Install the `returnops` command with pip if you prefer:

```bash
python3 -m pip install ./oss-ecom-returns-margin-recovery-pack
returnops analyze orders.csv returns.csv --as-of 2026-12-15
```

The sample files in `templates/` contain 10 fictional order lines and 16 fictional returns dated for a 2026-12-15 snapshot. Replace them with an export from Shopify, WooCommerce, BigCommerce, Amazon or your warehouse that uses the columns below.

## What it calculates

| Metric | Formula or rule |
| --- | --- |
| Units return rate | Returned units divided by units sold |
| Revenue return rate | Refunded amount divided by gross revenue |
| Gross return cost | `refund_amount + return_shipping` summed across returns |
| Recovered total | `restocking_fee + resale_value` summed across returns |
| Net margin leak | Gross return cost minus recovered total |
| Recovery rate | Recovered total divided by gross return cost |
| Average net loss per return | Net margin leak divided by return rows |
| Leak ratio | Net margin leak divided by gross revenue for the SKU |
| Open refund exposure | `refund_amount + return_shipping` for returns with no receipt or a pending disposition |
| Queue priority | Exposure plus 5 points per day since the return was requested |
| SKU flags | `high_return` when the units return rate meets the threshold, `high_leak` when the leak ratio meets the threshold |

The default config sets both thresholds to 10% and the receipt window to 7 days. Copy `templates/recovery-config.json`, change the values and pass `--config recovery-config.json`. Unknown keys are rejected so a typo fails loudly.

### Verified sample result (2026-12-15)

The committed files in [examples/](examples/) are generated from the committed CSVs. The unit tests recompute them and fail if any number drifts.

| Metric | Sample value |
| --- | --- |
| Units sold | 234 |
| Gross revenue | $8,674.00 |
| Returns | 16 rows / 17 units |
| Units return rate | 7.26% |
| Revenue return rate | 8.55% |
| Refunded amount | $742.00 |
| Return shipping | $75.50 |
| Recovered total | $219.30 |
| Gross return cost | $817.50 |
| Net margin leak | $598.20 |
| Recovery rate | 26.83% |
| Open returns | 6 rows / $244.00 exposure |
| High-return SKUs | 4 |
| High-leak SKUs | 3 |

## CSV schema

### orders.csv

Required columns: `order_id`, `sku`, `units_sold`, `gross_revenue`, `shipped_at`. Optional: `product_name`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `order_id` | Yes | text | Unique per row |
| `sku` | Yes | text | Product identifier; multiple order lines for the same SKU are summed |
| `product_name` | No | text | Displayed in reports and the queue |
| `units_sold` | Yes | integer | 1 or more |
| `gross_revenue` | Yes | number | 0 or more, in one currency |
| `shipped_at` | Yes | `YYYY-MM-DD` | Must not be after `--as-of` |

### returns.csv

Required columns: `return_id`, `order_id`, `sku`, `reason`, `requested_at`, `received_at`, `quantity`, `refund_amount`, `return_shipping`, `restocking_fee`, `resale_value`, `disposition`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `return_id` | Yes | text | Unique per row |
| `order_id` | Yes | text | Must exist in orders.csv |
| `sku` | Yes | text | Must match the order line SKU |
| `reason` | No | text | Blank becomes `unspecified` |
| `requested_at` | Yes | `YYYY-MM-DD` | On or after `shipped_at`, on or before `--as-of` |
| `received_at` | No | `YYYY-MM-DD` | Blank until the item arrives |
| `quantity` | Yes | integer | 1 or more; one return row can cover several units |
| `refund_amount` | Yes | number | 0 or more |
| `return_shipping` | Yes | number | 0 or more |
| `restocking_fee` | Yes | number | 0 or more |
| `resale_value` | Yes | number | 0 or more; recovered resale or liquidation value |
| `disposition` | Yes | enum | `pending`, `restock`, `refurbish`, `liquidate` or `scrap`; anything other than `pending` requires `received_at` |

## Commands

| Command | Output |
| --- | --- |
| `returnops validate ORDERS RETURNS --as-of DATE` | Row-level errors and warnings, exit code 2 on failure |
| `returnops analyze ORDERS RETURNS --as-of DATE` | Markdown report with summary, SKU ranking, reasons and dispositions |
| `returnops analyze ... --format json` | The same analysis as JSON |
| `returnops sku ... --format table\|json\|csv [--flag high_return\|high_leak]` | SKU rows sorted by net margin leak |
| `returnops queue ... --format table\|json\|csv [--aging-days N]` | Open returns and pending dispositions sorted by priority |
| `returnops scaffold DIR [--force]` | Starter folder with sample CSVs, config and README |

The queue classifies each open row as `chase_return` (not received and past the receipt window), `await_return` (not received and still inside the window) or `assign_disposition` (received but disposition is pending). A warning is printed when a `restock` or `refurbish` row has `resale_value` 0.00.

## Tests

```bash
cd oss-ecom-returns-margin-recovery-pack
python3 -m unittest discover -s tests -v
```

## FAQ

**Does returnops send my order data anywhere?** No. It reads two local CSV files and prints to stdout. The package has no network code, telemetry, login or API key.

**Why does net margin leak subtract restocking fees and resale value?** A refund is not the whole loss. Return shipping adds cost, while restocking fees and resale recover part of it. The CLI keeps all four fields visible so finance can audit each row.

**How are high-return and high-leak SKUs flagged?** A SKU gets `high_return` when its units return rate meets `high_return_rate_pct` and `high_leak` when net margin leak divided by gross revenue meets `high_leak_ratio_pct`. Both default to 10%.

**Is the sample data real?** No. The 10 order lines and 16 returns are fictional and exist to verify the schema, formulas and tests.

**Does the free starter include an n8n workflow?** No. The free starter is the local Python CLI. The paid E-Commerce Returns & Margin Recovery Pack adds a 3-node n8n workflow, a 600-row sample dataset, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.

## Paid companion pack

The E-Commerce Returns & Margin Recovery Pack is $69 one time at https://benthepythondev.gumroad.com/l/cphqkz?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles. The Gumroad page lists every file and handles VAT and sales tax invoices as merchant of record. The free CLI in this folder does not require the paid pack.
