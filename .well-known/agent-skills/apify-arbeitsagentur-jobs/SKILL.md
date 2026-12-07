---
name: apify-arbeitsagentur-jobs
description: "Scrape Bundesagentur für Arbeit jobs with titles, employers, descriptions, locations, remote status, schedules and contacts. Export German jobs to JSON or CSV. Use when you want German vacancies from Bundesagentur fuer Arbeit with employer, location, remote status, schedule, description and contact details, not a… Runs on Apify as benthepythondev/arbeitsagentur-jobs-scraper at $0.00005 per Actor start + $0.0012 per result."
---

# Arbeitsagentur Jobs Scraper: Stellenangebote & Jobbörse

Scrape Bundesagentur für Arbeit jobs with titles, employers, descriptions, locations, remote status, schedules and contacts. Export German jobs to JSON or CSV.

- Actor: [benthepythondev/arbeitsagentur-jobs-scraper](https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.45 of version 1.0, 2026-12-07
- Price: $0.00005 per Actor start + $0.0012 per result

## When to use

You want German vacancies from Bundesagentur fuer Arbeit with employer, location, remote status, schedule, description and contact details, not a translated sample of them.

Not for: non-German boards, or the aggregator view across countries (apify-remote-jobs).

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/arbeitsagentur-jobs-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~arbeitsagentur-jobs-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"keywords": ["Softwareentwickler"], "locations": ["Berlin"], "radiusKm": 50, "offerType": "1", "workSchedules": [], "postedWithinDays": 14, "includeTemporaryAgencies": false, "includeDetails": true, "maxResultsPerSearch": 3, "maxPagesPerSearch": 3}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~arbeitsagentur-jobs-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/arbeitsagentur-jobs-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "keywords": [
    "Softwareentwickler"
  ],
  "locations": [
    "Berlin"
  ],
  "radiusKm": 50,
  "offerType": "1",
  "workSchedules": [],
  "postedWithinDays": 14,
  "includeTemporaryAgencies": false,
  "includeDetails": true,
  "maxResultsPerSearch": 3,
  "maxPagesPerSearch": 3
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `keywords` | array | default `Softwareentwickler`; at most 20 items | German or English roles, skills, occupations or employer terms to search. |
| `locations` | array | default `Berlin`; at most 20 items | Cities, regions or postcodes to search in Germany. |
| `radiusKm` | integer | default `50`; range 0-200 | Maximum distance around each requested location. |
| `offerType` | string | one of `1`, `2`, `4`, `34`; default `1` | Type of vacancy to request from the federal jobs API. |
| `workSchedules` | array | at most 5 items | Optional working-time filters from the source API. |
| `postedWithinDays` | integer | default `14`; range 0-100 | Only request jobs published within this many days; use 0 for any age. |
| `includeTemporaryAgencies` | boolean | default false | Include vacancies posted by temporary-work agencies in source results. |
| `includeDetails` | boolean | default true | Enrich each result with the full description, all locations, working time, remote status and public contacts. |

6 further inputs are on the [Input tab](https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`reference`, `title`, `occupation`, `employer`, `city`, `region`, `home_office_possible`, `home_office_type`, `full_time`, `published_at`, `entry_date`, `url`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.0012 per result. 1,000 rows cost about $1.20005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
