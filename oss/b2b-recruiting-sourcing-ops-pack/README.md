# ats-ops: free recruiting sourcing to ATS handoff CLI

`ats-ops` is a free, MIT-licensed Python command line tool that turns candidate exports from sourcing boards and spreadsheets into a clean, duplicate-free ATS handoff. It reads CSV or JSON, maps common stage names onto one pipeline, drops duplicate candidates, and reports bad emails, comp values and timestamps instead of crashing.

It is the free open-source starter for the [B2B Recruiting Sourcing & ATS Ops Pack](https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($79 one-time). The paid pack adds the importable n8n workflow, the 600-row sample dataset, the Notion workspace blueprint and the ROI spreadsheet. This CLI works on its own with no account, no API key and no network call.

## Quickstart

Requires Python 3.11 or newer. There are no third-party dependencies.

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack
python3 ats_ops.py normalize examples/sample_candidates.csv --out out
```

The run prints a one-line JSON summary and writes five files to `out/`:

```json
{"accepted": 18, "duplicates": 2, "out": "out", "rows_read": 20, "warnings_count": 8}
```

Check the data quality without writing files:

```bash
python3 ats_ops.py audit examples/sample_candidates.csv
```

Model the pack's payback assumptions:

```bash
python3 ats_ops.py payback
```

## Commands

| Command | What it does |
| --- | --- |
| `normalize INPUT --out DIR` | Write `candidates.jsonl`, `ats_handoff.json`, `notion.csv`, `duplicates.csv` and `report.json`. Add `--strict` to exit 1 when there are duplicates or warnings. |
| `audit INPUT` | Print the same report as JSON and write nothing. Supports `--strict`. |
| `payback` | Compute monthly value, payback days and first-year net from the pack defaults. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly`, `--pack-price`. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `candidates`, `items` or `data` array.

## Input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto ten canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `candidate_id` | `candidate_id`, `id`, `candidate`, `profile_id`, `profile_url` | Missing ids become `ROW-0001`, `ROW-0002`, and a warning is recorded. |
| `candidate_name` | `candidate_name`, `entity_name`, `name`, `full_name`, `candidate` | Empty values are flagged. |
| `role` | `role`, `job_title`, `title`, `position` | Used to derive a requisition id when `requisition_id` is absent. |
| `requisition_id` | `requisition_id`, `req_id`, `requisition`, `req` | Defaults to `REQ-<ROLE SLUG>`. |
| `stage` | `stage`, `status`, `pipeline_stage` | Mapped to the pipeline below. Blank defaults to `sourced`. |
| `email` | `email`, `email_address`, `e-mail`, `candidate_email` | Lowercased. Invalid addresses are dropped from the handoff and flagged. |
| `source` | `source`, `channel`, `board`, `origin` | Defaults to `import`. |
| `comp_amount` | `comp_amount`, `metric_value`, `salary`, `comp`, `compensation` | Parsed as a decimal, rounded to 2 places. Non-numeric and negative values are flagged. |
| `currency` | `currency`, `curr` | Uppercased, defaults to `USD`. Anything other than a 3-letter code is flagged. |
| `captured_at` | `captured_at`, `captured`, `timestamp`, `created_at`, `date` | ISO 8601. Timezone-aware values are converted to UTC with a `Z` suffix; naive values are treated as UTC. |

The 5-column schema used by the B2B Recruiting Sourcing & ATS Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `candidate_id`, `entity_name` to `candidate_name`, `metric_value` to `comp_amount`. See `examples/pack_schema_sample.csv`.

## Pipeline stages

| Canonical stage | Accepted aliases |
| --- | --- |
| `sourced` | sourced, new, lead, prospect, imported, added |
| `screened` | screened, screen, phone screen, review, contacted, replied |
| `submitted` | submitted, submit, submitted to client, sent, client review |
| `interview` | interview, interviewing, onsite, technical, final |
| `offer` | offer, offered, offer extended |
| `hired` | hired, placed, accepted, won |
| `rejected` | rejected, declined, withdrawn, lost, archived |
| `unknown` | anything else, kept and flagged with the original text in `stage_raw` |

## Duplicate handling

- Two rows with the same email address (case-insensitive) are merged. The first row wins and the later row is written to `duplicates.csv` with the kept candidate id.
- Name and role are compared only when at least one of the two rows has no email. Two different valid emails for the same name and role stay separate.
- Duplicate rows are not included in `candidates.jsonl`, `ats_handoff.json` or `notion.csv`. They are counted in `report.json`.

## Output files

| File | Contents |
| --- | --- |
| `candidates.jsonl` | One normalized candidate object per line, including `stage_raw`. |
| `ats_handoff.json` | Object with `generated_by`, `count` and a `candidates` array ready for an ATS import step or webhook. |
| `notion.csv` | Headers `Requisition ID, Role / Entity, Comp Metric, Currency, Captured Timestamp, Pipeline Stage` matching the pack's Notion blueprint. |
| `duplicates.csv` | Row number, candidate id, kept candidate id, reason, email, name and role for every dropped duplicate. |
| `report.json` | Counts by stage and currency, warning totals by code, every warning with its row number, and the paid pack attribution. |

`report.json` and the other files are deterministic for the same input: running the command twice produces byte-identical files.

## Payback defaults

`python3 ats_ops.py payback` uses the same defaults as the paid pack: 4.5 hours saved per week, $75 blended hourly rate, $129 per month replaced SaaS cost, $79 one-time pack price, and 52 weeks per year.

| Metric | Default output |
| --- | --- |
| Monthly time value | $1,462.50 |
| Monthly benefit | $1,591.50 |
| Payback | 1.51 days |
| First-year net after pack price | $19,019.00 |

These are model inputs you control. Replace them with your own numbers with the CLI flags.

## What the free CLI does not do

- It does not scrape LinkedIn, Indeed, Wellfound or any job board, and it does not send email or call an ATS API.
- It does not store data. Every command reads local files and writes only to the directory you pass with `--out`.
- It does not replace an ATS. It prepares a clean handoff payload for your existing ATS, webhook or spreadsheet step.
- It does not bundle the paid pack's n8n workflow, 600-row sample dataset, Notion template or ROI spreadsheet.

## Tests

From the repository root:

```bash
python3 -m unittest tests.test_b2b_recruiting_oss_starter
```

## Paid pack

If you want the importable 3-node n8n workflow, the 600-row schema-check CSV, the Notion workspace blueprint and the ROI spreadsheet calculator, the one-time $79 pack is on Gumroad:

- [B2B Recruiting Sourcing & ATS Ops Pack, $79 one-time](https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles)
- Buyer guide with sample previews: https://listingrail.com/packs/b2b-recruiting-sourcing-ats/

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
