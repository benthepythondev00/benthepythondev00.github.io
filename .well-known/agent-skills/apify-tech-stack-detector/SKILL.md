---
name: apify-tech-stack-detector
description: "Find a website's email provider and connected SaaS tools from DNS, plus its CMS, frameworks, analytics, payments and CDN. Bulk URLs, JSON, CSV and API. Use when you are qualifying a list of domains and need the email provider and SaaS tools read from DNS, plus CMS, frameworks, analytics, payments and CDN from… Runs on Apify as benthepythondev/tech-stack-detector at $0.002875 per result + $0.00005 per Actor start."
---

# Tech Stack Detector - Wappalyzer & BuiltWith Alternative

Find a website's email provider and connected SaaS tools from DNS, plus its CMS, frameworks, analytics, payments and CDN. Bulk URLs, JSON, CSV and API.

- Actor: [benthepythondev/tech-stack-detector](https://apify.com/benthepythondev/tech-stack-detector?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.44 of version 1.0, 2026-12-19
- Price: $0.002875 per result + $0.00005 per Actor start

## When to use

You are qualifying a list of domains and need the email provider and SaaS tools read from DNS, plus CMS, frameworks, analytics, payments and CDN from the pages.

Not for: proving what a site loads at runtime in a logged-in session; the DNS and page markers are the evidence.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/tech-stack-detector --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~tech-stack-detector/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"urls": ["https://stripe.com"], "maxUrls": 1}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~tech-stack-detector/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/tech-stack-detector"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "urls": [
    "https://stripe.com"
  ],
  "maxUrls": 1
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `urls` | array | default `https://stripe.com`; at most 10000 items | List of website URLs to analyze. Can include or omit https:// |
| `maxUrls` | integer | default `0`; range 0-10000 | Maximum number of URLs to analyze (0 = unlimited) |
| `includeDns` | boolean | default true | Also read each domain's MX and TXT records (SPF and domain verification tokens) to find the email provider (Google Workspace, Microsoft 365, Zoho...), email senders… |

## Output

Fields in the output example the Actor's README documents, in its order:

`Email`, `confidence`, `detectedBy`, `header`, `cookie`, `html`, `script`, `meta`, `dns`, `analysis_time_ms`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.002875 per result + $0.00005 per Actor start. 1,000 rows cost about $2.87505 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/tech-stack-detector?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
