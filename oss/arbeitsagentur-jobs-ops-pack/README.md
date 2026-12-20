# job-ops: free Arbeitsagentur jobs feed CLI

`job-ops` is a free, MIT-licensed Python command line tool that turns Arbeitsagentur job exports into a clean, duplicate-free alert feed. It reads CSV or JSON, maps common column names onto one record shape, drops repeated job references, flags bad salaries, timestamps, URLs and booleans instead of crashing, and writes a Google Sheets-ready CSV plus a JSON handoff.

The `monitor` command keeps a local state file per monitor id and emits only new or changed jobs. That mirrors the `onlyChanges` and `monitorId` pattern used when an n8n workflow runs on a schedule.

It is the free open-source starter for the [Arbeitsagentur Jobs Ops Pack](https://benthepythondev.gumroad.com/l/zepsx?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($99 one-time). The paid pack adds an inactive 3-node n8n change-review workflow, 500 synthetic open-role observations with expected flags, a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide. This CLI works on its own with no account, no API key and no network call.

## Quickstart

Requires Python 3.11 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack
python3 job_ops.py normalize examples/sample_jobs.csv --out out
```

The run prints a one-line JSON summary and writes five files to `out/`:

```json
{"accepted": 19, "duplicates": 1, "out": "out", "rows_read": 20, "warnings_count": 10}
```

Check the data quality without writing files:

```bash
python3 job_ops.py audit examples/sample_jobs.csv
```

Run a monitor that emits only new or changed jobs:

```bash
python3 job_ops.py monitor examples/sample_jobs.csv --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs
```

Model the pack payback assumptions:

```bash
python3 job_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `normalize INPUT --out DIR` | Write `jobs.jsonl`, `jobs_handoff.json`, `sheets.csv`, `duplicates.csv` and `report.json`. Add `--strict` to exit 1 when there are duplicates or warnings. |
| `audit INPUT` | Print the same report as JSON and write nothing. Supports `--strict`. |
| `monitor INPUT --state FILE --out DIR` | Compare rows against the JSON state file and write `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv`, `duplicates.csv` and `report.json` with only new or changed jobs. Add `--dry-run` to leave the state file untouched, or `--now ISO8601` to fix the run timestamp. |
| `serve INPUT [--host 127.0.0.1] [--port 8765]` | Run a local read-only JSON HTTP API exposing `/health`, `/schema`, `/summary`, `/jobs` (filters `q`, `city`, `region`, `remote`, `full_time`, `currency`, `min_salary`) and `/jobs/{job_id}`. |
| `payback` | Compute monthly time value, monthly benefit, payback days and first-year net from editable defaults. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly`, `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `jobs`, `items` or `data` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto these canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `job_id` | `job_id`, `id`, `reference`, `ref`, `reference_number` | Missing ids become `JOB-0001`, `JOB-0002`, and a warning is recorded. |
| `title` | `title`, `job_title`, `position` | Kept as text. |
| `occupation` | `occupation`, `beruf`, `occupation_label` | Kept as text. |
| `employer` | `employer`, `company`, `company_name`, `entity_name` | Kept as text. |
| `city` | `city`, `location`, `ort`, `work_location` | Kept as text. |
| `region` | `region`, `state`, `bundesland` | Kept as text. |
| `remote` | `remote`, `home_office_possible`, `homeoffice` | Parses true/false, 1/0, yes/no, ja/nein. Invalid text becomes false and is flagged. |
| `remote_type` | `remote_type`, `home_office_type`, `homeoffice_type` | Kept as text. |
| `full_time` | `full_time`, `fulltime`, `is_full_time` | Parses true/false, 1/0, yes/no, ja/nein. Invalid text becomes false and is flagged. |
| `published_at` | `published_at`, `published`, `date_posted`, `created_at` | ISO 8601. Timezone-aware values are converted to UTC with a `Z` suffix; naive values are treated as UTC. |
| `entry_date` | `entry_date`, `start_date` | ISO date, written as `YYYY-MM-DD`. |
| `url` | `url`, `link`, `job_url`, `application_url` | Non-http(s) values are cleared and flagged. |
| `salary` | `salary`, `comp_amount`, `metric_value`, `compensation`, `gehalt` | Parsed as a decimal, rounded to 2 places. Comma decimals are accepted; non-numeric and negative values are flagged. |
| `currency` | `currency`, `curr` | Uppercased. Blank defaults to `EUR`; anything other than a 3-letter code is kept and flagged. |
| `source` | `source`, `channel`, `board` | Defaults to `import`. |
| `captured_at` | `captured_at`, `fetched_at`, `captured`, `timestamp`, `date` | ISO 8601 UTC. Not part of the monitor fingerprint. |

The 5-column sample schema (`id, entity_name, metric_value, currency, captured_at`) maps directly through aliases: `id` to `job_id`, `entity_name` to `employer`, `metric_value` to `salary`. See `examples/pack_schema_sample.csv`.

## Duplicate and monitor handling

- During a single run, the first row for a `job_id` wins. Later rows with the same id are written to `duplicates.csv` with the row number that was kept.
- `monitor` stores one fingerprint per `job_id` in `--state`. The fingerprint covers the job fields but not `captured_at`, so a new fetch timestamp does not trigger a false change.
- A job not in the state file is emitted as `new`. A known job whose fingerprint changed is emitted as `changed`. Unchanged jobs are skipped and only their `last_seen` timestamp is updated.
- The state file is written atomically after the output files, and only when `--dry-run` is not set. Reusing one state file with a different `--monitor-id` fails instead of mixing saved searches.

## Output files

| File | Contents |
| --- | --- |
| `jobs.jsonl` | One normalized job object per line (normalize). |
| `jobs_handoff.json` | Object with `generated_by`, `count` and a `jobs` array ready for a webhook, n8n step or Google Sheets import. |
| `sheets.csv` | Headers `Job ID, Title, Occupation, Employer, City, Region, Remote, Remote Type, Full Time, Salary, Currency, Published At, Entry Date, URL`. |
| `duplicates.csv` | Row number, job id, kept row number and reason for every dropped duplicate. |
| `report.json` | Counts by city, currency and remote status, warning totals by code, every warning with its row number, and the pack attribution. |
| `new_jobs.jsonl`, `new_jobs.json`, `new_jobs.csv` | Monitor output for new and changed jobs only. The CSV appends a `Change Type` column. |

Output files are deterministic for the same input: running `normalize` or `audit` twice produces byte-identical files.

## Payback defaults

`python3 job_ops.py payback` uses editable example inputs: 4 hours saved per week, $65 blended hourly rate, $0 per month replaced SaaS cost, $99 one-time pack price, and 52 weeks per year.

| Metric | Default output |
| --- | --- |
| Monthly time value | $1,126.67 |
| Monthly benefit | $1,126.67 |
| Payback | 2.67 days |
| First-year net after pack price | $13,421.04 |

These are model inputs you control, not a guarantee of savings. Replace them with your own numbers with the CLI flags.

## What the free CLI does not do

- It does not scrape Bundesagentur für Arbeit or any job board, and it does not send email or call an ATS or spreadsheet API.
- It does not store data in a hosted service. Every command reads local files and writes only to the directory you pass with `--out` and the state file you pass with `--state`.
- It does not replace an n8n workflow. It prepares clean JSON and CSV payloads for your existing automation step and handles change detection for repeated runs.
- It does not bundle the paid pack's n8n workflow, 500 synthetic observations, expected flags, review worksheet, time budget calculator or setup guide.

## Local JSON API, OpenAPI 3.1 and Postman

Start the local read-only JSON server on loopback (no API key, no outbound network call):

```bash
python3 job_ops.py serve examples/sample_jobs.csv --port 8765
```

- OpenAPI 3.1 specification: `openapi-3.1.json`
- Postman Collection v2.1: `postman_collection.json`
- Public Postman collection: https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/23f656c3-0a67-4c5e-bcc8-12861c54b7b4
- APIs.json discovery manifest: `apis.json`
- Context7 coding-agent index config: `context7.json`
- Agent skill manifest: `SKILL.md` and `skills/arbeitsagentur-jobs-ops-pack/SKILL.md`
- Standalone public repository: https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack
- Localized metadata, landing copy and store listing index: `i18n/README.md`

## Localized documentation and store metadata

Localized metadata, landing copy strings, landing copy documents, `llms.txt` references and store listing drafts are available in six languages:

- Index: https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/README.md
- Deutsch (`de`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/de.md
- Espanol (`es`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/es.md
- Francais (`fr`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/fr.md
- Portugues do Brasil (`pt-BR`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/pt-br.md
- Japanese (`ja`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ja.md
- Korean (`ko`): https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/ko.md

Localized store listing drafts and metadata packages live in `i18n/locales.json`, `i18n/store-listings.json` and `i18n/store-listings/`. Regenerate the derived docs with `python3 scripts/build_i18n_docs.py`.

## Tests

From the repository root:

```bash
python3 -m unittest tests.test_arbeitsagentur_jobs_ops_oss_starter
```

From the starter directory:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_i18n_docs.py --check
```

## Paid pack

If you want the inactive 3-node n8n change-review workflow, 500 synthetic observations, expected flags, review worksheet for spreadsheets or Notion, time budget calculator and setup guide, the one-time $99 pack is on Gumroad:

- [Arbeitsagentur Jobs Ops Pack, $99 one-time](https://benthepythondev.gumroad.com/l/zepsx?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
