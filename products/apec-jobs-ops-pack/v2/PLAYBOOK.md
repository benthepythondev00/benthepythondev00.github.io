# APEC Jobs Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# APEC Jobs Ops Pack — Setup Playbook

- Vertical: `recruiting_ops`
- Bundle format: `domain_workflow_v2` (`apec_french_executive_jobs` v2.0)
- Included workflow: `apec-jobs-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `apec-jobs-ops-pack_sample_500.csv` (500 synthetic rows; columns: `job_id, region, contract, executive_level, status, posted_date, snapshot_date`)
- Expected sample output: `apec-jobs-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `apec-jobs-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Filters rows to French regions (`FR-*` / `France`) and executive levels (`cadre`, `executive`, `directeur`, `manager`).
- Identifies unchanged `job_id` with an updated `posted_date` as `repost` rather than a new vacancy.

## Quickstart
1. Open n8n and import `apec-jobs-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample vacancy snapshots` -> `Filter French cadre roles & detect reposts` manually without credentials and compare output with `apec-jobs-ops-pack_expected_output.json`.
3. Replace `Sample vacancy snapshots` with a CSV reader using `apec-jobs-ops-pack_sample_500.csv` or your own authorized export mapped to columns: `job_id, region, contract, executive_level, status, posted_date, snapshot_date`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All job IDs and postings are synthetic. No live APEC scraper or job-board connector is included. No live feed, credentials, or vendor integration is included.
