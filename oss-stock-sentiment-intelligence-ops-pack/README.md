# Stock Sentiment Intelligence Ops Pack, open-source starter

`sentimentops` is a local Python CLI for analysts and data teams watching stock chatter. Point it at a CSV of ticker sentiment observations and it validates the rows, calculates a mentions-weighted sentiment index for a window against the prior window, ranks tickers by index and momentum, and builds an explainable alert queue. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Live docs page: https://benthepythondev00.github.io/oss-stock-sentiment-intelligence-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-stock-sentiment-intelligence-ops-pack
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-16)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-stock-sentiment-intelligence-ops-pack
python3 -m sentimentops validate templates/sentiment.csv --as-of 2026-12-16
python3 -m sentimentops analyze templates/sentiment.csv --as-of 2026-12-16
python3 -m sentimentops entities templates/sentiment.csv --as-of 2026-12-16 --sort delta
python3 -m sentimentops alerts templates/sentiment.csv --as-of 2026-12-16 --band medium
```

Create a fresh workspace from the sample data and config:

```bash
python3 -m sentimentops scaffold ~/sentimentops-workspace
```

Install the `sentimentops` command with pip if you prefer:

```bash
python3 -m pip install ./oss-stock-sentiment-intelligence-ops-pack
sentimentops analyze sentiment.csv --as-of 2026-12-16
```

The sample CSV in `templates/sentiment.csv` contains 20 synthetic observations for 6 fictional tickers dated for a 2026-12-16 snapshot. Replace it with an export that uses the columns below.

## Data sources and accepted CSV layouts

### Actor exports measure attention

Save the [public CSV](https://listingrail.com/datasets/files/stock-sentiment-intelligence.csv) as `actor.csv` or download a full dataset CSV from the [Stock Sentiment Intelligence actor](https://apify.com/benthepythondev/stock-sentiment-intelligence). Keep the original headers. Use a date that covers your export.

```bash
python3 -m sentimentops validate actor.csv --as-of 2026-12-16
python3 -m sentimentops entities actor.csv --as-of 2026-12-16 --sort mentions
python3 -m sentimentops alerts actor.csv --as-of 2026-12-16 --format json
```

The actor derives `sentiment_signal` from changes in 24-hour mentions and rank. Even a surge in complaints can produce `STRONG_BULLISH`. The CLI recognizes `ticker`, `scraped_at` and `sentiment_signal` together with `mentions_24h_ago` or `rank_change`. Keep at least one of those last two columns. If you remove both markers, the three ordinary labels are interpreted as explicit sentiment.

All five actor labels (`STRONG_BULLISH`, `BULLISH`, `NEUTRAL`, `BEARISH`, `STRONG_BEARISH`) appear as `momentum_signal` on the latest snapshot. Mentions, rank and coverage still drive alerts. Sentiment fields stay unavailable (`null` in JSON, blank in CSV, `n/a` in tables) unless you supply independent scores. Only scored rows enter the index and its weights. The actor's 24-hour changes describe that snapshot, even with `--days 7`. Fallback mention and rank comparisons require the same actor source in both windows.

### Explicit sentiment inputs

| Field | Accepted column names | Required |
| --- | --- | --- |
| Ticker | `ticker` or `entity_name` | One of them |
| Timestamp | `scraped_at` or `captured_at` | One of them |
| Observation score | `sentiment_signal` (`BULLISH`, `NEUTRAL`, `BEARISH`) or `sentiment_score` / `metric_value` (-100 to 100) | One of them |
| Mentions weight | `mentions_24h` or `mentions` | No, defaults to 1 |
| Display name | `name` | No, falls back to the ticker |
| Source | `source` | No, identifies the feed |
| Rank | `rank`, `rank_24h_ago` | No |
| Mention change | `mention_change_pct` | No, calculated from mentions when a prior value exists |
| Engagement | `engagement_ratio` | No |
| Row id | `id` | No, must be unique when present |

The paid pack's 400-row dataset (`id`, `entity_name`, `metric_value`, `currency`, `captured_at`) also loads directly: `entity_name` maps to the ticker and `metric_value` is used as the observation score.

Timestamps accept `YYYY-MM-DD` or ISO 8601 datetimes. Timezone-aware values are converted to UTC before the date is compared with `--as-of`. Extra columns such as `upvotes_24h` are ignored.

### Comparing weekly article counts

The index uses every scored row in each window. Displayed mentions use **one latest snapshot per ticker**. The output key `mentions_24h` also carries the `mentions` alias in its original units. `total_mentions_current` sums those latest values across tickers. With one row per article and `mentions=1`, two windows can show 1 versus 1 even if one has many more articles.

For weekly volume, deduplicate article matches per ticker first. Write one row per ticker per week with the UTC week end, mean signed score on the -100 to 100 scale and match count. Omit `mention_change_pct` so the CLI compares those counts.

```bash
python3 -m sentimentops entities tests/fixtures/weekly.csv --as-of 2026-09-14 --days 7
```

In the [fictional weekly input](tests/fixtures/weekly.csv), AURG goes from 40 to 60 matches (+50%) and from -12.50 to +17.50 (+30 points). These counts measure ticker matches. The same article may cover several tickers. The CLI subtracts rounded indices and uses Python rounding. Use the original score sums and counts for full-precision changes.

## What it calculates

| Metric | Formula or rule |
| --- | --- |
| Observation score | Explicit labels map to `100` for bullish, `0` for neutral, `-100` for bearish. A numeric `sentiment_score` or `metric_value` takes precedence. Actor labels never supply a score. |
| Ticker sentiment index | Mean observation score in the current window weighted by `mentions_24h` (weight `1` when the column is blank). If every weight is zero, the plain mean is used. |
| Prior index and delta | The same weighted mean over the prior window; delta is current minus prior, rounded to 2 decimals. |
| Direction | `new` with no prior observations, `rising` at +5 or more, `falling` at -5 or less, otherwise `flat` (thresholds configurable). |
| Label | `bullish` at +25 or higher, `bearish` at -25 or lower, otherwise `neutral`. |
| Mention change | `mention_change_pct` from the latest observation, or computed from latest versus prior-window mentions when the column is blank. |
| Rank gain | `rank_24h_ago - rank` from the latest observation, or prior-window rank minus current rank when that column is blank. Positive means the ticker moved up. |
| Alert score | Deterministic 0-100 weighted sum of the alert signals below. Bands are `high` at 60+, `medium` at 30 to 59, `low` below 30. |

Window definition: the current window is the `days` calendar days ending on and including `--as-of` (default 7). The prior window is the same number of days immediately before it.

### Verified sample result (2026-12-16)

The committed sample report in [examples/sample-report.md](examples/sample-report.md) is generated from the committed CSV. The unit tests recompute it and fail if any number drifts.

| Metric | Sample value |
| --- | --- |
| Tickers tracked | 6 |
| Observations (all / current / prior) | 20 / 11 / 9 |
| Weighted sentiment index (current) | +41.64 |
| Weighted sentiment index (prior) | +40.45 |
| Index change | +1.19 |
| Bullish / neutral / bearish tickers | 3 / 2 / 1 |
| Alerts (high / medium / low) | 1 / 2 / 3 |
| Average mentions (latest snapshot) | 167.50 |
| Total mentions (latest snapshot) | 1,005 |
| Top rising ticker | CDRA (+50.00) |
| Top falling ticker | BRVQ (-200.00) |

## Alert scoring

Every ticker with observations in the current window gets an alert row with its signals printed. The default weights are below; edit `templates/alert-config.json` or pass `--config alert-config.json` to change weights, thresholds or band cutoffs. The config parser rejects unknown keys so typos fail loudly.

| Signal | Default points |
| --- | --- |
| Sentiment index at or below -50 | 35 |
| Sentiment index at or below -25 (when not already at -50 or lower) | 20 |
| Sentiment index fell 20 or more points against the prior window | 30 |
| Mentions up 100% or more | 20 |
| Rank up 5 or more places | 15 |
| Both bullish and bearish observations in the current window | 15 |
| Mentions down 50% or more | 10 |
| Fewer than 2 observations in the window | 10 |

Each row also prints a plain next step: review negative drivers, check the bearish chatter, verify the positive catalyst, compare sources, confirm a rank jump, re-check low chatter, collect another snapshot, or no action.

## Commands

| Command | Purpose |
| --- | --- |
| `sentimentops validate FILE --as-of DATE` | Check headers, timestamps, scores, numbers, duplicates and required fields |
| `sentimentops analyze FILE --as-of DATE [--days N] [--format markdown\|json]` | Print the summary, movers, ticker table and alert queue |
| `sentimentops entities FILE --as-of DATE [--days N] [--sort score\|delta\|mentions\|ticker] [--label bullish\|neutral\|bearish] [--format table\|json\|csv]` | List tickers with index, change, mentions, rank gain and sources |
| `sentimentops alerts FILE --as-of DATE [--days N] [--band low\|medium\|high] [--format table\|json\|csv]` | Rank tickers by alert score with signals and next steps |
| `sentimentops scaffold DIR [--force]` | Copy the sample CSV, alert config and workspace README |

`--as-of` defaults to today. Pass a fixed date when you need reproducible output.

## Sample files

- `templates/sentiment.csv`: 20 synthetic observations for 6 fictional tickers dated around 2026-12-16
- `templates/alert-config.json`: editable alert weights, thresholds and bands
- `examples/sample-report.md`: full Markdown report
- `examples/sample-analysis.json`: machine-readable summary, highlights and top alerts
- `examples/sample-entities.json`: ticker ranking for the 7-day window
- `examples/sample-alerts.json`: full alert ranking with signals

All tickers and companies in the bundled sample are fictional and the numbers exist to verify the schema and formulas. The tool is an operations utility, not investment advice.

## Tests

```bash
cd oss-stock-sentiment-intelligence-ops-pack
python3 -m unittest discover -s tests -v
```

The test suite covers schema validation, both accepted CSV layouts, hand-calculated weighted indexes, alert scores, CLI exit codes, JSON and CSV shapes, scaffold behavior and the committed sample outputs.

## Free CLI vs paid ops pack

The starter is free and MIT licensed. It runs locally from a CSV and gives you the calculation engine and audit trail.

The paid [Stock Sentiment Intelligence Ops Pack](https://benthepythondev.gumroad.com/l/wacqv?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles) ($59 one-time, Gumroad Merchant of Record) adds the rollout pieces:

- Importable 3-node n8n workflow (`stock-sentiment-intelligence-ops-pack_workflow.json`)
- 400-row synthetic sample dataset (`stock-sentiment-intelligence-ops-pack_sample_400.csv`) with `id`, `entity_name`, `metric_value`, `currency` and `captured_at` columns
- Notion workspace blueprint (`NOTION_TEMPLATE.md`)
- ROI spreadsheet calculator (`stock-sentiment-intelligence-ops-pack_calculator.csv`)
- Quickstart setup playbook (`PLAYBOOK.md`)

Use the free CLI first. Buy the pack when you want the dataset, the importable workflow and the Notion, ROI and playbook templates without building them yourself. The Gumroad page is the only checkout.

## FAQ

**Does sentimentops send my data anywhere?**
No. It reads the CSV from local disk and prints to stdout. There is no network code, telemetry, login or API key.

**Which CSV formats work?**
Exports with `ticker` or `entity_name`, a timestamp column, and either `sentiment_signal` or a numeric score (`sentiment_score` or `metric_value`). The full actor export loads as attention data. The paid pack supplies numeric scores.

**How is the ticker index weighted?**
Each scored observation contributes its score times `mentions_24h` (weight 1 when mentions are blank). Divide by the sum of those weights. If all weights are zero, the plain mean is used. Without scores the index is unavailable.

**How are mentions and rank changes found?**
The latest observation per ticker in the current window supplies the display values. `mention_change_pct` and rank gain come from that row when present, otherwise they are calculated from the latest observation in the prior window.

**Are the sample tickers real?**
No. All 6 tickers, company names and values are fictional and exist to verify the schema, formulas and tests for a 2026-12-16 snapshot.

**Does the free starter run on a schedule?**
No. The free starter is the local Python CLI. The paid pack adds the importable 3-node n8n workflow, the 400-row dataset, a Notion blueprint, an ROI calculator and a setup playbook.

## License

MIT. See [LICENSE](LICENSE).
