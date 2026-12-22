# EU & US District Rental Yield Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# EU & US District Rental Yield Ops Pack — Setup Playbook

- Vertical: `proptech_real_estate`
- Bundle format: `domain_workflow_v2` (`district_rental_yield` v2.0)
- Included workflow: `eu-us-district-rental-yield-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `eu-us-district-rental-yield-ops-pack_sample_600.csv` (600 synthetic rows; columns: `listing_id, district, purchase_price, rent_amount, rent_interval, currency`)
- Expected sample output: `eu-us-district-rental-yield-ops-pack_expected_output.json` (5 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `eu-us-district-rental-yield-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Normalizes monthly (x12) and annual (x1) rent into `annual_rent` and `gross_yield_pct` (1,000/mo and 12,000/yr against 240,000 both return 5%).
- Excludes rows with zero/missing purchase price (`invalid_or_zero_purchase_price`) or missing rent frequency (`missing_or_unsupported_rent_interval`).
- Never mixes currencies across a district (`incomparable_currency`) or infers an unstated rent interval.

## Quickstart
1. Open n8n and import `eu-us-district-rental-yield-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample district rent & price rows` -> `Normalize rent interval & calculate yield` manually without credentials and compare output with `eu-us-district-rental-yield-ops-pack_expected_output.json`.
3. Replace `Sample district rent & price rows` with a CSV reader using `eu-us-district-rental-yield-ops-pack_sample_600.csv` or your own authorized export mapped to columns: `listing_id, district, purchase_price, rent_amount, rent_interval, currency`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All listings, districts, and prices are synthetic. No live property feed or currency conversion API is included. No live feed, credentials, or vendor integration is included.
