---
name: apify-x-profiles
description: "Scrape X/Twitter profiles without login: bio, followers, following, posts count, verification and latest posts with likes and views. Export JSON/CSV. Use when you need X (Twitter) profiles without an account or API key: bio, followers, verification, join date, pictures and the latest posts a logged-out… Runs on Apify as benthepythondev/x-profile-scraper at $0.0004 per result + $0.00005 per Actor start."
---

# X (Twitter) Profile Scraper - No Login, With Latest Posts

Scrape X/Twitter profiles without login: bio, followers, following, posts count, verification and latest posts with likes and views. Export JSON/CSV.

- Actor: [benthepythondev/x-profile-scraper](https://apify.com/benthepythondev/x-profile-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.12 of version 1.0, 2026-12-19
- Price: $0.0004 per result + $0.00005 per Actor start

## When to use

You need X (Twitter) profiles without an account or API key: bio, followers, verification, join date, pictures and the latest posts a logged-out visitor sees with likes, reposts, replies and views.

Not for: full post history, follower lists, search or replies to a post; this reads the profile record and the posts shown on the profile page.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/x-profile-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~x-profile-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"handles": ["NASA", "https://x.com/elonmusk"], "includeLatestPosts": true, "maxItems": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~x-profile-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/x-profile-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "handles": [
    "NASA",
    "https://x.com/elonmusk"
  ],
  "includeLatestPosts": true,
  "maxItems": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `handles` | array | default `NASA`, `https://x.com/elonmusk`; at most 100 items | X handles (NASA or @NASA) or profile links (https://x.com/NASA, twitter.com links work too). One row per profile. Up to 100 per run. |
| `includeLatestPosts` | boolean | default true | Adds the posts X shows a logged-out visitor on the profile (usually 5 to 11, newest first) with full counts and media. No extra charge. |
| `maxItems` | integer | default `100`; range 1-100 | Stops after this many profiles (1 to 100 per run). Only saved profiles are charged. |

## Output

Fields in the output example the Actor's README documents, in its order:

`id`, `userName`, `name`, `url`, `description`, `location`, `website`, `createdAt`, `birthdate`, `followers`, `following`, `statusesCount`, `subscribersCount`, `highlightedPostsCount`, `isBlueVerified`, `verifiedType`, `affiliation`, `isProtected`, `profilePicture`, `coverPicture`, `text`, `likeCount`, `retweetCount`, `replyCount`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.0004 per result + $0.00005 per Actor start. 1,000 rows cost about $0.40005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/x-profile-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
