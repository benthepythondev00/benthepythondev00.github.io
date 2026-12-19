---
name: apify-best-buy-prices
description: "Best Buy API alternative: export product prices, deals, open-box offers and SKUs, or schedule it to catch new deals and price drops automatically. JSON & CSV. Use when you track Best Buy prices: product rows with price, deals, open-box offers and SKU, and a scheduled monitor that flags new deals and price drops. Runs on Apify as benthepythondev/bestbuy-scraper at $0.004 per result + $0.00005 per Actor start."
---

# Best Buy Scraper + Price Change Monitor: Deals & Open-Box

Best Buy API alternative: export product prices, deals, open-box offers and SKUs, or schedule it to catch new deals and price drops automatically. JSON & CSV.

- Actor: [benthepythondev/bestbuy-scraper](https://apify.com/benthepythondev/bestbuy-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.48 of version 1.0, 2026-12-19
- Price: $0.004 per result + $0.00005 per Actor start

## When to use

You track Best Buy prices: product rows with price, deals, open-box offers and SKU, and a scheduled monitor that flags new deals and price drops.

Not for: other retailers, or a general price comparison across stores.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/bestbuy-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~bestbuy-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "search", "searchQuery": "laptop", "maxProducts": 3}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~bestbuy-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/bestbuy-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "search",
  "searchQuery": "laptop",
  "maxProducts": 3
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `search`, `category`, `direct_urls`; default `search` | Choose how to scrape products |
| `searchQuery` | string | default `laptop` | Search keywords (e.g., 'laptop', 'gaming laptop', 'macbook pro') |
| `onSaleOnly` | boolean | default false | Only show products that are on sale |
| `openBoxOnly` | boolean | default false | Only keep open box deals when true, for example to find discounted returns. Default false returns all items. |
| `sortBy` | string | one of `bestMatch`, `priceLow`, `priceHigh`, `rating`, `bestSelling`, `newest`; default `bestMatch` | Sort order for search results |
| `maxProducts` | integer | default `5`; range 1-1000 | Maximum number of products to scrape |
| `includeSpecifications` | boolean | default false | Include source specifications, features, description and image URLs. These fields can be empty when Best Buy does not supply them. |
| `proxyConfiguration` | object | default `{&#x27;useApifyProxy&#x27;: False}` | Public API requests use direct access by default. You may supply an Apify or custom proxy. |

10 further inputs are on the [Input tab](https://apify.com/benthepythondev/bestbuy-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`skuId`, `title`, `brand`, `modelNumber`, `price`, `originalPrice`, `savings`, `savingsPercent`, `onSale`, `rating`, `reviewCount`, `condition`, `openBoxCondition`, `availability`, `isSponsored`, `source`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.004 per result + $0.00005 per Actor start. 1,000 rows cost about $4.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/bestbuy-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
