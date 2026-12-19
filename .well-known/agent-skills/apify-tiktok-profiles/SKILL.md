---
name: apify-tiktok-profiles
description: "Export public TikTok profiles to CSV or JSON: exact followers, likes, bios, business category and the latest videos with play counts. No login needed. Use when you export public TikTok profiles with exact follower and like counts, bios, business category and the latest videos with play counts, without a… Runs on Apify as benthepythondev/tiktok-profile-scraper at $0.003 per result + $0.005 per Actor start."
---

# TikTok Profile Scraper - Followers, Likes & Bios

Export public TikTok profiles to CSV or JSON: exact followers, likes, bios, business category and the latest videos with play counts. No login needed.

- Actor: [benthepythondev/tiktok-profile-scraper](https://apify.com/benthepythondev/tiktok-profile-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.30 of version 1.0, 2026-12-19
- Price: $0.003 per result + $0.005 per Actor start

## When to use

You export public TikTok profiles with exact follower and like counts, bios, business category and the latest videos with play counts, without a login.

Not for: private accounts, direct messages, or video downloads (instagram-video-downloader covers Instagram video only).

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/tiktok-profile-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~tiktok-profile-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"profiles": ["nasa"], "maxProfiles": 1}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~tiktok-profile-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/tiktok-profile-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "profiles": [
    "nasa"
  ],
  "maxProfiles": 1
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `preset` | string | one of `none`, `weekly_creator_snapshot`; default `none` | Optional bounded preset for repeat snapshots of the same profiles. Weekly creator snapshot fills unset fields (1000ms delay, recent videos with per-video stats for at… |
| `profiles` | array | default `nasa`; at most 50 items | One to 10,000 usernames, @handles or canonical HTTPS profile URLs. Duplicate handles are looked up once. Video URLs and shortened share links are not accepted. |
| `maxProfiles` | integer | default `3`; range 0-10000 | Maximum unique profiles to look up after duplicate removal. Zero processes the supplied list, up to 10,000 entries. |
| `delayBetweenRequests` | integer | default `500`; range 0-10000 | Delay in milliseconds between requests to avoid rate limiting. Recommended: 500-1000ms |
| `includeRecentVideos` | boolean | default true | Add the videos TikTok lists for the profile (pinned ones and the latest ten, with play counts, posting times and links), their average and median plays, the posting rate… |
| `includeVideoStats` | boolean | default false | Read the latest videos from TikTok's creator list instead of the embed list: each video then also has likes, comments, shares, music title and its engagement rate… |
| `maxVideosPerProfile` | integer | default `10`; range 1-50 | How many of the latest videos get likes, comments and shares when the option above is on. 1 to 50. |

## Output

Fields in the output example the Actor's README documents, in its order:

`username`, `user_id`, `nickname`, `followers`, `following`, `likes`, `video_count`, `bio`, `bio_link`, `avatar_url`, `verified`, `private_account`, `business_account`, `business_category`, `tiktok_shop_seller`, `recent_videos`, `id`, `url`, `description`, `plays`, `posted_at`, `pinned`, `cover_url`, `video_url`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.003 per result + $0.005 per Actor start. 1,000 rows cost about $3.005 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/tiktok-profile-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
