---
name: apify-instagram-highlights
description: "Scrape Instagram story highlights from public profiles: titles, covers and every story with image and video URLs, link stickers and mentions. No login. Use when you need the story highlights of public Instagram profiles: titles, covers, dates and every story inside with image, video, link stickers and… Runs on Apify as benthepythondev/instagram-highlights-scraper at $0.00005 per Actor start + $0.005 per result."
---

# Instagram Highlights Scraper - Stories & Media, No Login

Scrape Instagram story highlights from public profiles: titles, covers and every story with image and video URLs, link stickers and mentions. No login.

- Actor: [benthepythondev/instagram-highlights-scraper](https://apify.com/benthepythondev/instagram-highlights-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.11 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.005 per result

## When to use

You need the story highlights of public Instagram profiles: titles, covers, dates and every story inside with image, video, link stickers and mentions, without a login. Pass highlightUrls to read a specific highlight beyond the first ten shown on a profile.

Not for: private accounts, unsaved active stories, or a profile's posts and followers.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/instagram-highlights-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~instagram-highlights-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"usernames": ["nasa"], "maxHighlightsPerUser": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~instagram-highlights-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/instagram-highlights-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "usernames": [
    "nasa"
  ],
  "maxHighlightsPerUser": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `usernames` | array | default `nasa`; at most 50 items | Instagram accounts whose story highlights are read: plain names (nasa), @names or profile links. Each highlight Instagram lists for a logged-out visitor becomes one row… |
| `maxHighlightsPerUser` | integer | default `0`; range 0-10 | Reads at most this many highlights per username, in the order Instagram shows them on the profile. 0 reads every highlight Instagram lists for a visitor (10 at most)… |

1 further inputs are on the [Input tab](https://apify.com/benthepythondev/instagram-highlights-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`highlightId`, `highlightUrl`, `title`, `coverUrl`, `position`, `createdAt`, `latestStoryAt`, `isPinned`, `mediaCount`, `reportedCount`, `videoCount`, `imageCount`, `links`, `mentions`, `mediaLinksExpireAt`, `id`, `mediaType`, `imageUrl`, `videoUrl`, `timestamp`, `takenAt`, `durationSeconds`, `hasAudio`, `width`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.005 per result. 1,000 rows cost about $5.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/instagram-highlights-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
