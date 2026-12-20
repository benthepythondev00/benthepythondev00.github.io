# Tech Stack Detector Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Tech Stack Detector Ops Pack — Setup Playbook

- Vertical: `b2b_saas_ops`
- Bundle format: `domain_workflow_v2` (`tech_stack_two_scan_confirm` v2.0)
- Included workflow: `tech-stack-detector-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `tech-stack-detector-ops-pack_sample_600.csv` (600 synthetic rows; columns: `domain, technology, timestamp, confidence, scan_status`)
- Expected sample output: `tech-stack-detector-ops-pack_expected_output.json` (2 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `tech-stack-detector-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Ignores failed scans (`scan_status != 'complete'`) and detections below 0.7 confidence.
- Marks a dependency `confirmed_added` only after appearing in two consecutive complete scans after baseline; single-scan additions stay `unconfirmed_change`.

## Quickstart
1. Open n8n and import `tech-stack-detector-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample domain tech scans` -> `Confirm added dependencies across 2 scans` manually without credentials and compare output with `tech-stack-detector-ops-pack_expected_output.json`.
3. Replace `Sample domain tech scans` with a CSV reader using `tech-stack-detector-ops-pack_sample_600.csv` or your own authorized export mapped to columns: `domain, technology, timestamp, confidence, scan_status`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All domains and scan records are synthetic. No live web scanner or crawler is included. No live feed, credentials, or vendor integration is included.
