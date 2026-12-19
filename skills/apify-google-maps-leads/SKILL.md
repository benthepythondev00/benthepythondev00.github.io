---
name: apify-google-maps-leads
description: "Build local lead lists from Google Maps: name, phone, website, address and rating for any niche in any city. Emails from websites included. CSV or JSON. Use when you are building a local lead list for a niche in a city and need name, phone, website, address, rating and the emails published on each business's… Runs on Apify as benthepythondev/google-maps-business-scraper at $0.005 per Actor start + $0.004 per result."
---

# Google Maps Scraper - Business Leads by City: Phone & Website

Build local lead lists from Google Maps: name, phone, website, address and rating for any niche in any city. Emails from websites included. CSV or JSON.

- Actor: [benthepythondev/google-maps-business-scraper](https://apify.com/benthepythondev/google-maps-business-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.57 of version 1.0, 2026-12-19
- Price: $0.005 per Actor start + $0.004 per result

## When to use

You are building a local lead list for a niche in a city and need name, phone, website, address, rating and the emails published on each business's own site.

Not for: private owner data, or emails the business does not publish on its own site.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/google-maps-business-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~google-maps-business-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "search", "query": "coffee shops", "location": "Berlin, Germany", "maxResults": 3, "includePhotos": false, "includeReviews": false, "includeLeadScore": true}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~google-maps-business-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/google-maps-business-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "search",
  "query": "coffee shops",
  "location": "Berlin, Germany",
  "maxResults": 3,
  "includePhotos": false,
  "includeReviews": false,
  "includeLeadScore": true
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `query` | string | default `restaurants` | What to search for on Google Maps, as you would type it there: a kind of business ("dentist", "coffee shop"), a brand or a business name. Searched in the location below. |
| `location` | string | default `San Francisco, CA` | City, district, state or country to search in, for example "San Francisco, CA", "Mitte, Berlin" or "Texas". With a location the Actor can read past Google's list of… |
| `maxResults` | integer | default `10`; range 1-20000 | Places to save for each search (each query in each location), up to 20,000. One Google list holds about 120 to 240 places; for more the Actor searches the map of the… |
| `geoSplit` | boolean | default true | On: when a search asks for more places than Google's one list holds (about 120 to 240), the location's area is cut into a grid of map tiles, each tile is searched… |
| `mode` | string | one of `search`, `direct_urls`; default `search` | "search" runs the queries and reads the links. "direct_urls" reads only the links and ignores the query fields. |
| `websiteFilter` | string | one of `any`, `has_website`, `no_website`; default `any` | "has_website" saves only places with a website, "no_website" only places without one (prospects for web design and local marketing). Filtered places are not charged. |
| `skipClosedPlaces` | boolean | default false | Leave out places Google marks as permanently closed. `skipClosed` is read as well. |
| `requireWebsite` | boolean | default false | Save only places that list a website, the same as websiteFilter "has_website". Filtered places are not charged. |

17 further inputs are on the [Input tab](https://apify.com/benthepythondev/google-maps-business-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`name`, `rating`, `review_count`, `address`, `phone`, `website`, `categories`, `has_hours`, `plus_code`, `url`, `lead_score`, `place_id`, `cid`, `feature_id`, `kgmid`, `category`, `description`, `price`, `latitude`, `longitude`, `neighborhood`, `street`, `city`, `state`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.005 per Actor start + $0.004 per result. 1,000 rows cost about $4.005 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/google-maps-business-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
