---
name: apify-craigslist-real-estate
description: "Extract Craigslist FSBO homes and rentals with monitor mode (new & price drops), neighborhood rent-vs-median benchmarks, scam flags, photos and lead scores. Use when you need Craigslist FSBO homes, apartments or rooms in a city with price, beds, baths, photos and owner contact flags, plus optional monitor mode… Runs on Apify as benthepythondev/craigslist-real-estate-scraper at $0.01 per result + $0.00005 per Actor start."
---

# Craigslist Real Estate Scraper - FSBO Listings & Rentals

Extract Craigslist FSBO homes and rentals with monitor mode (new & price drops), neighborhood rent-vs-median benchmarks, scam flags, photos and lead scores.

- Actor: [benthepythondev/craigslist-real-estate-scraper](https://apify.com/benthepythondev/craigslist-real-estate-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.63 of version 1.0, 2026-12-19
- Price: $0.01 per result + $0.00005 per Actor start

## When to use

You need Craigslist FSBO homes, apartments or rooms in a city with price, beds, baths, photos and owner contact flags, plus optional monitor mode that emits only new listings and price drops with neighborhood rent medians and a 0 to 100 lead score.

Not for: rental portals other than Craigslist, or proving a listing is still live without a new run; monitor mode only tracks what the Actor has seen before.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/craigslist-real-estate-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~craigslist-real-estate-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "search", "city": "sfbay", "category": "apa", "maxListings": 5, "includePhotos": true, "includeContactInfo": true, "includeLeadScore": true}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~craigslist-real-estate-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/craigslist-real-estate-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "search",
  "city": "sfbay",
  "category": "apa",
  "maxListings": 5,
  "includePhotos": true,
  "includeContactInfo": true,
  "includeLeadScore": true
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `search`, `direct_urls`; default `search` | Choose how to scrape listings |
| `city` | string | default `sfbay` | City code (e.g., 'sfbay', 'newyork', 'losangeles', 'chicago', 'seattle') |
| `category` | string | one of `apa`, `roo`, `rea`, `sub`, `vac`; default `apa` | Type of real estate listing |
| `listingType` | string | one of `all`, `owner`, `dealer`; default `all` | Filter by listing source. Craigslist supports this only for Real Estate for Sale; for rentals, rooms, sublets and vacation rentals it returns all listings. |
| `searchDistance` | integer | default `0`; range 0-100 | Search radius from postal code in miles |
| `maxListings` | integer | default `5`; range 1-500 | Maximum number of listings to scrape |
| `includePhotos` | boolean | default true | Include the photo URLs of each listing in the output. Example: true. Set false for a smaller dataset. |
| `includeContactInfo` | boolean | default true | Extract contact information: the reply link, plus every US phone number (E.164) and email address the poster wrote into the title or the description, deduped. Example… |

11 further inputs are on the [Input tab](https://apify.com/benthepythondev/craigslist-real-estate-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`by_owner`, `rea`, `phone_numbers`, `emails`, `contactObfuscated`, `isDeleted`, `removedReason`, `deleted`, `expired`, `flagged`, `not_found`, `neighborhood`, `medianGroup`, `medianGroupPrice`, `medianSampleSize`, `priceVsMedianPct`, `possibleScam`, `onlyNew`, `trackPriceDrops`, `monitorId`, `seedOnly`, `post_id`, `previousPrice`, `priceDropAmount`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.01 per result + $0.00005 per Actor start. 1,000 rows cost about $10.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/craigslist-real-estate-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
