---
name: douyin-video-downloader-ops-pack
description: Free CLI and local JSON API that normalizes Douyin post exports (Apify douyin-video-scraper datasets, flat CSV or JSON, or the 5-column pack schema) into canonical records, flags bad fields, drops duplicate post ids, emits only new or changed posts per monitor id, builds a curl download manifest and serves a read-only local API. Use when a video ops or data team needs clean Douyin post rows before an n8n, Notion, sheets or download step.
---

# Douyin Video & Downloader Ops Pack (free starter CLI)

`douyin-ops` is a Python 3.11+ standard-library CLI and local read-only JSON API that turns Douyin post exports into clean records and a download manifest. No account, API key or network call.

- Source: https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack
- Mirror: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/douyin-video-downloader-ops-pack
- Paid sibling pack ($59 one-time, 3-node n8n workflow, 400-row sample, Notion blueprint, ROI sheet, playbook): https://benthepythondev.gumroad.com/l/uandnc?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when you have a Douyin video scraper export (the Apify `douyin-video-scraper` dataset shape), a flat CSV or JSON export, or the 5-column schema from the Douyin Video & Downloader Ops Pack (`id, entity_name, metric_value, currency, captured_at`) and need one normalized table, a deduplicated post list, a download manifest or a change-only feed for repeated runs.

Not for: scraping Douyin, downloading media itself, bypassing access controls, sending outreach, calling a hosted API, or replacing an n8n workflow.

## Run it

```bash
git clone https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack.git
cd oss-douyin-video-downloader-ops-pack
python3 douyin_ops.py normalize examples/sample_posts.json --out out
```

The command prints a one-line JSON summary and writes `posts.jsonl`, `posts_handoff.json`, `sheets.csv`, `duplicates.csv` and `report.json` into `out/`.

Audit only, no files written:

```bash
python3 douyin_ops.py audit examples/sample_posts.json
```

Emit only new or changed posts for a saved monitor:

```bash
python3 douyin_ops.py monitor examples/sample_posts.json --state state/douyin.json --out monitor-out --monitor-id douyin-video-ops
```

Write a download manifest and curl script:

```bash
python3 douyin_ops.py plan examples/sample_posts.json --out plan-out --kind video
python3 douyin_ops.py plan examples/sample_posts.json --out plan-out --kind all
```

Serve the same normalized rows locally:

```bash
python3 douyin_ops.py serve examples/sample_posts.json --port 8765
```

Model payback for the pack assumptions (4 hours saved per week, $65 per hour, $0 per month replaced SaaS, $59 pack price):

```bash
python3 douyin_ops.py payback
```

Add `--strict` to `normalize`, `audit` or `monitor` to exit 1 when there are duplicates or warnings.

## Input fields

Aliases accepted (case-insensitive, spaces, hyphens and underscores ignored): `post_id` (`id`, `aweme_id`, `video_id`), `url`, `share_url`, `input_url`, `type`, `status`, `status_reason`, `text` (`caption`, `description`), `author_name` (`author`, `creator`, `entity_name`), `author_id`, `hashtags`, `create_time` (`createTime`, `createDate`, `published_at`), `duration_seconds`, `video_url`, `video_quality`, `audio_url` (`musicMeta.playUrl` fallback), `cover_url` (`videoMeta.cover` fallback), `images`, `image_count`, `digg_count` (`likes`, `metric_value`), `comment_count`, `share_count`, `collect_count` (`saves`), `music_title`, `currency`, `captured_at` (`scrapedAt`). Nested `statistics`, `authorMeta`, `musicMeta` and `videoMeta` objects from the Apify actor dataset are read directly.

The 5-column pack schema maps as: `id` to `post_id`, `entity_name` to `author_name`, `metric_value` to `digg_count`, `currency` to `currency`, `captured_at` to `captured_at`.

## Output

`posts_handoff.json` has `generated_by`, `count` and a `posts` array with `post_id`, `url`, `type`, `status`, `status_reason`, `text`, `author_name`, `author_id`, `hashtags`, `create_time`, `duration_seconds`, `video_url`, `video_quality`, `audio_url`, `cover_url`, `images`, `image_count`, `digg_count`, `comment_count`, `share_count`, `collect_count`, `music_title`, `currency`, `captured_at` and `source`. `sheets.csv` uses the headers `Post ID, Type, Status, Author, Text, Hashtags, Likes, Comments, Shares, Saves, Video Quality, Duration Seconds, Video URL, Audio URL, Cover URL, Images, Create Time, URL`.

`monitor` writes `new_posts.jsonl`, `new_posts.json`, `new_posts.csv` (with a `Change Type` column), `duplicates.csv` and `report.json`, and updates the state file atomically.

`plan` writes `download_plan.json`, `download_plan.csv` and `download.sh` with one `curl` line per media file. It only plans posts with status `ok` and never downloads media.

`serve` exposes GET `/health`, `/schema`, `/summary`, `/posts` (filters `q`, `type`, `status`, `quality`, `author`, `min_likes`) and `/posts/{post_id}` on `127.0.0.1`. OpenAPI 3.1 lives in `openapi-3.1.json`; the Postman Collection v2.1 lives in `postman_collection.json`.

## Limits

- No scraping, no media download, no API calls, no email sending, no hosted storage.
- Invalid URLs, timestamps, durations, types and currency codes are flagged and cleared or defaulted; invalid counts become null; negative counts are kept and flagged.
- Repeated `post_id` values are dropped after the first row and listed in `duplicates.csv`.
- The monitor fingerprint covers post content (`post_id`, `type`, `status`, `text`, `author_name`, `author_id`, `hashtags`, `create_time`, `duration_seconds`, `video_quality`, `image_count`, `music_title`) and excludes statistics, media links and `captured_at`, so refreshing counts or signed links does not count as a change.
- Output is deterministic for the same input.

## Attribution

- Paid pack on Gumroad ($59 one-time): https://benthepythondev.gumroad.com/l/uandnc?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- README: https://github.com/benthepythondev00/oss-douyin-video-downloader-ops-pack#readme
- Related guide: https://benthepythondev00.github.io/how-to-get-tiktok-profile-data.html
