# Threads User Posts Ops Pack: offline n8n redacted post change report (en)

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** 59 USD one-time
- **Localized docs URL:** https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/en.md
- **Meta title:** Threads User Posts Ops Pack: Offline n8n Post Change Report | 59 USD
- **Meta description:** Offline n8n workflow for Threads post snapshots: flags new and edited posts, suppresses duplicate rows and redacts author handles from every output. 400 synthetic rows, 2 verified reference results, Notion blueprint and calculator. 59 USD.

## Subtitle

Offline n8n post change report with a 3-node workflow, 400 synthetic rows, 2 verified reference results, a Notion blueprint and a spreadsheet calculator.

## Store listing description

Offline n8n kit for comparing dated Threads post snapshots. Includes an inactive 3-node workflow, 400 synthetic rows with post_id, author_handle, edit_timestamp, text_version and snapshot_date, 2 verified reference results, a Notion blueprint and a calculator. Bring your own authorized export.

### Included in the 59 USD download

- Inactive 3-node n8n workflow threads-user-posts-ops-pack_workflow_v2.json for Redacted Post Change Report
- Synthetic 400-row sample CSV threads-user-posts-ops-pack_sample_400.csv with columns post_id, author_handle, edit_timestamp, text_version and snapshot_date
- Expected sample output threads-user-posts-ops-pack_expected_output.json with 2 verified reference results
- Notion workspace blueprint in NOTION_TEMPLATE.md with 3 review views: New Posts, Edited Posts and Duplicate Suppression
- Spreadsheet calculator threads-user-posts-ops-pack_calculator.csv with formulas for hours saved and net monthly savings
- Setup playbook and V2 ZIP V2-threads-user-posts-ops-pack.zip; the original archive remains attached for reference

### Limits and scope

All posts and handles are synthetic. No Threads API credentials, live scraping automation, live feed or vendor integration is included. The original archive remains attached for reference; use the V2 ZIP and the V2 workflow. Created with AI assistance and verified in code.

## Get the kit

[Get the 59 USD Threads User Posts Ops Pack](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

## Search tags

threads posts, n8n workflow, n8n template, post change report, author redaction, csv review, duplicate check, social ops, notion blueprint, offline workflow, data validation, dev data

## AEO / Buyer FAQ (en)

### What is included in the 59 USD V2 kit?

The V2 ZIP includes an inactive 3-node n8n workflow (threads-user-posts-ops-pack_workflow_v2.json), 400 synthetic rows with post_id, author_handle, edit_timestamp, text_version and snapshot_date, an expected output JSON with 2 verified reference results, a Notion blueprint with 3 views, a spreadsheet calculator and a setup playbook. Open the V2 ZIP first; the original archive stays attached for reference.

### How does the workflow decide between new_post and edited_post?

It validates every row, groups snapshots by snapshot_date and deduplicates identical (post_id, edit_timestamp, text_version) rows within a day while rejecting conflicting same-day versions. It compares the two latest snapshot dates: a post present only on the latest date becomes new_post, a post whose text_version or edit_timestamp changed becomes edited_post and unchanged posts stay out of the report.

### Does the workflow keep author handles in the output?

No. Every emitted item drops the author_handle field and sets author_redacted: true. The input sample and your export include author_handle for validation and deduplication, but no handle appears in the output JSON.

### How do I run the built-in sample without credentials?

Open the V2 ZIP, import threads-user-posts-ops-pack_workflow_v2.json into n8n and leave it inactive. Run Sample post snapshots then Diff posts, suppress duplicates & redact authors. Compare the 2 results with threads-user-posts-ops-pack_expected_output.json.

### What are the limits and is any live Threads data included?

No live Threads data is included. All posts and handles in the sample are synthetic, and there is no Threads API credential, scraper, scheduled sync, live feed or vendor integration. Bring your own authorized CSV snapshot export and map its columns. Created with AI assistance and verified in code.
