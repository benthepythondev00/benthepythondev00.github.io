# kpi-ops: free agency client KPI alerting CLI

`kpi-ops` is a free, MIT-licensed Python command line tool that reads agency client KPI exports from CSV or JSON, computes cost per lead from spend and leads, compares each row with its target CPL, flags bad data, and writes digest files you can route to n8n, Slack or email. It uses only the Python standard library and makes no network calls.

It is the free open-source starter for the [Agency Automated Client KPI & Alerting Pack](https://benthepythondev.gumroad.com/l/vqblwh?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($49 one-time). The paid pack adds the importable 4-node n8n workflow, the 300-row sample CSV, the Notion dashboard blueprint, the ROI calculator and the setup playbook. This CLI works on its own with no account, no API key and no hosted service.

## Quickstart

Requires Python 3.11 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/agency-client-reporting-pack
python3 kpi_ops.py evaluate examples/sample_kpis.csv --out out
```

The run prints a one-line JSON summary and writes six files to `out/`:

```json
{"accepted": 12, "breaches": 3, "duplicates": 0, "no_data": 1, "out": "out", "rows_read": 12, "warnings_count": 1, "warns": 4}
```

Inspect the report without writing files:

```bash
python3 kpi_ops.py audit examples/sample_kpis.csv
```

Model the pack's payback assumptions:

```bash
python3 kpi_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `evaluate INPUT --out DIR` | Write `normalized.csv`, `alerts.csv`, `alerts.json`, `report.json`, `slack_payload.json` and `email_digest.txt`. Add `--strict` to exit 1 when there are alerts, warnings or duplicates. |
| `audit INPUT` | Print the same JSON report to stdout and write nothing. Supports `--strict`. |
| `payback` | Compute monthly value, payback days and first-year net from the pack defaults. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly`, `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be an array or an object with a `rows`, `data`, `items`, `alerts`, `kpis` or `clients` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto eight canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `client_id` | `client_id`, `clientid`, `account_id`, `id`, `clientcode` | Missing ids become `ROW-0001`, `ROW-0002` and a warning is recorded. |
| `account_name` | `account_name`, `client_name`, `client`, `name`, `account` | Shown in alerts and digests. |
| `channel` | `channel`, `platform`, `source`, `network`, `medium` | Blank defaults to `Unspecified` with a warning. |
| `spend_usd` | `spend_usd`, `spend`, `ad_spend`, `cost_usd`, `cost` | Parsed as a decimal, rounded to 2 places. Missing, non-numeric and negative values are flagged. |
| `leads` | `leads`, `lead_count`, `conversions`, `leads_count` | Whole number, 0 or greater. Invalid and negative values are flagged. |
| `cpl_usd` | `cpl_usd`, `cpl`, `cost_per_lead`, `cost_per_lead_usd` | Optional. When spend and leads are valid, derived CPL is the source of truth and a difference over 1 cent is flagged as `cpl_mismatch`. |
| `target_cpl_usd` | `target_cpl_usd`, `target_cpl`, `cpl_target`, `max_cpl`, `target` | Required for an OK, WARN or BREACH state. Missing or non-positive values are flagged. |
| `alert_state` | `alert_state`, `alert`, `status`, `state` | Optional supplied state. The CLI recalculates it and records `alert_state_mismatch` when the supplied value differs. |

The 8-column schema used by the Agency Automated Client KPI & Alerting Pack (`client_id, account_name, channel, spend_usd, leads, cpl_usd, target_cpl_usd, alert_state`) maps directly. See `examples/pack_schema_sample.csv`.

## Alert states and thresholds

CPL ratio is `computed_cpl / target_cpl_usd`. Defaults are `--warn-ratio 1.0` and `--breach-ratio 1.2`.

| State | Rule |
| --- | --- |
| `OK` | Ratio is at or below `warn_ratio` (1.0). |
| `WARN` | Ratio is above `warn_ratio` and below `breach_ratio`. |
| `BREACH` | Ratio is at or above `breach_ratio` (1.2). |
| `NO_DATA` | Leads are 0 or CPL cannot be derived, so the row needs a manual look. |
| `UNKNOWN` | Target CPL is missing or invalid. |

`--breach-ratio` must be greater than `--warn-ratio`. A row with 0 leads is counted in the NO DATA totals and included in the Slack and email digests.

## Duplicate handling

Rows with the same `client_id` and `channel` (case-insensitive) are treated as one record. The first row wins and the later row is written to `report.json` under `duplicates` with the kept row number. A client with rows on different channels stays as multiple rows, and the report rolls them up under `clients`.

## Output files

| File | Contents |
| --- | --- |
| `normalized.csv` | Every accepted row in input order with derived CPL, variance percentage and recalculated state. |
| `alerts.csv` | Only non-OK rows, sorted BREACH, WARN, NO DATA, UNKNOWN, then client id and channel. |
| `alerts.json` | Machine digest with thresholds, summary, `alerts` and `grouped` buckets for n8n or a webhook. |
| `report.json` | Counts by state, warning totals by code, every warning and duplicate with its data row number, totals, per-client rollup and pack attribution. |
| `slack_payload.json` | Slack Block Kit payload with the summary, up to 15 rows per state, and an attribution context block. |
| `email_digest.txt` | Plain-text digest with a subject line, grouped alerts and attribution. |

Row numbers in `warnings` and `duplicates` are 1-based data rows; the header is not counted. The output is deterministic for the same input and thresholds: running the command twice produces byte-identical files.

## Payback defaults

`python3 kpi_ops.py payback` uses the same defaults as the pack's ROI calculator: 5 hours saved per week, $85 blended hourly rate, $149 per month replaced SaaS cost, $49 one-time pack price, and 52 weeks per year.

| Metric | Default output |
| --- | --- |
| Monthly time value | $1,841.67 |
| Monthly benefit | $1,990.67 |
| Payback | 0.74 days |
| First-year net after pack price | $23,839.00 |

These are model inputs you control. Replace them with your own numbers with the CLI flags.

## What the free CLI does not do

- It does not scrape ad platforms or call Google Ads, Meta, Slack or email APIs. You feed it a CSV or JSON export and route the digest files yourself.
- It does not store data. Every command reads local files and writes only to the directory you pass with `--out`.
- It does not replace a reporting dashboard. It evaluates rows and prepares alert payloads for your existing n8n workflow or scheduler.
- It does not bundle the paid pack's n8n workflow, 300-row sample dataset, Notion dashboard blueprint, ROI calculator CSV or setup playbook.

## Tests

From the repository root:

```bash
python3 -m unittest tests.test_agency_client_reporting_oss_starter
```

The Playwright page check is in `e2e/agency-client-reporting-oss.spec.ts`.

## Paid pack

If you want the importable 4-node n8n workflow, the 300-row schema-check CSV, the Notion dashboard blueprint, the ROI calculator and the quickstart playbook, the one-time $49 pack is on Gumroad:

- [Agency Automated Client KPI & Alerting Pack, $49 one-time](https://benthepythondev.gumroad.com/l/vqblwh?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)
- Buyer guide with sample previews: https://listingrail.com/packs/agency-client-kpi-alerting/

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
