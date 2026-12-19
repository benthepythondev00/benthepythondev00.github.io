---
name: apify-facebook-profiles
description: "Scrape public Facebook profiles & Pages with no login: exact followers, bio, verified badge, work, education, email, phone, links & latest post. JSON, CSV, MCP. Use when you need what a logged-out visitor sees on public Facebook profiles and Pages: exact follower count, bio, verified badge, work, education, city… Runs on Apify as benthepythondev/facebook-profile-scraper at $0.00005 per Actor start + $0.004 per result."
---

# Facebook Profile Scraper - Public Profiles & Pages, No Login

Scrape public Facebook profiles & Pages with no login: exact followers, bio, verified badge, work, education, email, phone, links & latest post. JSON, CSV, MCP.

- Actor: [benthepythondev/facebook-profile-scraper](https://apify.com/benthepythondev/facebook-profile-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.12 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.004 per result

## When to use

You need what a logged-out visitor sees on public Facebook profiles and Pages: exact follower count, bio, verified badge, work, education, city, links, published email, phone, address and latest post date.

Not for: private profiles, friends-only content, follower lists or posts; this reads the public profile card only.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/facebook-profile-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~facebook-profile-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"profiles": ["https://www.facebook.com/zuck", "https://www.facebook.com/NASA"]}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~facebook-profile-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/facebook-profile-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "profiles": [
    "https://www.facebook.com/zuck",
    "https://www.facebook.com/NASA"
  ]
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `profiles` | array | default `https://www.facebook.com/zuck`, `https://www.facebook.com/NASA`; at most 50 items | Profiles to read, one row each: links (https://www.facebook.com/zuck, https://www.facebook.com/profile.php?id=4, https://www.facebook.com/people/Name/100063663337621/)… |

1 further inputs are on the [Input tab](https://apify.com/benthepythondev/facebook-profile-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`profileId`, `pageId`, `url`, `sourceUrl`, `username`, `name`, `profileType`, `accountType`, `category`, `verified`, `bio`, `followers`, `following`, `talkingAbout`, `wereHere`, `work`, `education`, `currentCity`, `hometown`, `joined`, `email`, `phone`, `address`, `externalLinks`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.004 per result. 1,000 rows cost about $4.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/facebook-profile-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
