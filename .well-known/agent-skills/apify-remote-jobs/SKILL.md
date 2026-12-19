---
name: apify-remote-jobs
description: "Remote jobs API alternative: aggregate remote listings across 7 boards with verified worldwide vs US-only eligibility proof and new-job monitoring. JSON & CSV. Use when you need remote job rows you can actually apply to: each row is labelled worldwide, region-restricted or unclear, and the employer's own sentence is… Runs on Apify as benthepythondev/remote-jobs-aggregator at $0.0045 per result + $0.005 per Actor start + $0.003 salary extracted."
---

# Remote Jobs Scraper: Worldwide vs US-only Filter, 7 Boards

Remote jobs API alternative: aggregate remote listings across 7 boards with verified worldwide vs US-only eligibility proof and new-job monitoring. JSON & CSV.

- Actor: [benthepythondev/remote-jobs-aggregator](https://apify.com/benthepythondev/remote-jobs-aggregator?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.95 of version 1.0, 2026-12-19
- Price: $0.0045 per result + $0.005 per Actor start + $0.003 salary extracted

## When to use

You need remote job rows you can actually apply to: each row is labelled worldwide, region-restricted or unclear, and the employer's own sentence is kept as evidence. Set eligibleFrom to the countries you can work from and restricted jobs fall away.

Not for: on-site jobs, or exhaustive coverage of one national job board (arbeitsagentur-jobs-scraper for Germany, apec-jobs-scraper for French executive roles).

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/remote-jobs-aggregator --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~remote-jobs-aggregator/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"searchKeywords": "python", "platforms": ["arbeitnow", "jobicy", "himalayas", "remoteok", "remotive", "workingnomads"], "maxJobsPerPlatform": 3, "maxTotalJobs": 18, "debugMode": false}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~remote-jobs-aggregator/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/remote-jobs-aggregator"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "searchKeywords": "python",
  "platforms": [
    "arbeitnow",
    "jobicy",
    "himalayas",
    "remoteok",
    "remotive",
    "workingnomads"
  ],
  "maxJobsPerPlatform": 3,
  "maxTotalJobs": 18,
  "debugMode": false
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `searchQueries` | array | default `python developer`; at most 50 items | One or more searches, e.g. 'python developer', 'react', 'marketing'. A job is kept when it matches any of them; inside one search all terms must appear somewhere in the… |
| `searchKeywords` | string |  | One search, e.g. 'python developer'. Kept so saved inputs keep working; it is searched together with Searches. Use Searches for new inputs. |
| `platforms` | array | default 7 items; at most 7 items | Choose the keyless sources to combine. |
| `maxJobsPerPlatform` | integer | default `25`; range 1-500; jobs | Maximum records collected from each selected source before cross-board deduplication. Up to 500; RemoteOK, Remotive, Working Nomads and We Work Remotely publish fewer… |
| `maxTotalJobs` | integer | default `20`; range 0-2000; jobs | Maximum dataset rows across all boards (up to 2,000). Use 0 for no total limit. |
| `excludeKeywords` | array | at most 50 items | Drop jobs containing any of these terms in the title, company, location, description, or tags. |
| `companyKeywords` | array | at most 50 items | Keep jobs whose company contains at least one supplied term. |
| `locationKeywords` | array | at most 50 items | Keep jobs whose location contains at least one term, such as Europe, Germany, or Worldwide. |

15 further inputs are on the [Input tab](https://apify.com/benthepythondev/remote-jobs-aggregator?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`sources`, `job_id`, `scraped_at`, `is_new`, `monitor_id`, `first_seen_at`, `remote_scope`, `eligible_locations`, `eligibility_evidence`, `work_arrangement`, `visa_sponsorship`, `visa_sponsorship_evidence`, `salary_usd_yearly_min`, `salary_usd_yearly_max`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.0045 per result + $0.005 per Actor start + $0.003 salary extracted. 1,000 rows cost about $4.505 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/remote-jobs-aggregator?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
