# douyin-ops: free Douyin video downloader ops CLI

`douyin-ops` is a free, MIT-licensed Python command line tool and local JSON API that turns Douyin post exports and the 5-column schema shipped in the Douyin Video & Downloader Ops Pack into clean, duplicate-free records and a curl download manifest. It reads Apify `douyin-video-scraper` dataset JSON, flat CSV or JSON, maps common column names and nested actor fields onto one record shape, drops repeated post ids, flags bad URLs, timestamps, durations, counts, types and currency codes instead of crashing, writes a Google Sheets-ready CSV plus JSON handoff, emits only new or changed posts per monitor id and plans downloads.

It is the free open-source starter for the [Douyin Video & Downloader Ops Pack](https://benthepythondev.gumroad.com/l/uandnc?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($59 one-time). The paid pack adds the importable 3-node n8n workflow, the 400-row sample dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart playbook. This CLI works on its own with no account, no API key and no network call.

- Public starter repo: https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack
- Mirror in the site repository: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/douyin-video-downloader-ops-pack
- Related Apify actor: https://apify.com/benthepythondev/douyin-video-scraper
- License: MIT
- Python: 3.11 or newer, standard library only

## Quickstart

```bash
git clone https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack.git
cd oss-douyin-video-downloader-ops-pack
python3 douyin_ops.py normalize examples/sample_posts.json --out out
```

The run prints a one-line JSON summary and writes five files to `out/`:

```json
{"accepted": 12, "duplicates": 1, "out": "out", "rows_read": 13, "warnings_count": 10}
```

Check the data quality without writing files:

```bash
python3 douyin_ops.py audit examples/sample_posts.json
```

Emit only new or changed posts:

```bash
python3 douyin_ops.py monitor examples/sample_posts.json --state state/douyin.json --out monitor-out --monitor-id douyin-video-ops
```

Write a download manifest and curl script (nothing is downloaded by the CLI itself):

```bash
python3 douyin_ops.py plan examples/sample_posts.json --out plan-out --kind video
python3 douyin_ops.py plan examples/sample_posts.json --out plan-out --kind all
```

Serve the normalized rows over a read-only local API:

```bash
python3 douyin_ops.py serve examples/sample_posts.json --port 8765
curl -s "http://127.0.0.1:8765/posts?type=video&min_likes=1000"
```

Model the pack payback assumptions:

```bash
python3 douyin_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `normalize INPUT --out DIR` | Write `posts.jsonl`, `posts_handoff.json`, `sheets.csv`, `duplicates.csv` and `report.json`. Add `--strict` to exit 1 when there are duplicates or warnings. |
| `audit INPUT` | Print the same report as JSON and write nothing. Supports `--strict`. |
| `monitor INPUT --state FILE --out DIR` | Compare rows against the JSON state file and write `new_posts.jsonl`, `new_posts.json`, `new_posts.csv`, `duplicates.csv` and `report.json` with only new or changed posts. Add `--dry-run` to leave the state file untouched, or `--now ISO8601` to fix the run timestamp. |
| `plan INPUT --out DIR --kind KIND` | Write `download_plan.json`, `download_plan.csv` and `download.sh`. `KIND` is `video` (default), `audio`, `cover`, `images` or `all`. Only status `ok` posts with a valid media URL are included. |
| `serve INPUT --port 8765` | Serve GET `/health`, `/schema`, `/summary`, `/posts` (filters `q`, `type`, `status`, `quality`, `author`, `min_likes`) and `/posts/{post_id}` on `127.0.0.1`. |
| `payback` | Compute monthly time value, monthly benefit, payback days and first-year net from editable defaults. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly`, `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects (including an Apify `douyin-video-scraper` dataset export) or an object with a `rows`, `posts`, `items` or `data` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Nested `statistics`, `authorMeta` and `musicMeta` objects from the Apify actor dataset are read directly. Common aliases map onto these canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `post_id` | `post_id`, `id`, `aweme_id`, `video_id` | When missing, the id is extracted from a `/video/<id>`, `/note/<id>` or `modal_id=<id>` URL. Missing ids become `POST-0001`, `POST-0002`, and a warning is recorded. |
| `url` | `url`, `post_url`, `link`, `shareUrl` | Non-http(s) values are cleared and flagged. When missing, the `share_url` or `https://www.douyin.com/video/<id>` for numeric ids is used. |
| `type` | `type`, `post_type`, `media_type` | `video` or `imageText` (`image`, `photo` and `images` are accepted). Unknown values fall back to `video` and are flagged. |
| `status` | `status` | Lowercased, defaults to `ok`. Actor outcomes such as `not_found` and `private` are kept as rows. |
| `status_reason` | `status_reason`, `statusReason`, `reason` | Kept as text. |
| `text` | `text`, `caption`, `description` | Kept as text. Hashtags are parsed from it when no hashtag list is supplied. |
| `author_name` | `author_name`, `author`, `creator`, `entity_name`, `authorMeta.name` | Kept as text. |
| `author_id` | `author_id`, `creator_id`, `authorMeta.id` | Kept as text. |
| `hashtags` | `hashtags`, `tags` | List of `{name}` objects, strings or a comma/space separated string. |
| `create_time` | `create_time`, `createTime`, `createDate`, `create_date`, `published_at`, `date` | ISO 8601 or Unix seconds. Converted to UTC with a `Z` suffix. |
| `duration_seconds` | `duration_seconds`, `durationSeconds`, `duration` | Decimal rounded to 2 places. Non-numeric or negative values become null and are flagged. |
| `video_url` | `video_url`, `videoUrl`, `download_url`, `mp4_url` | Non-http(s) values are cleared and flagged. |
| `video_quality` | `video_quality`, `videoQuality`, `quality` | Kept as text, for example `1080p`. |
| `audio_url` | `audio_url`, `audioUrl`, `audio`, or `musicMeta.playUrl` | Non-http(s) values are cleared and flagged. |
| `cover_url` | `cover_url`, `coverUrl`, `cover`, `thumbnail`, or `videoMeta.cover` | Non-http(s) values are cleared and flagged. |
| `images` | `images` | List of `{url}` objects or a `|`, `;` or newline separated string. |
| `image_count` | `image_count`, `imageCount` | Used when no image URLs are present. |
| `digg_count` | `digg_count`, `diggCount`, `likes`, `metric_value` | Integer. Non-numeric becomes null and is flagged; negative is kept and flagged. |
| `comment_count` | `comment_count`, `commentCount`, `comments` | Integer, same rules as likes. |
| `share_count` | `share_count`, `shareCount`, `shares` | Integer, same rules as likes. |
| `collect_count` | `collect_count`, `collectCount`, `saves`, `favorites` | Integer, same rules as likes. |
| `music_title` | `music_title`, `musicMeta.title`, `music` | Kept as text. |
| `currency` | `currency`, `curr` | Uppercased. Blank defaults to `CNY`; anything other than a 3-letter code is kept and flagged. |
| `captured_at` | `captured_at`, `scrapedAt`, `fetched_at`, `timestamp` | ISO 8601 UTC. Not part of the monitor fingerprint. |
| `source` | `source`, `channel` | Defaults to `import`. |

The 5-column schema used by the Douyin Video & Downloader Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `post_id`, `entity_name` to `author_name`, `metric_value` to `digg_count`, `currency` to `currency` and `captured_at` to `captured_at`. See `examples/pack_schema_sample.csv`; all 5 rows pass with 0 warnings.

## Duplicate and monitor handling

- During a single run, the first row for a `post_id` wins. Later rows with the same id are written to `duplicates.csv` with the row number that was kept.
- `monitor` stores one fingerprint per `post_id` in `--state`. The fingerprint covers post content (`post_id`, `type`, `status`, `text`, `author_name`, `author_id`, `hashtags`, `create_time`, `duration_seconds`, `video_quality`, `image_count`, `music_title`). It excludes statistics, media links and `captured_at`, so a fresh scrape with new like counts or rotated signed links does not trigger a false change.
- A post not in the state file is emitted as `new`. A known post whose fingerprint changed is emitted as `changed`. Unchanged posts are skipped and only their `last_seen` timestamp is updated.
- The state file is written atomically after the output files, and only when `--dry-run` is not set. Reusing one state file with a different `--monitor-id` fails instead of mixing saved monitors.

## Output files

| File | Contents |
| --- | --- |
| `posts.jsonl` | One normalized post object per line (normalize). |
| `posts_handoff.json` | Object with `generated_by`, `count` and a `posts` array ready for a webhook, n8n step or Google Sheets import. |
| `sheets.csv` | Headers `Post ID, Type, Status, Author, Text, Hashtags, Likes, Comments, Shares, Saves, Video Quality, Duration Seconds, Video URL, Audio URL, Cover URL, Images, Create Time, URL`. |
| `duplicates.csv` | Row number, post id, kept row number and reason for every dropped duplicate. |
| `report.json` | Counts by type, status and quality, totals for likes, comments, shares and saves, warning totals by code, every warning with its row number, and the pack attribution. |
| `new_posts.jsonl`, `new_posts.json`, `new_posts.csv` | Monitor output for new and changed posts only. The CSV appends a `Change Type` column. |
| `download_plan.json`, `download_plan.csv`, `download.sh` | Plan output: one item per media file, plus a POSIX shell script with one `curl -L --fail --retry 2` line per file. |

Output files are deterministic for the same input: running `normalize` or `audit` twice produces byte-identical files.

## Download plan

`plan` reads the normalized rows, keeps only posts with status `ok`, and writes one download item per valid media URL for the requested kind:

- `video`: `video_url`, filename `<post_id>-video.<ext>`
- `audio`: `audio_url`, filename `<post_id>-audio.<ext>`
- `cover`: `cover_url`, filename `<post_id>-cover.<ext>`
- `images`: every URL in `images`, filenames `<post_id>-image-1.<ext>`, `<post_id>-image-2.<ext>` and so on
- `all`: every available media kind in that per-post order

On the committed sample with `--kind all`, the plan has 19 downloads (6 video, 5 audio, 6 cover, 2 images) across 8 posts and skips 4 accepted posts that have no downloadable media (a `not_found` post, a `private` post, a row with cleared media links and the generated-id row). The script writes into a `downloads/` folder and never runs during the CLI command.

## Local JSON API

`python3 douyin_ops.py serve examples/sample_posts.json --port 8765` binds `127.0.0.1` by default and serves:

| Route | Returns |
| --- | --- |
| `GET /health` | `{"status": "ok", "tool": "douyin-ops", "version": "1.0.0"}` |
| `GET /schema` | Canonical fields, header aliases, warning codes and input formats. |
| `GET /summary` | The same audit report as `report.json`. |
| `GET /posts` | `{"total": 12, "count": 12, "posts": [...]}`. Query filters: `q`, `type`, `status`, `quality`, `author`, `min_likes`. A non-integer `min_likes` returns HTTP 400. |
| `GET /posts/{post_id}` | One post record, or HTTP 404 with `{"error": "post not found"}`. |

Only GET is allowed; other methods return HTTP 405. The OpenAPI 3.1 spec is in `openapi-3.1.json` and the Postman Collection v2.1 is in `postman_collection.json`.

## Payback defaults

`python3 douyin_ops.py payback` uses editable example inputs: 4 hours saved per week, $65 blended hourly rate, $0 per month replaced SaaS cost, $59 one-time pack price, and 52 weeks per year.

| Metric | Default output |
| --- | --- |
| Monthly time value | $1,126.67 |
| Monthly benefit | $1,126.67 |
| Payback | 1.59 days |
| First-year net after pack price | $13,461.04 |

These are model inputs you control, not a guarantee of savings. Replace them with your own numbers with the CLI flags.

## What the free CLI does not do

- It does not scrape Douyin, download media, call the Apify actor or any API, send email, or send outreach. It reads local files and writes only to the directory you pass with `--out` and the state file you pass with `--state`.
- It does not store data in a hosted service. The `serve` command runs only on the host where you start it and binds `127.0.0.1` by default.
- It does not replace an n8n workflow. It prepares clean JSON and CSV payloads, handles change detection for repeated runs and prepares a curl script for your download step.
- It does not bundle the paid pack's n8n workflow, 400-row sample dataset, Notion template, ROI spreadsheet or quickstart playbook.

## Tests

From this directory:

```bash
python3 -m unittest discover -s tests
```

From the repository root:

```bash
python3 -m unittest tests.test_douyin_video_downloader_oss_starter
```

## Paid pack

If you want the 3-node n8n workflow, the 400-row schema-check CSV, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart setup playbook, the one-time $59 pack is on Gumroad:

- [Douyin Video & Downloader Ops Pack, $59 one-time](https://benthepythondev.gumroad.com/l/uandnc?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)
- Related tutorial: https://benthepythondev00.github.io/how-to-get-tiktok-profile-data.html

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
