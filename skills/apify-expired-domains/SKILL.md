---
name: apify-expired-domains
description: "Scrape ExpiredDomains.net listings with domain, backlinks, domain pop, archive age, drops, related domains and TLD status. Use when you are sourcing expired or deleted domains from ExpiredDomains.net and need backlinks, domain pop, Archive.org age, drop date, WHOIS status and TLD… Runs on Apify as benthepythondev/expired-domains-scraper at $0.00005 per Actor start + $0.0025 per result."
---

# Expired Domains Scraper - SEO Domain Data

Scrape ExpiredDomains.net listings with domain, backlinks, domain pop, archive age, drops, related domains and TLD status.

- Actor: [benthepythondev/expired-domains-scraper](https://apify.com/benthepythondev/expired-domains-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.25 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.0025 per result

## When to use

You are sourcing expired or deleted domains from ExpiredDomains.net and need backlinks, domain pop, Archive.org age, drop date, WHOIS status and TLD flags, filtered by TLD, backlinks, age or name length before saving.

Not for: live domain registration, appraisal or purchase flows; it reads the public listing tables and can open a domain's ExpiredDomains search page.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/expired-domains-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~expired-domains-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"urls": ["https://www.expireddomains.net/deleted-com-domains/"], "maxResults": 5, "tlds": ["com"], "maxLength": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~expired-domains-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/expired-domains-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "urls": [
    "https://www.expireddomains.net/deleted-com-domains/"
  ],
  "maxResults": 5,
  "tlds": [
    "com"
  ],
  "maxLength": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `urls` | array | default `https://www.expireddomains.net/deleted-domains/`; at most 20 items | ExpiredDomains.net listing URLs to scrape, such as deleted domains (/deleted-domains/), deleted .com domains (/deleted-com-domains/), expired domains or filtered search… |
| `maxResults` | integer | default `50`; range 1-500 | Maximum number of domains to return per listing URL. Without filters the Actor reads the first page (25 domains); with filters it reads further pages until this many… |
| `tlds` | array | default `com`; at most 20 items | Keep only these endings, e.g. com, net, org, io (with or without the dot). Empty keeps every TLD. Tip: /deleted-com-domains/ lists .com only. |
| `maxLength` | integer | default `15`; range 1-63 | Keep only domains whose name (without the TLD) has at most this many characters. |

5 further inputs are on the [Input tab](https://apify.com/benthepythondev/expired-domains-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`domain`, `domain_tld`, `backlinks`, `domain_pop`, `archive_birth_year`, `archive_crawl_results`, `dmoz`, `registered_tlds`, `related_domains`, `dropped`, `whois_status`, `tld_status`, `source_url`, `domain_search_url`, `source`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.0025 per result. 1,000 rows cost about $2.50005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/expired-domains-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
