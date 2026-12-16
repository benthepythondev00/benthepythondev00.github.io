---
name: tech-stack-detector-ops-pack
description: "Detect a website's tech stack from captured headers, HTML, scripts, cookies, meta tags and DNS records, and review what changed between two snapshots with a zero-dependency Python CLI and local JSON API. Use when a developer or SaaS ops team asks which tools a site runs or what changed in its stack."
---

# Tech Stack Detector and Change Review CLI

Review website technology stacks and stack changes without sending data to a hosted service. `stack_ops.py` from the [oss-tech-stack-detector-ops-pack starter](https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack) reads a local JSON snapshot of captured signals, matches 73 signatures across 9 categories, flags invalid input, writes detections and a change review, and serves the rows from a local read-only JSON API.

## When to use

Use this when a user wants to turn captured site signals into a structured technology list, compare a baseline snapshot against a newer one, review added, removed or upgraded tools, or expose the results to n8n, Postman or a script through a local API. The input is the user's own captured snapshot; the CLI does not fetch or scrape websites.

Not for: proving what a site loads at runtime in a logged-in browser, scanning hosts without permission, or claiming a full security audit. The CLI only matches the signals in the file you give it.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack.git
cd oss-tech-stack-detector-ops-pack
python3 stack_ops.py scan examples/sample_sites.json --out out
python3 stack_ops.py review examples/sample_baseline.json examples/sample_current.json --out review
python3 stack_ops.py serve examples/sample_sites.json --port 8765
```

## Commands

- `scan INPUT --out DIR`: write `detections.jsonl`, `detections.csv` and `report.json`. Add `--strict` to fail on warnings or `--now ISO` to fix the timestamp.
- `review BASELINE CURRENT --out DIR`: write `changes.jsonl`, `changes.csv`, `review.json` and `summary.md`. Add `--include-unchanged`, `--strict` or `--now ISO`.
- `catalog`: print every signature, its category and signal kinds as JSON.
- `payback`: model monthly time value, monthly benefit, payback days and first-year net for the $99 pack.
- `serve SNAPSHOT --port 8765`: local read-only JSON API. Add `--baseline BASELINE` for `/changes`.

## Snapshot fields

A snapshot is a JSON array of site objects, or an object with a `sites`, `items` or `data` array. Each site needs `url`; the scheme is optional. Optional signals are `status_code`, `headers` (object), `html` (string), `scripts` (array), `cookies` (array), `meta` (object) and `dns` (`mx` and `txt` arrays).

## Outputs and rules

- Detection fields: `site_url`, `domain`, `technology`, `category`, `confidence`, `version`, `detected_by`, `evidence`.
- Categories: CMS, Frontend Framework, Analytics, Payment, Customer Support, CDN, Server, Email Provider, Verified SaaS.
- `confidence` is `high` or `medium`. `detected_by` is `header`, `cookie`, `html`, `script`, `meta` or `dns`.
- Change rows carry `change` (`added`, `removed`, `version_changed`, and `unchanged` with `--include-unchanged`) and `flag` (`new_tool`, `removed_tool`, `version_change`).
- Invalid site entries and bad field types are skipped or ignored with typed warnings in `report.json`; the run does not crash.

## Local API routes

`GET /health`, `GET /schema`, `GET /summary`, `GET /technologies`, `GET /sites`, `GET /sites/{domain}`, `GET /changes`.

## Sample output

Scanning `examples/sample_sites.json` reads 9 entries, scans 8 sites, finds 61 detections across 53 unique technologies and records 1 `missing_url` warning. Reviewing the sample baseline against the sample current snapshot compares 5 domains, reports 5 changes (2 added, 1 removed, 2 version changed) across 3 domains and leaves 22 technologies unchanged.

## Limits

The CLI does not fetch pages, resolve DNS, run a browser or call an API. Signature matching only finds tools in the 73-signature catalog and can miss runtime-only or niche tools. Read `confidence` and `detected_by` before trusting a surprising row. The paid Tech Stack Detector Ops Pack on Gumroad is a separate one-time $99 purchase with a 60-day money-back guarantee.
