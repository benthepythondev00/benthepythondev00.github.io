# Competitor Price, Stock & MAP Violation Ops Pack — Setup Playbook

- Vertical: `ecom_merchants`
- Bundle format: `domain_workflow_v2` (`map_violation_monitor` v2.0)
- Included workflow: `competitor-price-stock-map-violation-ops-pack_workflow.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `competitor-price-stock-map-violation-ops-pack_sample_600.csv` (600 synthetic rows; columns: `sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency`)
- Expected sample output: `competitor-price-stock-map-violation-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `competitor-price-stock-map-violation-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Every row compares `rival_price_usd` against `map_floor_usd` in the same currency.
- Out-of-stock rivals emit `rival_out_of_stock_opportunity`; in-stock prices below floor emit `map_violation` with exact negative `map_gap_usd`.

## Quickstart
1. Open n8n and import `competitor-price-stock-map-violation-ops-pack_workflow.json`. Leave the workflow inactive.
2. Run `Sample SKU rival pricing rows` -> `Detect MAP breaches & stockout openings` manually without credentials and compare output with `competitor-price-stock-map-violation-ops-pack_expected_output.json`.
3. Replace `Sample SKU rival pricing rows` with a CSV reader using `competitor-price-stock-map-violation-ops-pack_sample_600.csv` or your own authorized export mapped to columns: `sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All pricing rows are synthetic. No live web scraping or automated repricer integration is included. No live feed, credentials, or vendor integration is included.
