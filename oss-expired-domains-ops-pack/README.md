# Expired Domains Ops Pack: free domain expiry and status split CLI

`domain_ops.py` is a free, MIT-licensed Python 3.9+ command line tool and local JSON API that validates domain registry snapshot exports from CSV or JSON, groups snapshots by domain and `observed_date`, compares the latest status with the previous snapshot and splits each domain into `upcoming_expiry`, `status_changed`, `past_expiry_status_unconfirmed` or `monitored_unchanged`. Every result keeps `available_confirmed: false` with the note that an expiration date alone never establishes registration availability. It also resolves the raw-grid time budget workbook and serves the split result from a local read-only HTTP API. It uses only the Python standard library and needs no account, API key or network call.

This is the free open-source starter for the [Expired Domains Ops Pack](https://benthepythondev.gumroad.com/l/yvjml?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-expired-domains-ops-pack) ($59 one-time, V2 Domain Expiry and Status Split kit). The paid V2 kit adds 400 synthetic rows across 300 unique domains, an inactive 3-node n8n workflow (`expired-domains-ops-pack_workflow_v2.json`), 3 verified reference results (`alpha.example`, `beta.example`, `gamma.example`), a Notion workspace blueprint, a spreadsheet calculator (`=C2*C4/60` and `=C6*C3-C5`) and a setup playbook. All domains and dates in the samples are synthetic. No WHOIS/RDAP query tool, registrar purchase integration, live feed, credentials or vendor integration is included. The CLI works on its own.

- Source: https://github.com/benthepythondev00/oss-expired-domains-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops
- Install the agent skill: `npx skills add benthepythondev00/oss-expired-domains-ops-pack --skill expired-domains-ops`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 2.0.0 (verified 2026-12-20)

## Why use it

- **One command, no dependencies.** Python 3.9+ standard library only. No pip install, no account, no keys, no data upload.
- **Same split rule as the paid V2 workflow.** `domain_ops.py split` groups snapshots by domain, orders them by `observed_date`, compares the latest status with the previous snapshot and applies the published 30-day window. The committed `examples/reference_sample.csv` has 5 rows across 3 domains and reproduces the 3 verified reference results.
- **Expiry dates never confirm availability.** Every result sets `available_confirmed` to `false` and carries the note `Expiration date alone never establishes registration availability.` The CLI never calls a registrar, WHOIS or RDAP service.
- **Safe with bad data.** Invalid domains, dates and statuses, missing columns and conflicting snapshots at one domain and `observed_date` stop the run with the line number and exit code 2 before any output file is written. Exact duplicate snapshots are skipped and counted.
- **Time budget workbook.** `domain_ops.py budget` resolves the paid calculator formulas `=C2*C4/60` (hours saved per month) and `=C6*C3-C5` (net monthly savings) from a raw CSV grid with overrides by row label.
- **Local JSON API.** `domain_ops.py serve` exposes `/health`, `/schema`, `/summary`, `/domains`, `/domains/{domain}`, `/buckets` and `/snapshots` for n8n, Postman or your own scripts.
- **Runs in CI.** The included GitHub Actions workflow splits a CSV on a schedule or manual run and uploads the CSV, Markdown summary and JSON as artifacts.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-expired-domains-ops-pack.git
cd oss-expired-domains-ops-pack
python3 domain_ops.py split examples/reference_sample.csv --upcoming-days 30 --csv reports/domains.csv --md reports/summary.md --json reports/report.json
python3 domain_ops.py split examples/sample_snapshots.csv --quiet
python3 domain_ops.py budget examples/time_budget_template.csv --set monthly_records=600 --set minutes_saved_per_record=1 --set monthly_cost_usd=50
python3 domain_ops.py serve examples/reference_sample.csv --port 8765
```

On the included 5-row reference sample, `split` reports:

```text
# Expired Domains Ops Pack: Domain Expiry and Status Split

- Upcoming window: 30 days
- Rows read: 5
- Unique snapshots: 5
- Domains: 3
- Duplicate snapshots skipped: 0
- upcoming_expiry: 1
- status_changed: 1
- past_expiry_status_unconfirmed: 1
- monitored_unchanged: 0
- Needs review: 3
- Results with available_confirmed true: 0

| Domain | Bucket | Previous status | Current status | Expiry date | Days to expiry | Available confirmed |
| --- | --- | --- | --- | --- | --- | --- |
| alpha.example | upcoming_expiry | active | active | 2026-12-25 | 6 | false |
| beta.example | status_changed | active | pending_delete | 2026-12-10 | -9 | false |
| gamma.example | past_expiry_status_unconfirmed |  | active | 2026-12-01 | -18 | false |

Expiration date alone never establishes registration availability. Verify live registrar availability separately.
```

`reports/domains.csv` matches `examples/expected_reference.csv`:

```csv
domain,bucket,previous_status,current_status,expiry_date,days_to_expiry,available_confirmed,availability_note
alpha.example,upcoming_expiry,active,active,2026-12-25,6,false,Expiration date alone never establishes registration availability.
beta.example,status_changed,active,pending_delete,2026-12-10,-9,false,Expiration date alone never establishes registration availability.
gamma.example,past_expiry_status_unconfirmed,,active,2026-12-01,-18,false,Expiration date alone never establishes registration availability.
```

The 17-row `examples/sample_snapshots.csv` covers all four buckets and boundary cases. It has 16 unique snapshots across 9 domains, 1 duplicate snapshot skipped, 3 `upcoming_expiry`, 2 `status_changed`, 2 `past_expiry_status_unconfirmed` and 2 `monitored_unchanged` domains, with 7 domains needing review. The committed files in `examples/` are verified by the tests and fail if any number drifts.

## Commands

| Command | What it does |
| --- | --- |
| `split INPUT [--upcoming-days DAYS] [--csv PATH] [--md PATH] [--json PATH] [--quiet] [--strict]` | Validate snapshots and split domains into the four buckets. Writes the domains CSV, Markdown summary and JSON report when paths are given. `--strict` exits 1 when at least one domain is outside `monitored_unchanged`. |
| `budget INPUT [--set LABEL=VALUE ...] [--json PATH] [--quiet]` | Resolve a raw-grid CSV workbook with cell references, parentheses and the `+ - * /` operators. Override input rows by their parameter label. |
| `serve INPUT [--port 8765] [--upcoming-days DAYS]` | Serve the split result from a local read-only JSON API on `127.0.0.1`. |
| `scaffold DIR [--force]` | Copy the example CSV and JSON files into a workspace directory. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv`, `.json` or `.jsonl` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `snapshots`, `domains`, `data` or `items` array.

## Input schema

The file needs a header row (or matching keys in JSON). Header names are matched case-insensitively, with spaces, hyphens and slashes treated as underscores. Required columns are `domain`, `observed_date`, `status` and `expiry_date`. Extra columns are ignored.

| Column | Accepted headers | Notes |
| --- | --- | --- |
| `domain` | `domain`, `domain_name`, `host`, `name`, `entity_name` | Lowercased, scheme and path removed, leading `www.` removed, trailing dot removed, IDN converted to ASCII. Invalid or empty values stop the run with the line number. |
| `observed_date` | `observed_date`, `snapshot_date`, `observed`, `observed_at`, `date` | Required `YYYY-MM-DD` calendar date. |
| `status` | `status`, `registry_status`, `domain_status`, `state` | Trimmed and lowercased, for example `active`, `pending_delete` or `inactive`. Empty values stop the run. |
| `expiry_date` | `expiry_date`, `expiration_date`, `expires`, `expiry`, `expiration` | Required `YYYY-MM-DD` calendar date. |

The paid V2 sample schema is `domain, observed_date, status, expiry_date`. See `examples/reference_sample.csv`.

## What `split` computes

- Rows are grouped by normalized domain and ordered by `observed_date` in ascending order.
- For each domain, the latest snapshot is the current snapshot and the second latest snapshot is the previous snapshot. A domain with one snapshot has `previous_status: null`.
- `days_to_expiry = expiry_date - observed_date` in days, using the latest snapshot.
- Bucket precedence, checked in order:
  1. The latest two snapshots have different statuses: `status_changed`.
  2. Otherwise `days_to_expiry` is below 0: `past_expiry_status_unconfirmed`.
  3. Otherwise `days_to_expiry` is at or below `--upcoming-days` (default 30): `upcoming_expiry`.
  4. Otherwise: `monitored_unchanged`.
- Every result has `available_confirmed: false` and `availability_note: "Expiration date alone never establishes registration availability."`.
- Exact duplicate snapshots for one domain and `observed_date` are skipped and counted. Conflicting status or `expiry_date` values at one domain and `observed_date` stop the run with the line number and exit code 2.
- Results are sorted by domain. Output columns are `domain`, `bucket`, `previous_status`, `current_status`, `expiry_date`, `days_to_expiry`, `available_confirmed` and `availability_note`.

## Output files

| File | Contents |
| --- | --- |
| `split --csv PATH` | One row per domain with the 8 output columns above. |
| `split --md PATH` | Markdown summary with counts, bucket totals and a table of domains. |
| `split --json PATH` | Object with `generated_by`, `product`, `pack`, `upcoming_days`, `summary`, `domains` and `attribution`. |
| `budget --json PATH` | Object with `generated_by`, `workbook`, `formula`, `hours_formula`, resolved `values` and `attribution`. |

All outputs are deterministic for the same input.

## Local HTTP API

Start a read-only server over your snapshot export:

```bash
python3 domain_ops.py serve examples/reference_sample.csv --port 8765
```

Then call it:

```bash
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/schema
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/domains
curl -sS "http://127.0.0.1:8765/domains?bucket=upcoming_expiry"
curl -sS "http://127.0.0.1:8765/domains?status=active&q=alpha"
curl -sS http://127.0.0.1:8765/domains/alpha.example
curl -sS http://127.0.0.1:8765/buckets
curl -sS http://127.0.0.1:8765/snapshots
```

The server binds to `127.0.0.1` by default. It has no authentication and is meant for local automation, not public hosting. Unknown paths return JSON 404, invalid query values return JSON 400 and non-GET methods return JSON 405 with `allowed: ["GET"]`. The OpenAPI 3.1 spec is [openapi-3.1.json](openapi-3.1.json) and the Postman Collection v2.1 is [postman_collection.json](postman_collection.json). Import the collection, set `baseUrl` to your local server, and send the requests. A public copy lives in the [Postman workspace](https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview).

## Time budget workbook

`budget` reads a raw CSV grid like a spreadsheet, addressing cells by column letter and row number. The committed `examples/time_budget_template.csv` matches the paid calculator layout:

```csv
section,parameter,default_value,formula_or_notes
Inputs,monthly_records,400,Expected records processed per month
Inputs,hourly_analyst_rate_usd,65.00,Blended ops team hourly cost
Inputs,minutes_saved_per_record,0,Enter measured minutes saved per observation
Inputs,monthly_cost_usd,0,Include subscriptions and review time
Model,hours_saved_per_month,=C2*C4/60,Records times minutes divided by 60
Summary,net_monthly_savings_usd,=C6*C3-C5,Labor savings less ongoing cost
```

`python3 domain_ops.py budget examples/time_budget_template.csv --set monthly_records=600 --set minutes_saved_per_record=1 --set monthly_cost_usd=50` returns `hours_saved_per_month: 10.0` and `net_monthly_savings_usd: 600.0`. Only numbers, cell references, parentheses and `+ - * /` are accepted. Circular references, formula overrides and other operations stop with exit code 2.

## Sample files

- `examples/reference_sample.csv`: the 5-row built-in sample from the paid V2 workflow across `alpha.example`, `beta.example` and `gamma.example`.
- `examples/expected_reference.json`: the 3 verified reference results as a JSON array, matching the paid expected output.
- `examples/expected_reference.csv`: the CSV split output for the reference sample.
- `examples/sample_snapshots.csv`: 17 fictional rows across 9 domains covering all four buckets, boundary days 0, 30 and 31, status change precedence, duplicate snapshot skipping and multiple snapshots.
- `examples/sample_domains.csv`, `examples/sample_report.json`, `examples/sample_summary.md`: committed outputs generated from `examples/sample_snapshots.csv`.
- `examples/time_budget_template.csv`: raw-grid time budget workbook using the paid calculator formulas.

## Use it in a GitHub Action

Copy [.github/workflows/expiry-split.yml](.github/workflows/expiry-split.yml) into your repository, point it at your own CSV, and run it manually or on a schedule. It splits snapshots, resolves the time budget sample and uploads the reports as build artifacts.

## FAQ

### What is the Expired Domains Ops Pack domain expiry and status split?

It is an offline domain candidate triage rule that sorts domain registry snapshots into `upcoming_expiry`, `status_changed`, `past_expiry_status_unconfirmed` or `monitored_unchanged`. It groups snapshots by domain, orders them by `observed_date`, compares the latest status with the previous snapshot and uses a 30-day upcoming window. Every result keeps `available_confirmed: false` because an expiration date alone never establishes registration availability.

### Does an expiry date mean the domain is available to register?

No. An expiration date alone never establishes registration availability. Every result sets `available_confirmed` to `false` and includes the availability note. The CLI does not include a WHOIS/RDAP query tool or registrar purchase integration; verify live registrar availability separately before you act on a domain.

### How does the split decide each bucket?

A status change between the latest two snapshots becomes `status_changed`. Otherwise an expiry date before the observed date becomes `past_expiry_status_unconfirmed`, an expiry date within `--upcoming-days` (default 30 days) becomes `upcoming_expiry`, and later unchanged domains stay in `monitored_unchanged`.

### How do I run the reference sample and check the 3 results?

Clone the repository, run `python3 domain_ops.py split examples/reference_sample.csv`, and compare the output with `examples/expected_reference.json`: `alpha.example` is `upcoming_expiry` at 6 days, `beta.example` is `status_changed` at -9 days and `gamma.example` is `past_expiry_status_unconfirmed` at -18 days.

### What is in the $59 paid V2 kit?

The V2 ZIP includes the inactive 3-node n8n workflow `expired-domains-ops-pack_workflow_v2.json`, 400 synthetic rows across 300 unique domains with `domain`, `observed_date`, `status` and `expiry_date` columns (100 `upcoming_expiry`, 99 `status_changed` and 101 `past_expiry_status_unconfirmed`), an expected output JSON with 3 verified reference results, a Notion blueprint with 3 views, a spreadsheet calculator and a setup playbook.

### Is the sample data real?

No. Every sample domain and date is fictional and uses the reserved `.example` suffix. Do not include private domain portfolios, credentials or personal data in a CSV.

### Does `domain_ops.py` connect to n8n, a registrar or a live feed?

No. It reads only the CSV or JSON file you pass in and makes no network calls. The paid V2 kit includes an inactive 3-node n8n workflow that runs without credentials; the free CLI does not connect to n8n or any registrar.

## Limits

- The starter computes only from the file you supply. It does not perform WHOIS/RDAP lookups, query a registrar, check DNS, scrape listing sites, buy domains, send outreach or decide whether to register a domain.
- A bucket is a review signal. Inspect the underlying snapshots and verify live registrar availability separately before acting. Expiration dates and status snapshots can be stale or wrong.
- All domains and dates in the committed samples are synthetic. No live feed, scraper, registrar purchase integration, credentials or vendor integration is included.
- The paid V2 n8n workflow and 400-row dataset are separate paid files and are not bundled here. The time budget resolver accepts only cell references, numbers, parentheses and `+ - * /`; it is not a full spreadsheet engine.
- Created with AI assistance and verified in code. Not affiliated with n8n, Gumroad, Notion or any registrar; all names are trademarks of their owners.

## Files

`domain_ops.py`, `README.md`, `SKILL.md`, `skills/expired-domains-ops/SKILL.md`, `llms.txt`, `openapi-3.1.json`, `postman_collection.json`, `context7.json`, `apis.json`, `LICENSE`, `.gitignore`, `examples/reference_sample.csv`, `examples/expected_reference.json`, `examples/expected_reference.csv`, `examples/sample_snapshots.csv`, `examples/sample_domains.csv`, `examples/sample_report.json`, `examples/sample_summary.md`, `examples/time_budget_template.csv`, `tests/test_domain_ops.py`, `.github/workflows/ci.yml` and `.github/workflows/expiry-split.yml`.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
python3 domain_ops.py split examples/reference_sample.csv --csv reports/domains.csv --quiet
diff -u examples/expected_reference.csv reports/domains.csv
```

## Attribution

- Live product and checkout ($59 one-time): https://benthepythondev.gumroad.com/l/yvjml?utm_source=github_oss&utm_medium=readme_footer&utm_campaign=oss-expired-domains-ops-pack
- Source and docs: https://github.com/benthepythondev00/oss-expired-domains-ops-pack
- Postman workspace: https://www.postman.com/benthepythondev0/expired-domains-ops-pack-starter/overview
- OpenAPI 3.1: https://raw.githubusercontent.com/benthepythondev00/oss-expired-domains-ops-pack/main/openapi-3.1.json
- Agent skill: https://raw.githubusercontent.com/benthepythondev00/oss-expired-domains-ops-pack/main/SKILL.md
- Support: benthepythondev0@gmail.com
