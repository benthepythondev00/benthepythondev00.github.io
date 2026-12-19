---
name: apify-snapchat-stories
description: "Snapchat API alternative: scrape active public Snapchat stories and highlights with media URLs, previews, timestamps and creator profiles. No login, fast HTTP. Use when you need the public Snapchat stories and saved highlights of creators as rows: media link, preview, type, timestamp, location and creator profile… Runs on Apify as benthepythondev/snapchat-stories-scraper at $0.00005 per Actor start + $0.002 per result."
---

# Snapchat Stories Scraper - Active Stories and Highlights

Snapchat API alternative: scrape active public Snapchat stories and highlights with media URLs, previews, timestamps and creator profiles. No login, fast HTTP.

- Actor: [benthepythondev/snapchat-stories-scraper](https://apify.com/benthepythondev/snapchat-stories-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.16 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.002 per result

## When to use

You need the public Snapchat stories and saved highlights of creators as rows: media link, preview, type, timestamp, location and creator profile, with active stories kept separate from curated highlights.

Not for: friends-only Snaps, private accounts, messages or a complete historical archive; it reads only what anonymous public profile pages expose.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/snapchat-stories-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~snapchat-stories-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"usernames": ["nasa", "jeremy-lynch"], "includeActiveStory": true, "includeCuratedHighlights": true, "maxProfiles": 5, "maxSnapsPerProfile": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~snapchat-stories-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/snapchat-stories-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "usernames": [
    "nasa",
    "jeremy-lynch"
  ],
  "includeActiveStory": true,
  "includeCuratedHighlights": true,
  "maxProfiles": 5,
  "maxSnapsPerProfile": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `usernames` | array | default `nasa`; at most 50 items | Public Snapchat usernames, @handles, or full snapchat.com profile URLs. |
| `includeActiveStory` | boolean | default true | Return currently active public story snaps when the profile exposes them. |
| `includeCuratedHighlights` | boolean | default true | Return durable curated public profile highlight snaps. |
| `maxProfiles` | integer | default `10`; range 1-100 | Maximum number of supplied profiles processed in one run. |
| `maxSnapsPerProfile` | integer | default `15`; range 1-100 | Maximum active-story and curated-highlight snap rows saved for each profile. |

## Output

Fields in the output example the Actor's README documents, in its order:

`record_id`, `source_type`, `story_id`, `highlight_id`, `story_type`, `story_title`, `story_subtitle`, `story_emoji`, `story_thumbnail_url`, `story_share_id`, `story_canonical_suffix`, `story_tap_id`, `snap_id`, `snap_index`, `media_type`, `media_url`, `preview_url`, `overlay_url`, `attachment_url`, `transcript_url`, `snap_title`, `snap_subtitles`, `is_sponsored`, `has_attachment`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.002 per result. 1,000 rows cost about $2.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/snapchat-stories-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
