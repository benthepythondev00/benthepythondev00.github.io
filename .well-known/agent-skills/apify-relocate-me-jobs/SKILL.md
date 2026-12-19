---
name: apify-relocate-me-jobs
description: "Scrape Relocate.me international tech jobs with title, company, country, city, relocation support signals, description and URL. Use when you want Relocate.me tech jobs that mention relocation support or visa sponsorship, with title, company, country, city, description and listing link… Runs on Apify as benthepythondev/relocate-me-jobs-scraper at $0.00005 per Actor start + $0.003 per result."
---

# Relocate.me Jobs Scraper - Visa Tech Jobs

Scrape Relocate.me international tech jobs with title, company, country, city, relocation support signals, description and URL.

- Actor: [benthepythondev/relocate-me-jobs-scraper](https://apify.com/benthepythondev/relocate-me-jobs-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.18 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.003 per result

## When to use

You want Relocate.me tech jobs that mention relocation support or visa sponsorship, with title, company, country, city, description and listing link, searched by keyword or a Relocate.me URL.

Not for: general job boards or remote-only listings; Relocate.me carries a smaller set focused on international roles.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/relocate-me-jobs-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~relocate-me-jobs-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"searchUrls": ["https://relocate.me/search?query=python"], "keyword": "python", "maxResults": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~relocate-me-jobs-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/relocate-me-jobs-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "searchUrls": [
    "https://relocate.me/search?query=python"
  ],
  "keyword": "python",
  "maxResults": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `searchUrls` | array | default `https://relocate.me/search?query=python`; at most 20 items | Paste Relocate.me search or international-jobs URLs. If empty, the actor builds a keyword search. |
| `keyword` | string | default `python` | Keyword used when Search URLs is empty. |
| `maxResults` | integer | default `40`; range 1-1000 | Maximum number of jobs to return per URL. |

## Output

Fields in the output example the Actor's README documents, in its order:

`job_id`, `title`, `company`, `country`, `city`, `location`, `description`, `url`, `source`, `search`, `is_partner_ad`, `remote_scope`, `eligible_locations`, `eligibility_evidence`, `is_hybrid`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.003 per result. 1,000 rows cost about $3.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/relocate-me-jobs-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
