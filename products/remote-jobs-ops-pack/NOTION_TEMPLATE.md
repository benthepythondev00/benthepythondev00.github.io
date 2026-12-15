# Notion dashboard blueprint — Remote Jobs Ops Pack

Two databases and three saved views, built in about 15 minutes. Field names match the CSV columns
so a CSV import lands in the right columns. The workflow writes to Google Sheets first; you can copy
or sync the same rows into Notion whenever you want the pipeline view.

## 1. Remote Jobs database

Create a database called **Remote Jobs** and use the CSV import (new page -> Import -> CSV ->
`remote-jobs-ops-pack_sample_500.csv`). Notion imports every column as text, so change the types
after the import:

| Property | Type | Settings |
| --- | --- | --- |
| Title | Title | the `title` column |
| Job ID | Text | Jobicy job id, unique per row |
| Company | Text | the `company` column |
| Category | Multi-select | e.g. Marketing & Sales, Development, Design, Customer Support |
| Job Type | Multi-select | e.g. Full-Time, Part-Time, Contract, Freelance |
| Experience Level | Select | Entry, Junior, Mid-level, Senior, Director, Executive, or empty |
| Location | Text | Jobicy's location or region restriction, e.g. Germany, UK, Worldwide |
| Published | Date | `published_at` |
| Expires | Date | `expires_at` |
| Apply URL | URL | `url` |
| Source | Select | jobicy |
| Tags | Multi-select | `tags` split on `;` |
| Fetched | Date | 2026-12-15 snapshot date |
| Days Since Posted | Formula | `dateBetween(now(), prop("Published"), "days")` |
| Closing Soon | Formula | `if(prop("Expires") < dateAdd(now(), 7, "days"), "yes", "no")` |

If you would rather type rows than import the CSV, the two formulas above are the only calculated
properties.

### Saved view 1: New Remote Jobs (table)

Layout: Table. Columns in this order: Title, Company, Category, Job Type, Location, Published,
Expires, Apply URL. Sort Published descending. Filter Published is within the last 30 days.
This is the daily triage list.

### Saved view 2: Recruiting Pipeline (board)

The second database, **Recruiting Pipeline**, holds the roles you decide to pursue:

| Property | Type | Settings |
| --- | --- | --- |
| Role | Title | Job title and company, e.g. "Senior PR Manager — Wellhub" |
| Job | Relation | Links to Remote Jobs |
| Stage | Select | Watching, Applying, Screened, Interview, Offer, Closed |
| Priority | Select | High, Medium, Low |
| Owner | Person | Recruiter or ops person responsible |
| Next Action | Date | Next follow-up date |
| Notes | Text | Fit notes, salary notes, contact name |
| Days In Stage | Formula | `dateBetween(now(), prop("Stage Changed"), "days")` |
| Stage Changed | Date | Update when Stage changes |

Layout: Board, grouped by Stage in the order Watching, Applying, Screened, Interview, Offer,
Closed. Card properties: Company, Priority, Owner, Next Action. This is the weekly recruiting ops
review view.

### Saved view 3: Follow-ups Due (table)

On **Recruiting Pipeline**, add a table view filtered to Stage is not Closed and Next Action is on
or before today, sorted by Next Action ascending, showing Role, Company, Stage, Owner and Next
Action. Use it each morning so no application or reply goes stale.

## 3. How the views work together

1. Run the n8n workflow in the pack to append the latest Jobicy rows to your Google Sheet, or import
   a newer CSV into **Remote Jobs**.
2. Open **New Remote Jobs** first and move the roles worth pursuing into **Recruiting Pipeline**.
3. Set Stage, Priority, Owner and Next Action on each role.
4. Work **Follow-ups Due** every morning; move Stage as the conversation advances.

## Important limits

The CSV is a point-in-time snapshot of public Jobicy listings fetched on 2026-12-15. Jobicy listings
expire and change, and the workflow fetches the first 100 current jobs per run from the public API.
Always open the Apply URL to confirm a role is still open before applying or contacting anyone.
Notion is a tracker, not a job board or an applicant tracking system.
