# Marketplace Seller Fee & Margin Audit CLI: Free Settlement Auditor

Audit a marketplace settlement CSV in one command. `feeaudit.py` is a zero-dependency Python 3.9+ CLI that computes total seller fees, fee rate, net revenue after refunds, net profit, net margin, profit per unit and marketplace medians, flags the SKUs an operator needs to review, and writes an enriched CSV, a Markdown summary or JSON. A local read-only HTTP API (`serve`) exposes the same scored rows for n8n, Postman or any script.

This is the free MIT starter for the [Marketplace Seller Fee & Margin Audit Pack](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=github&utm_medium=oss_starter&utm_campaign=marketplace-seller-fee-audit-pack). The CLI covers the arithmetic, validation and triage for free. The paid pack adds the 800-row sample dataset, an importable 3-node n8n workflow, a Notion workspace blueprint, an ROI calculator and a setup playbook.

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no API key.
- **Marketplace margin arithmetic.** Computes marketplace fees, fulfillment fees and other platform fees, fee rate, take rate (fees plus refunds), net revenue, net profit, net margin, ad rate, return rate and profit per unit.
- **Safe with missing data.** A blank `cogs` stays blank and adds `missing_cogs`; net profit and net margin are not invented. Invalid numbers stop the run with the CSV line number before any output file is written.
- **Data-quality check.** Rejects duplicate SKU IDs, non-positive revenue, zero or fractional units, negative money and malformed dates.
- **Local JSON API.** `feeaudit.py serve` exposes `/skus`, `/skus/{sku_id}`, `/summary`, `/schema` and `/health` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow audits a CSV on a schedule or manual dispatch and uploads the CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter.git
cd marketplace-seller-fee-audit-pack-starter
python3 feeaudit.py examples/settlements.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

The command prints a Markdown summary, writes `reports/audit.csv` with every computed column, saves the summary to `reports/summary.md` and the scored rows to `reports/audit.json`. The example file uses 16 fictional SKUs across five marketplaces, so you can see the output before loading real data.

On the included example the summary reports:

```text
- SKUs audited: 16
- Marketplaces covered: 5
- Gross revenue: $58,010.00
- Total marketplace and fulfillment fees: $16,288.23
- Blended fee rate: 28.1%
- Net revenue after fees and refunds: $39,491.47
- Net profit (rows with COGS): $5,174.17
- Blended net margin: 9.7%
- Rows missing COGS: 1
- negative_margin: 2
- thin_margin: 3
- high_fee_rate: 10
- high_take_rate: 10
- high_ad_rate: 7
- high_return_rate: 5
- missing_cogs: 1
```

## Input CSV

The file needs a header row. Seven columns are required; the rest are optional.

| Column | Required | Meaning |
| --- | --- | --- |
| `sku_id` | yes | Unique seller SKU identifier. Duplicates are rejected. |
| `marketplace` | yes | Sales channel, for example Amazon, eBay, Etsy, Walmart or TikTok Shop. |
| `product_name` | yes | Human readable product name. |
| `units` | yes | Units sold in the settlement period. Whole number of 1 or more. |
| `gross_revenue` | yes | Gross product revenue in USD. Must be greater than 0. |
| `marketplace_fees` | yes | Referral, commission and marketplace fees in USD. |
| `fulfillment_fees` | yes | Fulfillment, pick and pack, or marketplace shipping fees in USD. |
| `other_fees` | no | Storage, subscription or other platform fees. Defaults to 0. |
| `cogs` | no | Cost of goods sold. Blank adds `missing_cogs` and leaves profit blank. |
| `ad_spend` | no | Advertising spend. Defaults to 0. |
| `shipping_cost` | no | Seller-funded outbound shipping. Defaults to 0. |
| `returns_refunds` | no | Refunds and return costs. Defaults to 0. |
| `captured_at` | no | Settlement date (`YYYY-MM-DD`). Validated when present. |

Money columns may be plain numbers (`1850`), numbers with commas (`1,850`), or numbers with a dollar sign (`$1,850.00`). Any extra columns you add are preserved in the enriched CSV.

## Formulas

| Column | Formula |
| --- | --- |
| `total_fees` | `marketplace_fees + fulfillment_fees + other_fees` |
| `fee_rate_pct` | `total_fees / gross_revenue * 100` |
| `net_revenue` | `gross_revenue - total_fees - returns_refunds` |
| `total_cost` | `cogs + ad_spend + shipping_cost` (blank when `cogs` is blank) |
| `net_profit` | `net_revenue - total_cost` (blank when `cogs` is blank) |
| `net_margin_pct` | `net_profit / gross_revenue * 100` (blank when `cogs` is blank) |
| `profit_per_unit` | `net_profit / units` (blank when `cogs` is blank) |
| `take_rate_pct` | `(total_fees + returns_refunds) / gross_revenue * 100` |
| `ad_rate_pct` | `ad_spend / gross_revenue * 100` |
| `return_rate_pct` | `returns_refunds / gross_revenue * 100` |

Money columns round to 2 decimals and percent columns round to 1 decimal. `verdict` is `loss` when net profit is below 0, `thin` when net margin is below the thin margin threshold, `healthy` otherwise, and `missing_cogs` when COGS is blank.

## Flags

The `flags` column is a comma-separated list you can filter on in a spreadsheet or the API.

| Flag | Meaning |
| --- | --- |
| `negative_margin` | Net profit is below 0. |
| `thin_margin` | Net margin is 0 or more and below `--thin-margin` (default 10.0). |
| `high_fee_rate` | `fee_rate_pct` is at or above `--fee-rate` (default 15.0). |
| `high_take_rate` | `take_rate_pct` is at or above `--take-rate` (default 20.0). |
| `high_ad_rate` | `ad_spend` is above 0 and `ad_rate_pct` is at or above `--ad-rate` (default 15.0). |
| `high_return_rate` | `returns_refunds` is above 0 and `return_rate_pct` is at or above `--return-rate` (default 5.0). |
| `missing_cogs` | The row has no COGS, so profit and margin stay blank. |

## Options

| Option | Default | What it does |
| --- | --- | --- |
| `csv_path` | required | Marketplace settlement CSV to audit. |
| `--csv PATH` | not written | Write the enriched table. |
| `--md PATH` | not written | Write the Markdown summary. |
| `--json PATH` | not written | Write scored rows and summary as JSON. |
| `--thin-margin N` | `10.0` | Net margin percent below which a row gets `thin_margin`. |
| `--fee-rate N` | `15.0` | Fee rate percent at or above which a row gets `high_fee_rate`. |
| `--take-rate N` | `20.0` | Take rate percent at or above which a row gets `high_take_rate`. |
| `--ad-rate N` | `15.0` | Ad rate percent at or above which a row gets `high_ad_rate`. |
| `--return-rate N` | `5.0` | Return rate percent at or above which a row gets `high_return_rate`. |
| `--quiet` | off | Skip printing the Markdown summary. |

## Local HTTP API

Start a read-only server over your scored snapshot:

```bash
python3 feeaudit.py serve examples/settlements.csv --port 8766
```

Then call it:

```bash
curl -sS http://127.0.0.1:8766/skus
curl -sS http://127.0.0.1:8766/skus/AMZ-1002
curl -sS http://127.0.0.1:8766/summary
curl -sS http://127.0.0.1:8766/schema
curl -sS http://127.0.0.1:8766/health
```

Routes:

| Route | Returns |
| --- | --- |
| `GET /skus` | Count and every scored SKU row. |
| `GET /skus/{sku_id}` | One scored SKU row, or 404 with a JSON error. |
| `GET /summary` | Blended fee rate, net margin, flag counts, marketplace summary and lowest and highest margin SKUs. |
| `GET /schema` | JSON Schema for the input CSV row and the scored output row. |
| `GET /health` | Server status and version. |

The OpenAPI 3.1 spec is `openapi-3.1.json` and the Postman Collection v2.1 is `postman_collection.json`. The public Postman collection is at https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/5d389620-1fe4-4338-b796-f27afdfdb8d1.

## Developer files

| File | Use it for |
| --- | --- |
| `openapi-3.1.json` | OpenAPI 3.1 spec for the local API. |
| `postman_collection.json` | Postman Collection v2.1 with every request. |
| `SKILL.md` and `skills/marketplace-seller-fee-audit-pack/SKILL.md` | Agent Skill for coding assistants and the skills.sh directory. |
| `context7.json` | Context7 docs configuration for the repository. |
| `apis.json` | APIs.io manifest pointing to the OpenAPI spec, Postman collection and Skill. |
| `llms.txt` | Compact facts for AI crawlers. |
| `examples/settlements.csv` | 16 fictional SKUs that exercise every flag and formula. |
| `tests/test_feeaudit.py` | Unit, CLI and HTTP API tests. |

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## What the paid Marketplace Seller Fee & Margin Audit Pack adds

The free CLI covers the arithmetic, validation and triage. The paid pack is the repeatable workspace around the same numbers for an ecommerce or marketplace ops team.

| Included in the $79 pack | What it is for |
| --- | --- |
| 800-row sample dataset (`marketplace-seller-fee-audit-pack_sample_800.csv`) | 800 populated records with `id`, `entity_name`, `metric_value`, `currency` and `captured_at` for schema checks. |
| 3-node n8n workflow (`marketplace-seller-fee-audit-pack_workflow.json`) | Importable automation pipeline for a scheduled data source to Google Sheets run. |
| Notion workspace blueprint (`NOTION_TEMPLATE.md`) | Pre-structured database views for tables, pipelines and operational alerts. |
| ROI spreadsheet calculator (`marketplace-seller-fee-audit-pack_calculator.csv`) | Editable capacity and monthly savings model for your ops team. |
| Quickstart setup playbook (`PLAYBOOK.md`) | Rollout checklist for credential wiring and schedule activation. |

One-time $79 on [Gumroad](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=github&utm_medium=oss_starter&utm_campaign=marketplace-seller-fee-audit-pack). Instant ZIP download after checkout, 60-day money-back guarantee, and Gumroad handles VAT and sales tax.

## Limits

- The CLI computes from the CSV you supply. It does not fetch live settlements, scrape marketplaces, call a seller API or read a database.
- The flag thresholds are screening heuristics, not accounting, tax or investment advice. Confirm fee categories and refunds against your settlement reports.
- The sample rows are fictional. Replace them with your own export before acting on a flag.

## License and attribution

MIT. See [LICENSE](LICENSE). Built by [benthepythondev](https://benthepythondev.gumroad.com/). Support: benthepythondev0@gmail.com. LLM reference: https://benthepythondev00.github.io/oss-marketplace-seller-fee-audit-pack/llms.txt.
