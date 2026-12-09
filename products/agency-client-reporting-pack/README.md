# Agency Automated Client KPI & Alerting Pack

A monthly client report and the alerting that tells you which account needs a call, built from one CSV
of channel performance. Import the n8n workflow, press execute, and it computes spend, leads, cost per
lead, click-through rate and return on ad spend per client, raises the alerts you set thresholds for,
and writes a one-page report the client can read on a phone.

Five clients, two channels, 300 channel-days of sample data are included, with two faults planted so
you can watch the alerts fire before you point it at your own export.

## What is inside

| File | Use |
| --- | --- |
| `agency-client-reporting-pack_workflow.json` | n8n workflow: fetch CSV, parse, compute KPIs and alerts, email digest, append alert log. Runs on the sample without a credential. |
| `agency-client-reporting-pack_sample_300.csv` | 300 rows: `date, client, channel, impressions, clicks, cost_usd, conversions, revenue_usd`. |
| `agency-client-reporting-pack_alerts.json` | Client budgets, cost-per-lead targets and the six alert rules. |
| `report/index.html` | The client report: headline figures, leads per day, channel split, the alert ledger, and the client table. Mobile and print ready. |
| `NOTION_TEMPLATE.md` | Two databases and three views for the month-to-month board. |
| `agency-client-reporting-pack_calculator.csv` | The time model: hours per report before and after, blended rate, payback. |
| `PLAYBOOK.md` | Setup in seven steps, the rule tuning table, the monthly run, and the limits. |

## Three steps to see it work

1. Import `agency-client-reporting-pack_workflow.json` into n8n and press Execute workflow. It reads the
   pack's public sample CSV, so the KPIs and alerts compute with no credentials.
2. Open `report/index.html`. Every figure on it comes from that CSV, computed before the page was
   written, so the screen and the data cannot disagree.
3. Change a budget or a target in `agency-client-reporting-pack_alerts.json`, rebuild, and watch the
   alert list follow.

## What it measures

Cost per lead is spend divided by leads. Click-through rate is clicks over impressions, with a floor per
channel. Budget used is spend against the monthly budget in the alerts file. Cost per lead change compares
the last seven days with the seven before, so a quiet weekend is not read as a trend. Return on ad spend
is the revenue you record against spend. The report's "How these numbers are worked out" panel carries
the same definitions.

## The six alert rules

Cost per lead over the client's target, spend over budget, budget unspent, click-through below the
channel floor, two or more days of spend with no leads, and a cost-per-lead jump against the previous
week. Each rule names the numbers that made it fire, so an alert says what happened and what to check.

## Limits worth knowing

The sample data is generated to demonstrate the schema. The workflow reads a CSV over HTTP and does not
hold ad-platform API credentials, because those are per-client OAuth grants. The report is a template:
put your agency's name in the chrome before you send it.

Requires n8n 1.40 or newer for the node versions used. The report needs no network and no build step.
