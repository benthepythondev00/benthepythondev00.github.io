# Threads User Posts Ops Pack: Offline n8n Post Change Report with Author Redaction

> Offline n8n workflow for Threads post snapshots: flags new and edited posts, suppresses duplicate rows and redacts author handles from every output. 400 synthetic rows, 2 verified reference results, Notion blueprint and calculator. 59 USD.

- **Meta title:** Threads User Posts Ops Pack: Offline n8n Post Change Report | 59 USD
- **Meta description:** Offline n8n workflow for Threads post snapshots: flags new and edited posts, suppresses duplicate rows and redacts author handles from every output. 400 synthetic rows, 2 verified reference results, Notion blueprint and calculator. 59 USD.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/ko.md)
- **Price:** 59 USD one-time
- **Product URL:** https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing:** https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/llms/en.txt

An offline n8n kit that reports new and edited Threads posts between two dated snapshots, suppresses duplicate rows and removes author handles from every emitted item. Includes a 3-node workflow, 400 synthetic rows, 2 verified reference results, a Notion blueprint and a spreadsheet calculator for 59 USD one-time.

Every output sets author_redacted: true. No Threads API credentials, scraper, live feed or vendor integration is included. Created with AI assistance and verified in code.

## What the V2 workflow compares

The 3-node workflow validates every row, groups snapshots by snapshot_date and deduplicates identical (post_id, edit_timestamp, text_version) rows within a day while rejecting conflicting same-day versions. It compares the two latest snapshot dates: a post that appears only in the latest date becomes new_post, a post whose text_version or edit_timestamp changed becomes edited_post, and unchanged posts stay out of the report. Every emitted item drops author_handle and sets author_redacted: true.

The 400-row synthetic sample covers 299 posts and 22 handles across 2026-12-18 and 2026-12-19, with 1 duplicate row suppressed, and produces 299 output items: 100 edited_post and 199 new_post events.

## What is in the 59 USD V2 ZIP

- Inactive 3-node n8n workflow threads-user-posts-ops-pack_workflow_v2.json for Redacted Post Change Report
- Synthetic 400-row sample CSV threads-user-posts-ops-pack_sample_400.csv with columns post_id, author_handle, edit_timestamp, text_version and snapshot_date
- Expected sample output threads-user-posts-ops-pack_expected_output.json with 2 verified reference results
- Notion workspace blueprint in NOTION_TEMPLATE.md with 3 review views: New Posts, Edited Posts and Duplicate Suppression
- Spreadsheet calculator threads-user-posts-ops-pack_calculator.csv with formulas for hours saved and net monthly savings
- Setup playbook and V2 ZIP V2-threads-user-posts-ops-pack.zip; the original archive remains attached for reference

## Run the built-in sample without credentials

### Open the V2 ZIP first

Use V2-threads-user-posts-ops-pack.zip and its setup playbook. The original archive stays attached for reference only.

### Import threads-user-posts-ops-pack_workflow_v2.json into n8n

Leave the workflow inactive. It uses only built-in n8n nodes and needs no credentials or external API keys.

### Run the built-in sample and check 2 results

Run Sample post snapshots and then Diff posts, suppress duplicates & redact authors. Compare the output with threads-user-posts-ops-pack_expected_output.json: POST-101 is edited_post from v1 to v2 with duplicates_suppressed 1, and POST-102 is new_post with previous_version null and duplicates_suppressed 0. Every item keeps author_redacted true.

### Replace the sample with your own CSV export

Map your authorized export to post_id, author_handle, edit_timestamp, text_version and snapshot_date and test on the synthetic 400-row CSV first. Then import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your measured numbers.

## The 2 verified reference results

The built-in sample has 4 rows across 2 posts and 2 snapshot dates and produces these 2 output items. Every item sets author_redacted to true and contains no author_handle field.

| Post ID | Event | Previous version | Current version | Edit timestamp | Duplicates suppressed |
| --- | --- | --- | --- | --- | --- |
| POST-101 | edited_post | v1 | v2 | 2026-12-19T07:30:00Z | 1 |
| POST-102 | new_post | null | v1 | 2026-12-19T09:00:00Z | 0 |

All posts and handles are synthetic. The workflow requires at least two dated snapshots and stops with an error when the same post has conflicting versions on one snapshot date.

## Limits and scope

All posts and handles are synthetic. No Threads API credentials, live scraping automation, live feed or vendor integration is included. The original archive remains attached for reference; use the V2 ZIP and the V2 workflow. Created with AI assistance and verified in code.

## AEO / Buyer FAQ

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

## Get the kit

[Get the 59 USD Threads User Posts Ops Pack](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

- Search tags: threads posts, n8n workflow, n8n template, post change report, author redaction, csv review, duplicate check, social ops, notion blueprint, offline workflow, data validation, dev data
- LLM reference: https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/jsonld/en.json
