# Sample for Diff Threads post CSV snapshots with author redaction

This folder holds the synthetic input used as the default `csvText` in `../workflow.json` and the expected output of the two Code nodes.

- `sample_post_snapshots.csv`: 8 synthetic snapshot rows across two dates (`2026-12-18` and `2026-12-19`) covering 4 posts (`POST-101` edited from `v1` to `v2` with 1 duplicate row on `2026-12-19`, `POST-102` new on `2026-12-19`, `POST-103` unchanged across both dates and excluded by default, and `POST-104` edited from `v1` to `v3`).
- `expected_changes.json`: the 3 redacted change items returned by the workflow, including `post_id`, `event_type`, `previous_version`, `current_version`, `edit_timestamp`, `author_redacted: true` and `duplicates_suppressed` (with `author_handle` stripped from every item).

To run it: import `../workflow.json` into n8n, open **Report settings** and keep or replace `csvText` with the CSV above, then click **Test workflow**. Review the 3 output items and compare them with `expected_changes.json`. Set `eventFilter` to `new_post` to keep only `POST-102`, `eventFilter` to `edited_post` to keep `POST-101` and `POST-104`, `minDuplicatesSuppressed` to `1` to keep only `POST-101`, `postIdPrefix` to `POST-104` to isolate that post, or `includeUnchanged` to `true` to include `POST-103`.

Source product for tracking (kept out of the n8n workflow JSON and submission description because n8n's Self-Serve Terms forbid advertising or promotion for another company or site inside published templates): [Threads User Posts Ops Pack](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=n8n_template&utm_medium=sample_readme&utm_campaign=factory_bundles) ($59 one-time, includes the 400-row synthetic dataset, V2 workflow, expected output, ROI calculator, Notion blueprint and playbook).
