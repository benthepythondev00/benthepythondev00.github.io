---
name: cold-outbound-deliverability-icp-ops
description: "Audit a cold outbound lead CSV, check sending domain deliverability and ICP fit, and build a capped day-by-day send plan with the local outboundops CLI. Use when asked to clean a lead list, size safe daily volume, or rank ICP fit; no upload, account or API key."
---

# Cold Outbound Deliverability & ICP Ops (outboundops)

A local, zero-dependency Python CLI that cleans a lead list, scores ICP fit, checks sending domain authentication and 30-day bounce and complaint rates, and builds a day-by-day send queue within each domain's safe daily cap. It is the free open-source starter for the Cold Outbound Deliverability & ICP Ops Pack.

- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-cold-outbound-deliverability-icp-pack
- Docs: https://benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack/
- Paid ops pack ($99 one-time): https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=oss_starter&utm_medium=agent_skill&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a lead export and a sending domain snapshot and wants to:

- validate a leads CSV and a sending domains CSV before loading them into another tool;
- clean a lead list for invalid syntax, duplicates, role mailboxes, free providers, disposable domains and company-domain mismatches;
- score leads by ICP fit with an explainable points breakdown;
- check SPF, DKIM and DMARC status and 30-day bounce and complaint rates per sending domain;
- build a day-by-day send plan that respects each domain's safe daily cap.

Do not use it for sending email, checking live DNS records, verifying mailboxes over SMTP or changing DNS. It is local analysis on CSV files.

## Install and run

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-cold-outbound-deliverability-icp-pack
python3 -m outboundops validate templates/leads.csv --domains templates/domains.csv
python3 -m outboundops deliverability templates/domains.csv --format json
python3 -m outboundops clean templates/leads.csv --suppressions templates/suppressions.txt --format json
python3 -m outboundops icp templates/leads.csv --suppressions templates/suppressions.txt --format json
python3 -m outboundops plan templates/leads.csv templates/domains.csv --suppressions templates/suppressions.txt --as-of 2026-12-16 --format json
```

Python 3.9 or newer. No pip packages are required. Install the console script with `python3 -m pip install ./oss-cold-outbound-deliverability-icp-pack` if you want `outboundops` on PATH.

## Input schema

Leads CSV required columns: `lead_id`, `email`, `company_domain`, `industry`, `employees`, `title`. Optional: `company_name`, `revenue_band`, `tech_stack`.

Sending domains CSV required columns: `domain`, `sent_30d`, `bounced_30d`, `complained_30d`, `spf`, `dkim`, `dmarc`, `warmup_days`. Optional: `daily_cap`.

Suppression list: one entry per line. Full emails match by canonical address, `@domain` matches that domain and its subdomains, and a bare domain also matches its subdomains.

Use `--as-of YYYY-MM-DD` on `plan` for a fixed report date. Without it the CLI uses today.

## Scoring rules

Hygiene suppresses rows with reasons `invalid_email`, `suppressed`, `duplicate`, `role_based`, `free_provider`, `disposable_domain` or `domain_mismatch`. A row can list more than one reason.

Deliverability health starts at 100. Each missing SPF, DKIM or DMARC record subtracts 15. Bounce rate subtracts 10 at 1%, 25 at 2% and 40 at 5%. Complaint rate subtracts 10 at 0.1%, 25 at 0.3% and 35 at 0.5%. Warmup under 21 days subtracts 5, under 14 days 10 and under 7 days 20. Actions are `fix_auth` (any auth fail, cap 0), `pause` (bounce 5% or more or complaints 0.3% or more, cap 0), `warmup` (warmup under 14 days, cap up to 10), `ramp` (warmup under 21 days or score below 70, cap up to 20) and `scale` (requested cap, default 40).

ICP scoring adds points for target industry (25), employee band (20, or 10 near band), target revenue band (15), senior title (20, or 10 for influencer title) and matching tech tools (5 each, capped at 15). The score caps at 100. Default tiers: A at 75 or more, B at 50, C at 25, D below 25. Override targets, weights and bands with `--config icp-config.json`. Unknown config keys are rejected.

## Output

`deliverability --format json` returns `summary` (`domains`, `active_domains`, `blocked_domains`, `daily_capacity`, `total_sent_30d`, `actions`) and `domains` rows with bounce and complaint rates, auth flags, `failed_auth`, `warmup_days`, `health_score`, `action`, `daily_cap` and `next_step`.

`clean --format json` returns `summary`, `by_reason`, `clean` rows and `suppressed` rows with `reasons`.

`icp --format json` returns `summary` (including `tier_counts`) and `leads` sorted by score with `signals`.

`plan --format json` returns `summary`, `domains`, `queue` rows with `assigned_domain` and `day`, plus `skipped` lists for hygiene, below ICP floor and unassigned capacity.

## Boundaries

- The starter does not resolve DNS, verify mailboxes, send email, schedule runs or write to Google Sheets or Notion. The paid Cold Outbound Deliverability & ICP Ops Pack provides the 3-node n8n workflow, 650-row dataset, Notion blueprint, ROI calculator and setup playbook.
- All timestamps and counts come from the CSV files you provide. The CLI makes no network calls and keeps no state.
