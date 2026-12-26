# Relocate.me Jobs Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Relocate.me Jobs Ops Pack — Setup Playbook

- Vertical: `recruiting_ops`
- Bundle format: `domain_workflow_v2` (`relocate_me_visa_matching` v2.0)
- Included workflow: `relocate-me-jobs-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `relocate-me-jobs-ops-pack_sample_500.csv` (500 synthetic rows; columns: `vacancy_id, location, visa_support, observed_date`)
- Expected sample output: `relocate-me-jobs-ops-pack_expected_output.json` (4 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `relocate-me-jobs-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- The default targets are exactly `Berlin, Germany` and `Amsterdam, Netherlands`. Case and spaces around the comma are ignored. A city alone, an extra region or a different country yields `excluded_location_mismatch`.
- Only explicit support at a target location yields `matched_explicit_relocation`. Missing or unrecognized support stays `unknown` and yields `location_matched_support_unknown` at a target location.

## Quickstart
1. Open n8n and import `relocate-me-jobs-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample relocation vacancies` -> `Match location & explicit visa support` manually without credentials and compare output with `relocate-me-jobs-ops-pack_expected_output.json`.
3. Replace `Sample relocation vacancies` with a CSV reader using `relocate-me-jobs-ops-pack_sample_500.csv` or your own authorized export mapped to columns: `vacancy_id, location, visa_support, observed_date`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All vacancies are synthetic. No live Relocate.me feed or job-application automation is included. No live feed, credentials, or vendor integration is included.
