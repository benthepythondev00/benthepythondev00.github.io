---
name: agency-client-kpi-alerting-pack
description: Free CLI that evaluates agency client KPI rows (CSV or JSON), computes cost per lead from spend and leads, compares each row with its target CPL, flags bad data, and writes normalized CSV, alerts JSON, a Slack Block Kit payload and an email digest. Use when an agency team needs a repeatable weekly KPI alert check before client calls or an n8n alerting workflow.
---

# Agency Automated Client KPI & Alerting Pack (free starter CLI)

`kpi-ops` is a Python 3.11+ standard-library CLI that turns agency client KPI exports into alert digests. No account, API key or network call.

- Free CLI and docs: https://benthepythondev00.github.io/oss/agency-client-reporting-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/agency-client-reporting-pack
- Paid pack ($49 one-time, 4-node n8n workflow, 300-row sample, Notion blueprint, ROI calculator, setup playbook): https://benthepythondev.gumroad.com/l/vqblwh?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a client KPI export with spend, leads and target CPL columns and needs to know which accounts are OK, WARN or BREACH before a weekly call, or wants a clean JSON payload to send to Slack, email or n8n. It supports the pack's 8-column schema (`client_id, account_name, channel, spend_usd, leads, cpl_usd, target_cpl_usd, alert_state`).

Not for: scraping ad platforms, sending messages, hosting a dashboard, or replacing a reporting SaaS with client logins.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/agency-client-reporting-pack
python3 kpi_ops.py evaluate path/to/kpis.csv --out kpi-ops-out
```

The command prints a one-line JSON summary and writes `normalized.csv`, `alerts.csv`, `alerts.json`, `report.json`, `slack_payload.json` and `email_digest.txt` into `kpi-ops-out/`.

Audit only, no files written:

```bash
python3 kpi_ops.py audit path/to/kpis.csv
```

Model payback for the pack assumptions (5 hours saved per week, $85 per hour, $149 per month SaaS replaced, $49 pack price):

```bash
python3 kpi_ops.py payback
```

Add `--strict` to `evaluate` or `audit` to exit 1 when there are alerts, warnings or duplicates. Override thresholds with `--warn-ratio` (default 1.0) and `--breach-ratio` (default 1.2).

## Input fields

Aliases accepted (case-insensitive): `client_id` (`account_id`, `id`), `account_name` (`client_name`, `client`, `name`), `channel` (`platform`, `source`, `network`), `spend_usd` (`spend`, `ad_spend`, `cost`), `leads` (`lead_count`, `conversions`), `cpl_usd` (`cpl`, `cost_per_lead`), `target_cpl_usd` (`target_cpl`, `cpl_target`, `max_cpl`, `target`), `alert_state` (`alert`, `status`, `state`).

CPL is derived from `spend_usd / leads` when both are valid. A supplied `cpl_usd` is used only when CPL cannot be derived, and a difference over 1 cent is flagged as `cpl_mismatch`.

## Output

- `alerts.json` has `thresholds`, `summary`, `alerts` and `grouped` buckets (`BREACH`, `WARN`, `NO_DATA`, `UNKNOWN`) plus pack attribution.
- `report.json` has `state_counts`, `warning_counts`, `warnings`, `duplicates`, `totals`, per-client rollup and thresholds.
- `slack_payload.json` is a Block Kit message with a summary and up to 15 rows per state.
- `email_digest.txt` is a plain-text digest with a subject line.

## Limits

- No scraping, no ad-platform API calls, no message sending, no persistent storage.
- Rows with the same `client_id` and `channel` are deduplicated; the first row wins and the later one is listed under `duplicates`.
- Zero-lead rows become `NO_DATA`; missing or invalid targets become `UNKNOWN`; neither is guessed.
- Output is deterministic for the same input and thresholds.

## Attribution

The paid sibling pack is the Agency Automated Client KPI & Alerting Pack, $49 one-time: https://benthepythondev.gumroad.com/l/vqblwh?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
