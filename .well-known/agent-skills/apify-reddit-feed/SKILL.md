---
name: apify-reddit-feed
description: "Keep a subreddit feed after Reddit ends RSS on Nov 13, 2026. Scheduled runs return only new posts as RSS, JSON or CSV. $0.003 per post, no login. Use when you need a subreddit feed that survives the Reddit RSS shutdown: posts with full comment threads, and a scheduled mode that returns only posts it has… Runs on Apify as benthepythondev/reddit-scraper at $0.003 per result + $0.005 per Actor start."
---

# Reddit Scraper: Posts & Full Comment Threads, Excel Rows, MCP

Keep a subreddit feed after Reddit ends RSS on Nov 13, 2026. Scheduled runs return only new posts as RSS, JSON or CSV. $0.003 per post, no login.

- Actor: [benthepythondev/reddit-scraper](https://apify.com/benthepythondev/reddit-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.6.118 of version 1.6, 2026-12-19
- Price: $0.003 per result + $0.005 per Actor start

## When to use

You need a subreddit feed that survives the Reddit RSS shutdown: posts with full comment threads, and a scheduled mode that returns only posts it has not seen before.

Not for: backfilling years of history before the Actor's archive window (reddit-archive-scraper reads dated archive pages instead).

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/reddit-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~reddit-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "subreddit", "subreddit": "AskReddit", "sort": "hot", "maxPosts": 10, "includeComments": false}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~reddit-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/reddit-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "subreddit",
  "subreddit": "AskReddit",
  "sort": "hot",
  "maxPosts": 10,
  "includeComments": false
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `subreddit`, `post`, `user`, `search`; default `subreddit` | What to scrape from Reddit |
| `subreddit` | string | default `AskReddit` | Subreddit to scrape (e.g., 'python' or 'r/python'). A subreddit link or an old RSS feed link such as https://www.reddit.com/r/python/.rss also works. Required for… |
| `sort` | string | one of `hot`, `new`, `top`, `rising`, `controversial`, `relevance`; default `hot` | How posts are ordered: hot, new, top, rising, controversial, or relevance (search only). Example: top. |
| `timeFilter` | string | one of `hour`, `day`, `week`, `month`, `year`, `all`; default `all` | Time range for top/controversial sort |
| `maxPosts` | integer | default `10`; range 0-10000 | Maximum number of posts to scrape (0 = unlimited) |
| `strictMatch` | boolean | default false | Search mode only. Reddit's search also returns posts that only relate to your words (in New order, 15 of the 30 newest results for "home assistant" lacked one of the… |
| `deepScrape` | boolean | default false | Reddit ends a subreddit list after about 950 posts and a search after about 240. When on, the Actor also reads the other orders and time ranges of the same subreddit or… |
| `onlyNew` | boolean | default false | Watch a subreddit, search or user: every run returns only the posts earlier runs of the watch have not returned, oldest first, so a schedule gives you a feed of new… |

14 further inputs are on the [Input tab](https://apify.com/benthepythondev/reddit-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`markdown`, `html`, `text`, `score`, `upvote_ratio`, `num_comments`, `permalink`, `url`, `link_flair_text`, `created_utc`, `word_count`, `token_count`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.003 per result + $0.005 per Actor start. 1,000 rows cost about $3.005 plus one $0.005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/reddit-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
