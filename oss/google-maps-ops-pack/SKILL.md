---
name: google-maps-ops-pack
description: "Audit a Google Maps business snapshot CSV for profile completeness, category and city review and rating medians, review tiers, a screening opportunity score, next action and data-quality flags using a zero-dependency Python CLI and local JSON API. Use when a local SEO or agency ops team asks which Google Maps profiles are missing contact details, which sit below their category and city median for reviews or rating, which have a rating risk, or which need follow-up after a maps export. Free MIT starter for the Google Maps Ops Pack."
---

# Google Maps Ops CLI

Audit a Google Maps business snapshot without uploading the export to a service. `mapsops.py` from the [Google Maps Ops Pack starter](https://github.com/benthepythondev00/google-maps-ops-pack-starter) reads a CSV, validates every row, computes a profile completeness score, category-and-city review and rating medians, review tiers, an opportunity score and a next action, flags rows that need attention, and writes an enriched CSV, a Markdown summary and JSON.

- Free docs: https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- Standalone repo: https://github.com/benthepythondev00/google-maps-ops-pack-starter
- Monorepo mirror: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/google-maps-ops-pack
- OpenAPI 3.1: `openapi-3.1.json` | Postman v2.1: `postman_collection.json` | APIs.json: `apis.json` | Context7: `context7.json`
- Localized metadata, landing copy docs and store listing drafts (de, es, fr, pt-BR, ja, ko): `i18n/README.md` and https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/README.md
- Paid sibling pack ($79 one-time, inactive 3-node n8n change-review workflow, 450 synthetic observations, expected flags, review worksheet, time budget calculator, setup guide): https://benthepythondev.gumroad.com/l/boyksz?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=google-maps-ops-pack

## When to use

Use this when a user wants to screen their own Google Maps business export: which profiles are missing a phone, website, address, hours or coordinates, which sit below the median review count or rating for their category and city, which have a rating below 4.0 with enough reviews to matter, which have no reviews or fewer than 10 reviews, which phone numbers or website hosts repeat across rows, and which spreadsheet rows fail validation. It works on exports from the Google Maps Scraper, a manual spreadsheet or any list mapped to the documented columns.

Not for: fetching live listings, scraping Google Maps, calling a data API, editing Google Business Profile, predicting ranking changes or giving investment advice. This tool only computes from rows the user supplies.

## Run it

Requires Python 3.9 or newer. No packages to install.

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
python3 mapsops.py your-businesses.csv --csv reports/audit.csv --md reports/summary.md
```

Required CSV columns: `place_id`, `name`, `city`, `category`, `rating`, `review_count`. Optional columns: `state`, `phone`, `website`, `address`, `has_hours`, `latitude`, `longitude`, `captured_at` (`YYYY-MM-DD`), plus any descriptive columns, which are preserved in the output.

Options: `--csv PATH`, `--md PATH`, `--json PATH`, `--low-reviews N` (default 10), `--rating-risk N` (default 4.0), and `--quiet`.

## What it computes

- `category_city_median_reviews`: median `review_count` for the same category and city
- `category_city_median_rating`: median `rating` for the same category and city, ignoring blank ratings
- `reviews_gap = review_count - category_city_median_reviews`
- `rating_gap = rating - category_city_median_rating` (blank when rating is blank)
- `review_tier`: `none` (0), `low` (1-9), `building` (10-49), `established` (50-199), `authority` (200+)
- `profile_score`: category 10, phone 15, website 15, address 15, hours 10, coordinates 10, state 5, rating present 10, at least one review 10
- `opportunity_score`: `missing_phone` 15, `missing_website` 15, `missing_address` 5, `missing_hours` 5, `missing_coordinates` 5, `no_reviews` 15, `low_reviews` 10, `below_market_reviews` 10, `rating_risk` 15, `below_market_rating` 5, capped at 100
- `next_action`: `complete_profile`, then `reputation_response`, then `request_first_reviews`, then `grow_reviews`, else `monitor`
- `flags`: comma-separated values from `missing_phone`, `missing_website`, `missing_address`, `missing_hours`, `missing_coordinates`, `missing_rating`, `low_reviews`, `no_reviews`, `below_market_reviews`, `rating_risk`, `below_market_rating`, `duplicate_phone`, `duplicate_website`

A blank phone, website, address, hours, coordinates or rating stays blank and is flagged. Invalid numbers stop the run with the CSV line number and exit code 2 before any output file is written. Duplicate `place_id` values are rejected.

## Local JSON API

Start a read-only local server for n8n or scripts:

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
curl -sS http://127.0.0.1:8765/businesses
```

Routes: `GET /businesses`, `GET /businesses/{place_id}`, `GET /summary`, `GET /schema`, `GET /health`. OpenAPI 3.1 spec: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`. Public collection: https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Paid pack

The free CLI covers the scoring and triage. The paid [Google Maps Ops Pack](https://benthepythondev.gumroad.com/l/boyksz?utm_source=skill&utm_medium=agent_skill&utm_campaign=google-maps-ops-pack) is a one-time $79 manual n8n change-review kit for direction requests: an inactive 3-node n8n workflow (`review_workflow.json`), 450 synthetic observations (`observations.csv`), two verified expected flags (`expected.csv`), a review worksheet for spreadsheets or Notion (`review_queue.csv`), a time budget calculator (`time_budget.csv`) and a setup guide (`START_HERE.md`). The original archive remains as reference with empty workflow settings. The ZIP includes no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration.

## Limits

The sample rows are fictional. The CLI does not fetch live listings, scrape Google Maps, call a data API or change a Google Business Profile. The flags and scores are screening heuristics, not rankings or appraisals. A low review count can reflect a newer business or a small category. The paid pack is a manual review kit and does not scrape or sync live data.
