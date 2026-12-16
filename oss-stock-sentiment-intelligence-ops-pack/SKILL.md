---
name: stock-sentiment-intelligence-ops
description: "Validate stock sentiment observation CSVs, calculate a mentions-weighted sentiment index against the prior window, rank tickers and score alert priority locally with the sentimentops CLI. No upload, account or API key."
---

# Stock Sentiment Intelligence Ops (sentimentops)

A local, zero-dependency Python CLI that turns a stock sentiment observation CSV into a weighted ticker index, momentum ranking and an explainable alert queue. It is the free open-source starter for the Stock Sentiment Intelligence Ops Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-stock-sentiment-intelligence-ops-pack
- Docs: https://benthepythondev00.github.io/oss-stock-sentiment-intelligence-ops-pack/
- Paid ops pack ($59 one-time): https://benthepythondev.gumroad.com/l/wacqv?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a CSV of stock or crypto chatter observations (a Stock Sentiment Intelligence actor export, a warehouse export or the paid pack's dataset) and wants to:

- validate ticker, timestamp, signal, mention and rank columns before loading the file elsewhere;
- calculate a mentions-weighted sentiment index per ticker for a window and compare it with the prior window;
- rank tickers by sentiment, momentum, mentions or name;
- get an explainable alert score and next step for each ticker;
- keep the whole review on a local machine with no upload.

Do not use it for live trading, order placement or investment advice. It is read-only analysis on a local file.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-stock-sentiment-intelligence-ops-pack
python3 -m sentimentops validate templates/sentiment.csv --as-of 2026-12-16
python3 -m sentimentops analyze templates/sentiment.csv --as-of 2026-12-16 --format json
python3 -m sentimentops entities templates/sentiment.csv --as-of 2026-12-16 --sort delta
python3 -m sentimentops alerts templates/sentiment.csv --as-of 2026-12-16 --band medium --format json
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-stock-sentiment-intelligence-ops-pack` if you want `sentimentops` on PATH.

## Input schema

Required alias groups (any one column from each group):

- ticker: `ticker` or `entity_name`
- timestamp: `scraped_at` or `captured_at` (ISO date or datetime, timezone values converted to UTC)
- explicit sentiment or actor momentum as described below. For explicit sentiment use `sentiment_signal` (`BULLISH`, `NEUTRAL`, `BEARISH`) or `sentiment_score` / `metric_value` from -100 to 100

Optional columns: `name`, `source`, `mentions_24h` (or `mentions`), `rank`, `rank_24h_ago`, `mention_change_pct`, `engagement_ratio`, `id` (unique when present). Extra columns such as `upvotes_24h` are ignored.

Keep the full actor header. The CLI recognizes `ticker`, `scraped_at` and `sentiment_signal` with `mentions_24h_ago` or `rank_change`. All five actor labels, including `STRONG_BULLISH` and `STRONG_BEARISH`, describe mention and rank momentum. Read them in `momentum_signal` and sort by mentions. Only independently scored rows enter sentiment calculations. Unavailable indices are null in JSON.

Mention totals sum the latest snapshot per ticker. For weekly article counts, provide one row per ticker per week with the week end, mean signed score and count in `mentions`. See `tests/fixtures/weekly.csv`.

Use `--as-of YYYY-MM-DD` for reproducible results. Without it the CLI uses today. `--days` sets the current and prior window length (default 7).

## Output

`analyze --format json` returns `as_of`, `window_days`, `metrics`, highlights (`top_bullish`, `top_bearish`, `top_rising`, `top_falling`, `biggest_mention_surge`), `top_alerts` and `alert_rule_version`. Metrics include observation counts, weighted index for current and prior windows, overall delta, bullish/neutral/bearish ticker counts, alert counts, average and total mentions.

Each ticker row has `ticker`, `name`, `sentiment_index`, `prior_sentiment_index`, `sentiment_delta`, `direction`, `label`, `latest_signal`, `observations`, `mentions_24h`, `mention_change_pct`, `rank`, `rank_gain`, `engagement_ratio` and `sources`.

Each alert row adds `alert_score`, `alert_band`, `next_step` and `signals` (reason and points).

## Alert rules

Default weights: sentiment index at or below -50 adds 35; at or below -25 adds 20; sentiment drop of 20 or more points adds 30; mentions up 100% or more adds 20; rank gain of 5 or more adds 15; both bullish and bearish observations in the window add 15; mentions down 50% or more adds 10; fewer than 2 observations adds 10. The score caps at 100. Bands are high (60+), medium (30-59) and low (0-29).

Override weights, thresholds and bands with `--config alert-config.json`. Unknown config keys are rejected.

## Boundaries

- Scores and indexes are deterministic arithmetic on the rows you supply. The tool does not fetch Reddit, news, prices or quotes.
- The free starter does not schedule runs, write to Google Sheets or write to Notion. The paid Stock Sentiment Intelligence Ops Pack provides the importable 3-node n8n workflow, the 400-row synthetic dataset, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.
- Sample data in the repository is synthetic and fictional. Output is not investment advice.
