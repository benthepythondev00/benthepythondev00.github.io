# Listingrail B2B2B Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Listingrail B2B2B Ops Pack — Setup Playbook

- Vertical: `proptech_real_estate`
- Bundle format: `domain_workflow_v2` (`listingrail_b2b2b_portal_dedupe` v2.0)
- Included workflow: `listingrail-b2b2b-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `listingrail-b2b2b-ops-pack_sample_600.csv` (600 synthetic rows; columns: `portal, property_key, unit_key, rent_amount, rent_period, currency, area_value, area_unit`)
- Expected sample output: `listingrail-b2b2b-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `listingrail-b2b2b-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Merges duplicate portal records by `(property_key, unit_key, currency)` while keeping distinct units at the same address separate.
- Normalizes monthly/annual rents and `sqft`/`sqm` areas (1,000/mo and 12,000/yr for 50 m² merge into one unit at 20 per m²).
- A missing, invalid or non-positive rent or unsupported rent period on any row flags `unsupported_or_missing_rent`. The match is false and both rent bounds and rent per m² are null.
- A missing or non-positive area flags `missing_area`. An unsupported unit flags `unsupported_area_unit` and prevents a match. Either issue leaves `area_sqm` and `monthly_rent_per_sqm` null for the whole group.

## Quickstart
1. Open n8n and import `listingrail-b2b2b-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample multi-portal unit rows` -> `Merge unit records & normalize area/rent` manually without credentials and compare output with `listingrail-b2b2b-ops-pack_expected_output.json`.
3. Replace `Sample multi-portal unit rows` with a CSV reader using `listingrail-b2b2b-ops-pack_sample_600.csv` or your own authorized export mapped to columns: `portal, property_key, unit_key, rent_amount, rent_period, currency, area_value, area_unit`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All portal rows and unit keys are synthetic. No live portal scraper, credentials, or Listingrail API key is included. No live feed, credentials, or vendor integration is included.
