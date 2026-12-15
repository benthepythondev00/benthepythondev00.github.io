# negkw-ops: free paid search negative keyword and CRO CLI

`negkw-ops` is a free, MIT-licensed Python command line tool for paid search and landing page work. It reads a Google Ads search term export (CSV or JSON), flags rows that spent money without converting or never earned a click, recommends exact and phrase negative keywords, checks them against an existing negative list, audits a local landing page HTML file against ten CRO checks, and models payback for the paid pack.

It is the free open-source starter for the [Paid Search Negative-Keyword & CRO Pack](https://benthepythondev.gumroad.com/l/bdogoth?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($69 one-time). The paid pack adds the importable n8n workflow, the 700-row sample dataset, the Notion dashboard blueprint, the ROI calculator CSV and the setup playbook. This CLI works on its own with no account, no API key and no network call.

- Live docs page: https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/paid-search-neg-keyword-cro-pack
- Buyer guide: https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/
- License: MIT
- Python: 3.11 or newer, standard library only
- Version: 1.0.0

## Quickstart

There is nothing to install.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack
python3 negkw_ops.py negatives examples/sample_search_terms.csv --existing examples/existing_negatives.txt --out out
```

The run prints one line of JSON and writes four files to `out/`:

```json
{"accepted": 21, "exact_candidates": 11, "flagged": 13, "out": "out", "phrase_candidates": 3, "rows_read": 22, "warnings_count": 2}
```

Audit without writing files:

```bash
python3 negkw_ops.py audit examples/sample_search_terms.csv --existing examples/existing_negatives.txt
```

Audit a landing page HTML file:

```bash
python3 negkw_ops.py cro examples/sample_landing.html
```

Model the pack payback assumptions:

```bash
python3 negkw_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `negatives INPUT --out DIR` | Write `flagged_terms.csv`, `clean_terms.csv`, `recommended_negatives.csv` and `report.json`. Supports `--existing`, `--min-cost`, `--max-cpa`, `--min-impressions` and `--strict`. |
| `audit INPUT` | Print the same report JSON without writing files. Supports the same thresholds and `--strict`. |
| `cro PAGE [--out FILE]` | Score a local HTML file on ten CRO checks and print JSON. Add `--strict` to exit 1 when any check fails. |
| `payback` | Compute monthly time value, payback days and first-year net from the pack defaults. Override with `--hours-saved-monthly`, `--hourly-rate`, `--saas-monthly`, `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a UTF-8 `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `search_terms`, `terms`, `items` or `data` array.

`--strict` on `negatives` or `audit` exits 1 when there are any warnings or flagged rows, after writing the outputs.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and punctuation ignored. Google Ads Search Terms Report exports and simpler spreadsheet exports both work.

| Canonical field | Accepted headers | Behavior |
| --- | --- | --- |
| `search_term` | `search_term`, `search term`, `search query`, `query`, `term`, `keyword`, `entity_name` | Lowercased and whitespace collapsed. Empty values are skipped with a `missing_search_term` warning. |
| `campaign` | `campaign`, `campaign name` | Copied to the outputs. |
| `ad_group` | `ad_group`, `ad group` | Copied to the outputs. |
| `match_type` | `match_type`, `match type` | Copied to the outputs. |
| `impressions` | `impressions`, `impr` | Parsed as a number. Blank is treated as missing. |
| `clicks` | `clicks` | Parsed as a number. |
| `cost` | `cost`, `spend`, `cost_usd`, `amount spent`, `metric_value` | Parsed as a decimal, currency symbols and commas removed. |
| `conversions` | `conversions`, `conv` | Parsed as a decimal, so fractional conversions work. |
| `currency` | `currency`, `currency code`, `curr` | Uppercased, defaults to `USD`. Non 3-letter codes add an `invalid_currency` warning. |

Non-numeric or negative values are never fatal. The field becomes empty on that row and a warning records the row, field, code and original value in `report.json`.

## Negative keyword rules

Each accepted row is checked against three rules. A row is flagged when at least one rule matches:

| Rule | Default trigger | Reason code |
| --- | --- | --- |
| Cost with no conversions | `cost >= 25` and `conversions == 0` | `cost_no_conversions` |
| CPA above target | `cost >= 25`, `conversions > 0` and `cost / conversions > 100` | `cpa_above_target` |
| High impressions with no clicks | `impressions >= 1000` and `clicks == 0` | `no_clicks` |

Override the thresholds with `--min-cost`, `--max-cpa` and `--min-impressions`.

Every flagged search term becomes an `Exact` negative candidate. Phrases of two or three words that appear in at least two different flagged search terms become `Phrase` candidates. Filler words (`a`, `an`, `the`, `and`, `or`, `for`, `to`, `of`, `in`, `on`, `at`, `my`, `your`, `me`, `how`, `is`, `are`, `with`) are ignored when building phrases. A three-word phrase is dropped when one of its two-word sub-phrases covers the exact same flagged terms, so the output avoids redundant suggestions.

Existing negatives passed with `--existing` are treated as whole-word phrases. A candidate is skipped and listed in `report.json` under `already_covered` when an existing negative appears inside it as a contiguous run of words.

## Output files

| File | Contents |
| --- | --- |
| `recommended_negatives.csv` | `negative`, `match_type`, `reason`, `wasted_cost`, `terms_count`, `evidence_terms`. Exact rows sort first, then by wasted cost descending and negative text. |
| `flagged_terms.csv` | Normalized flagged rows with impressions, clicks, cost, conversions, CPA, currency and reason codes. |
| `clean_terms.csv` | Normalized rows that triggered no rule. |
| `report.json` | Row counts, warning totals and list, totals, wasted cost, thresholds, recommendation counts, already-covered list, recommendations and attribution. |

Outputs are deterministic for the same input and flags.

## Sample run

The committed `examples/sample_search_terms.csv` has 22 rows and the optional `examples/existing_negatives.txt` lists two negatives already in the shared list. The run reads 22 rows, accepts 21, skips 1 row with an empty search term, records 2 warnings (`invalid_cost` and `missing_search_term`), flags 13 rows, leaves 8 clean rows and totals $1,494.00 of wasted spend. It recommends 11 exact negatives and 3 phrase negatives (`drain cleaning`, `emergency plumber`, `plumber austin`), and reports 2 exact candidates (`plumber salary`, `plumbing course online`) as already covered.

The run results are sample data for the CLI. They are not live Google Ads account data.

## CRO audit checks

`negkw_ops.py cro PAGE` parses the local HTML file and scores ten checks at 10 points each:

| Check | Pass condition |
| --- | --- |
| `title` | Title tag is 10 to 60 characters. |
| `meta_description` | Meta description is 50 to 160 characters. |
| `single_h1` | Exactly one `h1` element. |
| `primary_cta` | A button exists, or a link has call to action wording or a CTA style hook. |
| `short_form` | Five or fewer visible form fields. |
| `trust_signals` | Body text mentions a guarantee, refund, review, privacy, terms, security or licensing. |
| `mobile_viewport` | Viewport meta contains `width=device-width`. |
| `image_alts` | Every image has a non-empty `alt` attribute. |
| `contact_link` | A `mailto:`, `tel:` or contact link exists. |
| `structured_data` | A JSON-LD script block exists. |

The score is 0 to 100 with a status of `strong` (80 or above), `needs_work` (50 to 70) or `weak` (40 or below). This is a checklist, not a ranking score.

## Payback defaults

`python3 negkw_ops.py payback` uses the paid pack defaults: 14 hours saved per month, $65 hourly rate, $0 replaced SaaS cost and $69 one-time pack price.

| Metric | Default output |
| --- | --- |
| Monthly time value | $910.00 |
| Payback | 2.31 days (30.4375 days per month) |
| First-year net | $10,851.00 |

These are model outputs for the stated assumptions, not a promise of savings.

## Limits

- No scraping, no Google Ads API calls, no campaign changes, no auto-apply of negatives.
- No network calls, analytics or data upload. It reads local files or stdin and writes only where you point it.
- Negatives are recommendations for review. Search terms can have legitimate branded or seasonal intent, so check the evidence columns before applying them.
- The CRO command audits a local HTML file only and does not fetch a live URL or render JavaScript.

## Paid pack

The $69 one-time Paid Search Negative-Keyword & CRO Pack on Gumroad adds a 3-node n8n workflow, a 700-row sample CSV, a Notion dashboard blueprint, an ROI calculator CSV and a setup playbook:

- Checkout: https://benthepythondev.gumroad.com/l/bdogoth?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles
- Buyer guide (sample files and FAQ): https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/

This project is not affiliated with or endorsed by Google. Google Ads is a trademark of Google LLC.
