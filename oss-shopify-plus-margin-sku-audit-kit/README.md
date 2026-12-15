# Shopify Plus Margin & SKU Audit Kit, open-source starter

`marginop` is a local Python CLI for Shopify and DTC merchants. Point it at a product export CSV and it validates the rows, calculates gross margin per SKU, values your inventory at cost and retail, flags negative and below-target margins, checks MAP floors and stock levels, and prints the price each flagged SKU needs to reach your target margin. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Live docs page: https://benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit
- Paid kit ($79 one-time): https://benthepythondev.gumroad.com/l/rshzfi?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-15)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-shopify-plus-margin-sku-audit-kit
python3 -m marginop validate templates/shopify_products_sample.csv
python3 -m marginop audit templates/shopify_products_sample.csv --config templates/audit-config.json
python3 -m marginop skus templates/shopify_products_sample.csv --below-margin
python3 -m marginop skus templates/shopify_products_sample.csv --below-map --format markdown
```

Create a fresh workspace from the sample CSV and config:

```bash
python3 -m marginop scaffold ~/marginop-workspace
```

Install the `marginop` command with pip if you prefer:

```bash
python3 -m pip install ./oss-shopify-plus-margin-sku-audit-kit
marginop audit shopify_products_sample.csv --config audit-config.json
```

The sample CSV in `templates/shopify_products_sample.csv` contains 20 fictional SKUs from a fictional vendor. Replace it with an export from Shopify admin, a distributor sheet or your warehouse system using the columns below.

## Commands

| Command | What it prints |
| --- | --- |
| `validate <csv>` | Row count, status counts and the active margin target, or every validation error with its line number and exit code 2 |
| `audit <csv>` | Markdown summary, flagged SKUs and formulas (`--format json` for machine output, `--top N` for flagged rows) |
| `skus <csv>` | Per-SKU metrics as CSV, Markdown or JSON (`--format csv|markdown|json`) with optional filters |
| `scaffold <dir>` | A new workspace with the sample CSV, `audit-config.json` and a short README |

Options that work with `validate`, `audit` and `skus`:

- `--config <path>` reads `min_margin_pct`, `low_stock_threshold` and `currency_symbol` from JSON.
- `--min-margin <number>` overrides the target gross margin percent, from 0 to 99.9.
- `--low-stock <number>` overrides the low-stock threshold in units.

Filters for `skus`: `--below-margin`, `--below-map`, `--out-of-stock`, `--low-stock-only`, `--top N`.

## What it calculates

| Metric | Formula or rule |
| --- | --- |
| Gross margin per unit | `price - unit_cost` |
| Gross margin % | `gross_margin / price * 100`; shown as `n/a` when price is 0 |
| Markup % | `gross_margin / unit_cost * 100` |
| Retail value | `price * quantity` |
| Inventory cost | `unit_cost * quantity` |
| Gross margin value | `(price - unit_cost) * quantity` |
| Blended margin % | `gross_margin_value / retail_value * 100` across the whole file |
| Target price | `unit_cost / (1 - min_margin_pct / 100)` |
| Price rise to hit target | `(target_price - price) * quantity` for SKUs below target or at a loss |
| Below MAP | true when `map_price` is present and `price < map_price` |

SKU flags are assigned in this order: `zero_price`, `negative_margin`, `below_target_margin`, `below_map`, `out_of_stock`, `low_stock`, `ok`. A SKU that is below target and below MAP carries the margin flag while `below_map` stays `yes` in the column output.

### Verified sample result (2026-12-15)

The committed report in [examples/sample-audit.md](examples/sample-audit.md) is generated from the committed CSV and config. The unit tests recompute it and fail if any number drifts.

| Metric | Sample value |
| --- | --- |
| SKUs audited | 20 |
| Active / draft / archived | 19 / 1 / 0 |
| Units on hand | 1,851 |
| Retail value | $41,180.50 |
| Inventory cost | $17,377.70 |
| Gross margin value | $23,802.80 |
| Blended margin | 57.8% |
| Negative margin SKUs | 1 |
| Below target margin SKUs | 3 |
| Below MAP SKUs | 3 |
| Out of stock SKUs | 1 |
| Low stock SKUs | 1 |
| Zero price SKUs | 1 |
| Flagged SKUs | 7 |
| Price rise to hit target | $972.22 |

## CSV schema

Required columns: `sku`, `product_title`, `price`, `unit_cost`, `quantity`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `sku` | Yes | text | Unique per row; duplicates are rejected |
| `product_title` | Yes | text | Product name shown in reports |
| `price` | Yes | number | Selling price in one currency, 0 or more |
| `unit_cost` | Yes | number | Landed cost per unit in the same currency, 0 or more |
| `quantity` | Yes | integer | Units on hand, 0 or more |
| `variant_title` | No | text | Variant label |
| `compare_at_price` | No | number | Compare-at price, 0 or more |
| `map_price` | No | number | Minimum advertised price floor, 0 or more |
| `vendor` | No | text | Vendor or supplier label |
| `product_type` | No | text | Product category |
| `status` | No | `active`, `draft` or `archived` | Defaults to `active` |

Header matching ignores case and extra spaces. A Shopify product export maps with these aliases:

| Tool column | Shopify export column |
| --- | --- |
| `sku` | `Variant SKU` |
| `product_title` | `Title` |
| `variant_title` | `Option1 Value` |
| `price` | `Variant Price` |
| `unit_cost` | `Cost per item` |
| `quantity` | `Variant Inventory Qty` |
| `compare_at_price` | `Variant Compare At Price` |
| `product_type` | `Type` |
| `vendor` | `Vendor` |

`Cost per item` is not present in every Shopify export. Add it as a column in the export or a spreadsheet before running the audit. Prices may include a dollar sign and thousands commas; values are read as decimal numbers.

### Sample row

```csv
sku,product_title,variant_title,price,unit_cost,quantity,compare_at_price,map_price,vendor,product_type,status
NW-MUG-002,Enamel Camp Mug,16 oz,22.00,17.50,150,26.00,24.00,Northwind Supply,Drinkware,active
```

## Output files

- `examples/sample-audit.md`: full markdown audit for the sample CSV.
- `examples/sample-audit.json`: machine-readable audit with config, summary metrics and flagged SKUs.
- `examples/sample-skus.csv`: every SKU with all calculated columns.
- `examples/sample-below-margin.csv`: only the zero, negative and below-target SKUs.
- `templates/audit-config.json`: target margin, low-stock threshold and currency symbol.

## Honest limits

- The 20 sample rows are fictional and exist to verify the schema, formulas and tests. They are not real product prices.
- The tool reads a local CSV and prints to stdout. It does not connect to the Shopify Admin API, schedule runs, write to Google Sheets or sync to Notion.
- MAP and compare-at checks only compare numbers in your file. The tool does not scrape competitor prices or verify a reseller agreement.
- Amounts use one currency and print with the configured symbol. It does not convert currencies.
- The free starter is the local Python CLI. The paid Shopify Plus Margin & SKU Audit Kit adds an importable n8n workflow JSON, a 750-row sample CSV dataset, a Notion dashboard blueprint, a spreadsheet calculator CSV and a quickstart setup file.

## Paid companion kit

The Shopify Plus Margin & SKU Audit Kit is a $79 one-time download with an importable n8n workflow JSON, a 750-row sample CSV dataset, a Notion dashboard blueprint, a spreadsheet calculator CSV and a quickstart setup file. Buy it at https://benthepythondev.gumroad.com/l/rshzfi?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles.

## FAQ

**Does marginop send my product data anywhere?**
No. It reads the CSV from local disk and prints to stdout. It has no network code, telemetry, login or API key.

**Can I use it on a normal Shopify plan, not only Shopify Plus?**
Yes. The math is the same on any Shopify plan. The paid kit is named for Shopify Plus and DTC catalog teams, while this CLI accepts any CSV with the documented columns.

**How do I know a SKU is below target?**
The CLI computes `gross_margin / price * 100` and flags the SKU when that number is lower than `min_margin_pct` from `audit-config.json` or `--min-margin`. The report prints the price and the cost cut that would reach the target.

**Does it scrape competitor prices?**
No. You supply competitor or MAP numbers in the CSV. The free CLI only audits the file you give it.

**Why is the sample result showing one negative margin SKU?**
The sample includes one clearance cap priced at $8.50 with a $8.90 cost and one zero-price draft sample with a $3.00 cost. The tests check both edge cases so the flags are deterministic.

## Tests

```bash
python3 -m unittest discover -s tests
```

Run the suite from inside `oss-shopify-plus-margin-sku-audit-kit` to check the validation rules, margin math, target prices, MAP flags, stock flags, CSV and JSON output, and the CLI exit codes.
