# Diff Threads post CSV snapshots with author redaction

## Who it is for

Social-ops, brand-safety, compliance and research teams that export dated CSV snapshots of Meta Threads posts and need a clean change log of new and edited posts with author handles stripped out before sharing reports internally.

## How it works

Paste dated post snapshots into **Report settings** and run the workflow. The first Code node parses the CSV and validates every row: required columns (`post_id`, `edit_timestamp`, `text_version`, `snapshot_date`), valid ISO 8601 edit timestamps and `YYYY-MM-DD` snapshot dates. The second Code node groups rows by `snapshot_date`, collapses identical same-day duplicates into a `duplicates_suppressed` count, stops the run if the same `post_id` carries conflicting versions on the same date, and compares the two latest dated snapshots. Each output item reports `post_id`, `event_type` (`new_post` or `edited_post`), `previous_version`, `current_version`, `edit_timestamp`, `author_redacted: true` and `duplicates_suppressed`, with `author_handle` stripped from all output. Optional filters let you narrow the report by `eventFilter` (`any`, `new_post` or `edited_post`), `minDuplicatesSuppressed`, `postIdPrefix` or `includeUnchanged`. The default 8-row sample returns 3 items: `POST-101` (`edited_post`, `v1` to `v2`, 1 duplicate suppressed), `POST-102` (`new_post`, `v1`) and `POST-104` (`edited_post`, `v1` to `v3`), while unchanged `POST-103` is excluded.

## Setup

No credentials, Meta Developer tokens or external services are required. Open **Report settings**, paste your CSV into `csvText` using the header `post_id,author_handle,edit_timestamp,text_version,snapshot_date` (`author_handle` is optional and always redacted), and adjust `eventFilter` (default `any`), `minDuplicatesSuppressed` (default `0`), `postIdPrefix` (default empty) and `includeUnchanged` (default `false`). Click **Test workflow** and inspect the redacted output items.

## Requirements and limits

Uses built-in n8n nodes only (Manual Trigger, Edit Fields, Code). At least two distinct `snapshot_date` values are required so the workflow can compare a prior snapshot against the latest snapshot; conflicting versions for the same `post_id` on one date raise an explicit error instead of guessing. This workflow does not call the Meta Threads API, scrape accounts or publish posts; it processes exported CSV snapshots offline. To automate storage or alerts, replace **Report settings** with a Google Sheets, HTTP Request or file node emitting the same fields and connect a destination after **Diff posts, suppress duplicates & redact authors**.
