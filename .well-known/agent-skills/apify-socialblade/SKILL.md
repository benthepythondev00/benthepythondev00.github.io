---
name: apify-socialblade
description: "Scrape SocialBlade stats for YouTube, TikTok, Instagram and Twitch: audience, grade, ranks, profile fields and 15-day history. Export JSON, CSV or Excel. Use when you are vetting or benchmarking YouTube, TikTok, Instagram and Twitch creators and need SocialBlade grade, ranks, audience counts and up to 15 days… Runs on Apify as benthepythondev/socialblade-scraper at $0.00005 per Actor start + $0.003 per result."
---

# SocialBlade Scraper - Creator Stats and History

Scrape SocialBlade stats for YouTube, TikTok, Instagram and Twitch: audience, grade, ranks, profile fields and 15-day history. Export JSON, CSV or Excel.

- Actor: [benthepythondev/socialblade-scraper](https://apify.com/benthepythondev/socialblade-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.35 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.003 per result

## When to use

You are vetting or benchmarking YouTube, TikTok, Instagram and Twitch creators and need SocialBlade grade, ranks, audience counts and up to 15 days of daily history, or the platform ranking list.

Not for: private analytics or a creator's real-time view count; SocialBlade publishes the stats and history this returns.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/socialblade-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~socialblade-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"profileUrls": [{"url": "https://socialblade.com/youtube/handle/mkbhd"}, {"url": "https://socialblade.com/tiktok/user/khaby.lame"}, {"url": "https://socialblade.com/twitch/user/shroud"}], "maxProfiles": 3}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~socialblade-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/socialblade-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "profileUrls": [
    {
      "url": "https://socialblade.com/youtube/handle/mkbhd"
    },
    {
      "url": "https://socialblade.com/tiktok/user/khaby.lame"
    },
    {
      "url": "https://socialblade.com/twitch/user/shroud"
    }
  ],
  "maxProfiles": 3
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `profiles`, `ranking`; default `profiles` | profiles: read the creators you list below. ranking: return SocialBlade's top list for the chosen platform (YouTube lists can be narrowed by category and country), one… |
| `profileUrls` | array | default 4 items; at most 20 items | Creator profile URLs from SocialBlade, YouTube, TikTok, Instagram or Twitch, for example https://www.youtube.com/@mkbhd or… |
| `handles` | array | default `@mkbhd`; at most 20 items | Bare creator handles such as @mkbhd or khaby.lame, read on the platform chosen below. A YouTube channel ID (UC...) also works. Full links are accepted here too. Leave… |
| `platform` | string | one of `youtube`, `tiktok`, `instagram`, `twitch`; default `youtube` | Platform the bare handles belong to. Links carry their own platform and ignore this. |
| `maxProfiles` | integer | default `10`; range 1-100 | Maximum number of profiles processed in one run. In ranking mode: how many creators from the top of the list to return (default 10 here, up to 100). |
| `includeHistory` | string | one of `yes`, `no`; default `yes` | Profiles mode. Leave empty or yes to get the daily history, the 7, 30 and 90 day gains and the spike dates. Set no for the profile numbers alone. |
| `trackHistory` | boolean | default false | Saves each profile's daily history in the key-value store 'socialblade-history' of your account and adds it to the 15 days SocialBlade shows, so a weekly schedule builds… |

3 further inputs are on the [Input tab](https://apify.com/benthepythondev/socialblade-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`platform`, `id`, `username`, `display_name`, `profile_url`, `avatar_url`, `banner_url`, `description`, `website_url`, `country`, `channel_type`, `created_at`, `grade`, `audience_count`, `followers`, `subscribers`, `following`, `views`, `videos`, `media_count`, `likes`, `engagement_rate`, `average_likes`, `average_comments`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.003 per result. 1,000 rows cost about $3.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/socialblade-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
