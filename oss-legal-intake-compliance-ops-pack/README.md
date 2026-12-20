# intakeops: free legal intake backlog review CLI

`intakeops.py` is a free, MIT-licensed Python 3.9+ command line tool that validates legal intake backlog observations from CSV or JSON, groups readings by id and unit, compares consecutive readings, flags changes at or above 10 percent in either direction, routes incomplete matter intake submissions and serves the reviewed rows from a local read-only JSON API. It uses only the Python standard library and needs no account, API key or network call.

This is the free open-source starter for the [Legal Intake & Compliance Ops Pack](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-legal-intake-compliance-ops-pack) ($129 one-time, sold on Gumroad as Legal intake backlog review for n8n, manual kit). The paid manual kit adds 400 synthetic observations, an inactive 3-node n8n workflow with four built-in observations that run without credentials, an expected CSV with two flags, a matter intake review worksheet, a time budget calculator and a setup guide. It reviews exported counts only and does not include a live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. The CLI works on its own.

- Source: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/legal-intake-compliance-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-legal-intake-compliance-ops-pack/legal-intake-compliance-ops
- Install the agent skill: `npx skills add benthepythondev00/oss-legal-intake-compliance-ops-pack --skill legal-intake-compliance-ops`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 1.0.0 (verified 2026-12-20)

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys, no data upload.
- **Same review rule as the paid kit.** `intakeops.py review` compares consecutive readings by `id` and unit and flags changes of 10 percent or more in either direction. The committed sample reproduces the listing example: Intake team 1 starts at 60 cases, rises to 72 (+20%), stays flat, then falls to 54 (-25%).
- **Matter intake routing.** `intakeops.py route` applies the published worksheet formula to each submission: duplicate=1 goes to Duplicate, an incomplete form goes to Form, a missing owner goes to Assign, and everything else goes to Review. It also reports shared matter references and expected queue mismatches.
- **Safe with bad data.** Invalid numbers, missing columns, naive timestamps, duplicate submission ids and conflicting values at one timestamp stop the run with the line number and exit code 2 before any output file is written. Exact duplicate observations are skipped and counted.
- **The paid pack 5-column schema loads directly.** `id, entity_name, metric_value, currency, captured_at` works as-is with `currency` used as the unit when `unit` is absent.
- **Local JSON API.** `intakeops.py serve` exposes `/health`, `/schema`, `/summary`, `/observations`, `/observations/{id}`, `/series` and `/changes` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow reviews a CSV on a schedule or manual run and uploads the CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack.git
cd oss-legal-intake-compliance-ops-pack
python3 intakeops.py review examples/intake_team_sample.csv --threshold 10 --csv reports/flags.csv --md reports/summary.md --json reports/report.json
python3 intakeops.py review examples/sample_observations.csv --threshold 10 --quiet
python3 intakeops.py route examples/intake_worksheet.csv --csv reports/queues.csv --md reports/queues.md --json reports/queues.json
python3 intakeops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50
python3 intakeops.py serve examples/intake_team_sample.csv --port 8765
```

On the included 4-row intake team example, the review reports:

```text
# Legal Intake Backlog Change Review

- Threshold: 10%
- Observations: 4
- Series: 1
- Comparisons: 3
- Material changes: 2
- Within threshold: 1
- Duplicate observations skipped: 0
- Increases: 1, decreases: 1
- Top increase: intake-team-1 +20.00%
- Top decrease: intake-team-1 -25.00%

| ID | Entity | Unit | Captured at | Previous | Metric value | Change % |
| --- | --- | --- | --- | --- | --- | --- |
| intake-team-1 | Intake team 1 | cases | 2026-12-02T09:00:00Z | 60 | 72 | +20.00% |
| intake-team-1 | Intake team 1 | cases | 2026-12-04T09:00:00Z | 72 | 54 | -25.00% |
```

`reports/flags.csv` matches `examples/expected_flags.csv`:

```csv
id,entity_name,metric_value,unit,captured_at,previous,change_percent
intake-team-1,Intake team 1,72,cases,2026-12-02T09:00:00Z,60,20
intake-team-1,Intake team 1,54,cases,2026-12-04T09:00:00Z,72,-25
```

The 12-row `examples/sample_observations.csv` uses the paid pack 5-column schema and has 11 unique observations, 3 series, 8 comparisons, 5 material changes (2 increases, 3 decreases), 3 within threshold and 1 duplicate skipped. It includes exact +10.00% and -10.00% boundary cases. The committed files in `examples/` are verified by the tests and fail if any number drifts.

## Commands

| Command | What it does |
| --- | --- |
| `review INPUT [--threshold PCT] [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Validate observations and flag material percent changes. Writes the flags CSV, Markdown review and JSON report when paths are given. `--strict` exits 1 when at least one material change is flagged. |
| `route INPUT [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Route incomplete matter intake submissions to Duplicate, Form, Assign or Review. `--strict` exits 1 when a submission needs a follow-up queue or an `expected_queue` does not match. |
| `budget INPUT [--set LABEL=VALUE ...] [--json PATH] [--quiet]` | Resolve a raw-grid CSV workbook with cell references and the `+ - * /` operators. Override inputs by row label. |
| `serve INPUT [--port 8765] [--threshold PCT]` | Serve validated observations, series summaries and material changes from a local read-only JSON API on 127.0.0.1. |
| `scaffold DIR [--force]` | Copy the example CSV files into a workspace directory. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv`, `.json` or `.jsonl` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `observations`, `submissions`, `data` or `items` array.

## Input schema for review

The file needs a header row (or matching keys in JSON). Header names are matched case-insensitively, with spaces, hyphens and slashes treated as underscores. Required columns are `id`, `metric_value` and `captured_at`. Optional columns are `entity_name`, `unit` and `currency`.

| Column | Accepted headers | Notes |
| --- | --- | --- |
| `id` | `id`, `series_id`, `record_id`, `intake_team_id`, `queue_id`, `entity_id` | Stable across readings. Combined with `unit` to form one series. |
| `metric_value` | `metric_value`, `value`, `metric`, `pending_reviews`, `cases`, `count`, `amount` | Finite number greater than 0. Plain, comma grouped or dollar prefixed values accepted. |
| `captured_at` | `captured_at`, `timestamp`, `captured`, `date`, `time`, `snapshot_date`, `snapshot_at`, `recorded_at` | `YYYY-MM-DD` or an ISO 8601 datetime with a time zone (`Z` or `+/-HH:MM`). Naive datetimes are rejected. |
| `entity_name` | `entity_name`, `name`, `label`, `title`, `entity`, `team_name` | Display name, held constant inside one series. Defaults to `id`. |
| `unit` | `unit`, `metric_unit`, `measure` | Unit for the reading, for example `cases`. Defaults to `currency` when blank or absent, then `default`. |
| `currency` | `currency`, `curr`, `currency_code` | Uppercased and used as the unit only when `unit` is blank or absent. |

The paid kit's 5-column schema (`id, entity_name, metric_value, currency, captured_at`) loads directly with `currency` as the unit. See `examples/pack_schema_sample.csv`. Extra columns are ignored.

## What `review` computes

- Readings are grouped by `(id, unit)` and ordered by `captured_at` in UTC.
- Each consecutive pair is one comparison. `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals.
- A change is material when its absolute percent change is at or above `--threshold` (default 10) in either direction. The threshold is inclusive, so +10.00% and -10.00% are flagged.
- `direction` is `increase`, `decrease` or `flat`.
- Duplicate rows with the same `id`, `unit`, `captured_at`, `entity_name` and `metric_value` are skipped and counted. Conflicting values at one timestamp in a series stop the run with the line number and exit code 2.
- An `entity_name` change inside one series stops the run with the line number and exit code 2.

## Matter intake routing worksheet

`route` reads the worksheet columns `submission`, `matter_ref`, `duplicate`, `form_complete`, `owner_assigned` and an optional `expected_queue`. Flag fields accept `0` or `1` (also `true`/`false` and `yes`/`no`).

The queue rule matches the worksheet formula `=IF(C2=1,"Duplicate",IF(D2=0,"Form",IF(E2=0,"Assign","Review")))`:

| Condition, checked in order | Queue |
| --- | --- |
| `duplicate = 1` | `Duplicate` |
| otherwise `form_complete = 0` | `Form` |
| otherwise `owner_assigned = 0` | `Assign` |
| otherwise | `Review` |

On the committed `examples/intake_worksheet.csv`, the four submissions route to one submission each in Duplicate, Form, Assign and Review, across three matter references (`M01` is shared by `S01` and `S02`). The output CSV matches `examples/expected_queues.csv`.

- Submission ids are unique keys; a repeated submission id stops the run with the line number and exit code 2.
- Every matter reference is grouped and counted. Rows in a matter with more than one submission carry the `shared_matter` flag.
- If `expected_queue` is present, each computed queue is compared with it and a mismatch adds the `expected_mismatch` flag and increments `expected_mismatches`.
- Flags are written in a fixed order as a comma-separated column in CSV and an array in JSON: `duplicate_submission`, `incomplete_form`, `unassigned_owner`, `shared_matter`, `expected_mismatch`.

This worksheet routes paperwork only. It does not perform a conflicts check, verify identity, establish compliance or decide whether to open a matter.

## Output files

| File | Contents |
| --- | --- |
| `review --csv PATH` | Material changes only, with columns `id,entity_name,metric_value,unit,captured_at,previous,change_percent`. |
| `review --md PATH` | Markdown review with counts, top changes and a table of material changes. |
| `review --json PATH` | Object with `generated_by`, `product`, `threshold_percent`, `summary`, `series`, `changes` and `attribution`. |
| `route --csv PATH` | Routed submissions with columns `submission,matter_ref,duplicate,form_complete,owner_assigned,queue,expected_queue,flags`. |
| `route --md PATH` | Markdown routing summary and table. |
| `route --json PATH` | Object with `generated_by`, `product`, `summary`, `matters`, `rows` and `attribution`. |
| `budget --json PATH` | Object with `generated_by`, `workbook`, `formula`, resolved `values` and `attribution`. |

All outputs are deterministic for the same input. The JSON review report omits the full observation list; use the local API or your input file for row-level data.

## Local HTTP API

Start a read-only server over your observations:

```bash
python3 intakeops.py serve examples/intake_team_sample.csv --port 8765
```

Then call it:

```bash
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/schema
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/observations
curl -sS http://127.0.0.1:8765/observations/intake-team-1
curl -sS http://127.0.0.1:8765/series
curl -sS http://127.0.0.1:8765/changes
```

The server binds to `127.0.0.1` by default. It has no authentication and is meant for local automation, not public hosting. Unknown paths return JSON 404, and non-GET methods return JSON 405 with `allowed: ["GET"]`. The OpenAPI 3.1 spec is [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is [postman_collection.json](postman_collection.json). Import the collection, set `baseUrl` to your local server, and send the requests. A public copy lives in the [Postman workspace](https://www.postman.com/benthepythondev0/legal-intake-compliance-ops-pack-starter/overview).

## Time budget workbook

`budget` reads a raw CSV grid like a spreadsheet, addressing cells by column letter and row number. The committed template is:

```csv
input,value
monthly_reviews,120
minutes_saved,0
hourly_cost_usd,30
monthly_expenses_usd,0
net_usd,=B2*B3/60*B4-B5
```

`python3 intakeops.py budget examples/time_budget_template.csv --set minutes_saved=5 --set monthly_expenses_usd=50` returns `net_usd: 250.0`. Only numbers, cell references, parentheses and `+ - * /` are accepted. Circular references and other operations stop with exit code 2. The paid kit includes its own time budget calculator CSV.

## Sample files

- `examples/intake_team_sample.csv`: 4 fictional readings for Intake team 1 (60, 72, 72, 54 cases), the same arithmetic example shown on the product listing.
- `examples/expected_flags.csv`: the two material changes for Intake team 1 (+20% and -25%), used by the tests to verify the CLI.
- `examples/sample_observations.csv`: 12 fictional rows in the paid pack 5-column schema, containing 3 series, one duplicate export row, material and small changes and exact +10% and -10% boundary cases.
- `examples/pack_schema_sample.csv`: 3 fictional rows in the 5-column schema `id, entity_name, metric_value, currency, captured_at`.
- `examples/intake_worksheet.csv`: the 4-row matter intake routing worksheet.
- `examples/expected_queues.csv`: routed output for the worksheet.
- `examples/time_budget_template.csv`: raw-grid time budget template.
- `examples/sample_flags.csv`, `examples/sample_review.json`, `examples/sample_review_summary.md`: output generated from `examples/sample_observations.csv`.
- `examples/sample_route_report.json`, `examples/sample_route_summary.md`: output generated from `examples/intake_worksheet.csv`.

## Use it in a GitHub Action

Copy [.github/workflows/legal-intake-review.yml](.github/workflows/legal-intake-review.yml) into your repository, point it at your own CSV, and run it manually or on a schedule. It reviews observations, routes the worksheet example and uploads the reports as build artifacts.

## FAQ

### What is a legal intake backlog review?

A legal intake backlog review turns pending matter inquiries into one next administrative step. It checks whether a submission is a duplicate of an existing record, whether the intake form and owner are complete, and whether counts by team or queue moved by a material amount since the previous reading. `intakeops.py` performs those checks on rows you supply.

### Does `intakeops.py` connect to n8n, a court system or a live legal intake feed?

No. It reads only the CSV or JSON file you pass in and makes no network calls. The paid kit is a manual n8n review kit; both the kit and this starter state that no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.

### How does the 10 percent change rule work?

Readings are grouped by `id` and unit and sorted by `captured_at` in UTC. For each consecutive pair, `change_percent = (metric_value - previous) / previous * 100`, rounded half-up to 2 decimals. A change is flagged when its absolute percent change is at or above `--threshold` (default 10) in either direction, including exactly +10% or -10%.

### What does the matter intake routing worksheet do?

It applies the published spreadsheet formula to the columns `submission`, `matter_ref`, `duplicate`, `form_complete` and `owner_assigned`: duplicate first, then missing form, then missing owner, otherwise Review. It reports shared matter references and checks an optional `expected_queue` column. It routes paperwork only and cannot perform a conflicts check or establish compliance.

### Is the sample data real?

No. Every sample row is fictional and uses invented ids and timestamps. Do not include client names, case files, personal data, access tokens or credentials in a CSV.

## Limits

- The starter computes only from the file you supply. It does not perform a conflicts check, verify identities, check bar rules, provide legal advice, send client communications, connect to a practice-management system or change live intake settings.
- A flagged change is a signal to review. Check staffing and queue age before reallocating reviews, and inspect the underlying rows before acting.
- The paid n8n workflow is a separate file and is not bundled here. The time budget resolver accepts only cell references, numbers, parentheses and `+ - * /`; it is not a full spreadsheet engine.
- Not affiliated with n8n, Gumroad, Notion or any legal software vendor. All names are trademarks of their owners.

## Files

`intakeops.py`, `README.md`, `SKILL.md`, `skills/legal-intake-compliance-ops/SKILL.md`, `llms.txt`, `openapi-3.1.json`, `postman_collection.json`, `context7.json`, `apis.json`, `LICENSE`, `.gitignore`, `examples/intake_team_sample.csv`, `examples/expected_flags.csv`, `examples/sample_observations.csv`, `examples/pack_schema_sample.csv`, `examples/intake_worksheet.csv`, `examples/expected_queues.csv`, `examples/time_budget_template.csv`, `examples/sample_flags.csv`, `examples/sample_review.json`, `examples/sample_review_summary.md`, `examples/sample_route_report.json`, `examples/sample_route_summary.md`, `tests/test_intakeops.py`, `.github/workflows/ci.yml` and `.github/workflows/legal-intake-review.yml`.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
python3 intakeops.py review examples/intake_team_sample.csv --threshold 10 --csv reports/flags.csv --quiet
diff -u examples/expected_flags.csv reports/flags.csv
```

## Attribution

- Live product and checkout ($129 one-time): https://benthepythondev.gumroad.com/l/umnkgs?utm_source=github_oss&utm_medium=readme_footer&utm_campaign=oss-legal-intake-compliance-ops-pack
- Source and docs: https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack
- Postman workspace: https://www.postman.com/benthepythondev0/legal-intake-compliance-ops-pack-starter/overview
- OpenAPI 3.1: https://raw.githubusercontent.com/benthepythondev00/oss-legal-intake-compliance-ops-pack/main/openapi-3.1.json
- Agent skill: https://raw.githubusercontent.com/benthepythondev00/oss-legal-intake-compliance-ops-pack/main/SKILL.md
- Support: benthepythondev0@gmail.com
