# Douyin Video & Downloader Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Douyin Video & Downloader Ops Pack — Setup Playbook

- Vertical: `dev_data`
- Bundle format: `domain_workflow_v2` (`douyin_authorized_export_checklist` v2.0)
- Included workflow: `douyin-video-downloader-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `douyin-video-downloader-ops-pack_sample_400.csv` (400 synthetic rows; columns: `clip_id, owner_permission, format, duration_sec, export_status`)
- Expected sample output: `douyin-video-downloader-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `douyin-video-downloader-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Only clips with `owner_permission = 'authorized'` are eligible; unknown or missing usage rights are strictly excluded (`excluded_unverified_rights`).
- Checks allowed formats (`mp4`, `mov`), bounded positive duration, and export status before marking `export_ready`.

## Quickstart
1. Open n8n and import `douyin-video-downloader-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample clip inventory` -> `Enforce rights & validate export format` manually without credentials and compare output with `douyin-video-downloader-ops-pack_expected_output.json`.
3. Replace `Sample clip inventory` with a CSV reader using `douyin-video-downloader-ops-pack_sample_400.csv` or your own authorized export mapped to columns: `clip_id, owner_permission, format, duration_sec, export_status`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All clip records are synthetic. This kit creates an offline export checklist only; no video downloader, bypass, or scraper is included. No live feed, credentials, or vendor integration is included.
