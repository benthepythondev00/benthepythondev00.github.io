---
name: apify-favicon-extractor
description: "Get favicons and logos from a list of domains in bulk: best icon size, apple-touch and manifest icons, PNG download, og:image. $2 per 1,000 sites. Use when you have a list of domains and need each site's best icon or logo at the largest size available, plus apple-touch, manifest icons and og:image, as a… Runs on Apify as benthepythondev/favicon-extractor at $0.00005 per Actor start + $0.001 per result."
---

# Favicon Extractor: Bulk Favicon & Logo from Domain

Get favicons and logos from a list of domains in bulk: best icon size, apple-touch and manifest icons, PNG download, og:image. $2 per 1,000 sites.

- Actor: [benthepythondev/favicon-extractor](https://apify.com/benthepythondev/favicon-extractor?utm_source=agent-skill&utm_medium=skill-md)
- Build read: 1.0.19 of version 1.0, 2026-12-07
- Price: $0.00005 per Actor start + $0.001 per result

## When to use

You have a list of domains and need each site's best icon or logo at the largest size available, plus apple-touch, manifest icons and og:image, as a downloadable PNG.

Not for: brand recognition or logo similarity search: a domain that publishes no icon returns no icon.

## Run it

Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):

```bash
apify call benthepythondev/favicon-extractor --input-file input.json
```

HTTP, one call, returns the dataset rows directly:

```bash
curl -sS -X POST 'https://api.apify.com/v2/acts/benthepythondev~favicon-extractor/run-sync-get-dataset-items?token=$APIFY_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"urls": ["https://apify.com"]}'
```

The synchronous call gives up after 300 seconds. For a longer run, call `POST /v2/acts/benthepythondev~favicon-extractor/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.

From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:

1. `fetch-actor-details` with `{"actor": "benthepythondev/favicon-extractor"}` returns this input schema and the price.
2. `call-actor` with the same input starts the run and returns its `datasetId`.
3. `get-dataset-items` with that `datasetId` returns the rows.

## Inputs

The Actor's own example input, copied from its current build:

```json
{
  "urls": [
    "https://apify.com"
  ]
}
```

| Input | Type | Default or range | What it does |
| --- | --- | --- | --- |
| `urls` | array | default `https://apify.com`; at most 50 items | Domains or full links to read icons from, up to 50 per run (example.com, https://example.com/page). Duplicates are skipped. On the free Apify plan the first 3 websites… |
| `preferredSize` | integer | default `0`; range 0-4096 | The best_icon field picks the smallest icon at or above this size (for example 64, 180 or 512). 0 picks the largest icon the site declares, SVG first. |
| `includeManifest` | boolean | default true | Also read the icons from the site's web app manifest (site.webmanifest), usually 192x192 and 512x512 PNGs. They go into manifest_icons and count for best_icon. |
| `downloadPng` | boolean | default false | Download the best non-SVG icon (ICO, PNG, JPG, GIF, WebP), convert it to PNG and save it in this run's key-value store. Each row gets png_url, png_width and png_height… |
| `pngSize` | integer | default `0`; range 0-1024 | With PNG download on: scale the PNG down to fit this many pixels on its longest side. 0 keeps the original size. Icons are never scaled up. |
| `dedupe` | boolean | default true | Read each website once, even when the list has it several times (apify.com, www.apify.com and https://apify.com/ count as one). |
| `maxConcurrency` | integer | default `20`; range 1-50 | How many websites are read at the same time. |

## Output

Fields in the output example the Actor's README documents, in its order:

`input`, `url`, `final_url`, `domain`, `status_code`, `primary_favicon`, `favicons`, `favicon_count`, `rel`, `href`, `sizes`, `type`, `color`, `best_icon`, `best_icon_size`, `best_icon_type`, `best_icon_rel`, `apple_touch_icon`, `manifest_url`, `manifest_icons`, `og_image`, `schema_logo`, `png_url`, `png_width`

```bash
curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \
  -o rows.json
```

## Cost

$0.00005 per Actor start + $0.001 per result. 1,000 rows cost about $1.00005 plus one $0.00005 Actor start at the price read for this build.

## Attribution

- Actor: https://apify.com/benthepythondev/favicon-extractor?utm_source=agent-skill&utm_medium=skill-md
- New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged)
- Managed feed with a free 25-row sample instead of running it yourself: https://benthepythondev00.github.io/feeds/
- Every skill in this catalog: https://benthepythondev00.github.io/skills/
