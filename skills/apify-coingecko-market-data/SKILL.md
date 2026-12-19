---
name: apify-coingecko-market-data
description: "Scrape CoinGecko crypto data: live prices, market caps, historical charts, trending coins & categories. Bitcoin, Ethereum & more. No API key. Export JSON/CSV. Use when you need CoinGecko market data without an API key: live prices, market caps, historical charts, trending coins and categories. Runs on Apify as benthepythondev/crypto-intelligence at $0.001 per result + $0.00005 per Actor start."
---

# 🪙 Crypto Intelligence - CoinGecko Market Data

Scrape CoinGecko crypto data: live prices, market caps, historical charts, trending coins & categories. Bitcoin, Ethereum & more. No API key. Export JSON/CSV.

- Actor: [benthepythondev/crypto-intelligence](https://apify.com/benthepythondev/crypto-intelligence?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.16 of version 1.0, 2026-12-19
- Price: $0.001 per result + $0.00005 per Actor start

## When to use

You need CoinGecko market data without an API key: live prices, market caps, historical charts, trending coins and categories.

Not for: order books, exchange trading or anything that needs millisecond prices.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/crypto-intelligence --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~crypto-intelligence/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "markets", "coinIds": ["bitcoin", "ethereum"], "vsCurrency": "usd", "vsCurrencies": ["usd"], "order": "market_cap_desc", "days": 7, "includeDetails": true, "maxResults": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~crypto-intelligence/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/crypto-intelligence"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "markets",
  "coinIds": [
    "bitcoin",
    "ethereum"
  ],
  "vsCurrency": "usd",
  "vsCurrencies": [
    "usd"
  ],
  "order": "market_cap_desc",
  "days": 7,
  "includeDetails": true,
  "maxResults": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `prices`, `markets`, `coin_details`, `historical`, `trending`, `categories`; default `markets` | How to retrieve cryptocurrency data |
| `coinIds` | array | default `bitcoin`, `ethereum` | CoinGecko coin IDs (e.g., bitcoin, ethereum, solana) |
| `vsCurrency` | string | default `usd` | Currency to quote prices in |
| `vsCurrencies` | array | default `usd` | Multiple currencies for price mode (e.g., usd, eur, btc) |
| `order` | string | one of `market_cap_desc`, `market_cap_asc`, `volume_desc`, `volume_asc`, `id_asc`, `id_desc`; default `market_cap_desc` | How to sort market results |
| `days` | integer | default `7`; range 1-365 | Number of days for historical data (1-365) |
| `includeDetails` | boolean | default true | Include market cap, volume, and 24h change in price data |
| `maxResults` | integer | default `10`; range 1-500 | Maximum number of results to return |

1 further inputs are on the [Input tab](https://apify.com/benthepythondev/crypto-intelligence?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`coin_id`, `last_updated_at`, `id`, `symbol`, `name`, `image`, `current_price`, `market_cap`, `market_cap_rank`, `fully_diluted_valuation`, `total_volume`, `high_24h`, `low_24h`, `price_change_24h`, `market_cap_change_24h`, `market_cap_change_percentage_24h`, `circulating_supply`, `total_supply`, `max_supply`, `ath`, `ath_change_percentage`, `ath_date`, `atl`, `atl_change_percentage`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.001 per result + $0.00005 per Actor start. 1,000 rows cost about $1.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/crypto-intelligence?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
