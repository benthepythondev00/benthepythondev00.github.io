# Expired Domains Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Expired Domains Ops Pack — Setup Playbook

- Vertical: `agency_seo_ops`
- Bundle format: `domain_workflow_v2` (`expired_domains_status_split` v2.0)
- Included workflow: `expired-domains-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `expired-domains-ops-pack_sample_400.csv` (400 synthetic rows; columns: `domain, observed_date, status, expiry_date`)
- Expected sample output: `expired-domains-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `expired-domains-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Splits domains into `upcoming_expiry`, `status_changed`, and `past_expiry_status_unconfirmed`.
- Always keeps `available_confirmed: false` when only an expiration date is observed; verify live registrar availability separately.

## Quickstart
1. Open n8n and import `expired-domains-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample domain registry snapshots` -> `Split upcoming expiry vs status changes` manually without credentials and compare output with `expired-domains-ops-pack_expected_output.json`.
3. Replace `Sample domain registry snapshots` with a CSV reader using `expired-domains-ops-pack_sample_400.csv` or your own authorized export mapped to columns: `domain, observed_date, status, expiry_date`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All domains and dates are synthetic. No WHOIS/RDAP query tool or registrar purchase integration is included. No live feed, credentials, or vendor integration is included.
