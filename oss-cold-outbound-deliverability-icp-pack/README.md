# Cold Outbound Deliverability & ICP Ops Pack, open-source starter

`outboundops` is a local Python CLI for RevOps and outbound teams. Point it at a leads CSV and a sending domains CSV and it validates the files, removes bad contacts, scores ICP fit, checks domain authentication and 30-day bounce and complaint rates, and builds a day-by-day send plan that stays inside each domain's safe daily cap. It uses only the Python standard library, needs no account or API key, and never uploads your data.

- Live docs page: https://benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-cold-outbound-deliverability-icp-pack
- License: MIT
- Python: 3.9 or newer, zero third-party dependencies
- Version: 1.0.0 (verified 2026-12-16)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack
python3 -m outboundops validate templates/leads.csv --domains templates/domains.csv
python3 -m outboundops deliverability templates/domains.csv
python3 -m outboundops clean templates/leads.csv --suppressions templates/suppressions.txt
python3 -m outboundops icp templates/leads.csv --suppressions templates/suppressions.txt
python3 -m outboundops plan templates/leads.csv templates/domains.csv --suppressions templates/suppressions.txt --as-of 2026-12-16
```

Create a fresh workspace from the sample files:

```bash
python3 -m outboundops scaffold ~/outboundops-workspace
```

Install the `outboundops` command with pip if you prefer:

```bash
python3 -m pip install ./oss-cold-outbound-deliverability-icp-pack
outboundops deliverability domains.csv
```

The sample files use fictional `.example` companies and domains dated for a 2026-12-16 snapshot. Replace them with a lead export and a domain snapshot that use the columns below.

## What it does

| Command | Purpose |
| --- | --- |
| `outboundops validate LEADS.csv [--domains DOMAINS.csv]` | Check headers, required fields, email syntax, numbers and auth values; exit code 2 on failure |
| `outboundops deliverability DOMAINS.csv [--format markdown\|json\|csv\|table]` | Score each sending domain, show failed auth records and compute its safe daily cap |
| `outboundops clean LEADS.csv [--suppressions FILE] [--out-clean FILE] [--out-suppressed FILE]` | Split clean leads from suppressed rows with every reason listed |
| `outboundops icp LEADS.csv [--config FILE] [--suppressions FILE]` | Clean leads and rank them by explainable 0-100 ICP fit score |
| `outboundops plan LEADS.csv DOMAINS.csv [--as-of DATE] [--days N] [--min-tier A\|B\|C\|D]` | Build a day-by-day queue inside each domain's daily cap |
| `outboundops scaffold DIR [--force]` | Copy the sample leads, domains, config, suppression list and workspace README |

All commands support `--format markdown|json|csv|table`. `validate` is strict about email syntax. `clean`, `icp` and `plan` accept malformed rows and suppress them with the reason `invalid_email` instead of stopping.

### Verified sample result (2026-12-16)

The committed files in [examples/](examples/) are generated from the committed templates, and the unit tests recompute them and fail if any number drifts.

| Result | Sample value |
| --- | --- |
| Leads validated | 24 |
| Clean leads | 17 |
| Suppressed rows | 7 |
| ICP tiers A / B / C / D | 5 / 7 / 4 / 1 |
| Top ICP score | 95 (L002, tier A) |
| Sending domains | 5 (3 active, 2 blocked) |
| Safe daily capacity | 70 sends per day |
| Eligible leads at minimum tier C | 16 |
| Queued day-1 leads | 16 |
| Below ICP floor (tier D) | 1 |

## Leads CSV schema

Required columns: `lead_id`, `email`, `company_domain`, `industry`, `employees`, `title`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `lead_id` | Yes | text | Unique per row |
| `email` | Yes | email | The contact address |
| `company_domain` | Yes | domain | Used for domain matching and hygiene |
| `industry` | Yes | text | Compared with `target_industries` |
| `employees` | Yes | integer | 0 or more |
| `title` | Yes | text | Matched against senior and influencer title keywords |
| `company_name` | No | text | Label shown in reports |
| `revenue_band` | No | text | Compared with `target_revenue_bands` |
| `tech_stack` | No | text | Separate tools with `;`, `|` or `,` |

## Sending domains CSV schema

Required columns: `domain`, `sent_30d`, `bounced_30d`, `complained_30d`, `spf`, `dkim`, `dmarc`, `warmup_days`.

| Column | Required | Type | Notes |
| --- | --- | --- | --- |
| `domain` | Yes | domain | Unique per row |
| `sent_30d` | Yes | integer | Messages sent in the last 30 days |
| `bounced_30d` | Yes | integer | Hard bounces in the last 30 days, not above `sent_30d` |
| `complained_30d` | Yes | integer | Spam complaints in the last 30 days, not above `sent_30d` |
| `spf`, `dkim`, `dmarc` | Yes | `pass` or `fail` | `true`/`false` and `yes`/`no` are also accepted |
| `warmup_days` | Yes | integer | Days the domain has been in warmup |
| `daily_cap` | No | integer | Requested sends per day, at least 1; default is 40 |

## Lead hygiene rules

A row is suppressed when any rule fires. A row can carry more than one reason.

| Reason | Rule |
| --- | --- |
| `invalid_email` | The address fails syntax checks |
| `suppressed` | The address or its domain appears in the suppression list; `@domain` blocks that domain and its subdomains |
| `duplicate` | Same canonical address appeared earlier; case is ignored, `+tag` is stripped and dots are stripped on Gmail |
| `role_based` | Local part is a role mailbox such as `sales`, `info`, `support`, `admin`, `billing` or `noreply` |
| `free_provider` | Domain is a consumer mail provider such as Gmail, Yahoo, Outlook, iCloud or Proton |
| `disposable_domain` | Domain is on the built-in disposable mail list |
| `domain_mismatch` | Email domain is not the company domain or a subdomain of it |

Suppression files hold one entry per line. Lines starting with `#` are comments. Full emails match by canonical address, `@domain` matches that domain and its subdomains, and a bare domain also matches its subdomains.

## Deliverability rules

Health starts at 100 and is clamped to 0 to 100. Rates use the raw 30-day counts and display rounded to two decimals.

| Signal | Deduction |
| --- | --- |
| Each missing SPF, DKIM or DMARC record | 15 each |
| Bounce rate at 1%, 2%, 5% | 10, 25, 40 |
| Complaint rate at 0.1%, 0.3%, 0.5% | 10, 25, 35 |
| Warmup under 21 days, 14 days, 7 days | 5, 10, 20 |

The action and daily cap follow the first matching rule:

| Action | Condition | Daily cap |
| --- | --- | --- |
| `fix_auth` | Any of SPF, DKIM or DMARC is missing | 0 |
| `pause` | Bounce rate is 5% or more, or complaint rate is 0.3% or more | 0 |
| `warmup` | Warmup under 14 days | Lower of requested cap and 10 |
| `ramp` | Warmup under 21 days, or health score below 70 | Lower of requested cap and 20 |
| `scale` | Otherwise | Requested cap, default 40 |

Domain rows sort by health score descending, then domain name.

## ICP scoring rules

The default config lives in `templates/icp-config.json`. Pass `--config icp-config.json` to change targets, weights, bands or the default cap. Unknown keys are rejected so typos fail loudly.

| Rule | Default points |
| --- | --- |
| Industry is in `target_industries` | 25 |
| Employees inside `employee_min` to `employee_max` | 20 |
| Employees between half the minimum and double the maximum | 10 |
| Revenue band is in `target_revenue_bands` | 15 |
| Senior title keyword (`ceo`, `founder`, `owner`, `chief`, `vp`, `vice president`, `head`, `director`) | 20 |
| Influencer title keyword (`manager`, `lead`, `revops`, `operations`) when no senior title matches | 10 |
| Each matching target tech tool | 5, capped at 15 total |

The score caps at 100. Tiers default to A at 75 or more, B at 50, C at 25 and D below 25. Every row prints the exact signals and points that fired.

## Send plan rules

1. Run hygiene first unless you pass no suppression list; suppressed rows are skipped.
2. Clean leads are scored and sorted by ICP score descending, then `lead_id`.
3. Leads below `--min-tier` (default C) are skipped.
4. Domains with a cap of 0 are not used.
5. Each day assigns leads round-robin across sending domains sorted by health score, within each domain's daily cap, for the requested number of days (`--days`, default 5).
6. Eligible leads left after the window are listed under `unassigned_capacity`.

## Sample files

- `templates/leads.csv`: 24 fictional leads for the 2026-12-16 snapshot
- `templates/domains.csv`: 5 fictional sending domains with 30-day counts and auth status
- `templates/icp-config.json`: editable ICP targets, weights, bands and default cap
- `templates/suppressions.txt`: sample email and domain suppression entries
- `examples/sample-report.md`: full Markdown send plan report
- `examples/sample-plan.json`: machine-readable send plan
- `examples/sample-deliverability.json`: domain health report
- `examples/sample-hygiene.json`: clean and suppressed row split with reasons
- `examples/sample-icp.json`: ranked ICP fit report
- `examples/sample-queue.csv`: day-by-day send queue

## Tests

```bash
cd oss-cold-outbound-deliverability-icp-pack
python3 -m unittest discover -s tests -v
```

The test suite covers config validation, email canonicalization, each hygiene reason, domain validation, every deliverability threshold and action cap, hand-calculated ICP scores, tier boundaries, plan capacity limits, CLI exit codes, scaffold behavior and the committed sample outputs.

## Free CLI vs paid ops pack

The starter is free and MIT licensed. It runs locally from CSV files and gives you the audit trail and planning logic.

The paid [Cold Outbound Deliverability & ICP Ops Pack](https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles) ($99 one-time, Gumroad Merchant of Record) adds the no-code rollout pieces:

- 3-node n8n workflow (`cold-outbound-deliverability-icp-pack_workflow.json`)
- 650-row structured sample dataset (`cold-outbound-deliverability-icp-pack_sample_650.csv`)
- Notion workspace blueprint (`NOTION_TEMPLATE.md`)
- ROI spreadsheet calculator (`cold-outbound-deliverability-icp-pack_calculator.csv`)
- Quickstart setup playbook (`PLAYBOOK.md`)

Use the free CLI first. Buy the pack when you want the scheduled n8n pipeline, the 650-row dataset and the Notion rollout templates without wiring them yourself. The Gumroad page is the only checkout and handles VAT and sales tax invoices.

## FAQ

**Does outboundops send my lead or domain data anywhere?**
No. It reads CSV files from local disk and prints to stdout. The package has no network code, telemetry, login or API key.

**How are Gmail duplicates handled?**
Addresses are lowercased, `+tag` suffixes are removed, and dots are removed from the local part on `gmail.com` and `googlemail.com`. `jane.doe+events@gmail.com` and `janedoe@gmail.com` count as the same contact.

**What bounce and complaint rates move a domain to pause?**
A bounce rate of 5% or more, or a complaint rate of 0.3% or more, pauses the domain with a cap of 0. A missing SPF, DKIM or DMARC record gives `fix_auth` with a cap of 0 first.

**Are the sample companies and domains real?**
No. All 24 leads and 5 sending domains use reserved `.example` names and exist to verify the schema, formulas and tests for a 2026-12-16 snapshot.

**Does the free starter include an n8n workflow?**
No. The free starter is the local Python CLI. The paid pack adds a 3-node n8n workflow, a 650-row sample dataset, a Notion blueprint, an ROI calculator and a setup playbook.

## License

MIT. See [LICENSE](LICENSE).
