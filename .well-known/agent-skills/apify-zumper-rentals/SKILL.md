---
name: apify-zumper-rentals
description: "Zumper rental scraper with built-in rent-drop monitor and scheduled rental data feed. Catch US apartment rent cuts with previous price as JSON, CSV, or API. Use when you export Zumper rentals for a US city, or schedule it so new listings and rent changes arrive with the previous price attached. Runs on Apify as benthepythondev/zumper-rental-scraper at $0.015 per result + $0.00005 per Actor start + $0.01 contact phone."
---

# Zumper Rental Scraper: Rent Drop Monitor & Apartment Feed

Zumper rental scraper with built-in rent-drop monitor and scheduled rental data feed. Catch US apartment rent cuts with previous price as JSON, CSV, or API.

- Actor: [benthepythondev/zumper-rental-scraper](https://apify.com/benthepythondev/zumper-rental-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.1.72 of version 1.1, 2026-12-19
- Price: $0.015 per result + $0.00005 per Actor start + $0.01 contact phone

## When to use

You export Zumper rentals for a US city, or schedule it so new listings and rent changes arrive with the previous price attached.

Not for: rental portals outside Zumper's US coverage.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/zumper-rental-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~zumper-rental-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "search", "location": "austin-tx", "propertyType": "apartments-for-rent", "maxListings": 10, "includePhotos": true}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~zumper-rental-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/zumper-rental-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "search",
  "location": "austin-tx",
  "propertyType": "apartments-for-rent",
  "maxListings": 10,
  "includePhotos": true
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `search`, `direct_urls`; default `search` | Choose whether to search listings or scrape specific URLs |
| `locations` | array | default `san-francisco-ca`; at most 50 items | One or more Zumper city slugs to search, city then state (e.g. 'san-francisco-ca', 'new-york-ny', 'austin-tx'). Each is searched on its own with the filters below, and… |
| `propertyType` | string | one of `apartments-for-rent`, `houses-for-rent`, `condos-for-rent`, `townhomes-for-rent`, `rooms-for-rent`; default `apartments-for-rent` | Type of property to search |
| `airbnbFriendly` | boolean | default false | Use Zumper's verified Airbnb-friendly feature filter |
| `maxListings` | integer | default `10`; range 1-10000 | Maximum number of listings to scrape per location (in direct_urls mode: for the whole run) |
| `maxPages` | integer | default `20`; range 1-1000 | Zumper serves 10 listings per result page. The default reads 20 pages, about 200 listings per search. Raise it together with Maximum Listings to export a whole city, for… |
| `includePhotos` | boolean | default true | Include Zumper photo IDs and photo count for each listing |
| `useApifyProxy` | boolean | default true | Route API requests through Apify US residential proxy. Recommended for reliable access from cloud runs. |

11 further inputs are on the [Input tab](https://apify.com/benthepythondev/zumper-rental-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`source`, `scraped_at`, `listing_id`, `url`, `name`, `address`, `city`, `state`, `zipcode`, `neighborhood`, `latitude`, `longitude`, `price_min`, `price_max`, `beds_min`, `beds_max`, `baths_min`, `baths_max`, `rating`, `property_type`, `amenities`, `pets_allowed`, `phone`, `agent_name`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.015 per result + $0.00005 per Actor start + $0.01 contact phone. 1,000 rows cost about $15.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/zumper-rental-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
