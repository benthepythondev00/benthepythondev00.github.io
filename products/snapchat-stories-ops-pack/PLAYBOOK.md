# Snapchat Stories Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Snapchat Stories Ops Pack — Setup Playbook

- Vertical: `dev_data`
- Bundle format: `domain_workflow_v2` (`snapchat_stories_lifecycle` v2.0)
- Included workflow: `snapchat-stories-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `snapchat-stories-ops-pack_sample_400.csv` (400 synthetic rows; columns: `story_id, timestamp, visibility, expiry, read_status`)
- Expected sample output: `snapchat-stories-ops-pack_expected_output.json` (2 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `snapchat-stories-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Ignores failed reads (`read_status != 'ok'`) and preserves state if the latest read failed (`read_failed_state_preserved`).
- Classifies prior stories absent in the current `ok` read as `expired_story` only when `expiry <= current_timestamp`.

## Quickstart
1. Open n8n and import `snapchat-stories-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample story reads` -> `Separate new vs expired stories safely` manually without credentials and compare output with `snapchat-stories-ops-pack_expected_output.json`.
3. Replace `Sample story reads` with a CSV reader using `snapchat-stories-ops-pack_sample_400.csv` or your own authorized export mapped to columns: `story_id, timestamp, visibility, expiry, read_status`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All story IDs and timestamps are synthetic. No Snapchat account access or scraping connector is included. No live feed, credentials, or vendor integration is included.
