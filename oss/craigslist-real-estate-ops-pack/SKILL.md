---
name: craigslist-real-estate-ops-pack
description: Free CLI that normalizes Craigslist real estate listing exports (CSV or JSON) into deduplicated records, computes a neighborhood and bedroom median price, flags deals and possible scam rows, scores leads from 0 to 100, and writes n8n webhook JSON plus a Notion-ready CSV. Use when a real estate or rental ops team needs to clean FSBO and rental exports from Craigslist or the Craigslist Real Estate Scraper before alerting or importing into a spreadsheet, Notion or n8n.
---

# Craigslist Real Estate Ops Pack (free starter CLI)

`cl-ops` is a Python 3.11+ standard-library CLI that turns raw Craigslist listing exports into clean, scored records. No account, API key or network call.

- Free CLI and docs: https://benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/craigslist-real-estate-ops-pack
- Paid sibling pack ($99 one-time, n8n workflow, 600-row sample, Notion blueprint, ROI calculator, playbook): https://benthepythondev.gumroad.com/l/vsdwj?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a Craigslist rental or FSBO listing export with mixed headers or price formats and needs clean, deduplicated records with a local median check and a deal shortlist. It supports listing exports and the 5-column schema from the Craigslist Real Estate Ops Pack (`id, entity_name, metric_value, currency, captured_at`).

Not for: scraping Craigslist, posting listings, sending outreach, storing data in a hosted database, or replacing a CRM.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack
python3 craigslist_ops.py normalize path/to/listings.csv --out cl-ops-out
```

The command prints a one-line JSON summary and writes `listings.jsonl`, `n8n_webhook.json`, `notion.csv`, `duplicates.csv` and `report.json` into `cl-ops-out/`.

Audit only, no files written:

```bash
python3 craigslist_ops.py audit path/to/listings.csv
```

Model payback for the pack assumptions (5 hours saved per week, $75 per hour, $99 pack price):

```bash
python3 craigslist_ops.py payback
```

Add `--strict` to `normalize` or `audit` to exit 1 when there are duplicates or warnings.

## Input fields

Aliases accepted (case-insensitive): `listing_id` (`id`, `post_id`), `title` (`entity_name`, `name`, `headline`), `url` (`link`, `post_url`), `price` (`metric_value`, `rent`, `amount`), `bedrooms` (`beds`, `br`), `neighborhood`, `city`, `category` (`type`, `listing_type`, `section`), `posted_at` (`captured_at`, `date`), `contact`, `currency`, `source`.

Categories map to `rental`, `sale` or `other`; an unknown category becomes `other` and records an `unknown_category` warning.

## Median and flags

Median groups are `(neighborhood, city, bedrooms)` with a `(city, bedrooms)` fallback, each requiring at least 5 valid comparables. Rentals under $300 and sale listings under $25,000 are excluded from the comparison pool. A row at or below `-20%` vs its median (configurable with `--deal-threshold`) is a deal; at or below `-50%` it is flagged `possible_scam` and kept out of the deals list.

## Output

`n8n_webhook.json` has `generated_by`, `deal_threshold_pct`, `count` and a `deals` array. `notion.csv` has headers `Listing ID, Title, Price, Currency, Bedrooms, Neighborhood, Category, Price vs Median %, Lead Score, Deal, Possible Scam, Posted At, URL`.

## Limits

- No scraping, no Actor calls, no Notion or n8n API calls, no email sending, no persistent storage.
- Rows without a valid price are kept with `price: null` and an `invalid_price` warning.
- The output is deterministic for the same input. Missing medians stay `null` instead of being guessed.

## Attribution

- Free tool page: https://benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack/
- Paid pack on Gumroad ($99 one-time): https://benthepythondev.gumroad.com/l/vsdwj?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Buyer tutorial: https://benthepythondev00.github.io/how-to-get-craigslist-real-estate-listings-data.html
