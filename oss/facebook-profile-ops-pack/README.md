# facebook-profile-ops: free Facebook profile audit CLI

`facebook-profile-ops` is a free, MIT-licensed Python command line tool that turns a Facebook Page or profile export (CSV or JSON) into a clean operations worklist. It validates rows, maps common export headers onto one schema, merges duplicate profiles, computes a 0-100 completeness score, engagement rate and grade, flags missing fields or stale activity, and serves the same rows from a local read-only JSON API.

It is the free open-source starter for the [Facebook Profile Ops Pack](https://benthepythondev.gumroad.com/l/kltowm?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($59 one-time). The paid pack adds the importable 3-node n8n workflow, a 400-row structured sample dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart setup playbook. This CLI works on its own with no account, no API key, no Facebook login and no network call.

Landing page and docs: https://benthepythondev00.github.io/facebook-profile-ops-pack/

## Quickstart

Requires Python 3.9 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/oss-facebook-profile-ops-pack.git
cd oss-facebook-profile-ops-pack
python3 facebook_profile_ops.py normalize examples/sample_profiles.csv --out reports
```

The run prints a one-line JSON summary and writes six files into `reports/`:

```json
{"accepted": 10, "duplicates": 2, "out": "reports", "rows_read": 12, "warnings_count": 1}
```

Check the data quality without writing files:

```bash
python3 facebook_profile_ops.py audit examples/sample_profiles.csv --as-of 2026-12-15
```

Model the pack's payback assumptions:

```bash
python3 facebook_profile_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `normalize INPUT --out DIR` | Write `profiles_enriched.csv`, `profiles.jsonl`, `notion_handoff.csv`, `duplicates.csv`, `report.json` and `report.md`. Add `--strict` to exit 1 when duplicates or warnings exist. |
| `audit INPUT` | Print the same report as JSON and write nothing. Supports `--strict`. |
| `serve INPUT --port 8765` | Start the local read-only JSON API. Supports `--host`, `--port`, `--as-of` and `--low-engagement-threshold`. |
| `payback` | Compute monthly value, payback days and first-year net from the pack defaults. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` and `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `profiles`, `items`, `data` or `records` array.

`--as-of YYYY-MM-DD` sets the snapshot date used for `days_since_last_post`. When omitted, the CLI uses the latest `captured_at` date in the input, or today in UTC if the input has none.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `profile_id` | `profile_id`, `id`, `page_id`, `entity_id`, `profile`, `user_id` | Blanks are derived from username, URL slug or name and reported as a `derived_profile_id` warning. |
| `profile_name` | `profile_name`, `name`, `entity_name`, `page_name`, `full_name` | Empty names are kept and flagged through completeness. |
| `username` | `username`, `handle`, `profile_username`, `userhandle`, `screen_name` | Leading `@` is stripped. |
| `profile_url` | `profile_url`, `url`, `page_url`, `link`, `profile_link`, `fb_url` | Facebook profile URLs are normalized to lowercase host and path; invalid URLs stop the run with the line number. |
| `category` | `category`, `page_category`, `type`, `industry` | Free text. Blank values trigger `missing_category`. |
| `source` | `source`, `origin`, `channel`, `list` | Free text. |
| `followers` | `followers`, `followers_count`, `fans`, `fan_count`, `follower_count`, `metric_value` | Whole number, zero or higher. Commas are accepted. |
| `likes` | `likes`, `likes_count`, `like_count` | Whole number, zero or higher. |
| `posts_count` | `posts_count`, `posts`, `post_count`, `total_posts` | Whole number, zero or higher. |
| `avg_post_reactions` | `avg_post_reactions`, `avg_reactions`, `avg_reacts`, `reactions_avg` | Non-negative number. |
| `avg_post_comments` | `avg_post_comments`, `avg_comments`, `comments_avg` | Non-negative number. |
| `avg_post_shares` | `avg_post_shares`, `avg_shares`, `shares_avg` | Non-negative number. |
| `verified` | `verified`, `is_verified`, `verification` | `yes`, `no` or a known alias. Anything else becomes `unknown` with an `unknown_verified` warning. |
| `website` | `website`, `website_url`, `site`, `web_url` | Must be an http or https URL with a dotted host. Invalid values raise the `invalid_website` flag. |
| `contact_email` | `contact_email`, `email`, `business_email`, `email_address` | Invalid values raise the `invalid_email` flag and do not count as a contact channel. |
| `phone` | `phone`, `phone_number`, `tel`, `telephone` | Counts as a contact channel when present. |
| `last_post_date` | `last_post_date`, `last_posted_at`, `last_post`, `latest_post`, `last_activity_date` | `YYYY-MM-DD` or an ISO timestamp. Bad dates stop the run with the line number. |
| `captured_at` | `captured_at`, `captured`, `snapshot_date`, `snapshot_at`, `as_of_date`, `date` | `YYYY-MM-DD` or an ISO timestamp. Used as the default snapshot date. |
| `currency` | `currency`, `curr` | Preserved as supplied. |
| `notes` | `notes`, `note`, `remark`, `comments` | Free text. |
| anything else | original header | Preserved in the enriched CSV and in the JSON `extra` object. |

The 5-column schema used by the Facebook Profile Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `profile_id`, `entity_name` to `profile_name`, `metric_value` to `followers`. See `examples/pack_schema_sample.csv`.

## Completeness score

The score adds up fixed weights for fields present on the profile:

| Component | Weight |
| --- | --- |
| `profile_url` present | 15 |
| `username` present | 10 |
| `category` present | 10 |
| `followers` greater than 0 | 10 |
| `posts_count` greater than 0 | 5 |
| Valid contact channel: website, email or phone | 15 |
| Last post within 30 days of `as_of` | 15 |
| Followers greater than 0 and at least one average engagement metric | 10 |
| `verified` is `yes` | 10 |

Grades: A 90-100, B 75-89, C 60-74, D 40-59, F below 40.

## Formulas

- `avg_interactions` = sum of the non-blank values in `avg_post_reactions`, `avg_post_comments` and `avg_post_shares`, rounded to 2 decimals. Blank when all three are blank.
- `engagement_rate_pct` = `avg_interactions / followers * 100`, rounded to 2 decimals. Blank when `followers` is missing or 0.
- `days_since_last_post` = `as_of - last_post_date` in days. Blank when `last_post_date` is blank.
- `completeness_score` = sum of the weights above. `grade` comes from the score bands.

## Flags

Flags are written in a fixed priority order as a comma-separated column in CSV and an array in JSON:

`missing_profile_url`, `missing_username`, `missing_category`, `missing_followers`, `missing_engagement_metrics`, `low_engagement`, `missing_contact`, `no_post_date`, `stale_profile`, `inactive_profile`, `unverified_profile`, `invalid_email`, `invalid_website`.

- `low_engagement` when an engagement rate is computable and below `--low-engagement-threshold` (default 1.0).
- `stale_profile` when the last post is 31 to 90 days before `as_of`; `inactive_profile` when it is more than 90 days before `as_of`; `no_post_date` when the date is blank.
- `missing_contact` when no valid website, valid email or phone is present.

## Duplicate handling

- Rows are matched on normalized profile URL, username (case-insensitive), profile id or, when none of those exist, profile name.
- The first row wins. Later matches are written to `duplicates.csv` with the row number, dropped profile id, kept profile id and the field that matched (`url`, `username`, `id` or `name`).
- Derived profile ids that collide get a `-2`, `-3` suffix.

## Output files

| File | Contents |
| --- | --- |
| `profiles_enriched.csv` | Every accepted profile with canonical, computed and extra columns. |
| `profiles.jsonl` | One JSON object per accepted profile, with `flags` as an array and `extra` for unmapped columns. |
| `notion_handoff.csv` | Nine Notion-friendly columns: Profile, Username, Category, Followers, Engagement Rate %, Completeness %, Grade, Flags, Profile URL. |
| `duplicates.csv` | Dropped duplicate rows and the profile that was kept. |
| `report.json` | Counts, averages, grade mix, flag counts, warnings and pack attribution. |
| `report.md` | Human-readable summary of the same report. |

## Local JSON API

Start the server on loopback and call any of these routes:

```bash
python3 facebook_profile_ops.py serve examples/sample_profiles.csv --port 8765
curl -sS http://127.0.0.1:8765/profiles?flag=low_engagement
curl -sS http://127.0.0.1:8765/profiles/FB-1001
curl -sS http://127.0.0.1:8765/summary
```

| Route | Description |
| --- | --- |
| `GET /profiles` | List scored profiles. Filters: `flag`, `category`, `grade`, `q`, `min_followers`, `max_followers`, `limit`, `offset`. |
| `GET /profiles/{profile_id}` | One profile or a JSON 404 with `profile_not_found`. |
| `GET /summary` | The same report as `report.json`. |
| `GET /schema` | Columns, flags, weights, grades, formulas and header aliases. |
| `GET /health` | `status`, profile count and snapshot date. |

The server is read-only, binds `127.0.0.1` by default and makes no outbound calls. `openapi-3.1.json` and `postman_collection.json` describe every route.

## Validation and exit codes

- Invalid numbers, negative values, non-whole counts, malformed dates, malformed profile URLs and rows without any identifier stop the run with the row line number and exit code 2 before any output file is written.
- Invalid emails, invalid websites and unknown `verified` values are kept as flags or warnings instead of stopping the run.
- `--strict` exits 1 when duplicate rows or warnings exist.

## Developer files

- `openapi-3.1.json`: OpenAPI 3.1 spec for the local API.
- `postman_collection.json`: Postman Collection v2.1 with requests and response tests.
- `SKILL.md`: Agent Skill for coding assistants and skills directories.
- `context7.json`: Context7 documentation configuration.
- `apis.json`: APIs.io manifest.
- `llms.txt`: plain-text reference for AI crawlers and assistants.
- `.github/workflows/ci.yml`: unit tests on Python 3.9 to 3.12.

## Limits

- The CLI computes from the export you supply. It does not log in to Facebook, call the Meta Graph API, scrape profiles, verify pages or refresh metrics.
- Scores and flags are transparent operational heuristics, not Meta ranking factors or verified compliance checks.
- Sample rows are fictional. Do not put personal data, access tokens or credentials in the CSV; export only the public fields your team already has rights to process.
- The paid pack is a separate one-time purchase and is not required for the CLI to work.
