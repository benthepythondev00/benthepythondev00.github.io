# Craigslist undervalued rental alerts for n8n

A free n8n workflow that checks Craigslist rentals on a schedule and sends the listings priced at least 25% below the local median to Telegram or Slack.

It calls the [Craigslist Real Estate Scraper](https://apify.com/benthepythondev/craigslist-real-estate-scraper) Actor once per run, filters on the Actor's `priceVsMedianPct` field, and keeps no local state. The Actor's monitor mode handles duplicate suppression, so you do not run a database, Redis, or a Google Sheet.

- Workflow: [`workflow.json`](workflow.json)
- Guide: https://benthepythondev00.github.io/n8n-craigslist-price-alert-template.html
- Actor: https://apify.com/benthepythondev/craigslist-real-estate-scraper

## Why this exists

The n8n template library has no Craigslist workflow (search returns 0 workflows for "craigslist"). Craigslist itself has no public API for reading listings. The usual workaround is a scraper plus a spreadsheet of prices to compare against, which is exactly the state this workflow avoids: the Actor returns a neighborhood and bedroom-group median with every row, so the filter is one field comparison.

## What the workflow does

1. **Every 6 hours** (or a manual Test) passes the settings to the next node.
2. **Fetch Craigslist listings** POSTs to `run-sync-get-dataset-items` with `onlyNew: true` and `trackPriceDrops: true`. The response is one JSON row per listing.
3. **Keep deals below threshold** drops rows whose `priceVsMedianPct` is null, above your threshold, or flagged `possibleScam: true`, sorts the rest from deepest discount up, and builds the alert text.
4. **Send Telegram alert** sends one message per deal. **Send Slack webhook (optional)** is disabled until you paste an incoming webhook URL.

The workflow stores nothing. The Actor keeps its own 90-day / 5,000-post seen list in its key-value store, so a listing is not sent twice. Set `onlyNew` to `false` if you want every current match on every run.

## Import and setup

1. In n8n, open **Workflows -> Import from File** and pick `workflow.json`.
2. Create an Apify API token at <https://console.apify.com/settings/integrations>.
3. In **Fetch Craigslist listings**, create a **Header Auth** credential: name `Authorization`, value `Bearer <your Apify token>`. Select it.
4. Add a Telegram credential (bot token from @BotFather) and paste your chat id into **Send Telegram alert**.
5. Open **Alert settings** and set `city`, `category`, `maxListings`, `dealThresholdPct` and `monitorId`.
6. Click **Test workflow**, check the Telegram message, then activate the workflow.

For Slack instead: disable **Send Telegram alert**, enable **Send Slack webhook (optional)**, and replace `YOUR_SLACK_WEBHOOK_URL` with an incoming webhook URL.

## Settings

| Field | Default | What it does |
|---|---|---|
| `city` | `sfbay` | Craigslist site code (`sfbay`, `newyork`, `losangeles`, `austin`, `chicago`, `seattle`) |
| `category` | `apa` | `apa` apartments, `rea` for sale, `roo` rooms, `sub` sublets, `vac` vacation |
| `maxListings` | `100` | Cap per run. The Actor charges per returned listing |
| `dealThresholdPct` | `-25` | Keep rows at or below this percentage versus the median. `-15` is looser, `-40` is deeper |
| `monitorId` | `n8n-undervalued-sfbay` | Separate seen lists when you run more than one search |

The schedule is on **Every 6 hours**. Open it to change the interval or hour.

## What a run costs

- `$0.010` per returned listing on Apify Free (`$0.009` Bronze, `$0.0085` Silver, `$0.007` Gold and above), plus a `$0.00005` Actor start event per GB of memory (at least one).
- A first run that returns 100 listings costs about `$1.00`.
- Monitor runs that find no new listing or price drop return 0 rows, so they cost the start event only.

Prices were read from the public Actor pricing on 2026-12-07. Check the Actor page before a long-running schedule.

## Limits

- `priceVsMedianPct` is `null` when the `(neighborhood, bedrooms)` group and the `(city, bedrooms)` fallback both have fewer than 5 valid comps. Null rows are skipped, not treated as deals.
- The median pool excludes placeholder prices (under $300 for rentals, rooms, sublets and vacation rentals; under $25,000 for sale). A listing at least 50% below its median is flagged `possibleScam: true`, and this workflow drops those rows by default. Remove that line if you want to review them yourself.
- Craigslist changes its markup and rate limits. The Actor is maintained separately; this workflow only consumes its output.
- A scheduler is not instant. Lower the interval for faster alerts, and expect more runs (and more start fees).
- The Actor returns public listing data. You are responsible for how you use it. Do not use it for unsolicited marketing.

Not affiliated with Craigslist or n8n.

## Tested with

n8n 2.x (workflow JSON exported from the current editor), tested by importing the JSON into a fresh workflow and running it against the Actor on 2026-12-07. The sample run returned 40 listings from `sfbay`; 2 were at or below -25% and both were kept.

## License

MIT. See [LICENSE](LICENSE).
