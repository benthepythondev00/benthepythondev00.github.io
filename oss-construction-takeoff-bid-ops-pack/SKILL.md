---
name: construction-takeoff-bid-ops
description: "Validate a construction bid log CSV and calculate weighted pipeline, overdue and upcoming bid deadlines, win rate and takeoff margin with the local takeoffops CLI. Use when asked to track bids, bid deadlines or takeoff quantity x unit cost margins from a CSV; no upload, account or API key."
---

# Construction Takeoff & Bid Tracking (takeoffops)

A local, zero-dependency Python CLI that turns a bid log CSV into weighted pipeline value, a deadline queue with urgency bands, win rate and a takeoff cost versus bid value audit. It is the free open-source starter for the Construction Takeoff & Bid Tracking Ops Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack
- Guide: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack
- Paid ops pack ($139 one-time): https://benthepythondev.gumroad.com/l/noheb?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a construction bid log or estimating tracker CSV (from a spreadsheet, CRM export or the 550-row sample in the paid pack) and wants to:

- validate the bid log schema before importing it into another tool;
- calculate active bid value, weighted pipeline and win rate by stage;
- list overdue submissions and bids due in the next N days with urgency bands;
- compare quantity x unit cost takeoffs against estimated bid values and flag negative-margin or missing-breakdown rows.

Do not use it for PDF drawing measurement, takeoff quantity counting or invoicing. It is read-only analysis on a local CSV file.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-construction-takeoff-bid-ops-pack
python3 -m takeoffops validate templates/bid-log.csv --as-of 2026-12-15
python3 -m takeoffops pipeline templates/bid-log.csv --as-of 2026-12-15 --format json
python3 -m takeoffops deadlines templates/bid-log.csv --as-of 2026-12-15 --days 30
python3 -m takeoffops takeoff templates/bid-log.csv --as-of 2026-12-15 --format json
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-construction-takeoff-bid-ops-pack` if you want `takeoffops` on PATH.

## Input schema

Required columns: `id`, `entity_name`, `metric_value`, `currency`, `captured_at`.

Optional columns: `stage`, `due_date`, `probability_pct`, `estimator`, `takeoff_qty`, `unit`, `unit_cost`, `notes`.

Active stages are `invited`, `takeoff` and `submitted`; decided stages are `awarded` and `lost`. Active rows need `due_date` when the CSV includes that column. `takeoff_qty` and `unit_cost` must be set together or both blank. One currency per file. Use `--as-of YYYY-MM-DD` for reproducible results; without it the CLI uses today.

## Output

`pipeline --format json` returns `as_of`, `currency`, `stage_breakdown`, `active_bids`, `active_value`, `weighted_pipeline`, `due_soon_days`, `due_soon_count`, `due_soon_value`, `overdue_count`, `overdue_value`, `awarded_count`, `awarded_value`, `lost_count`, `lost_value`, `win_rate_pct` and `missing_takeoff_count`.

`deadlines --format json` returns `as_of`, `currency`, `window_days`, `count`, `value` and `rows`. Each row has `id`, `entity_name`, `stage`, `due_date`, `days_left`, `urgency`, `metric_value`, `currency`, `estimator` and `probability_pct`. Urgency is `overdue`, `critical` (within 3 days by default), `soon` (within 7 days) or `scheduled`.

`takeoff --format json` returns `currency`, `covered_count`, `missing_count`, `negative_margin_count`, `covered_estimated_value`, `total_takeoff_cost`, `total_margin`, `margin_pct` and `rows`. Each row has the takeoff inputs plus `takeoff_cost`, `margin`, `margin_pct` and `flag` (`negative_margin`, `missing_breakdown` or `ok`).

## Rules

- Weighted pipeline sums `metric_value * probability / 100` for active bids. Probability is the row's `probability_pct` when set, otherwise the stage default from `bid-config.json` (`invited` 10, `takeoff` 25, `submitted` 50).
- Overdue bids have a `due_date` before the as-of date. Due-soon bids fall between the as-of date and the due-soon window.
- Win rate is awarded bids divided by awarded plus lost bids; it is blank when no bid is decided.
- Takeoff cost is `takeoff_qty * unit_cost`. Margin is `metric_value - takeoff_cost`; negative margin rows are flagged before ok rows.
- `--config bid-config.json` overrides stage probabilities and deadline windows. Unknown keys are rejected.

## Boundaries

- Amounts use one currency and print with a dollar sign for USD or the currency code otherwise.
- The free starter reads local CSVs and prints Markdown, JSON, CSV or a table. It has no network code or telemetry.
- It does not perform PDF blueprint takeoff measurement. Pair it with Bluebeam, PlanSwift, Stack or your preferred measurement tool.
- The paid pack adds a 3-node n8n workflow, a 550-row sample dataset, a Notion workspace blueprint, an ROI spreadsheet calculator and a setup playbook.
