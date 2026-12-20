# Stock Sentiment Intelligence Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Stock Sentiment Intelligence Ops Pack — Setup Playbook

- Vertical: `dev_data`
- Bundle format: `domain_workflow_v2` (`stock_sentiment_window_agg` v2.0)
- Included workflow: `stock-sentiment-intelligence-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `stock-sentiment-intelligence-ops-pack_sample_400.csv` (400 synthetic rows; columns: `ticker, source, window, timestamp, mentions, score`)
- Expected sample output: `stock-sentiment-intelligence-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `stock-sentiment-intelligence-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Groups observations by `(ticker, window)` and computes mention-weighted `weighted_score`, `sample_size`, and `score_change`.
- Empty observations (`mentions == 0` or missing score) return `weighted_score: null` (`empty_observation`) rather than fabricating a 0 score.

## Quickstart
1. Open n8n and import `stock-sentiment-intelligence-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample ticker observations` -> `Aggregate by ticker/window & guard empties` manually without credentials and compare output with `stock-sentiment-intelligence-ops-pack_expected_output.json`.
3. Replace `Sample ticker observations` with a CSV reader using `stock-sentiment-intelligence-ops-pack_sample_400.csv` or your own authorized export mapped to columns: `ticker, source, window, timestamp, mentions, score`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All tickers, mentions, and scores are synthetic. No market data feed, financial advice, or broker integration is included. No live feed, credentials, or vendor integration is included.
