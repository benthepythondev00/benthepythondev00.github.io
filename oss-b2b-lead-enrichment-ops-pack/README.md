# B2B Lead Enrichment Ops Pack, open-source starter

`lead_ops.py` is a zero-dependency Python 3.9+ CLI and read-only local JSON API for B2B RevOps and data teams. Point it at a company account CSV and it validates the rows, normalizes domains, merges duplicate accounts, scores enrichment completeness, plans a BYO-provider waterfall under a budget and merges enrichment results without clobbering existing fields.

This is the free MIT starter for the [B2B Data Ops & Enrichment Automation Pack](https://benthepythondev.gumroad.com/l/rdpjif?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=factory_bundles), a $129 one-time kit for B2B RevOps and data teams. The CLI covers normalization, audit, budget planning and merge logic for free. The paid pack adds a 1,000-row structured sample CSV, an importable 4-node n8n workflow, a Notion dashboard blueprint, an ROI spreadsheet calculator and a quickstart setup playbook.

- Public Postman workspace: https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview
- Install the agent skill: `npx skills add benthepythondev00/b2b-lead-enrichment-ops-pack-starter`
- License: MIT
- Python: 3.9 or newer, standard library only
- Version: 1.0.0 (verified 2026-12-20)

## Why use it

- **One command, no dependencies.** No pip install, no account, no API key and no data upload.
- **Clean domains and no silent duplicates.** Any URL or domain becomes a lowercase host without scheme, path or leading `www.`. Rows that share a canonical domain merge into the richest record, and blank fields fill from the duplicate rows.
- **Transparent completeness score.** Five enrichment fields carry fixed weights that sum to 100. Missing fields and the next action are printed for every account.
- **Budgeted waterfall plan.** Define your own providers, covered fields, per-call costs and priority. The planner picks providers in order, skips calls that add no missing field and never spends past the budget.
- **Safe result merge.** Results below the confidence threshold and rows with no matching account are skipped. Existing values stay unless you pass `--overwrite`. Every updated row records its source, confidence score and sync date.
- **Local JSON API.** `lead_ops.py serve` exposes `/accounts`, `/accounts/{account_id}`, `/summary`, `/waterfall`, `/schema` and `/health` for n8n, Postman or your own scripts.
- **Developer files included.** OpenAPI 3.1 spec, Postman Collection v2.1, `SKILL.md` for coding agents, `context7.json` and an APIs.io `apis.json` manifest.

## Quick start

```bash
git clone https://github.com/benthepythondev00/b2b-lead-enrichment-ops-pack-starter.git
cd b2b-lead-enrichment-ops-pack-starter
python3 lead_ops.py audit examples/accounts.csv --csv reports/accounts.csv --md reports/summary.md --json reports/audit.json
python3 lead_ops.py waterfall examples/accounts.csv --csv reports/plan.csv --json reports/waterfall.json
python3 lead_ops.py apply examples/accounts.csv examples/enrichment-results.csv --out reports/enriched.csv --json reports/apply.json --as-of 2026-12-15
python3 lead_ops.py serve examples/accounts.csv --port 8765
```

The example file uses 24 fictional rows covering 20 unique companies on `.example` domains, so you can see normalization, duplicate merging and every status before loading real account data.

On the included example:

```text
- Input rows: 24
- Unique accounts: 20
- Duplicates merged: 4
- Average completeness: 71.0 / 100
- Status counts: VERIFIED 7, NEEDS_REVIEW 10, INCOMPLETE 3
- Ready for CRM sync: 7
```

The default waterfall config plans 29 lookups for $0.48 against a $10.00 budget and covers all 31 missing fields.

## Input CSV

The file needs a header row with `account_id`, `company_name` and `company_domain`. Extra columns you add are preserved in the enriched CSV.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `account_id` | Yes | text | Unique per row. Duplicate IDs stop the run with both line numbers. |
| `company_name` | Yes | text | Account display name. |
| `company_domain` | Yes | domain or URL | Scheme, path, query, port, trailing dot and leading `www.` are stripped. Other subdomains are kept. |
| `contact_email` | No | email | Lowercased and syntax-checked when present. |
| `industry` | No | text | Scored enrichment field. |
| `employee_band` | No | enum | One of `1-10`, `11-50`, `51-200`, `201-500`, `501-1000`, `1000+`. |
| `tech_stack_signal` | No | text | Semicolon or pipe separated tokens; trimmed, deduplicated and sorted alphabetically. |
| `crm_id` | No | text | Scored enrichment field. |
| `updated_at` | No | YYYY-MM-DD | Used to pick the primary row when duplicate domains have equal scores. |

Invalid headers, domains, emails, bands, dates or confidence values stop the run with the CSV line number and exit code 2 before any output file is written.

## Normalization and duplicate merging

1. `company_domain` is parsed as a host. `https://www.MeridianLogistics.example/about?ref=1` becomes `meridianlogistics.example`.
2. Rows with the same canonical domain form one group. The primary row has the highest pre-merge completeness score, then the latest `updated_at`, then the smallest `account_id`.
3. Blank enrichment fields on the primary row fill from the other rows in input order. Conflicts keep the primary value. Other duplicate rows are removed and counted in `duplicates_removed`.
4. Output rows stay in the input order of their primary row.

## Completeness scoring

| Field | Points |
| --- | --- |
| `contact_email` | 30 |
| `industry` | 20 |
| `employee_band` | 20 |
| `tech_stack_signal` | 15 |
| `crm_id` | 15 |

Status bands:

| Status | Rule |
| --- | --- |
| `VERIFIED` | Completeness score is 100 |
| `NEEDS_REVIEW` | Completeness score is 50 to 99 |
| `INCOMPLETE` | Completeness score is below 50 |

Missing fields are listed in priority order: `contact_email`, `industry`, `employee_band`, `tech_stack_signal`, `crm_id`. `priority_action` translates the first missing field into a plain next step, or prints `Ready for CRM sync` when nothing is missing.

## Waterfall planning

`templates/waterfall.json` defines a budget and an ordered list of providers. Each provider names the enrichment fields it can fill, a cost per call in USD, a priority and required account fields. The planner only builds a plan; it does not call any provider.

Rules:

1. Providers are considered in ascending priority, then ascending cost, then name.
2. A provider is selected for an account only when it adds at least one missing field and its required account fields are present.
3. Each selected provider is called at most once per account and adds its `cost_per_call` to the total.
4. A paid call is skipped when it would push total spend above `budget_usd`. Free calls (cost 0) still run with a zero budget.
5. `budget_status` is `COMPLETE`, `PLANNED`, `PARTIAL`, `BUDGET_CAPPED` or `UNRESOLVED`.

Edit the JSON file or pass `--budget 2.50` on the command line to override the configured budget. Unknown config keys stop the run with exit code 2.

## Applying enrichment results

`apply` reads a results CSV with `account_id` or `company_domain`, any of the five enrichment fields, an optional `confidence_score` from 0 to 1 (default 1.0) and an optional `enrichment_source` (default `csv_import`).

- Rows below `--min-confidence` (default 0.7) are skipped as `low_confidence`.
- Rows that match no account are skipped as `no_match`. Matching uses `account_id` when present, otherwise the normalized `company_domain`.
- Blank fields on the account fill from the result.
- Existing values stay unless `--overwrite` is passed. Identical values count as unchanged.
- Updated accounts record `enrichment_source`, `confidence_score` and `last_synced` (`--as-of`, default today), then have their score, status, missing fields and priority action recomputed.

## Commands

| Command | Purpose |
| --- | --- |
| `lead_ops.py audit FILE [--csv OUT] [--md OUT] [--json OUT] [--quiet]` | Validate, normalize, deduplicate and score accounts |
| `lead_ops.py waterfall FILE [--config PATH] [--budget USD] [--csv OUT] [--json OUT] [--quiet]` | Plan provider lookups and estimated cost under a budget |
| `lead_ops.py apply ACCOUNTS RESULTS --out OUT [--json REPORT] [--min-confidence 0.7] [--overwrite] [--as-of DATE]` | Merge enrichment results and write the enriched CSV |
| `lead_ops.py serve FILE [--config PATH] [--host 127.0.0.1] [--port 8765]` | Run the read-only local JSON API |

## Local JSON API

Start the server with `python3 lead_ops.py serve examples/accounts.csv --port 8765`.

| Route | Purpose |
| --- | --- |
| `GET /health` | Status, account count and version |
| `GET /schema` | Required columns, weights, status bands, routes and note |
| `GET /summary` | Input rows, unique accounts, duplicates, average score, status counts and missing field counts |
| `GET /accounts` | Normalized accounts. Filters: `status`, `missing`, `industry`, `domain` |
| `GET /accounts/{account_id}` | One account, or JSON 404 |
| `GET /waterfall` | Budgeted waterfall plan. Optional query: `budget` in USD |

Developer files:

- OpenAPI 3.1 spec: [openapi-3.1.json](openapi-3.1.json)
- Postman Collection v2.1: [postman_collection.json](postman_collection.json)
- Public Postman workspace: [B2B Lead Enrichment Ops Pack Starter](https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview)
- Agent skill: [SKILL.md](SKILL.md)
- Agent skill (skills.sh layout): [skills/b2b-lead-enrichment-ops/SKILL.md](skills/b2b-lead-enrichment-ops/SKILL.md)
- Skills.sh listing: [b2b-lead-enrichment-ops](https://www.skills.sh/benthepythondev00/b2b-lead-enrichment-ops-pack-starter/b2b-lead-enrichment-ops)
- Context7 config: [context7.json](context7.json)
- APIs.io manifest: [apis.json](apis.json)

## Committed sample files

- `examples/accounts.csv`: 24 fictional input rows, 20 unique accounts after merge
- `examples/sample-report.md`: verified Markdown audit report
- `examples/sample-audit.json`: verified audit JSON
- `examples/sample-waterfall.json` and `examples/sample-waterfall.csv`: verified waterfall plan
- `examples/enrichment-results.csv`: fictional provider results
- `examples/sample-enriched.csv` and `examples/sample-apply-report.json`: verified merge outputs

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The test suite covers normalization, validation errors, duplicate merging, hand-calculated scores, waterfall budget caps, confidence filtering, overwrite behavior, committed sample outputs, the HTTP API and the developer metadata files.

## Free CLI vs paid ops pack

The starter is free and MIT licensed. It runs locally from CSV files and gives you the normalization, scoring, budget plan and merge engine.

The paid [B2B Data Ops & Enrichment Automation Pack](https://benthepythondev.gumroad.com/l/rdpjif?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($129 one-time, Gumroad Merchant of Record) adds the no-code rollout pieces:

- Importable 4-node n8n workflow (`b2b-data-ops-enrichment-pack_workflow.json`)
- 1,000-row structured sample CSV (`b2b-data-ops-enrichment-pack_sample_1000.csv`)
- Notion dashboard blueprint (`NOTION_TEMPLATE.md`)
- ROI spreadsheet calculator (`b2b-data-ops-enrichment-pack_calculator.csv`)
- Quickstart setup playbook (`PLAYBOOK.md`)

Use the free CLI first. Buy the pack when you want the n8n workflow, Notion views and rollout checklist without wiring them by hand. The Gumroad page is the only checkout.

## FAQ

**Does lead_ops.py send my account data anywhere?**
No. It reads and writes local CSV files and prints to stdout. The API binds to 127.0.0.1 by default. There is no telemetry, login or provider call.

**How does domain normalization work?**
The input is parsed as a URL host. Scheme, port, path, query, fragment, trailing dot and a leading `www.` are removed, and the host is lowercased. Other subdomains such as `portal.vertexbio.example` are kept. The CLI does not ship a public suffix list.

**How are duplicate accounts merged?**
Rows with the same canonical domain merge into the row with the highest pre-merge completeness score, then the latest `updated_at`, then the smallest `account_id`. Blank enrichment fields fill from the duplicate rows; conflicting existing values keep the primary value.

**How is completeness scored?**
`contact_email` is worth 30 points, `industry` 20, `employee_band` 20, `tech_stack_signal` 15 and `crm_id` 15. A score of 100 is `VERIFIED`, 50 to 99 is `NEEDS_REVIEW` and below 50 is `INCOMPLETE`.

**How does the waterfall stay under budget?**
Providers run in priority order and are selected only when they fill a missing field. A paid call is skipped when it would exceed `budget_usd`; free calls still run. The sample plan uses 29 lookups and $0.48 of the $10.00 budget.

**Does `apply` overwrite my CRM values?**
No. It fills blank fields and leaves existing values alone unless you pass `--overwrite`. Results below the confidence threshold and unmatched rows are skipped and listed in the report.

**Is the sample data real?**
No. All 20 companies, contacts and provider results are fictional and use `.example` domains. The committed reports are regenerated and compared by the test suite.

**What is the difference between the free starter and the paid pack?**
The free starter is the local Python CLI, local JSON API, OpenAPI spec, Postman collection and agent files. The paid pack is $129 one-time and adds the 1,000-row sample CSV, 4-node n8n workflow, Notion blueprint, ROI calculator and setup playbook.

## License

MIT. See [LICENSE](LICENSE).
