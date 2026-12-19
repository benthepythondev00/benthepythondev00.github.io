---
name: apify-threads-user-posts
description: "Export every public post of any Threads account: text, date, likes, replies, reposts, media and links. Replies and reposts tabs too. No login needed. Use when you need every public post, reply or repost of a Threads account back to its first, with text, dates, likes, replies, reposts, media and links; set… Runs on Apify as benthepythondev/threads-user-posts-scraper at $0.00005 per Actor start + $0.003 per result."
---

# Threads User Posts Scraper - Full Post History

Export every public post of any Threads account: text, date, likes, replies, reposts, media and links. Replies and reposts tabs too. No login needed.

- Actor: [benthepythondev/threads-user-posts-scraper](https://apify.com/benthepythondev/threads-user-posts-scraper?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.18 of version 1.0, 2026-12-19
- Price: $0.00005 per Actor start + $0.003 per result

## When to use

You need every public post, reply or repost of a Threads account back to its first, with text, dates, likes, replies, reposts, media and links; set postedAfter and postedBefore for a date window.

Not for: private accounts, DMs or search across Threads; it reads the posts, replies and reposts tabs of the accounts you name.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/threads-user-posts-scraper --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~threads-user-posts-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"mode": "posts", "usernames": ["natgeo"], "maxResults": 5}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~threads-user-posts-scraper/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/threads-user-posts-scraper"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "mode": "posts",
  "usernames": [
    "natgeo"
  ],
  "maxResults": 5
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `mode` | string | one of `posts`, `replies`, `reposts`; default `posts` | Each tab is read newest first, back to the account's first post. |
| `usernames` | array | default `natgeo`; at most 500 items | Usernames, @handles or profile links, for example zuck, @natgeo or https://www.threads.com/@nasa. |
| `maxResults` | integer | default `20`; range 1-100000 | Rows to save for each account. The newest come first; raise it to go further back. |

2 further inputs are on the [Input tab](https://apify.com/benthepythondev/threads-user-posts-scraper?utm_source=agent-skill&utm_medium=skill-md#input).

## Output

Fields in the output example the Actor's README documents, in its order:

`id`, `code`, `url`, `text`, `posted_at`, `is_pinned`, `is_edited`, `is_reply`, `reply_to_author`, `likes`, `replies`, `reposts`, `quotes`, `shares`, `username`, `full_name`, `author_id`, `is_verified`, `attachment_text`, `link_title`, `quoted_post_url`, `reply_to_url`, `reply_to_text`, `reposted_by`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.003 per result. 1,000 rows cost about $3.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/threads-user-posts-scraper?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
