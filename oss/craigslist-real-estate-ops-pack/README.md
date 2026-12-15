# cl-ops: free Craigslist real estate ops starter CLI

`cl-ops` is a free, MIT-licensed Python command line tool for Craigslist real estate ops. It reads a CSV or JSON export of FSBO homes, rentals, rooms and sublets, maps common header aliases, removes duplicate listings, computes a neighborhood-and-bedroom median price, flags deals and possible scam rows, scores each lead from 0 to 100, and writes files ready for n8n, Notion and a spreadsheet.

It is the free open-source starter for the [Craigslist Real Estate Ops Pack](https://benthepythondev.gumroad.com/l/vsdwj?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($99 one-time). The paid pack adds the importable 3-node n8n workflow, the 600-row sample dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the setup playbook. This CLI works on its own with no account, API key or network call.

## Quickstart

Requires Python 3.11 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/craigslist-real-estate-ops-pack
python3 craigslist_ops.py normalize examples/sample_listings.csv --out out
```

The run prints a one-line JSON summary and writes five files to `out/`:

```json
{"accepted": 19, "deals": 1, "duplicates": 2, "out": "out", "rows_read": 21, "scam_flags": 1, "warnings_count": 4}
```

Audit without writing files:

```bash
python3 craigslist_ops.py audit examples/sample_listings.csv
```

Check the 5-column schema from the paid pack (`id, entity_name, metric_value, currency, captured_at`):

```bash
python3 craigslist_ops.py audit examples/pack_schema_sample.csv
```

Model the payback assumptions for the $99 pack:

```bash
python3 craigslist_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `normalize INPUT --out DIR` | Write `listings.jsonl`, `n8n_webhook.json`, `notion.csv`, `duplicates.csv` and `report.json`. Add `--strict` to exit 1 when there are duplicates or warnings. |
| `audit INPUT` | Print the same report as JSON and write nothing. Supports `--strict`. |
| `payback` | Compute weekly and monthly time value, payback days and first-year net from the pack price. Override with `--hours-saved-weekly`, `--hourly-rate` and `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `listings`, `items` or `data` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto twelve canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `listing_id` | `listing_id`, `id`, `post_id`, `cl_id`, `craigslist_id` | Missing ids become `ROW-0001`, `ROW-0002`, and so on. |
| `title` | `title`, `entity_name`, `name`, `headline`, `post_title`, `listing_title` | Empty values are allowed and score lower. |
| `url` | `url`, `link`, `post_url`, `listing_url`, `listing_link` | Normalized for deduplication: lowercased, scheme removed, trailing slash removed, fragment dropped. |
| `price` | `price`, `metric_value`, `rent`, `amount`, `monthly_rent`, `rent_amount` | Parses `$2,500/mo`, `2,300/month`, `1,200` and decimals. Non-numeric or non-positive values are dropped and flagged `invalid_price`. |
| `bedrooms` | `bedrooms`, `beds`, `bedroom_count`, `br`, `beds_baths`, `bedrooms_bathrooms` | `studio` becomes `0`. A leading number is read, so `2 bd` and `1BR` work. Unparseable text is flagged `invalid_bedrooms`. |
| `neighborhood` | `neighborhood`, `area`, `district`, `community`, `locale` | Primary median group key. |
| `city` | `city`, `location`, `site`, `craigslist_city`, `region` | Used in the median group key and the fallback. |
| `category` | `category`, `type`, `listing_type`, `section`, `post_type` | Maps to `rental`, `sale` or `other`. Unknown values are flagged `unknown_category`. |
| `posted_at` | `posted_at`, `captured_at`, `posted`, `date`, `created_at`, `timestamp`, `listed_at` | ISO 8601. Timezone-aware values are converted to UTC with a `Z` suffix; naive values are treated as UTC. Invalid values are flagged `invalid_timestamp`. |
| `contact` | `contact`, `email`, `phone`, `reply_email`, `contact_info` | Any non-empty value counts for the lead score. |
| `currency` | `currency`, `curr` | Uppercased, defaults to `USD`. Anything other than a 3-letter code is flagged `invalid_currency`. |
| `source` | `source`, `channel`, `origin` | Defaults to `import`. |

The 5-column schema used by the Craigslist Real Estate Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `listing_id`, `entity_name` to `title`, `metric_value` to `price`. See `examples/pack_schema_sample.csv`.

## Categories

| Canonical category | Accepted aliases |
| --- | --- |
| `rental` | `apa`, `apartment`, `apartments`, `apt`, `apts`, `rental`, `rentals`, `rent`, `roo`, `room`, `rooms`, `sub`, `sublet`, `sublets`, `vac`, `vacation`, `vacationrental`, `housing` |
| `sale` | `rea`, `re`, `fsbo`, `forsale`, `sale`, `house`, `home`, `condo`, `condos`, `townhome`, `townhouse`, `realestate` |
| `other` | blank, `other`, `unknown` |

A blank category maps to `other` with no warning, so the generic 5-column pack schema loads cleanly.

## Duplicate handling

- A row whose normalized URL matches an earlier row is dropped with reason `url`.
- Otherwise a row whose `listing_id` matches an earlier row, ignoring case, is dropped with reason `listing_id`.
- A row with neither a URL nor a listing id is matched on title, neighborhood, price and category, with reason `title_price`.
- The first row wins. Dropped rows are written to `duplicates.csv` with the kept listing id and are not counted in `listings.jsonl`, `n8n_webhook.json` or `notion.csv`.

## Median, deal and scam rules

- A row is a comparable only when it has a valid price and bedrooms, and its category is `rental` or `sale`.
- Placeholder floors match the paid data workflow: rentals under $300 and sale listings under $25,000 are excluded from the comparison pool.
- The primary group is `(neighborhood, city, bedrooms)`. When that group has fewer than 5 comparable rows, the CLI falls back to `(city, bedrooms)`.
- When both groups have fewer than 5 comparables, `price_vs_median_pct` is `null` and the row is neither a deal nor a scam flag.
- `price_vs_median_pct` is `(price - median) / median * 100`, rounded to one decimal place.
- A row is a deal when `price_vs_median_pct` is at or below `--deal-threshold` (default `-20`) and is not flagged as a possible scam.
- A row at or below `-50` percent is flagged `possible_scam` and is kept out of the deals list so a human reviews it first.

## Lead score

The score is deterministic and capped at 100:

| Signal | Points |
| --- | --- |
| Price at or below -35% vs median | 40 |
| Price at or below -20% vs median | 30 |
| Price at or below -10% vs median | 20 |
| Price below median | 12 |
| Price at or above median | 5 |
| No median available | 0 |
| Contact present | 15 |
| URL present | 10 |
| Bedrooms known | 10 |
| Neighborhood known | 10 |
| Valid posted timestamp | 10 |
| Title present | 5 |
| Category is `rental` or `sale` | 5 |

## Output files

| File | Contents |
| --- | --- |
| `listings.jsonl` | One normalized listing per line, including `median_group`, `group_median`, `price_vs_median_pct`, `possible_scam`, `is_deal` and `lead_score`. |
| `n8n_webhook.json` | Object with `generated_by`, `deal_threshold_pct`, `count` and a `deals` array sorted by lead score, ready for a webhook node. |
| `notion.csv` | Headers `Listing ID, Title, Price, Currency, Bedrooms, Neighborhood, Category, Price vs Median %, Lead Score, Deal, Possible Scam, Posted At, URL`. |
| `duplicates.csv` | Row number, listing id, kept listing id, reason, URL and title for every dropped duplicate. |
| `report.json` | Counts, warnings by code, category and currency totals, deal and scam counts, median groups and the paid pack attribution. |

`listings.jsonl`, `n8n_webhook.json`, `notion.csv`, `duplicates.csv` and `report.json` are deterministic for the same input. Running the command twice produces byte-identical files.

## Sample run

`examples/sample_listings.csv` has 21 rows: 7 Mission District 1-bedroom rentals (median $2,400), 5 Castro 2-bedroom rentals (median $3,200), a Noe Valley row that uses the city fallback (median $3,150), an FSBO sale listing, an Oakland room, a duplicate URL, a duplicate listing id and four malformed rows.

| Result | Value |
| --- | --- |
| Rows read | 21 |
| Accepted | 19 |
| Duplicates dropped | 2 |
| Warnings | 4 (`invalid_price` 2, `unknown_category` 1, `invalid_timestamp` 1) |
| Deals | 1 (CL-1006, $1,650, -31.3% vs $2,400) |
| Possible scam flags | 1 (CL-1007, $1,100, -54.2%) |

`examples/pack_schema_sample.csv` has 6 rows in the pack's 5-column schema. All 6 are accepted with 0 warnings and 0 deals because the schema has no bedrooms or neighborhood column.

## Payback defaults

`python3 craigslist_ops.py payback` uses 5 hours saved per week, $75 per hour, a $99 one-time pack price and 52 weeks per year. These are model inputs you control, not measured results.

| Metric | Default output |
| --- | --- |
| Weekly time value | $375.00 |
| Monthly time value | $1,625.00 |
| Payback | 1.85 days |
| First-year net after pack price | $19,401.00 |

## What the free CLI does not do

- It does not scrape Craigslist or call the Apify Actor. Bring your own CSV or JSON export, or run the [Craigslist Real Estate Scraper](https://apify.com/benthepythondev/craigslist-real-estate-scraper) and pass its dataset file in.
- It does not send messages, post to Craigslist, call a Notion API or call n8n. It writes local files for those tools to pick up.
- It does not store data. Every command reads local files or stdin and writes only to the directory passed with `--out`.
- It does not bundle the paid pack's n8n workflow, 600-row sample dataset, Notion template, ROI spreadsheet or playbook.

## Tests

From the repository root:

```bash
python3 -m unittest tests.test_craigslist_real_estate_ops_pack
```

## Paid pack

If you want the importable 3-node n8n workflow, the 600-row schema-check CSV, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart playbook, the one-time $99 pack is on Gumroad:

- [Craigslist Real Estate Ops Pack, $99 one-time](https://benthepythondev.gumroad.com/l/vsdwj?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)
- Related free guide: https://benthepythondev00.github.io/how-to-get-craigslist-real-estate-listings-data.html
- Related n8n template: https://benthepythondev00.github.io/n8n-craigslist-price-alert-template.html

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
