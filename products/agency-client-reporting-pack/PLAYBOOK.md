# Setup playbook

A monthly client KPI report is three things: the numbers, the thresholds that decide what needs a
call, and a page the client can read in a minute. This pack gives you all three in a form you can run
in an hour and repeat on the first working day of every month.

## What is in the pack

| File | What it is |
| --- | --- |
| `agency-client-reporting-pack_sample_300.csv` | 300 channel-days: five client accounts, two channels, November 2026. Same columns your export uses. |
| `agency-client-reporting-pack_workflow.json` | n8n workflow that reads a CSV, computes the KPIs and raises the alerts. Runs on the sample the moment you import it. |
| `agency-client-reporting-pack_alerts.json` | The client budgets and cost-per-lead targets, and the six alert rules with their thresholds. One place to tune. |
| `report/index.html`, `report/app.css`, `report/app.js` | The client report, one page, phone and print ready. Figures are computed before the page is written, so the screen cannot drift from the data. |
| `NOTION_TEMPLATE.md` | Two Notion databases and three views for the month-to-month board. |
| `agency-client-reporting-pack_calculator.csv` | The time model: clients, hours per report before and after, blended rate, payback. Formula cells, not pasted numbers. |
| `PLAYBOOK.md` | This file. |

## Step 1: see it work before you change anything

1. In n8n, choose Import from File and pick `agency-client-reporting-pack_workflow.json`.
2. Press Execute workflow. Nothing needs a credential: `Fetch KPI rows` reads the pack's public sample
   CSV, `Parse KPI CSV` splits it, and `Compute KPIs and alerts` returns one item per client.
3. Open the last node's output. Each item has the client, its KPI block, and the alerts that fired.

The sample carries two faults on purpose, so you can see the alerting: Halcyon Fitness' cost per lead
runs over its target and jumps in the last week, and Northwind Dental's Meta pixel records no leads on
18 and 19 November while spend keeps delivering.

## Step 2: point it at your own numbers

The workflow expects the report CSV's columns, in any order:

`date, client, channel, impressions, clicks, cost_usd, conversions, revenue_usd`

`date` is ISO (`2026-11-30`), `conversions` is leads or orders, `revenue_usd` is what those conversions
were worth. Two ways to feed it:

- Keep the HTTP node and give it a URL that returns the CSV. A Google Sheet published to the web as
  CSV works, and so does your warehouse's export endpoint.
- Replace `Fetch KPI rows` with a Google Sheets read of a sheet that holds the same columns, then wire
  it into `Parse KPI CSV`.

Nothing downstream changes. The two send nodes, `Email the digest` and `Append alert log`, ship
disabled: fill in the addresses and the sheet id, connect your SMTP or Google Sheets credential, then
enable them.

## Step 3: set each client's budget and target

Open `agency-client-reporting-pack_alerts.json`. Each entry in `clients` carries `budget` (the monthly
media budget you agreed) and `target_cpl` (what a lead is allowed to cost). The same list is inside
the workflow's `Targets and thresholds` node. Change both, or edit only the node and re-export, but
keep them equal: the report's figures and the workflow's alerts come from this one list.

## Step 4: tune the six rules

| Rule id | Fires when | Default | Raise or lower it when |
| --- | --- | --- | --- |
| `cpl_over_target` | Cost per lead is more than 15% over the client's target | 15% margin | The account has a long sales cycle and month-to-month swings of 20% are normal. |
| `budget_over` | More than 105% of the monthly budget is spent | 105% | You bill media on a fixed fee and want an alert the moment spend passes 100%. |
| `budget_under` | Less than 60% of the budget is spent when the month closes | 60% | Small accounts legitimately underspend; drop it to 40% for them. |
| `ctr_below_floor` | A channel's click-through rate is under 2.0% (Google) or 1.5% (Meta) | per channel | Only if you report on channels with different norms, such as display. |
| `zero_lead_days` | Two or more days in a row with spend over $100 and no leads | 2 days, $100 | Raise the floor to where a day's spend is real money for that account. |
| `cpl_week_spike` | Cost per lead is more than 25% above the 7 days before | 25% | Tighten to 15% once the tracking is trusted. |

Every rule reports the numbers that made it fire, so the alert reads as a finding, not as a colour.

## Step 5: the monthly run, about 25 minutes for six clients

1. Export the month's channel rows, or let the schedule fire on the 1st at 07:00.
2. Run the workflow. Read the alerts first, the totals second.
3. Open `report/index.html` in a browser. Choose a client in the picker, or leave it on All clients.
4. Press Copy summary for the email, or print to PDF for the attachment. Both come from the same view.
5. Log the alerts in the Notion board and tick `Report sent`. That checkbox is the only manual field.

## Step 6: make the report yours

The report's chrome says `Client KPI report`. Replace that wordmark with your agency's name in
`report/index.html` after the pack is unzipped, and keep the rest as it is. The page has no external
requests, no fonts to load and no analytics, so it opens from an email attachment and prints the same
way it renders.

## Step 7: check the arithmetic once

`agency-client-reporting-pack_calculator.csv` is a spreadsheet, not a claim. Put your own numbers in
the Inputs rows and read the Summary rows. The pack's own figures come from the sample: 6 clients, one
report each, 3.5 hours per report before and 25 minutes after, at a $65 blended rate. That is 21 hours
before, 2.5 hours after, 18.5 hours saved a month, $1,202.50 of time, and the $49 price back inside
two days of saved work. Change the inputs to your own and the summaries follow.

## Honest limits

- The sample CSV is invented. Five plausible accounts, 300 channel-days, generated so the arithmetic
  in the report is exactly the arithmetic in the file. It is there to test your mapping, not to claim
  market benchmarks.
- The workflow reads a CSV over HTTP. It does not call the Google Ads, Meta or GA4 APIs: those need
  per-client OAuth grants, and a pack cannot ship your credentials. Export from your platform or your
  warehouse and keep the column names.
- Revenue is the `revenue_usd` column. If you do not have closed revenue per lead, leave the column at
  zero and the report shows revenue as `$0.00` rather than inventing a return.
- The report is one page of KPIs plus alerts. It is not an attribution model and it does not deduplicate
  a lead that arrived through two channels.
