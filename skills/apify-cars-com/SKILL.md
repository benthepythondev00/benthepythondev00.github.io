---
name: apify-cars-com
description: "Scrape Cars.com listings: price, mileage, VIN, specs, CARFAX, dealer info, photos, deal ratings & flip scores. Search by ZIP or URL. Export JSON/CSV/Excel. Use when you need Cars.com listings with price, mileage, VIN, specs, CARFAX, dealer details, deal ratings and flip scores, searched by ZIP or by a search URL. Runs on Apify as benthepythondev/cars-com-scraper at $0.0025 per result + $0.00005 per Actor start."
---

# Cars.com Scraper - Vehicle Data & Deal Finder

Scrape Cars.com listings: price, mileage, VIN, specs, CARFAX, dealer info, photos, deal ratings & flip scores. Search by ZIP or URL. Export JSON/CSV/Excel.

- Actor: [benthepythondev/cars-com-scraper](https://apify.com/benthepythondev/cars-com-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.58 of version 1.0, 2026-12-19
- Price: $0.0025 per result + $0.00005 per Actor start

## When to use

You need Cars.com listings with price, mileage, VIN, specs, CARFAX, dealer details, deal ratings and flip scores, searched by ZIP or by a search URL.

Not for: other car marketplaces, or dealer inventory that is not published on Cars.com.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/cars-com-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~cars-com-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "search", "zipCode": "10001", "make": "toyota", "stockType": "used", "maxListings": 3}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~cars-com-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/cars-com-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "search",
  "zipCode": "10001",
  "make": "toyota",
  "stockType": "used",
  "maxListings": 3
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `search`, `direct_urls`; default `search` | Search mode or direct URL scraping |
| `zipCode` | string | default `10001` | US ZIP code for search location |
| `searchRadius` | integer | default `50`; range 10-500 | Maximum distance from ZIP code (10, 25, 50, 75, 100, 150, 200, 500) |
| `stockType` | string | one of `all`, `new`, `used`, `cpo`; default `all` | New, Used, or Certified Pre-Owned |
| `make` | string | one of ``, `toyota`, `ford`, `chevrolet`, `honda`, `nissan`, ...; default `toyota` | Vehicle make (e.g., Toyota, Honda, Ford, Ferrari, Lamborghini). Defaults to Toyota so automated quality checks return a small, reliable sample. |
| `model` | string |  | Vehicle model (e.g., Camry, Civic, F-150). Requires make to be set. |
| `dealRating` | array | at most 10 items | Filter by Cars.com deal rating |
| `listingUrls` | array | at most 20 items | Cars.com links for direct_urls mode: vehicle detail pages (/vehicledetail/...) and filtered search-result pages copied straight from your browser… |

12 further inputs are on the [Input tab](https://apify.com/benthepythondev/cars-com-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`model_trim`, `great_deal`, `good_deal`, `fair_deal`, `high_price`, `price_vs_market`, `original_list_price`, `price_drop_amount`, `days_on_market`, `price_direction`, `price_history`, `url`, `source`, `scraped_at`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.0025 per result + $0.00005 per Actor start. 1,000 rows cost about $2.50005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/cars-com-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
