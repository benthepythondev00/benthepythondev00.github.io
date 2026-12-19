---
name: apify-stock-sentiment
description: "Track trending stocks and crypto on Reddit and WallStreetBets. Get mentions, upvotes, 24-hour momentum, and bullish or bearish signals. Export JSON or CSV. Use when you want to see which stocks or crypto tickers Reddit is talking about now: mentions and upvotes in 24 hours, rank change, mention growth and a… Runs on Apify as benthepythondev/stock-sentiment-intelligence at $0.004 per result + $0.005 per Actor start."
---

# Stock Sentiment Intelligence

Track trending stocks and crypto on Reddit and WallStreetBets. Get mentions, upvotes, 24-hour momentum, and bullish or bearish signals. Export JSON or CSV.

- Actor: [benthepythondev/stock-sentiment-intelligence](https://apify.com/benthepythondev/stock-sentiment-intelligence?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.21 of version 1.0, 2026-12-19
- Price: $0.004 per result + $0.005 per Actor start

## When to use

You want to see which stocks or crypto tickers Reddit is talking about now: mentions and upvotes in 24 hours, rank change, mention growth and a BULLISH, BEARISH or NEUTRAL signal from WallStreetBets, r/stocks and r/investing.

Not for: price quotes, order books or trading signals by themselves; the sentiment comes from Reddit mentions and may lag the market.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/stock-sentiment-intelligence --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~stock-sentiment-intelligence/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "trending", "filterType": "all-stocks", "sources": ["wallstreetbets", "stocks", "investing"], "maxResults": 5, "includeCrypto": false}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~stock-sentiment-intelligence/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/stock-sentiment-intelligence"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "trending",
  "filterType": "all-stocks",
  "sources": [
    "wallstreetbets",
    "stocks",
    "investing"
  ],
  "maxResults": 5,
  "includeCrypto": false
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `trending`, `specific_tickers`, `multi_source`; default `trending` | How to collect sentiment data |
| `filterType` | string | one of `all-stocks`, `all-crypto`, `wallstreetbets`, `stocks`, `investing`, `cryptocurrency`, ...; default `all-stocks` | Which Reddit community or aggregation to use (for trending mode) |
| `sources` | array | default `wallstreetbets`, `stocks`, `investing` | Which subreddits to compare (for multi_source mode) |
| `maxResults` | integer | default `10`; range 1-500 | Maximum number of stocks to return |
| `includeCrypto` | boolean | default false | Also fetch top crypto sentiment when using all-stocks filter |

1 further inputs are on the [Input tab](https://apify.com/benthepythondev/stock-sentiment-intelligence?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`engagement_ratio`, `mention_change_pct`, `mentions_24h`, `mentions_24h_ago`, `name`, `rank`, `rank_24h_ago`, `rank_change`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.004 per result + $0.005 per Actor start. 1,000 rows cost about $4.005 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/stock-sentiment-intelligence?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
