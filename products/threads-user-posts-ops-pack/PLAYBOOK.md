# Threads User Posts Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Threads User Posts Ops Pack — Setup Playbook

- Vertical: `dev_data`
- Bundle format: `domain_workflow_v2` (`threads_posts_change_redacted` v2.0)
- Included workflow: `threads-user-posts-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `threads-user-posts-ops-pack_sample_400.csv` (400 synthetic rows; columns: `post_id, author_handle, edit_timestamp, text_version, snapshot_date`)
- Expected sample output: `threads-user-posts-ops-pack_expected_output.json` (2 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `threads-user-posts-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Deduplicates identical `(post_id, edit_timestamp, text_version)` snapshots and rejects conflicting same-day versions.
- Redacts `author_handle` from every emitted item (`author_redacted: true`).

## Quickstart
1. Open n8n and import `threads-user-posts-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample post snapshots` -> `Diff posts, suppress duplicates & redact authors` manually without credentials and compare output with `threads-user-posts-ops-pack_expected_output.json`.
3. Replace `Sample post snapshots` with a CSV reader using `threads-user-posts-ops-pack_sample_400.csv` or your own authorized export mapped to columns: `post_id, author_handle, edit_timestamp, text_version, snapshot_date`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All posts and handles are synthetic. No Threads API credentials or live scraping automation is included. No live feed, credentials, or vendor integration is included.
