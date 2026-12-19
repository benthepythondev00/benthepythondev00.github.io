---
name: apify-tiktok-videos
description: "Scrape TikTok profile videos by date range with views, likes, saves, sound and bio. Add comments and transcripts. No login. $1.50 per 1,000 videos. Use when you need TikTok profile videos or single videos with exact dates, views, likes, shares, saves, sound and author bio, optionally with comments and… Runs on Apify as benthepythondev/tiktok-scraper at $0.00005 per Actor start + $0.0015 video + $0.0003 comment."
---

# TikTok Scraper - Profiles, Videos, Comments, No Login

Scrape TikTok profile videos by date range with views, likes, saves, sound and bio. Add comments and transcripts. No login. $1.50 per 1,000 videos.

- Actor: [benthepythondev/tiktok-scraper](https://apify.com/benthepythondev/tiktok-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.15 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.0015 video + $0.0003 comment

## When to use

You need TikTok profile videos or single videos with exact dates, views, likes, shares, saves, sound and author bio, optionally with comments and transcripts, without a login or browser.

Not for: hashtag, keyword or music search, related videos and follower lists; TikTok serves those to signed requests and this Actor reads profiles and single videos only.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/tiktok-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~tiktok-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"profiles": ["nasa"], "maxResults": 5, "includeTranscript": false, "commentsPerVideo": 0, "maxRepliesPerComment": 1}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~tiktok-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/tiktok-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "profiles": [
    "nasa"
  ],
  "maxResults": 5,
  "includeTranscript": false,
  "commentsPerVideo": 0,
  "maxRepliesPerComment": 1
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `profiles` | array | default `nasa`; at most 100 items | Usernames, @handles or profile links (https://www.tiktok.com/@nasa). Each profile's videos and photo posts are read from the newest back, up to the maximum below; every… |
| `maxResults` | integer | default `20`; range 1-100000 | Videos to save for each profile, newest first. Set it high to export a profile's whole history. It does not apply to video links: every link is read. |
| `includeTranscript` | boolean | default false | Puts the text of TikTok's own subtitle track into the column transcript, for every video that has one. A video without a track (music, no speech, or not captioned by… |
| `commentsPerVideo` | integer | default `0`; range 0-100000 | Comments to save for each video, as rows of their own after the video rows: text, author, likes, reply count, time. 0 reads no comments. The number counts comments and… |
| `maxRepliesPerComment` | integer | default `0`; range 0-5000 | Replies to read under each comment that has some; they follow their comment and count towards the comments per video. 0 keeps to top-level comments. |

3 further inputs are on the [Input tab](https://apify.com/benthepythondev/tiktok-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`id`, `webVideoUrl`, `text`, `textLanguage`, `createTime`, `createTimeISO`, `isAd`, `isSlideshow`, `playCount`, `diggCount`, `commentCount`, `shareCount`, `collectCount`, `repostCount`, `authorMeta`, `name`, `nickName`, `profileUrl`, `verified`, `signature`, `bioLink`, `avatar`, `fans`, `following`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.0015 video + $0.0003 comment. 

## Attribution

- Actor: https://apify.com/benthepythondev/tiktok-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
