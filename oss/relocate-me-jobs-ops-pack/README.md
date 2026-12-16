# relocate-ops: free Relocate.me jobs change-review CLI

`relocate-ops` is a free, MIT-licensed Python command line tool for Recruiting Ops teams working with relocation-friendly tech roles. Point it at a Relocate.me-style job export (CSV or JSON), and it validates the rows, diffs two snapshots into a manual change review, shortlists visa-sponsored roles and models payback for the paid ops pack. It uses only the Python standard library, needs no account or API key, and never calls the network.

- Live docs page: https://benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/relocate-me-jobs-ops-pack
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-16)

It is the free open-source starter for the [Relocate.me Jobs Ops Pack](https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($79 one-time). The paid pack adds the importable 3-node n8n workflow, the 500-row synthetic dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart playbook. This CLI works on its own.

## Quickstart

Requires Python 3.9 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack
python3 relocate_ops.py audit examples/sample_jobs.csv
python3 relocate_ops.py review examples/sample_jobs.csv examples/sample_jobs_next.csv --out out
```

The audit prints a JSON quality report. The two committed sample snapshots differ by 2 added roles, 2 closed roles and 2 changed roles, so the review prints:

```json
{"added": 2, "changed": 2, "closed": 2, "out": "out", "rows_new": 19, "rows_old": 20, "unchanged": 15, "warnings_count": 10}
```

Filter the sample snapshot for German roles with visa sponsorship and a salary of at least 70,000 EUR:

```bash
python3 relocate_ops.py shortlist examples/sample_jobs.csv --country DE --visa-only --min-salary 70000 --currency EUR
```

Model the pack payback assumptions:

```bash
python3 relocate_ops.py payback
```

Install the `relocate-ops` command with pip if you prefer:

```bash
python3 -m pip install ./oss/relocate-me-jobs-ops-pack
relocate-ops audit examples/sample_jobs.csv
```

## Commands

| Command | What it does |
| --- | --- |
| `relocate-ops audit INPUT [--strict]` | Validate rows, drop repeated job ids and print a JSON report with warning counts, country counts, currency counts, remote counts and visa counts. Add `--strict` to exit 1 when there are duplicates or warnings. |
| `relocate-ops review OLD NEW --out DIR [--strict]` | Compare two snapshots by `job_id` and write `changes.json`, `changes.csv`, `review.md` and `report.json`. Add `--strict` to fail when either snapshot has duplicates or warnings. |
| `relocate-ops shortlist INPUT [--country CC] [--visa-only] [--remote-only] [--min-salary N] [--currency CCC] [--format table\|json\|csv]` | Filter accepted roles and print a table, JSON or CSV to stdout. |
| `relocate-ops payback [--hours-saved-weekly N] [--hourly-rate N] [--saas-monthly N] [--pack-price N]` | Print monthly time value, monthly benefit, payback days and first-year net for the pack price. |
| `relocate-ops --version` | Print `relocate-ops 1.0.0`. |

`INPUT` is a `.csv` or `.json` file, or `-` to read CSV or JSON from stdin. JSON can be a list of objects or an object with a `rows`, `jobs`, `items` or `data` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto these canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `job_id` | `job_id`, `id`, `reference`, `ref`, `job_reference` | Missing ids become `ROLE-0001`, `ROLE-0002` in accepted order and a warning is recorded. |
| `title` | `title`, `job_title`, `position`, `role` | Kept as text. A blank cell in a file that has a title column records a `missing_title` warning. |
| `employer` | `employer`, `company`, `company_name`, `entity_name` | Kept as text. |
| `country` | `country`, `country_code`, `destination_country` | Uppercased when the value is three characters or shorter. |
| `city` | `city`, `location`, `place` | Kept as text. |
| `remote` | `remote`, `is_remote`, `work_from_home`, `home_office` | Parses true/false, 1/0, yes/no, ja/nein. Invalid text becomes false and is flagged. |
| `visa_sponsorship` | `visa_sponsorship`, `visa`, `visa_supported`, `relocation_support`, `relocation` | Same boolean parsing as `remote`. Invalid text becomes false and is flagged. |
| `salary` | `salary`, `metric_value`, `comp_amount`, `compensation`, `annual_salary` | Decimal rounded to 2 places. Comma decimals are accepted. Non-numeric values become blank and are flagged. Negative values are kept and flagged. |
| `currency` | `currency`, `curr` | Uppercased. Blank defaults to `EUR`. A value that is not 3 letters is kept and flagged. |
| `url` | `url`, `link`, `job_url`, `apply_url`, `application_url` | Non-http(s) values are cleared and flagged. |
| `posted_at` | `posted_at`, `published_at`, `date_posted`, `created_at` | ISO 8601. Timezone-aware values are converted to UTC with a `Z` suffix. Date-only values become midnight UTC. |
| `closes_at` | `closes_at`, `expires_at`, `closing_date`, `valid_until` | Date written as `YYYY-MM-DD`. Invalid values become blank and are flagged. |
| `captured_at` | `captured_at`, `fetched_at`, `captured`, `timestamp`, `date` | ISO 8601 UTC. Not part of the change-review comparison. |
| `source` | `source`, `board`, `channel` | Defaults to `import`. |

The 5-column schema shipped in the Relocate.me Jobs Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `job_id`, `entity_name` to `employer`, `metric_value` to `salary`. See `examples/pack_schema_sample.csv`; all 5 rows pass with 0 warnings.

## Duplicate and change-review rules

- During a single snapshot, the first row for a `job_id` wins. Later rows with the same id are listed in the report under `duplicate_rows` with the row number that was kept.
- `review` compares the accepted rows of `OLD` and `NEW` by `job_id`:
  - a job id only in `NEW` is `new`;
  - a job id only in `OLD` is `closed`;
  - a job id in both with any tracked field different is `changed`;
  - a job id in both with the same tracked fields is `unchanged`.
- Tracked fields: `title`, `employer`, `country`, `city`, `remote`, `visa_sponsorship`, `salary`, `currency`, `url`, `posted_at`, `closes_at`, `source`. `captured_at` is ignored so a fresh fetch timestamp does not create a false change.
- Output files are deterministic for the same inputs: running `audit` or `review` twice produces byte-identical output.

## Output files

| File | Contents |
| --- | --- |
| `changes.json` | `generated_by`, inputs, summary counts and one object per change with `job_id`, `change_type`, fields and `changed_fields` (`from` and `to`). |
| `changes.csv` | Headers `Job ID, Change Type, Title, Employer, Country, City, Remote, Visa Sponsorship, Salary, Currency, Changed Fields, URL`. |
| `review.md` | Markdown review with a summary table and sections for added, changed and closed roles. Each changed field is listed as `from -> to`. |
| `report.json` | Combined row counts, warning counts, every warning with its snapshot and row number, plus the full old and new reports. |

## Payback defaults

`python3 relocate_ops.py payback` uses 5 hours saved per week, $45 per hour, $0 per month replaced SaaS and the $79 one-time pack price, with 52 weeks per year. These are editable model inputs, not a guarantee of savings.

| Metric | Default output |
| --- | --- |
| Monthly time value | $975.00 |
| Monthly benefit | $975.00 |
| Payback | 2.43 days |
| First-year net after pack price | $11,621.00 |

Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` and `--pack-price`.

## Sample files

- `examples/sample_jobs.csv`: 20 fictional rows for the 2026-12-15 snapshot, including 10 warnings and 1 duplicate
- `examples/sample_jobs_next.csv`: 19 clean rows for the 2026-12-16 snapshot
- `examples/pack_schema_sample.csv`: 5 rows in the paid pack's 5-column schema
- `examples/sample_run.json`: committed audit output
- `examples/sample_review.json`, `examples/sample_changes.csv`, `examples/sample_review.md`: committed change-review output

## Tests

```bash
cd oss/relocate-me-jobs-ops-pack
python3 -m unittest discover -s tests -v
```

From the repository root:

```bash
python3 -m unittest tests.test_oss_relocate_me_jobs_ops_pack
```

## What the free CLI does not do

- It does not scrape Relocate.me or any job board, and it does not send email or call an ATS or spreadsheet API.
- It does not store data in a hosted service. Every command reads local files and writes only to the directory you pass with `--out`.
- It does not replace an n8n workflow. It prepares clean JSON, CSV and Markdown review files for your existing automation step.
- It does not bundle the paid pack's n8n workflow, 500-row sample dataset, Notion template, ROI spreadsheet or quickstart playbook.

## Paid pack

If you want the importable 3-node n8n workflow, the 500-row schema-check CSV, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart setup playbook, the one-time $79 pack is on Gumroad:

- [Relocate.me Jobs Ops Pack, $79 one-time](https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)

Gumroad acts as Merchant of Record and handles VAT receipts. The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See [LICENSE](LICENSE).
