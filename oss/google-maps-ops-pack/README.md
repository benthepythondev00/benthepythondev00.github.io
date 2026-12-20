# Google Maps Ops CLI: Free Google Maps Business Profile Auditor

Audit a Google Maps business snapshot CSV in one command. `mapsops.py` is a zero-dependency Python 3.9+ CLI that scores profile completeness, computes category-and-city review and rating medians, tiers every business by review count, assigns a screening opportunity score and next action, flags the rows an operator needs to review, and writes an enriched CSV, a Markdown summary or JSON. A local read-only HTTP API (`serve`) exposes the same scored rows for n8n, Postman or any script.

This is the free MIT starter for the [Google Maps Ops Pack](https://benthepythondev.gumroad.com/l/boyksz?utm_source=github&utm_medium=oss_starter&utm_campaign=google-maps-ops-pack). The CLI covers the scoring, validation and triage for free. The paid pack adds a START-HERE ZIP with an inactive 3-node n8n change-review workflow for direction requests, 450 synthetic observations, expected.csv, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. The original archive remains as reference with empty workflow settings.

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no API key.
- **Google Maps ops arithmetic.** Scores a 0-100 profile completeness total, compares each business with the median review count and rating for its category and city, and turns the gaps into flags, an opportunity score and a next action.
- **Safe with missing data.** A blank phone, website, address, hours, coordinates or rating is flagged, not invented. Invalid numbers stop the run with the CSV line number before any output file is written.
- **Data-quality check.** Rejects duplicate place IDs, ratings outside 1 to 5, negative or fractional review counts, malformed dates and short phone numbers, and detects duplicate phone numbers and duplicate website hosts.
- **Local JSON API.** `mapsops.py serve` exposes `/businesses`, `/businesses/{place_id}`, `/summary`, `/schema` and `/health` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow audits a CSV on a schedule or manual dispatch and uploads the CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/google-maps-ops-pack-starter.git
cd google-maps-ops-pack-starter
python3 mapsops.py examples/businesses.csv --csv reports/audit.csv --md reports/summary.md --json reports/audit.json
```

The command prints a Markdown summary, writes `reports/audit.csv` with every computed column, saves the summary to `reports/summary.md` and the scored rows to `reports/audit.json`. The example file has 14 fictional Google Maps businesses across four cities and three categories, so you can see the output before loading real data.

On the included example the summary reports:

```text
- Businesses scored: 14
- Cities covered: 4
- Categories covered: 3
- Average rating: 4.47
- Total reviews: 1294
- Median reviews per business: 58
- Average profile score: 91.1
- missing_phone: 1
- missing_website: 1
- missing_address: 1
- missing_hours: 2
- missing_coordinates: 2
- missing_rating: 2
- low_reviews: 3
- no_reviews: 2
- below_market_reviews: 7
- rating_risk: 2
- below_market_rating: 5
- duplicate_phone: 2
- duplicate_website: 2
```

## Input CSV

The file needs a header row. Six columns are required; the rest are optional.

| Column | Required | Meaning |
| --- | --- | --- |
| `place_id` | yes | Unique Google Maps place identifier. Duplicates are rejected. |
| `name` | yes | Business name. |
| `city` | yes | City name. Grouped with category for medians. |
| `category` | yes | Primary Google Maps category. Grouped with city for medians. |
| `rating` | yes | Rating from 1.0 to 5.0. Leave blank when the place has no rating. |
| `review_count` | yes | Number of Google reviews. Non-negative integer. |
| `state` | no | State code or name. |
| `phone` | no | Phone number with at least 7 digits. Blank adds `missing_phone`. |
| `website` | no | Website URL or host. Blank adds `missing_website`. |
| `address` | no | Street address. Blank adds `missing_address`. |
| `has_hours` | no | `yes` or `no`. Anything other than yes adds `missing_hours`. |
| `latitude` | no | Latitude from -90 to 90. |
| `longitude` | no | Longitude from -180 to 180. |
| `captured_at` | no | Snapshot date (`YYYY-MM-DD`). Validated when present. |

Any extra columns you add are preserved in the enriched CSV.

## Computed columns

| Column | Formula |
| --- | --- |
| `category_city_median_reviews` | Median `review_count` for the same category and city. |
| `category_city_median_rating` | Median `rating` for the same category and city, ignoring blank ratings. |
| `reviews_gap` | `review_count - category_city_median_reviews` |
| `rating_gap` | `rating - category_city_median_rating` (blank when rating is blank) |
| `review_tier` | `none` (0), `low` (1-9), `building` (10-49), `established` (50-199), `authority` (200+) |
| `profile_score` | Sum of profile completeness points below, 0 to 100. |
| `opportunity_score` | Sum of flag points below, capped at 100. |
| `next_action` | First matching action from the list below. |
| `flags` | Comma-separated flags in the `flags` order below. |

Profile completeness points: category 10, phone 15, website 15, address 15, hours 10, coordinates 10, state 5, rating present 10, at least one review 10.

Opportunity points: `missing_phone` 15, `missing_website` 15, `missing_address` 5, `missing_hours` 5, `missing_coordinates` 5, `no_reviews` 15, `low_reviews` 10, `below_market_reviews` 10, `rating_risk` 15, `below_market_rating` 5.

`next_action` order: `complete_profile` when any contact or profile field is missing, then `reputation_response` when `rating_risk` is present, then `request_first_reviews` when there are no reviews, then `grow_reviews` when `low_reviews` or `below_market_reviews` is present, else `monitor`.

## Flags

| Flag | Meaning |
| --- | --- |
| `missing_phone` | The row has no phone number. |
| `missing_website` | The row has no website. |
| `missing_address` | The row has no street address. |
| `missing_hours` | `has_hours` is not yes. |
| `missing_coordinates` | Latitude or longitude is blank. |
| `missing_rating` | The row has no rating. |
| `low_reviews` | `review_count` is below `--low-reviews` (default 10). |
| `no_reviews` | `review_count` is 0. |
| `below_market_reviews` | `review_count` is below the category-and-city median. |
| `rating_risk` | `rating` is below `--rating-risk` (default 4.0) and `review_count` is at least 5. |
| `below_market_rating` | `rating` is below the category-and-city median rating. |
| `duplicate_phone` | The same normalized phone digits appear on more than one row. |
| `duplicate_website` | The same normalized website host appears on more than one row. |

## Options

| Option | Default | What it does |
| --- | --- | --- |
| `csv_path` | required | Google Maps business snapshot CSV to audit. |
| `--csv PATH` | not written | Write the enriched table. |
| `--md PATH` | not written | Write the Markdown summary. |
| `--json PATH` | not written | Write scored rows and summary as JSON. |
| `--low-reviews N` | `10` | Review count below which a row gets `low_reviews`. |
| `--rating-risk N` | `4.0` | Rating below which a rated row with 5 or more reviews gets `rating_risk`. |
| `--quiet` | off | Skip printing the Markdown summary. |

## Local HTTP API

Start a read-only server over your scored snapshot:

```bash
python3 mapsops.py serve examples/businesses.csv --port 8765
```

Then call it:

```bash
curl -sS http://127.0.0.1:8765/businesses
curl -sS http://127.0.0.1:8765/businesses/GM-1004
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/schema
curl -sS http://127.0.0.1:8765/health
```

Routes:

| Route | Returns |
| --- | --- |
| `GET /businesses` | Count and every scored business row. |
| `GET /businesses/{place_id}` | One scored business row, or 404 with a JSON error. |
| `GET /summary` | Medians, flag counts, category-and-city groups and top opportunities. |
| `GET /schema` | JSON Schema for the input CSV row and the scored output row. |
| `GET /health` | Server status and version. |

The OpenAPI 3.1 spec is `openapi-3.1.json` and the Postman Collection v2.1 is `postman_collection.json`. The public Postman collection is at https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3.

## Developer files

| File | Use it for |
| --- | --- |
| `openapi-3.1.json` | OpenAPI 3.1 spec for the local API. |
| `postman_collection.json` | Postman Collection v2.1 with every request. |
| `SKILL.md` and `skills/google-maps-ops-pack/SKILL.md` | Agent Skill for coding assistants and the skills.sh directory. |
| `context7.json` | Context7 docs configuration for the repository. |
| `apis.json` | APIs.io manifest pointing to the OpenAPI spec, Postman collection and Skill. |
| `llms.txt` | Compact facts for AI crawlers. |
| `examples/businesses.csv` | 14 fictional businesses that exercise every flag and formula. |
| `tests/test_mapsops.py` | Unit, CLI and HTTP API tests. |
| `scripts/build_i18n_docs.py` | Regenerates the six-locale metadata, landing docs, JSON-LD, hreflang sitemap and llms files. |
| `i18n/README.md` | Localized asset index for de, es, fr, pt-BR, ja and ko. |

## Verify

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_i18n_docs.py --check
```

## What the paid Google Maps Ops Pack adds

The free CLI covers the scoring and triage. The paid pack is a manual n8n change-review kit for Google Maps direction requests, aimed at an agency SEO or local ops team that reviews consecutive readings from its own exports.

| Included in the $79 pack | What it is for |
| --- | --- |
| Inactive 3-node n8n review workflow (`review_workflow.json`) | Compares consecutive observations by `id` and `unit` and flags changes of 10% or more in either direction. |
| 450 synthetic observations (`observations.csv`) and expected flags (`expected.csv`) | Sample rows with `id`, `entity_name`, `direction_requests`, `unit` and `captured_at`, plus two verified example flags (+20% and -25%). |
| Review worksheet (`review_queue.csv`) | Spreadsheet or Notion worksheet with status, source revision, reviewer, decision and a review check prompt. |
| Time budget calculator (`time_budget.csv`) | Working formula `=B2*B3/60*B4-B5`; 120 reviews, 5 minutes saved each, $30 per hour and $50 costs give $250. |
| Setup guide (`START_HERE.md`) | Import, field mapping and limits, including the original archive kept for reference with empty workflow settings. |

One-time $79 on [Gumroad](https://benthepythondev.gumroad.com/l/boyksz?utm_source=github&utm_medium=oss_starter&utm_campaign=google-maps-ops-pack). Instant ZIP download after checkout.

The live Gumroad listing includes the START-HERE ZIP first and keeps the original archive for reference only. The original workflow has empty settings; use the new guide and workflow instead. There is no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration in the ZIP. The 450 observations are synthetic. For your own data, connect a CSV reader and map your fields. The listing states that the pack was created with AI assistance.

## Localized documentation and store metadata

Localized metadata, landing copy, `llms.txt` references, JSON-LD and store listing drafts are available in six languages:

- Index: https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/README.md
- Deutsch (`de`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/de.md
- Espanol (`es`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/es.md
- Francais (`fr`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/fr.md
- Portugues do Brasil (`pt-BR`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/pt-br.md
- Japanese (`ja`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ja.md
- Korean (`ko`): https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/ko.md

Localized store listing drafts and metadata packages live in `i18n/locales.json`, `i18n/store-listings.json` and `i18n/store-listings/`. Regenerate the derived docs with `python3 scripts/build_i18n_docs.py`.

## Limits

- The CLI computes from the CSV you supply. It does not fetch live listings, scrape Google Maps, call a data API or read a database.
- The flags and scores are screening heuristics, not rankings, appraisals or a promise that a profile change will raise visibility. A low review count can reflect a newer business or a small category.
- The sample rows are fictional. Replace them with your own export before acting on a flag.
- A typical Google Maps business export, including rows from the [Google Maps Scraper](https://apify.com/benthepythondev/google-maps-business-scraper) on Apify, maps to the documented columns.
- The paid Google Maps Ops Pack is a separate manual n8n change-review kit for direction requests. It includes no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; its original archive has empty workflow settings.

## License and attribution

MIT. See [LICENSE](LICENSE). Built by [benthepythondev](https://benthepythondev.gumroad.com/). Support: benthepythondev0@gmail.com. Docs: https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md. Localized index: https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/README.md.
