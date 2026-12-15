# Remote Jobs Ops Pack — Setup Playbook

A one-time $99 operating kit for recruiting ops teams, talent researchers and boutique agencies
that want a repeatable daily remote-jobs feed without paying per-seat sourcing software. It ships an
importable n8n workflow, a 500-row real Jobicy remote-job snapshot, a Notion tracker blueprint, an
ROI calculator and this guide.

## What is in the ZIP

- `remote-jobs-ops-pack_workflow.json` — 4-node n8n workflow: daily schedule, Jobicy HTTP request, normalization Code node and Google Sheets append.
- `remote-jobs-ops-pack_sample_500.csv` — 500 real public Jobicy remote job listings across 13 columns, fetched on 2026-12-15.
- `NOTION_TEMPLATE.md` — two-database Notion blueprint (Remote Jobs and Recruiting Pipeline) with three saved views and formulas.
- `remote-jobs-ops-pack_calculator.csv` — spreadsheet ROI model with live formulas.
- `PLAYBOOK.md` — this file.

## What the sample CSV is and is not

The 500 rows are real public Jobicy listings fetched from the Jobicy API on 2026-12-15. Every row has
its Jobicy job id, title, company, category, job type, experience level, location, published date,
expiry date, source URL and tags. It is a point-in-time snapshot: remote jobs close, change or get
filled, so open the job URL before applying or sharing a role with a candidate.

## Quickstart (about 10 minutes)

1. Unzip the pack into a folder you control.
2. Open `remote-jobs-ops-pack_calculator.csv` in Excel, Google Sheets or LibreOffice. Replace the
   Inputs with your own monthly volume, review minutes, coverage share, hourly rate and tool costs.
   The default 500 postings per month produce 10.00 hours saved per month, $650.00 monthly time
   value, $7,512.00 net annual value, a 4.81-day payback on the $99 pack and $7,413.00 first-year
   net after the pack price.
3. Create a Google Sheet with one tab named `Remote Jobs`. Import
   `remote-jobs-ops-pack_sample_500.csv` into that tab so the header row matches the workflow's
   column names.
4. In n8n (cloud or self-hosted), choose **Workflows > Import from File** and pick
   `remote-jobs-ops-pack_workflow.json`.
5. Open the **Append to Remote Jobs sheet** node, connect your Google Sheets credential and replace
   `YOUR_SPREADSHEET_ID` with your spreadsheet id. The workflow ships inactive so the first test
   never writes until you run it.
6. Click **Test workflow** once to append the current Jobicy rows to your sheet.
7. Turn the workflow active when the test looks right. It runs daily at 07:00 and appends up to 100
   current Jobicy jobs per run.

## What the workflow does

- **Daily remote jobs sync** fires once a day at 07:00.
- **Fetch Jobicy remote jobs** calls the public Jobicy API endpoint
  `https://jobicy.com/api/v2/remote-jobs?count=100` with a plain GET request and no API key.
- **Normalize Jobicy rows** turns each job in the `jobs` array into one flat row with the 13 CSV
  columns: `job_id`, `title`, `company`, `category`, `job_type`, `experience_level`, `location`,
  `published_at`, `expires_at`, `url`, `source`, `tags`, `fetched_at`.
- **Append to Remote Jobs sheet** appends every normalized row to your Google Sheet.

## Column dictionary

| Column | Meaning |
| --- | --- |
| `job_id` | Jobicy job id |
| `title` | Job title |
| `company` | Employer or company name |
| `category` | Jobicy industry or category |
| `job_type` | Full-Time, Part-Time, Contract, Freelance or similar |
| `experience_level` | Entry, Junior, Mid-level, Senior, Director, Executive or empty |
| `location` | Jobicy's location or region restriction, e.g. Germany, UK, Worldwide |
| `published_at` | ISO timestamp when Jobicy published the row |
| `expires_at` | ISO timestamp when the listing expires |
| `url` | Public Jobicy listing URL |
| `source` | Always `jobicy` for rows from this workflow |
| `tags` | Semicolon-separated category, job type and experience level values |
| `fetched_at` | Date the row was pulled (2026-12-15 in the sample snapshot) |

## Honest limits

- It is not a hosted job board, ATS, recruiting CRM or candidate database. You run n8n and supply
  your own Google Sheets credential.
- The workflow reads Jobicy's public API and appends the first 100 jobs returned per run; it does not
  read LinkedIn, Indeed, Greenhouse or other boards and does not guarantee that every Jobicy job is
  fetched.
- The 500-row CSV is a point-in-time snapshot from 2026-12-15, not a live feed. Listings can close
  and compensation or location fields can change after the snapshot.
- Jobicy's API terms and availability can change; check them before running at high frequency. The
  workflow ships inactive.
- The ROI defaults are illustrative inputs for one team; replace them with your own numbers.

## Price, guarantee, support and license

One-time purchase of $99 with instant ZIP download. Gumroad is the merchant of record and issues
the VAT or sales-tax invoice at checkout.

60-day money-back guarantee: if the pack does not do what this page says, email
benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount
is refunded.

Support: benthepythondev0@gmail.com. License: one team, unlimited internal use; resale or
redistribution of the files is not allowed.
