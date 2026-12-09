# Listing research: Agency Automated Client KPI & Alerting Pack

The pack is a one-time $49 Gumroad download for small agencies that report on client marketing
performance. This file records what the listing promises, what the pack delivers, and what the
category leaders charge, so a later job can move the copy or the price on evidence instead of taste.

Live listing: https://benthepythondev.gumroad.com/l/vqblwh

## What the listing promises

Five files: an importable n8n workflow, a 300-row sample CSV, a Notion dashboard blueprint, an ROI
calculator CSV and a quickstart playbook. The audit checks each claim against the ZIP Gumroad serves;
the ZIP also carries the alert rules file and the client report page, which the copy does not name.

## Category and competitors (read 2026-12-09)

| Tool | Price seen | What it sells | What it leaves to us |
| --- | --- | --- | --- |
| AgencyAnalytics | $20 per client per month billed annually, https://agencyanalytics.com/pricing | 80+ integrations, white-label reports, client logins; the page claims 7,000 agencies | A one-time price and no per-client fee |
| DashThis | from $44/mo billed yearly for 3 dashboards and 15 sources, https://dashthis.com/pricing/ | Fast recurring dashboards on a template library | The alert thresholds and the arithmetic, which DashThis keeps inside the account |
| Whatagraph | from €699/mo billed annually, https://whatagraph.com/pricing | Enterprise reporting agents, monitoring and alerting included | Any budget below four figures a month |
| Databox | $399/mo billed annually ($499 monthly), https://databox.com/pricing | Metric layer, AI analyst, 20,000+ businesses claimed | The whole CSV-in, report-out path for an agency with six accounts |

The category sells an account, not a file. That is the gap this pack takes: the buyer keeps their own
sheet, their own thresholds and their own report page, and pays once.

## Voice

Taken from an AgencyAnalytics customer case study, https://agencyanalytics.com/company/customers/kim-walker
(Shop Marketing Pros, 77 clients):

> Before using AgencyAnalytics, our reporting was fragmented with various Google Sheets and reports from
> different programs. We had to utilize multiple plug-ins and integrations to gather data, and even then,
> we could not truly get an accurate picture of performance.

The same page says the agency was spending "up to 270 monthly billable hours on reporting". The wish is
not more charts: it is one place where the numbers are the same every time, and a way to know which
account needs a call.

## Feature baseline

Each item is a claim a buyer can check on the delivered files. Marked baseline means the QA run must
show it pass or fail one by one.

- [x] baseline The ZIP Gumroad serves carries the sample CSV, the workflow, the alerts config, the calculator, the Notion blueprint, the playbook and the report page.
- [x] baseline The sample CSV holds 300 rows, five clients, two channels, 30 days, and the eight columns the workflow parses.
- [x] baseline The workflow computes KPIs and alerts from the sample with no credential (fetch, parse, compute).
- [x] baseline The thresholds inside the workflow equal `agency-client-reporting-pack_alerts.json`.
- [x] baseline The report's headline figures equal the totals of the CSV in the same ZIP.
- [x] baseline The client picker shows that client's figures, and only that client's alerts.
- [x] baseline The alert ledger filters by severity and names the rule that fired.
- [x] baseline The report opens offline (no network request) and prints.
- [x] baseline The calculator recomputes from its own inputs instead of holding pasted results.
- [x] baseline The Notion blueprint defines two databases with formula properties and three named views.

## Why the sample data is invented

Competitor dashboards show real client data behind a login. A pack cannot ship a client's ad account, and
inventing "benchmarks" would be a claim nobody can check. The sample is generated from a fixed seed so the
arithmetic in the report is exactly the arithmetic in the CSV, with two faults planted (a two-day tracking
gap and a rising cost per lead) so the alerting is visible before a buyer connects anything.
