# Notion dashboard blueprint

Two databases and three views. The client report the pack generates is the monthly artefact; this is
the living board an account manager keeps between reports. Build it once, then duplicate the month.

## Database 1: `Client KPI` (one row per client per month)

| Property | Type | Formula or options | Notes |
| --- | --- | --- | --- |
| Account | Title | text | The client name, exactly as it appears in the CSV `client` column. |
| Month | Date | first day of the month | One row per month, so the same client has a history. |
| Spend | Number | currency, 2 decimals | From the CSV `cost_usd` column, summed per client and month. |
| Leads | Number | integer | From the CSV `conversions` column. |
| Target CPL | Number | currency, 2 decimals | Copy the target from `agency-client-reporting-pack_alerts.json`. |
| CPL | Formula | `round(prop("Spend") / prop("Leads") * 100) / 100` | Blank-safe version: `if(prop("Leads") == 0, 0, round(prop("Spend") / prop("Leads") * 100) / 100)`. |
| Variance | Formula | `round((prop("CPL") - prop("Target CPL")) * 100) / 100` | Positive means over target. |
| Status | Formula | `if(prop("Leads") == 0, "No leads", if(prop("CPL") > prop("Target CPL") * 1.15, "Over target", if(prop("CPL") > prop("Target CPL"), "Watch", "On target")))` | Uses the same 15% margin as the alert rule. |
| Alerts | Relation | to `Alert log` | Link the alerts the month's run raised for this client. |
| Report sent | Checkbox | checked by hand | The only field a person ticks. |

## Database 2: `Alert log` (one row per alert)

| Property | Type | Formula or options | Notes |
| --- | --- | --- | --- |
| Alert | Title | text | The alert headline from the run, for example `Cost per lead $35.10 against a $28.00 target`. |
| Client | Relation | to `Client KPI` | The account the alert belongs to. |
| Rule | Select | `cpl_over_target`, `budget_over`, `budget_under`, `ctr_below_floor`, `zero_lead_days`, `cpl_week_spike` | Same ids as the JSON and the workflow. |
| Severity | Select | `high`, `medium` | Comes from the rule, not from the reader. |
| Raised | Date | created time | Set by the workflow or by hand when you import the month. |
| State | Select | `Open`, `Acked`, `Closed` | What the account manager changes. |
| Detail | Text | text | The second line of the alert, which says what to check. |
| Owner | Person | people | Who is chasing it. |

## Views

| View | On | Layout | Filter | Sort |
| --- | --- | --- | --- | --- |
| `Clients this month` | Client KPI | Table | `Month` is within the current month | `Variance` descending |
| `Open alerts` | Alert log | Board, grouped by `Severity` | `State` is `Open` | `Raised` ascending |
| `Month summary` | Client KPI | Table, grouped by `Report sent` | none | `Account` ascending |

## Setup order

1. Create `Client KPI` with the properties above, then `Alert log` and its relation back.
2. Add the three views with the filters and sorts in the table.
3. Duplicate `Clients this month` for each new month, or add one row per client per month.
4. When the workflow emails a digest, paste each alert into `Alert log` with its rule id and severity.
   The rule ids in the JSON are the same strings, so nothing has to be retyped by hand.
