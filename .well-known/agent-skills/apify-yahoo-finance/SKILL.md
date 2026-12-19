---
name: apify-yahoo-finance
description: "Yahoo Finance scraper and yfinance alternative: quotes, ratios, OHLCV history, financial statements, holders, news. One charge per ticker, no API key. Use when you are replacing yfinance or reading Yahoo Finance pages: quotes, ratios, OHLCV history, financial statements, holders and news, charged once per… Runs on Apify as benthepythondev/yahoo-finance-scraper at $0.00375 per result + $0.005 per Actor start."
---

# Yahoo Finance Scraper: yfinance Alternative, Quotes

Yahoo Finance scraper and yfinance alternative: quotes, ratios, OHLCV history, financial statements, holders, news. One charge per ticker, no API key.

- Actor: [benthepythondev/yahoo-finance-scraper](https://apify.com/benthepythondev/yahoo-finance-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.44 of version 1.0, 2026-12-19
- Price: $0.00375 per result + $0.005 per Actor start

## When to use

You are replacing yfinance or reading Yahoo Finance pages: quotes, ratios, OHLCV history, financial statements, holders and news, charged once per ticker.

Not for: tick-level or intraday market data, or anything that needs an exchange feed.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/yahoo-finance-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~yahoo-finance-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"tickers": "AAPL, MSFT", "dataTypes": ["quote", "info"]}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~yahoo-finance-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/yahoo-finance-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "tickers": "AAPL, MSFT",
  "dataTypes": [
    "quote",
    "info"
  ]
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `tickers` | string | default `AAPL, MSFT, GOOGL, AMZN, META` | List of stock symbols to scrape, up to 50 per run (e.g., AAPL, MSFT, GOOGL). Comma-separated or one per line. |
| `dataTypes` | array | default `quote`, `info`; at most 10 items | Select which data to retrieve for each ticker |
| `historyPeriod` | string | one of `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, ...; default `1mo` | Time period for historical data (only used if 'history' is selected) |
| `historyInterval` | string | one of `1m`, `2m`, `5m`, `15m`, `30m`, `60m`, ...; default `1d` | Data interval for historical prices |

## Output

Fields in the output example the Actor's README documents, in its order:

`price`, `previous_close`, `open`, `day_high`, `day_low`, `volume`, `market_cap`, `name`, `sector`, `industry`, `employees`, `description`, `website`, `country`, `exchange`, `currency`, `pe_ratio`, `forward_pe`, `peg_ratio`, `price_to_book`, `eps`, `revenue`, `ebitda`, `net_income`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00375 per result + $0.005 per Actor start. 1,000 rows cost about $3.755 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/yahoo-finance-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
