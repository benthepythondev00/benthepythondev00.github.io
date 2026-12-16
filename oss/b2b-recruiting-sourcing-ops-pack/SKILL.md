---
name: b2b-recruiting-sourcing-ops-pack
description: Free CLI that normalizes recruiting sourcing exports (CSV or JSON) into a duplicate-free ATS handoff, maps stage aliases, flags bad emails and comp values, and writes Notion-ready CSV plus a JSON report. Use when a recruiting ops team needs to clean candidate exports from LinkedIn, Wellfound, Greenhouse, Lever or a spreadsheet before importing them into an ATS or Notion pipeline.
---

# B2B Recruiting Sourcing & ATS Ops Pack (free starter CLI)

`ats-ops` is a Python 3.11+ standard-library CLI that turns raw candidate exports into a clean ATS handoff. No account, API key or network call.

- Free CLI and docs: https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/b2b-recruiting-sourcing-ops-pack
- Paid sibling pack ($79 one-time, n8n workflow, 600-row sample, Notion blueprint, ROI spreadsheet): https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a candidate or sourcing export with mixed headers or stage names and needs one normalized file to import into an ATS, webhook or Notion table. It supports candidate exports and the 5-column schema from the B2B Recruiting Sourcing & ATS Ops Pack (`id, entity_name, metric_value, currency, captured_at`).

Not for: scraping job boards, sending outreach, storing candidate data in a hosted database, or replacing an ATS.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack
python3 ats_ops.py normalize path/to/export.csv --out ats-ops-out
```

The command prints a one-line JSON summary and writes `candidates.jsonl`, `ats_handoff.json`, `notion.csv`, `duplicates.csv` and `report.json` into `ats-ops-out/`.

Audit only, no files written:

```bash
python3 ats_ops.py audit path/to/export.csv
```

Model payback for the pack assumptions (4.5 hours saved per week, $75 per hour, $129 per month SaaS replaced, $79 pack price):

```bash
python3 ats_ops.py payback
```

Add `--strict` to `normalize` or `audit` to exit 1 when there are duplicates or warnings.

## Input fields

Aliases accepted (case-insensitive): `candidate_id` (`id`), `candidate_name` (`entity_name`, `name`, `full_name`), `role` (`job_title`), `requisition_id`, `stage` (`status`, `pipeline_stage`), `email`, `source`, `comp_amount` (`metric_value`, `salary`), `currency`, `captured_at`.

Stages map to: `sourced`, `screened`, `submitted`, `interview`, `offer`, `hired`, `rejected`; unknown values become `unknown` and keep the original text in `stage_raw`.

## Output

`ats_handoff.json` has `generated_by`, `count` and a `candidates` array with `candidate_id`, `candidate_name`, `role`, `requisition_id`, `stage`, `email`, `source`, `comp_amount`, `currency` and `captured_at`. `notion.csv` uses the headers `Requisition ID`, `Role / Entity`, `Comp Metric`, `Currency`, `Captured Timestamp`, `Pipeline Stage`.

## Limits

- No scraping, no ATS API calls, no email sending, no persistent storage.
- Invalid emails are dropped from the handoff and flagged in `report.json`; non-numeric comp values are written as empty while negative values are kept and flagged.
- The output is deterministic for the same input. Unknown stage names are never guessed.

## Attribution

- Free tool page: https://benthepythondev00.github.io/oss/b2b-recruiting-sourcing-ops-pack/
- Paid pack on Gumroad ($79 one-time): https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Buyer guide: https://listingrail.com/packs/b2b-recruiting-sourcing-ats/
