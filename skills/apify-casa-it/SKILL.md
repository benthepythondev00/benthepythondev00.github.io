---
name: apify-casa-it
description: "Scrape Casa.it Italy listings: price, rooms, surface, location, coordinates, agency name and phone. For sale or rent. Export to JSON, CSV or Excel. Use when you need Italian property listings from Casa.it for sale or rent: price, surface, rooms, floor, full address, coordinates, energy class, photos and… Runs on Apify as benthepythondev/casa-it-scraper at $0.00005 per Actor start + $0.005 per result."
---

# Casa.it Scraper - Italy Real Estate

Scrape Casa.it Italy listings: price, rooms, surface, location, coordinates, agency name and phone. For sale or rent. Export to JSON, CSV or Excel.

- Actor: [benthepythondev/casa-it-scraper](https://apify.com/benthepythondev/casa-it-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.32 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.005 per result

## When to use

You need Italian property listings from Casa.it for sale or rent: price, surface, rooms, floor, full address, coordinates, energy class, photos and the listing agency's phone and office address.

Not for: portals outside Italy, or listings that Casa.it does not publish; includeDetails opens each listing page for the agency contact and price per square metre.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/casa-it-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~casa-it-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"locations": ["milano"], "channel": "sale", "maxResults": 3}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~casa-it-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/casa-it-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "locations": [
    "milano"
  ],
  "channel": "sale",
  "maxResults": 3
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `locations` | array | default `milano` | Italian city or town names to search, e.g. 'Milano', 'Roma', 'Torino'. Each is turned into a Casa.it location automatically. |
| `channel` | string | one of `sale`, `rent`; default `sale` | Whether to scrape listings for sale (vendita) or to rent (affitto). |
| `searchUrls` | array |  | Optional: paste full Casa.it search-results URLs (e.g. https://www.casa.it/vendita/residenziale/roma/). Pagination is handled automatically. Use this to apply Casa.it… |
| `startUrls` | array |  | Optional: Casa.it search-results URLs and single listing URLs (https://www.casa.it/immobili/12345678/). A listing URL returns that one property as a full row. |
| `includeDetails` | boolean | default false | Open each listing page and add price per m², condo fees, last update date, all photos and the agency name; energy class, floor, GPS and agency phone and URL are filled… |
| `maxResults` | integer | default `10`; range 1-40 | Maximum number of listings to return per city or search URL. Keep small for tests. |

## Output

Fields in the output example the Actor's README documents, in its order:

`id`, `url`, `channel`, `title`, `property_type`, `property_type_group`, `category`, `price`, `price_formatted`, `price_min`, `price_max`, `price_period`, `currency`, `mortgage_estimate`, `area_sqm`, `rooms`, `bathrooms`, `parkings`, `floor`, `energy_class`, `availability`, `is_auction`, `depth`, `labels`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.005 per result. 1,000 rows cost about $5.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/casa-it-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
