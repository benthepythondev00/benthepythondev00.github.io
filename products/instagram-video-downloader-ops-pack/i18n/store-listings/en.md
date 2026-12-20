# Instagram Video Downloader Ops Pack: n8n video insights review, 400 observations & setup guide (en)

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** 59 USD (one-time)
- **Localized landing copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **LLM reference:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/en.txt
- **English landing copy:** https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- **Meta title:** Instagram Video Downloader Ops Pack (n8n video insights review + 400-row CSV) | 59 USD
- **Meta description:** Manual n8n change-review kit: inactive 3-node workflow, 400 synthetic Instagram video-play observations, two expected flags, review worksheet, time budget calculator and setup guide. 59 USD one-time.

## Subtitle

Manual n8n change-review kit for Instagram video play observations (400 synthetic rows, 10% flags), 59 USD one-time

## Store description

Manual operations kit for social media and analytics teams that compare recurring Instagram video-play observations by ID and unit, flag changes of 10% or more in n8n, and review them in spreadsheets or Notion.

### Included in the 59 USD ZIP

- Inactive 3-node n8n workflow (review_workflow.json) that compares consecutive readings by ID and unit and flags changes of 10% or more in either direction
- CSV with 400 synthetic observations (observations.csv; id, entity_name, video_plays, unit, captured_at) and expected.csv with two verified example flags (+20% and -25%)
- Review worksheet (review_queue.csv) for triage in spreadsheets or Notion
- Time budget calculator (time_budget.csv) with a working formula for saved hours and monthly net savings
- Setup guide (START_HERE.md) for import, field mapping and limits; the original archive stays in the ZIP for reference
- Original archive stays available for reference; its workflow has empty settings and you use the new guide and workflow instead

### Limits and scope

No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. Use your own exported insights or the 400 synthetic observations. This kit reviews video-play counts and does not download Instagram videos or read private accounts. The original archive stays in the ZIP for reference and its workflow has empty settings; use the new guide and workflow. Independent kit, not affiliated with or endorsed by Instagram or Meta. Created with AI assistance.

## Call to action

[Get the Instagram Video Downloader Ops Pack for 59 USD one-time](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

## Search tags

instagram n8n, video insights, n8n workflow, n8n template, instagram reels, change review, 400 observations, csv dataset, notion worksheet, time budget csv, play count alerts, manual kit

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
