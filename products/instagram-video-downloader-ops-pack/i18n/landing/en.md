# Review Instagram video play changes in n8n without a live feed

> Compare consecutive Instagram video-play readings by ID and unit in n8n. 400 synthetic observations, expected flags, review worksheet, time budget calculator and setup guide for 59 USD one-time.

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** 59 USD (one-time)
- **Localized landing copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **English landing copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Store listing draft:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/en.txt
- **Languages:** [English](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/de.md) | [Español](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/es.md) | [Français](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ja.md) | [한국어](https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/ko.md)

A manual kit for social media and analytics teams: import the inactive 3-node n8n workflow, compare consecutive video-play readings by ID and unit, flag changes of 10% or more, and triage them in spreadsheets or Notion. The 400-row sample is synthetic. Bring your own authorized export for real reviews.

**59 USD one-time on Gumroad. The built-in four observations run without credentials or an Instagram login. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.**

## What the kit does

This manual kit reviews exported Instagram video-play counts. The inactive n8n workflow compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. The ZIP includes a 400-row synthetic sample, two expected flags, a review worksheet, a time budget calculator and a setup guide. You connect your own CSV reader and map your fields for real exports.

### Files in the START-HERE ZIP

- Inactive 3-node n8n workflow (review_workflow.json) that compares consecutive readings by ID and unit and flags changes of 10% or more in either direction
- CSV with 400 synthetic observations (observations.csv; id, entity_name, video_plays, unit, captured_at) and expected.csv with two verified example flags (+20% and -25%)
- Review worksheet (review_queue.csv) for triage in spreadsheets or Notion
- Time budget calculator (time_budget.csv) with a working formula for saved hours and monthly net savings
- Setup guide (START_HERE.md) for import, field mapping and limits; the original archive stays in the ZIP for reference
- Original archive stays available for reference; its workflow has empty settings and you use the new guide and workflow instead

## Worked example: Studio reel 1

Studio reel 1 starts at 5,000 plays, rises to 6,000 (+20%), stays flat, then falls to 4,500 (-25%). The four built-in observations in review_workflow.json produce those two flags, and expected.csv lists the same two flags for comparison.

For the full 400-row synthetic observations.csv, expect 200 flags across 100 series with four readings each. Use your own exported insights for real work, compare equal time windows and separate promoted plays.

## Set up the workflow

### Open the START-HERE ZIP and import the workflow

Open START_HERE.md first. Import review_workflow.json into n8n and run the inactive workflow manually. The built-in four observations run without credentials, an Instagram login or a network call.

### Compare the two built-in flags

Run the workflow and open the Flag material changes node. Compare the two output items with expected.csv: +20% and -25% for Studio reel 1. The flat reading produces no alert, and the threshold is inclusive at 10% in either direction. Edit minimumPercent in the Code node to change it.

### Test all 400 synthetic observations

Replace Sample observations with a CSV reader that returns one item per row from observations.csv. All 400 observations are synthetic. Expect 200 flags: two per series across 100 series with four readings each.

### Map your own export

Connect a CSV reader and map your fields: id stable across revisions, entity_name descriptive, video_plays positive and numeric, unit consistent (plays) and captured_at an ISO timestamp with time zone. Convert values to the same unit first. A single observation has no comparison, and conflicting readings at one time stop the run. Compare equal time windows and separate promoted plays.

### Triage with the worksheet and time budget

Use review_queue.csv in spreadsheets or Notion, group by status and filter for unreviewed changes. Record the source revision, reviewer and decision before acting. Import time_budget.csv with formulas enabled and replace B2 to B5 with measured inputs: 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs return 250 USD. The workflow writes no spreadsheets.

## Limits and scope

- No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- The kit reviews exported video-play counts. It does not download Instagram videos, read private accounts or bypass access controls.
- The built-in four observations run without credentials. For your own data, connect a CSV reader and map your fields.
- The original archive stays in the ZIP for reference and its workflow has empty settings. Use the new guide and workflow instead.
- Independent kit, not affiliated with or endorsed by Instagram or Meta. Created with AI assistance.

## Buyer questions and answers (en)

### Does the pack download Instagram videos or scrape live data?

No. It is a manual n8n change-review kit for your own exported Instagram video-play insights. No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. The built-in four observations run without credentials, and the 400-row sample is synthetic.

### What is inside the 59 USD kit?

The START-HERE ZIP contains an inactive 3-node n8n workflow (review_workflow.json), 400 synthetic observations (observations.csv), expected.csv with two example flags (+20% and -25%), a review worksheet (review_queue.csv), a time budget calculator (time_budget.csv) and a setup guide (START_HERE.md). The original archive stays available for reference with empty workflow settings.

### How does the workflow flag changes?

It compares consecutive readings by ID and unit and flags changes of 10% or more in either direction. In the built-in example, Studio reel 1 starts at 5,000 plays, rises to 6,000 (+20%), stays flat, then falls to 4,500 (-25%). The flat reading produces no alert, and a single observation has no comparison. Conflicting readings at one time stop the run. Edit minimumPercent in the Flag material changes node to change the inclusive threshold.

### Can I use my own Instagram video insights export?

Yes. Connect a CSV reader and map your fields to id, entity_name, video_plays, unit and captured_at. Keep id stable across revisions, entity_name descriptive, video_plays positive and numeric, unit consistent (plays) and captured_at an ISO timestamp with time zone. Compare equal time windows and separate promoted plays. For the full 400-row synthetic test, expect 200 flags. The time budget calculator starts at 120 reviews, 0 minutes saved, 30 USD per hour and 0 USD expenses with the formula =B2*B3/60*B4-B5; with 5 minutes saved and 50 USD costs it returns 250 USD.

### How much does the pack cost and where do I buy it?

The pack costs 59 USD one-time in USD on Gumroad. Gumroad handles checkout and digital delivery as merchant of record. After purchase, open the START-HERE ZIP first, then import review_workflow.json into n8n and run it manually without credentials.

## Get the kit

One-time 59 USD on Gumroad for the START-HERE ZIP: inactive 3-node n8n workflow, 400 synthetic observations, expected flags, review worksheet, time budget calculator and setup guide. Gumroad handles checkout and digital delivery as merchant of record.

- **Buy on Gumroad (59 USD one-time):** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Read the English copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md

Prices and pack facts checked on 2026-12-20 against the live Gumroad listing https://benthepythondev.gumroad.com/l/hngpcu. Localized copy for de, es, fr, pt-BR, ja and ko is generated from i18n/locales.json and i18n/store-listings.json by scripts/build_i18n_docs.py.
