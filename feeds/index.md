# Managed data feeds: free 25-row samples in CSV and JSON

Scheduled, deduplicated data feeds from 15 production scrapers, delivered as JSON, CSV, webhook POST, S3, Snowflake or BigQuery. Real estate, Reddit, Meta Threads, LinkedIn, retail prices, app reviews, jobs and finance. $199 to $999 a month.

This is the Markdown version of https://benthepythondev00.github.io/feeds/. HTML page: https://benthepythondev00.github.io/feeds/

## Download 25 real rows, no form

Each file is one of our production runs, passed through the same normalizer the feed uses. Open the CSV or JSON and check the columns before you talk to anyone. Avatars, emails, phone numbers and LinkedIn member names are dropped; post text is cut at 300 characters.

<!-- feed-samples:start -->
| Source | What a row is | Search | Read on | Download |
| --- | --- | --- | --- | --- |
| Reddit (25 rows) | Public subreddit posts with score and comment count | r/python, r/AskReddit | 2026-12-03 | [CSV](https://benthepythondev00.github.io/feeds/samples/reddit.csv) · [JSON](https://benthepythondev00.github.io/feeds/samples/reddit.json) |
| Meta Threads (25 rows) | Posts matching a keyword or hashtag, with likes, replies and reposts | keyword openai | 2026-12-03 | [CSV](https://benthepythondev00.github.io/feeds/samples/threads.csv) · [JSON](https://benthepythondev00.github.io/feeds/samples/threads.json) |
| LinkedIn (25 rows) | Company and public-figure posts with reactions and comment count | google, microsoft | 2026-12-03 | [CSV](https://benthepythondev00.github.io/feeds/samples/linkedin.csv) · [JSON](https://benthepythondev00.github.io/feeds/samples/linkedin.json) |
| Real estate (Listingrail) | Daily listing changes from the portals we cover (Zumper, Zillow, Craigslist, Redfin, Realtor.com, Apartments.com, Rightmove, Zoopla, Idealista, Funda, Leboncoin, Immobiliare) | One search per portal | refreshed monthly | [Open](https://listingrail.com/feeds/) |
<!-- feed-samples:end -->

Need a different keyword, subreddit, city or date range? Send the search and we run it once on our account, then send the rows: mailto:benthepythondev0@gmail.com?subject=%5BFEED-SAMPLE%5D%2025-row%20sample%20for%20a%20custom%20search

## What one row holds

The 11 columns are the same in every sample and in the feed:

`id`, `platform`, `community`, `author`, `title`, `body`, `score`, `comments`, `url`, `published_at`, `captured_at`

Every feed record also carries a stable dedupe key (platform plus post id or listing id), a UTC capture timestamp and consistent field types, so a webhook consumer or warehouse load never breaks on an unexpected null.

## Delivery

- JSON or JSONL, one object per row
- CSV, one file per scheduled run
- Webhook POST to your endpoint, with only new and changed rows
- AWS S3, Google Cloud Storage, Snowflake or BigQuery
- Google Sheets through a scheduled import

## Pricing

| Tier | Price | What you get |
| --- | --- | --- |
| Starter | $199/month | 1 source, daily delivery, up to 15,000 deduplicated rows a month, 98% run-success target |
| Pro | $499/month | Up to 3 sources in one normalized feed, up to 4 refreshes a day, 100,000 rows a month, 99% target |
| Dedicated | $999/month | Up to 8 sources or multi-region coverage, hourly refresh, 500,000 rows a month, 99.5% target, priority channel |

Stripe checkout on the page, cancel any time, no setup fee on the standard 15 sources. Pay-per-run stays open on Apify and RapidAPI if you prefer that.

## Questions

**What is in a free sample?** 25 real rows from one of our production runs, in CSV and JSON, with the same 11 columns the feed delivers.

**Do you ask for an email before the sample?** No. The files download straight from the page. Email is only for a different keyword, subreddit, city or date range, which we run before you pay.

**How fresh are the samples?** Each table row names the day the run finished and the JSON file lists the exact `apifyRuns`.

**Which personal data is removed?** Avatars, emails, phone numbers and LinkedIn member names are dropped. Reddit and Threads handles stay because they are the public pseudonym a row is found by. Post text is cut at 300 characters and removed or deleted posts are excluded.

**Can I get a sample for another source or filter?** Yes. Send the source, filters and delivery target and we run that search once on our account. Real estate has 10 portals with 25-row samples on Listingrail.

## Links

- HTML page: https://benthepythondev00.github.io/feeds/
- llms.txt for this page: https://benthepythondev00.github.io/feeds/llms.txt
- Real estate feeds with 10 portal samples: https://listingrail.com/feeds/
- Custom Apify Actor development: https://benthepythondev00.github.io/custom-apify-actor.html
- Apify Store: https://apify.com/benthepythondev
- Reddit archive dumps: https://benthepythondev00.github.io/reddit-rag-dump.html
- Contact: mailto:benthepythondev0@gmail.com
